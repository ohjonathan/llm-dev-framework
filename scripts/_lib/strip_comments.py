#!/usr/bin/env python3
"""Comment-aware post-filter for scripts/grep-code-only.sh (issue #91).

Reads `git grep -nE` output (``path:line:content``) on stdin and a
``--pattern`` (the same ERE git-grep was run with). For each matched
line it computes the line's CODE REGION — the source text with any
UNAMBIGUOUS trailing comment removed — and re-tests the pattern against
that code region. A line SURVIVES (is printed verbatim) iff we CANNOT
prove its only match lay inside a comment; a line whose match is
PROVABLY comment-only is dropped.

The single hard invariant (Board F charter, ABSOLUTE): comment/prose can
NEVER suppress a genuine code-only gate hit. This module is therefore
written to the safe rule "when in doubt, COUNT it" — a line is dropped
ONLY when the pattern does NOT match the line's CODE REGION under the
SAME regex engine the gate uses. Any ambiguity — a ``#`` that might be
mid-token / parameter expansion / inside a string or here-doc, an
unterminated ``/* …`` block, or a re-test engine that errors for any
reason — is resolved by KEEPING the line. We fail TOWARD firing the gate.

ENGINE PARITY (D.4 round 2): the decision "does the gate pattern still
match the CODE REGION?" is evaluated with the SAME engine the gate fires
under — POSIX ERE via ``grep -E`` — NOT Python ``re``. The gate is
``git grep -E``; Python ``re`` is a DIFFERENT dialect that mis-handles
POSIX bracket classes (``[[:space:]]``, ``[[:alpha:]]``, …): it parses
``[[:space:]]`` as the char set ``[:space]`` and so DISAGREES with the
gate about what the code region matches. Re-testing with ``grep -E``
eliminates that dialect gap entirely. If ``grep`` is unavailable or
errors for any reason, we KEEP the line (safe rule — never drop).

Multi-line state is tracked per file: shell here-doc bodies and quotes,
ANSI-C quotes, JS template literals, Python triple-quoted string regions,
and open C/SQL block comments. Inside a
string/here-doc region, NO comment stripping happens (the text is
string/code content and counts). Inside an open block-comment region, the
content is comment and may be dropped — but the moment anything is
ambiguous we revert to counting.

Because git grep is invoked with -n only (no -C/-A/-B context), the
stream contains ONLY matched lines — the ``<<EOF`` opener or ``/*`` that
begins a region is usually NOT in the stream. So multi-line state cannot
be reconstructed from the stream alone; instead, for each matched file we
read the REAL file from disk (relative to the repo root where git grep
ran) and scan it top-to-bottom to learn the true region state at each
matched line number (see precompute_line_states). If carried state is
unavailable, the matched row is force-counted.

Languages are inferred from the file extension; an unknown extension is
treated as "no known comment syntax" → the whole line is code (counts).

Exit codes:
  0 — at least one matched line survived (real code hit; gate fires)
  1 — every matched line was provably comment-only (convenience dir.)
  2 — usage / internal error
"""

import argparse
import os
import re
import shutil
import subprocess
import sys


# Per-language comment configuration.
#   line     : line-comment leaders.
#   block    : (open, close) pairs for block comments.
#   shell_hash: `#` is a comment ONLY at a word boundary (shell rule).
#   py_triple: Python-style triple-quoted strings are tracked as
#              multi-line string regions (never comments).
#   heredoc  : shell here-doc bodies are tracked as multi-line string
#              regions (never comments).
_BASH_LIKE = {
    "line": ["#"],
    "block": [],
    "shebang_aware": True,
    "shell_hash": True,
    "heredoc": True,
    "multiline_quotes": {"'", '"', "`"},
    "sq_literal": True,
    "ansi_c_quotes": True,
    "embedded_sticky": True,
    "py_triple": False,
}
_HASH_LIKE = {
    "line": ["#"],
    "block": [],
    "shebang_aware": True,
    "shell_hash": True,
    "heredoc": False,
    "multiline_quotes": set(),
    "py_triple": False,
}
_PY_LIKE = {
    "line": ["#"],
    "block": [],
    "shebang_aware": True,
    "shell_hash": False,
    "heredoc": False,
    "multiline_quotes": set(),
    "py_triple": True,
}
_C_LIKE = {
    "line": ["//"],
    "block": [("/*", "*/")],
    "shebang_aware": False,
    "shell_hash": False,
    "heredoc": False,
    "multiline_quotes": set(),
    "py_triple": False,
}
_CPP_LIKE = {**_C_LIKE, "cpp_header_names": True}
_JS_LIKE = {
    **_C_LIKE,
    "multiline_quotes": {"`"},
    "template_interpolation_sticky": True,
    "shebang_aware": True,
}
_SQL_LIKE = {
    "line": ["--"],
    "block": [("/*", "*/")],
    "shebang_aware": False,
    "shell_hash": False,
    "heredoc": False,
    # SQL string literals may span physical lines. Carry single-quote
    # state so client-line and ordinary comment classification cannot
    # suppress a genuine match that occurs inside string data. The shared
    # scanner's conservative backslash handling can only keep the state
    # open longer (an overcount), never close it early and hide a hit.
    "multiline_quotes": {"'"},
    "py_triple": False,
    "sql_client_lines": True,
}

_EXT_LANG = {
    # bash / shell — `#` line comments (word-boundary rule), `#!`
    # shebang line is code, here-doc bodies are strings.
    ".sh": _BASH_LIKE,
    ".bash": _BASH_LIKE,
    ".zsh": _BASH_LIKE,
    ".ksh": _BASH_LIKE,
    # python — `#` line comments (always, regardless of position).
    # Triple-quoted strings are STRINGS, not comments; a forbidden
    # token in a docstring still counts.
    ".py": _PY_LIKE,
    ".pyi": _PY_LIKE,
    # yaml / toml / ini / conf — `#` line comments. Treated like shell
    # for the word-boundary rule (a `#` mid-token, e.g. a colour
    # `#fff` or a fragment, is not a comment).
    ".yaml": _HASH_LIKE,
    ".yml": _HASH_LIKE,
    ".toml": _HASH_LIKE,
    ".cfg": _HASH_LIKE,
    ".ini": _HASH_LIKE,
    ".conf": _HASH_LIKE,
    # SQL — `--` line comments and `/* … */` block comments.
    ".sql": _SQL_LIKE,
    # C-family — `//` line and `/* … */` block comments.
    ".c": _CPP_LIKE,
    ".h": _CPP_LIKE,
    ".cc": _CPP_LIKE,
    ".cpp": _CPP_LIKE,
    ".hpp": _CPP_LIKE,
    ".js": _JS_LIKE,
    ".mjs": _JS_LIKE,
    ".cjs": _JS_LIKE,
    ".ts": _JS_LIKE,
    ".tsx": _JS_LIKE,
    ".jsx": _JS_LIKE,
    ".go": _C_LIKE,
    ".java": _C_LIKE,
    ".rs": _C_LIKE,
}

# String-literal delimiters honored while scanning for a comment leader.
# Backslash escapes are honored inside double/single quotes; backticks
# (shell command substitution / JS template) are treated as opaque
# spans. This is deliberately conservative: any unterminated quote runs
# to end of line, which means a `#`/`--`/`//` after it is treated as
# STILL INSIDE the string (code) — fail toward counting.
_QUOTES = {'"', "'", "`"}

# Characters that, when they immediately precede a `#` in shell, make it
# a word boundary (so `#` begins a comment). Mid-WORD `#` (preceded by a
# word char or anything not below) is NOT a comment — it is code.
#
# `{` and `}` are DELIBERATELY EXCLUDED. In shell, a `#` immediately after
# `{` is parameter LENGTH expansion (`${#var}`) and a `#` immediately
# after `}` is mid-word (`${x}#tag`) — neither begins a comment. (The
# stronger guard is the `param_depth` tracking in `find_code_region`, which
# keeps EVERY `#` inside a `${…}` span as code; this boundary set is only
# the line-local fallback for a bare `#`.)
_SHELL_WORD_BOUNDARY_BEFORE_HASH = set(" \t;&|()<>")


# ---------------------------------------------------------------------
# Multi-line region detection. We track, per file:
#   * an open Python triple-quoted string (delimiter ''' or """),
#   * an open shell here-doc (terminator word),
#   * an open C/SQL block comment.
# These functions consume a physical line and return the updated state.
# Best-effort because git grep -n streams only matched lines.
# ---------------------------------------------------------------------

_HEREDOC_RE = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
_TRIPLE_RE = re.compile(r"'''|\"\"\"")


AMBIGUOUS_OPEN = "\x00AMBIGUOUS_OPEN\x00"
_HEREDOC_OPEN_RE = re.compile(
    r"<<(-?)\s*(?:'([A-Za-z_][A-Za-z0-9_]*)'|\"([A-Za-z_][A-Za-z0-9_]*)\"|([A-Za-z_][A-Za-z0-9_]*))"
)
_CPP_DIRECT_RE = re.compile(r"(?:include_next|include|embed)\b\s*(<)")
_CPP_PROBE_RE = re.compile(
    r"\b(?:__has_include_next|__has_include|__has_embed)\s*\(\s*(<)"
)


def _escaped_at(text, index):
    slashes = 0
    index -= 1
    while index >= 0 and text[index] == "\\":
        slashes += 1
        index -= 1
    return bool(slashes % 2)


def detect_open_triple(content, open_delim):
    """Advance Python triple state with parity-aware close candidates."""
    delim = open_delim
    i = 0
    while i < len(content):
        token = None
        if content.startswith("'''", i):
            token = "'''"
        elif content.startswith('\"\"\"', i):
            token = '\"\"\"'
        if token:
            if not delim:
                delim = token
            elif token == delim and not _escaped_at(content, i):
                delim = ""
            i += 3
            continue
        if not delim and content[i] in {'"', "'"}:
            quote = content[i]
            i += 1
            while i < len(content):
                if content[i] == "\\" and i + 1 < len(content):
                    i += 2
                    continue
                if content[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        i += 1
    return delim


def scan_triple_close(content, delim):
    """Scan a physical line that starts inside a Python triple."""
    i = 0
    while i < len(content):
        at = content.find(delim, i)
        if at < 0:
            return delim, len(content)
        if not _escaped_at(content, at):
            return "", at + len(delim)
        i = at + len(delim)
    return delim, len(content)


def _sticky_trigger(text, index, state, lang, heredoc=False):
    """Return True for the contract's exact unsupported grammar triggers."""
    if index and _escaped_at(text, index):
        return False
    if heredoc:
        return text.startswith("<<", index) and not text.startswith("<<<", index)
    if state == "`":
        if lang.get("template_interpolation_sticky") and text.startswith("${", index):
            return True
        return bool(lang.get("embedded_sticky") and text.startswith("$(", index))
    if state == '"' and lang.get("embedded_sticky"):
        return (
            text.startswith("`", index)
            or text.startswith("$(", index)
            or text.startswith("${", index)
        )
    return False


def _advance_open_quote(text, index, state, lang):
    if _sticky_trigger(text, index, state, lang):
        return AMBIGUOUS_OPEN, len(text)
    c = text[index]
    if state == "$'":
        if c == "\\" and index + 1 < len(text):
            return state, index + 2
        return ("" if c == "'" else state), index + 1
    if state == "'" and lang.get("sq_literal"):
        return ("" if c == "'" else state), index + 1
    if c == "\\" and state in {'"', "'", "`"} and index + 1 < len(text):
        return state, index + 2
    return ("" if c == state else state), index + 1


def detect_open_multiline_quote(content, open_quote, lang):
    """Advance shell/JS carried quote state from proven code text."""
    carried = lang.get("multiline_quotes") or set()
    if not carried and not lang.get("ansi_c_quotes") and not open_quote:
        return ""
    state = open_quote
    local_quote = ""
    i = 0
    while i < len(content):
        c = content[i]
        if state:
            state, i = _advance_open_quote(content, i, state, lang)
            if state == AMBIGUOUS_OPEN:
                return state
            continue
        if local_quote:
            if c == "\\" and i + 1 < len(content):
                i += 2
                continue
            if c == local_quote:
                local_quote = ""
            i += 1
            continue
        if c == "\\" and i + 1 < len(content):
            i += 2
            continue
        if lang.get("ansi_c_quotes") and content.startswith("$'", i):
            state = "$'"
            i += 2
            continue
        if c in carried:
            state = c
            i += 1
            continue
        if c in {'"', "'"}:
            local_quote = c
        i += 1
    return state


def scan_multiline_quote_close(content, open_quote, lang):
    """Return (state, index just after close) for a carried quote line."""
    state = open_quote
    i = 0
    while i < len(content) and state:
        state, i = _advance_open_quote(content, i, state, lang)
        if state == AMBIGUOUS_OPEN:
            return state, len(content)
    return state, i


def _scan_heredoc_openers(text):
    """Return an ordered ``(terminator, strip_tabs)`` queue and ambiguity."""
    openers = []
    quote = ""
    i = 0
    while i < len(text):
        c = text[i]
        if quote:
            if quote == '"' and c == "\\" and i + 1 < len(text):
                i += 2
                continue
            if c == quote:
                quote = ""
            i += 1
            continue
        if c == "\\" and i + 1 < len(text):
            i += 2
            continue
        if c in {'"', "'"}:
            quote = c
            i += 1
            continue
        if text.startswith("<<<", i):
            i += 3
            continue
        if text.startswith("<<", i):
            match = _HEREDOC_OPEN_RE.match(text, i)
            if not match:
                return openers, _sticky_trigger(text, i, "", _BASH_LIKE, heredoc=True)
            terminator = match.group(2) or match.group(3) or match.group(4)
            openers.append((terminator, bool(match.group(1))))
            i = match.end()
            continue
        i += 1
    return openers, False


def detect_heredoc_open(content):
    """Compatibility projection of the queue scanner's first opener."""
    openers, _ambiguous = _scan_heredoc_openers(content)
    return openers[0][0] if openers else None


def _scan_cpp_header_name(text, i):
    """Return the bounded, tagged C/C++ preprocessing operand result."""
    introducer = next(
        (token for token in ("??=", "%:", "#") if text.startswith(token, i)),
        None,
    )
    if introducer is None or text[:i].strip():
        return None
    rest_start = i + len(introducer)
    rest = text[rest_start:]
    stripped = rest.lstrip()
    direct = _CPP_DIRECT_RE.match(stripped)
    angle = None
    if direct:
        angle = rest_start + (len(rest) - len(stripped)) + direct.start(1)
    else:
        probe = _CPP_PROBE_RE.search(rest)
        if probe:
            prefix = rest[: probe.start()]
            if "//" not in prefix and "/*" not in prefix:
                angle = rest_start + probe.start(1)
    if angle is None:
        return None
    close = text.find(">", angle + 1)
    if close < 0 or "\\" in text[angle : close + 1]:
        return "ambiguous", len(text)
    return "closed", close + 1


def _classify_sql_client_line(text):
    """Classify only the four column-zero SQL client-line families."""
    if text.startswith("#"):
        return "client-comment"
    if text.startswith(".") or text.startswith("\\"):
        return "executable"
    if re.match(r"delimiter(?=\s|$)", text, flags=re.IGNORECASE | re.ASCII):
        return "executable"
    return None


def _scan_code_regions(content, lang, in_block):
    """Return ``(count_region, seed_region, block_open)`` from one scan."""
    if lang is None:
        return content, content, in_block
    block_pairs = lang["block"]
    if in_block:
        for _opener, closer in block_pairs:
            close_at = content.find(closer)
            if close_at >= 0:
                return _scan_code_regions(content[close_at + len(closer) :], lang, False)
        return "", "", True
    if lang.get("shebang_aware") and content.lstrip(" \t").startswith("#!"):
        return content, "", False
    if lang.get("sql_client_lines"):
        kind = _classify_sql_client_line(content)
        if kind == "executable":
            return content, "", False
        if kind == "client-comment":
            return "", "", False

    count = []
    seed = []
    quote = ""
    triple = ""
    param_depth = 0
    i = 0
    while i < len(content):
        c = content[i]
        if triple:
            if content.startswith(triple, i) and not _escaped_at(content, i):
                count.append(triple)
                seed.append(triple)
                triple = ""
                i += 3
            else:
                count.append(c)
                seed.append(c)
                i += 1
            continue
        if quote:
            if _sticky_trigger(content, i, quote, lang):
                count.append(content[i:])
                return "".join(count), AMBIGUOUS_OPEN, False
            count.append(c)
            seed.append(c)
            if quote == "$'":
                if c == "\\" and i + 1 < len(content):
                    count.append(content[i + 1])
                    seed.append(content[i + 1])
                    i += 2
                    continue
                if c == "'":
                    quote = ""
            elif quote == "'" and lang.get("sq_literal"):
                if c == "'":
                    quote = ""
            else:
                if c == "\\" and quote in {'"', "'", "`"} and i + 1 < len(content):
                    count.append(content[i + 1])
                    seed.append(content[i + 1])
                    i += 2
                    continue
                if c == quote:
                    quote = ""
            i += 1
            continue

        if lang.get("py_triple") and (
            content.startswith("'''", i) or content.startswith('\"\"\"', i)
        ):
            triple = content[i : i + 3]
            count.append(triple)
            seed.append(triple)
            i += 3
            continue
        if lang.get("cpp_header_names") and (
            content.startswith("#", i)
            or content.startswith("%:", i)
            or content.startswith("??=", i)
        ):
            tagged = _scan_cpp_header_name(content, i)
            if tagged:
                if tagged[0] == "ambiguous":
                    count.append(content[i:])
                    return "".join(count), AMBIGUOUS_OPEN, False
                span = content[i : tagged[1]]
                count.append(span)
                seed.append(span)
                i = tagged[1]
                continue
        if lang.get("ansi_c_quotes") and content.startswith("$'", i):
            count.append("$'")
            seed.append("$'")
            quote = "$'"
            i += 2
            continue
        if c in _QUOTES:
            count.append(c)
            seed.append(c)
            quote = c
            i += 1
            continue
        if lang.get("shell_hash"):
            if content.startswith("${", i):
                count.append("${")
                seed.append("${")
                param_depth += 1
                i += 2
                continue
            if c == "}" and param_depth:
                count.append(c)
                seed.append(c)
                param_depth -= 1
                i += 1
                continue
        if c == "\\" and i + 1 < len(content):
            pair = content[i : i + 2]
            count.append(pair)
            seed.append(pair)
            i += 2
            continue
        matched_block = False
        for opener, closer in block_pairs:
            if content.startswith(opener, i):
                close_at = content.find(closer, i + len(opener))
                if close_at >= 0:
                    i = close_at + len(closer)
                    matched_block = True
                    break
                count.append(content[i:])
                return "".join(count), "".join(seed), True
        if matched_block:
            continue
        is_leader = False
        for leader in lang["line"]:
            if not content.startswith(leader, i):
                continue
            if leader == "#" and lang.get("shell_hash"):
                if param_depth:
                    continue
                if i and content[i - 1] not in _SHELL_WORD_BOUNDARY_BEFORE_HASH:
                    continue
            is_leader = True
            break
        if is_leader:
            return "".join(count), "".join(seed), False
        count.append(c)
        seed.append(c)
        i += 1
    return "".join(count), "".join(seed), False


def find_code_region(content, lang, in_block):
    """Compatibility projection over the single two-channel scan."""
    count_region, _seed_region, block_open = _scan_code_regions(content, lang, in_block)
    return count_region, block_open


def precompute_line_states(path, lang):
    """Return ``{line: (force_count, in_block)}``, or None if unavailable."""
    if lang is None:
        return None
    want_triple = lang.get("py_triple", False)
    want_heredoc = lang.get("heredoc", False)
    want_quotes = bool(lang.get("multiline_quotes")) or bool(lang.get("ansi_c_quotes"))
    want_block = bool(lang.get("block"))
    if not (want_triple or want_heredoc or want_quotes or want_block):
        return None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
    except (OSError, ValueError):
        return None

    states = {}
    triple_open = ""
    heredoc_queue = []
    quote_open = ""
    block_open = False
    ambiguous = False
    for idx, content in enumerate(lines, start=1):
        force_count = ambiguous or bool(triple_open) or bool(heredoc_queue) or bool(quote_open)
        states[idx] = (force_count, block_open and not force_count)
        if ambiguous:
            continue
        working = content
        if triple_open:
            triple_open, tail = scan_triple_close(content, triple_open)
            if triple_open:
                continue
            working = content[tail:]
        elif heredoc_queue:
            term, strip_tabs = heredoc_queue[0]
            candidate = content.lstrip("\t") if strip_tabs else content
            if candidate == term:
                heredoc_queue.pop(0)
            continue
        elif quote_open:
            quote_open, tail = scan_multiline_quote_close(content, quote_open, lang)
            if quote_open == AMBIGUOUS_OPEN:
                ambiguous = True
                continue
            if quote_open:
                continue
            working = content[tail:]

        _count_region, seed_region, block_open = _scan_code_regions(
            working, lang, block_open
        )
        if lang.get("sql_client_lines") and seed_region and not block_open:
            sql_seed_lang = {**lang, "sql_client_lines": False}
            _unused_count, _unused_seed, block_open = _scan_code_regions(
                seed_region, sql_seed_lang, False
            )
        if seed_region == AMBIGUOUS_OPEN:
            ambiguous = True
            states[idx] = (True, False)
            continue
        if want_triple:
            triple_open = detect_open_triple(seed_region, "")
        if want_heredoc:
            openers, heredoc_ambiguous = _scan_heredoc_openers(seed_region)
            heredoc_queue.extend(openers)
            if heredoc_ambiguous:
                ambiguous = True
                states[idx] = (True, False)
        if want_quotes and not ambiguous:
            quote_open = detect_open_multiline_quote(seed_region, "", lang)
            if quote_open == AMBIGUOUS_OPEN:
                ambiguous = True
                states[idx] = (True, False)
    return states


def _resolve_grep():
    """Return an argv prefix for a POSIX-ERE ``grep -E`` re-test, or None.

    We re-test the CODE REGION with the SAME engine the gate fires under
    (POSIX ERE), so the decision can never disagree with ``git grep -E``
    about whether the code region matches. Prefer ``grep`` (BSD/GNU both
    accept ``-E`` for ERE). Returns None if no ``grep`` is on PATH, in
    which case the caller falls back to the safe rule (keep every line).
    """
    grep = shutil.which("grep")
    if grep:
        return [grep, "-E"]
    return None


def ere_matches(grep_argv, pattern, text):
    """Return True iff ``pattern`` (POSIX ERE) matches ``text`` under the
    SAME engine the gate uses (``grep -E``).

    This is the crux of the D.4 round-2 fix: the code-region re-test runs
    through ``grep -E`` rather than Python ``re`` so POSIX bracket classes
    (``[[:space:]]``, ``[[:alpha:]]``, ``[[:digit:]]``, …) evaluate exactly
    as ``git grep -E`` evaluated them when the gate fired.

    The pattern is passed via ``-e`` so a pattern beginning with ``-`` is
    not mistaken for an option; the text is fed on stdin and grep runs
    with ``-q`` (quiet) so we read only its exit status:
        rc 0  -> match     -> True
        rc 1  -> no match  -> False
        rc>=2 -> grep error (bad pattern, etc.)
    On ANY error path (rc>=2, grep missing, OS error, timeout) we raise so
    the caller applies the safe rule and KEEPS the line — we never let a
    re-test failure drop a line.
    """
    if grep_argv is None:
        raise RuntimeError("no grep -E engine available for code-region re-test")
    # `text` is a single physical line; feed it as one line on stdin.
    proc = subprocess.run(
        grep_argv + ["-q", "-e", pattern, "--"],
        input=text + "\n",
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
        timeout=30,
    )
    if proc.returncode == 0:
        return True
    if proc.returncode == 1:
        return False
    raise RuntimeError(
        "grep -E re-test errored (rc=%d) for pattern" % proc.returncode
    )


def main(argv):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--pattern", required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        return 2

    # The code-region re-test runs through `grep -E` (the SAME engine the
    # gate fires under), NOT Python `re`. This eliminates the ERE-vs-`re`
    # dialect gap that previously mis-decided POSIX-class patterns like
    # `family:[[:space:]]*agy` (Python `re` parses `[[:space:]]` as the
    # char set `[:space]` and disagrees with git-grep about the match).
    # If no `grep` is on PATH, grep_argv is None and the safe rule below
    # keeps every line (fail toward counting).
    grep_argv = _resolve_grep()

    survived = 0
    saw_any = False

    # Per-file precomputed multi-line state. git grep emits all matches
    # for a file contiguously (path order), so we read each file once.
    cur_path = None
    line_states = None  # dict {lineno: (in_string_region, in_block)} or None

    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if not line:
            continue
        saw_any = True
        # git grep -n output is `path:lineno:content`. Split into at
        # most 3 parts so a content field containing ':' is preserved.
        parts = line.split(":", 2)
        if len(parts) < 3:
            # Unexpected shape — fail toward counting: keep the line.
            sys.stdout.write(line + "\n")
            survived += 1
            continue
        path, lineno_str, content = parts

        lang = lang_for_path(path)

        if path != cur_path:
            cur_path = path
            # Read the real file once to reconstruct true multi-line
            # state at each matched line. None ⇒ unreadable ⇒ fall back
            # to the safe line-local heuristic below.
            line_states = precompute_line_states(path, lang)

        try:
            lineno = int(lineno_str)
        except ValueError:
            lineno = None

        force_count = False
        in_block = False
        if line_states is not None and lineno is not None and lineno in line_states:
            force_count, in_block = line_states[lineno]
        elif lang is not None and (
            lang.get("py_triple")
            or lang.get("heredoc")
            or lang.get("multiline_quotes")
            or lang.get("ansi_c_quotes")
            or lang.get("block")
        ):
            # State-capable files must never fall back to a potentially
            # suppressive line-local guess when the state is unavailable.
            force_count = True

        # ----- multi-line STRING / here-doc regions: NEVER comments ----
        # If the matched line sits inside a triple-quoted string or a
        # here-doc body, the whole content is string/code → COUNT it.
        if force_count:
            sys.stdout.write(line + "\n")
            survived += 1
            continue

        # Compute the code region, honoring any open block comment that
        # the file scan proved is active coming into this line.
        code_region, _block_after = find_code_region(content, lang, in_block)

        # SAFE-RULE DECISION (engine parity). Re-test the ORIGINAL gate
        # pattern against the CODE REGION using the SAME engine the gate
        # fired under (`grep -E`, POSIX ERE) — never Python `re`. KEEP the
        # line iff the code region STILL matches; drop it only when the
        # code region provably does NOT match (the occurrence was in a
        # comment tail). Any engine failure — grep missing, OS error,
        # timeout, or a pattern grep rejects — is resolved by KEEPING the
        # line (fail toward counting; never suppress a real code hit).
        #
        # Because the re-test uses the gate's own engine, POSIX bracket
        # classes (`[[:space:]]`, `[[:alpha:]]`, `[[:digit:]]`, …) now
        # evaluate identically to the gate: a real code-region hit can no
        # longer be dropped due to a Python-`re`-vs-ERE dialect mismatch.
        try:
            keep = ere_matches(grep_argv, args.pattern, code_region)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            # Re-test could not be performed/decided → safe rule: COUNT.
            keep = True

        if keep:
            sys.stdout.write(line + "\n")
            survived += 1
        # else: provably comment-only on this line — drop (convenience
        # direction). A code hit on ANY OTHER line still keeps the gate
        # firing.

    if not saw_any:
        return 1
    return 0 if survived else 1


def lang_for_path(path):
    """Return the comment config for a path, or None if the extension
    carries no known comment syntax (→ treat the whole line as code)."""
    _, ext = os.path.splitext(path)
    return _EXT_LANG.get(ext.lower())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
