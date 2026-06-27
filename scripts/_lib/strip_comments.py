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

Multi-line state is tracked per file: shell here-doc bodies (``<<EOF`` …
``EOF``), Python triple-quoted string regions (``'''`` / ``\"\"\"``), and
open C/SQL block comments (``/* … */`` spanning lines). Inside a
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
matched line number (see precompute_line_states). If a file cannot be
read (binary, deleted, permission), we fall back to the line-local
heuristic, which fails toward COUNTING.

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
    "py_triple": False,
}
_PY_LIKE = {
    "line": ["#"],
    "block": [],
    "shebang_aware": True,
    "shell_hash": False,
    "heredoc": False,
    "py_triple": True,
}
_C_LIKE = {
    "line": ["//"],
    "block": [("/*", "*/")],
    "shebang_aware": False,
    "shell_hash": False,
    "heredoc": False,
    "py_triple": False,
}
_SQL_LIKE = {
    "line": ["--"],
    "block": [("/*", "*/")],
    "shebang_aware": False,
    "shell_hash": False,
    "heredoc": False,
    "py_triple": False,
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
    ".yaml": _BASH_LIKE,
    ".yml": _BASH_LIKE,
    ".toml": _BASH_LIKE,
    ".cfg": _BASH_LIKE,
    ".ini": _BASH_LIKE,
    ".conf": _BASH_LIKE,
    # SQL — `--` line comments and `/* … */` block comments.
    ".sql": _SQL_LIKE,
    # C-family — `//` line and `/* … */` block comments.
    ".c": _C_LIKE,
    ".h": _C_LIKE,
    ".cc": _C_LIKE,
    ".cpp": _C_LIKE,
    ".hpp": _C_LIKE,
    ".js": _C_LIKE,
    ".mjs": _C_LIKE,
    ".cjs": _C_LIKE,
    ".ts": _C_LIKE,
    ".tsx": _C_LIKE,
    ".jsx": _C_LIKE,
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


def detect_open_triple(content, open_delim):
    """Update Python triple-quoted string state for one physical line.

    ``open_delim`` is "" if no triple-string is open, else the active
    delimiter. Returns the delimiter still open after this line ("" if
    none). Counts triple-quote delimiters left to right, toggling state.
    """
    delim = open_delim
    i = 0
    n = len(content)
    while i < n:
        m = _TRIPLE_RE.match(content, i)
        if m:
            tok = m.group(0)
            if not delim:
                delim = tok
                i += 3
                continue
            if tok == delim:
                delim = ""
                i += 3
                continue
            # A different triple inside an open one is string content.
            i += 3
            continue
        # When no triple is open, a single/double quote starts a normal
        # (single-line) string whose body we skip so an internal triple
        # fragment isn't miscounted. When a triple IS open, everything is
        # string content — just advance.
        if not delim and content[i] in {'"', "'"}:
            q = content[i]
            i += 1
            while i < n:
                if content[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if content[i] == q:
                    i += 1
                    break
                i += 1
            continue
        i += 1
    return delim


def detect_heredoc_open(content):
    """Return the here-doc terminator word opened on this line, or None.

    Recognizes the common ``<<EOF`` / ``<<-EOF`` / ``<<'EOF'`` /
    ``<<"EOF"`` forms. The ``<<`` operator is only honored when it is NOT
    inside a single/double-quoted string literal (so a literal ``"<<x"``
    is not misread). The terminator's OWN surrounding quotes (the
    ``<<'EOF'`` form) are part of here-doc syntax and ARE recognized.
    ``<<<`` (here-string) is single-line, not a here-doc body — excluded.

    A misfire here can only ever OVER-count (treat later lines as string
    content → keep them), which is the safe direction per the charter.
    """
    i = 0
    n = len(content)
    quote = ""
    while i < n:
        c = content[i]
        if quote:
            if c == "\\" and quote in {'"', "'"} and i + 1 < n:
                i += 2
                continue
            if c == quote:
                quote = ""
            i += 1
            continue
        if c in {'"', "'"}:
            quote = c
            i += 1
            continue
        if c == "<" and content.startswith("<<", i):
            # Exclude here-string `<<<`.
            if content[i + 2 : i + 3] == "<":
                i += 3
                continue
            m = _HEREDOC_RE.match(content, i)
            if m:
                return m.group(2)
            # `<<` not followed by a valid terminator word — not a
            # here-doc opener (could be a numeric shift `x<<2`). Skip.
            i += 2
            continue
        i += 1
    return None


def find_code_region(content, lang, in_block):
    """Return ``(code_region, block_open_after)``.

    ``code_region`` is ``content`` with an unambiguous trailing comment
    removed; ``block_open_after`` is True if a C/SQL block comment is
    still open at EOL (carried to the next physical line of this file).

    ``in_block`` is True if a block comment was open coming into this
    line (so the leading portion is comment until a close is found).

    Scans left to right tracking string-literal state so a comment
    leader inside a string is NOT treated as a comment. The safe rule:
    any construct whose comment boundary cannot be PROVEN stays in the
    code region so the pattern keeps matching.
    """
    if lang is None:
        return content, in_block

    line_leaders = lang["line"]
    block_pairs = lang["block"]
    shell_hash = lang.get("shell_hash", False)

    # If we begin inside an open block comment, consume up to a close.
    if in_block:
        if block_pairs:
            # Single closer assumed (/* */); find the first close.
            for _opener, closer in block_pairs:
                close_at = content.find(closer)
                if close_at >= 0:
                    # Re-enter code after the closer.
                    tail = content[close_at + len(closer) :]
                    code_tail, blk = find_code_region(tail, lang, False)
                    return code_tail, blk
            # Still inside the block at EOL — whole line is comment.
            return "", True
        # No block syntax but flagged in_block (shouldn't happen).
        return content, False

    # Shebang: a line that begins with `#!` is an interpreter directive,
    # not a comment. Treat the whole line as code.
    if lang.get("shebang_aware") and content.lstrip(" \t").startswith("#!"):
        return content, False

    out = []
    i = 0
    n = len(content)
    quote = ""
    # Unquoted ``${ … }`` parameter-expansion brace depth. Inside a
    # parameter expansion a ``#`` is NEVER a comment leader — it is the
    # LENGTH operator ``${#var}`` or the prefix-strip operator
    # ``${var#pat}`` / ``${var##pat}``. We track depth so a ``#`` anywhere
    # inside the span stays in the code region (the class-level fix for
    # codex's ``echo ${#octokit}`` blocker). Only meaningful for shell.
    param_depth = 0
    while i < n:
        c = content[i]

        if quote:
            out.append(c)
            if c == "\\" and quote in {'"', "'"}:
                # Escape — consume the next char verbatim (inside quotes).
                if i + 1 < n:
                    out.append(content[i + 1])
                    i += 2
                    continue
            if c == quote:
                quote = ""
            i += 1
            continue

        # Not inside a string. A quote opens a string span.
        if c in _QUOTES:
            quote = c
            out.append(c)
            i += 1
            continue

        # Shell parameter-expansion span tracking (`${ … }`). Enter on an
        # unquoted `${`; leave on the matching `}`. While depth>0 a `#` is
        # part of the expansion syntax, not a comment (see the `#` leader
        # check below). Nested `${…}` are counted via depth.
        if shell_hash:
            if c == "$" and content.startswith("${", i):
                param_depth += 1
                out.append("$")
                out.append("{")
                i += 2
                continue
            if c == "}" and param_depth > 0:
                param_depth -= 1
                out.append(c)
                i += 1
                continue

        # Backslash outside a quote escapes the next char (so `\#octokit`
        # is code, not a comment): emit both verbatim and skip.
        if c == "\\" and i + 1 < n:
            out.append(c)
            out.append(content[i + 1])
            i += 2
            continue

        # Block comment opener? Only strip when we can find a matching
        # close on the same line; otherwise (unterminated) the SAFE rule
        # says COUNT the line — keep the opener and the rest as code.
        matched_block = False
        for opener, closer in block_pairs:
            if content.startswith(opener, i):
                close_at = content.find(closer, i + len(opener))
                if close_at >= 0:
                    # Inline block comment — skip it, re-enter code.
                    i = close_at + len(closer)
                    matched_block = True
                    break
                # Unterminated block: ambiguous (close may be on a later
                # physical line we never saw). Per the safe rule, COUNT:
                # keep the opener + remainder in the code region AND mark
                # the block open so subsequent matched lines of this file
                # carry the state. The code region is NOT truncated.
                out.append(content[i:])
                return "".join(out), True
        if matched_block:
            continue

        # Line comment leader? This terminates the code region — but only
        # when the leader is PROVEN. For shell-style `#`, that requires a
        # word boundary; a mid-word `#`, a `${var#...}` parameter
        # expansion, or an escaped `\#` (handled above) is code.
        is_leader = False
        for leader in line_leaders:
            if not content.startswith(leader, i):
                continue
            if leader == "#" and shell_hash:
                # Shell rule: `#` is a comment only at start-of-line or
                # immediately after unquoted whitespace / a shell
                # metacharacter, AND not inside a `${ … }` parameter
                # expansion. A `#` inside `${…}` is the LENGTH operator
                # `${#var}` or the prefix-strip `${var#pat}` /
                # `${var##pat}` — code, never a comment. Mid-word `#`
                # (preceded by a word char or `$`/`}` etc.) is also code.
                if param_depth > 0:
                    # Inside `${…}` → parameter-expansion `#`, not a
                    # comment. Fall through (do not strip).
                    continue
                if i == 0:
                    is_leader = True
                    break
                prev = content[i - 1]
                if prev in _SHELL_WORD_BOUNDARY_BEFORE_HASH:
                    is_leader = True
                    break
                # Not a word boundary → mid-token `#` → code, not a
                # comment. Fall through (do not strip).
                continue
            is_leader = True
            break
        if is_leader:
            return "".join(out), False

        out.append(c)
        i += 1

    return "".join(out), False


def precompute_line_states(path, lang):
    """Read ``path`` from disk and return, for each 1-based line number, a
    tuple ``(in_string_region, in_block)`` describing the multi-line state
    coming INTO that physical line:

      * ``in_string_region`` — True if the line starts inside a Python
        triple-quoted string OR a shell here-doc body (string/code
        content → always COUNTS, never a comment);
      * ``in_block`` — True if the line starts inside an open C/SQL block
        comment.

    git grep -n emits only the matched lines (no context), so the only way
    to know whether a matched line sits inside a multi-line construct is
    to scan the real file from the top. Returns a dict {lineno: state}, or
    None when the file cannot be read (binary, deleted, permission) — in
    which case the caller falls back to the safe line-local heuristic
    (which fails toward COUNTING).
    """
    if lang is None:
        return None
    want_triple = lang.get("py_triple", False)
    want_heredoc = lang.get("heredoc", False)
    want_block = bool(lang.get("block"))
    if not (want_triple or want_heredoc or want_block):
        return None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
    except (OSError, ValueError):
        return None

    states = {}
    triple_open = ""
    heredoc_term = None
    block_open = False
    for idx, content in enumerate(lines, start=1):
        in_string = bool(triple_open) or (heredoc_term is not None)
        states[idx] = (in_string, block_open and not in_string)

        # Advance state to the START of the next line.
        if in_string:
            # We are inside a multi-line string/here-doc; only its closer
            # can change state (comment/block syntax is inert here).
            if want_triple and triple_open:
                triple_open = detect_open_triple(content, triple_open)
            if want_heredoc and heredoc_term is not None:
                if content.strip() == heredoc_term:
                    heredoc_term = None
            continue

        # Not in a string region: advance block-comment + open new
        # string/here-doc regions from this line's code region scan.
        _code, block_open = find_code_region(content, lang, block_open)
        if want_triple:
            triple_open = detect_open_triple(content, triple_open)
        if want_heredoc:
            term = detect_heredoc_open(content)
            if term is not None:
                heredoc_term = term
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

        in_string_region = False
        in_block = False
        if line_states is not None and lineno is not None and lineno in line_states:
            in_string_region, in_block = line_states[lineno]

        # ----- multi-line STRING / here-doc regions: NEVER comments ----
        # If the matched line sits inside a triple-quoted string or a
        # here-doc body, the whole content is string/code → COUNT it.
        if in_string_region:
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
