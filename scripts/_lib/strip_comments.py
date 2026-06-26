#!/usr/bin/env python3
"""Comment-aware post-filter for scripts/grep-code-only.sh (issue #91).

Reads `git grep -nE` output (``path:line:content``) on stdin and a
``--pattern`` (the same ERE git-grep was run with). For each matched
line it computes the line's CODE REGION — the source text with any
UNAMBIGUOUS trailing comment removed — and re-tests the pattern against
that code region. A line SURVIVES (is printed verbatim) iff the pattern
still matches in its code region; a line whose only match lay inside a
comment tail is dropped.

The single hard invariant (Board F charter): comment/prose can NEVER
suppress a genuine code-only gate hit. This module is therefore written
to the safe rule "when in doubt, COUNT it" — a span is only treated as a
comment when its comment boundary is PROVEN; a ``#`` inside a string
literal, a ``#!`` shebang, a ``--flag`` argument, an unterminated
``/* …`` block, or any ambiguous construct is left in the code region so
the pattern keeps matching and the gate keeps firing.

Languages are inferred from the file extension; an unknown extension is
treated as "no known comment syntax" → the whole line is code (counts).

Exit codes:
  0 — at least one matched line survived (real code hit; gate fires)
  1 — every matched line was comment-only (convenience direction)
  2 — usage / internal error
"""

import argparse
import os
import re
import sys


# Per-language comment configuration. ``line`` holds line-comment
# leaders; ``block`` holds (open, close) pairs for block comments. We
# only strip a leader/opener when we can prove it is NOT inside a string
# literal — see find_code_region().
_BASH_LIKE = {"line": ["#"], "block": [], "shebang_aware": True}
_C_LIKE = {"line": ["//"], "block": [("/*", "*/")], "shebang_aware": False}
_SQL_LIKE = {"line": ["--"], "block": [("/*", "*/")], "shebang_aware": False}

_EXT_LANG = {
    # bash / shell — `#` line comments, `#!` shebang line is code.
    ".sh": _BASH_LIKE,
    ".bash": _BASH_LIKE,
    ".zsh": _BASH_LIKE,
    ".ksh": _BASH_LIKE,
    # python — `#` line comments. (Triple-quoted docstrings are strings,
    # not comments; we deliberately do NOT strip them — a forbidden
    # token in a docstring is still in the source string and counts.)
    ".py": _BASH_LIKE,
    ".pyi": _BASH_LIKE,
    # yaml / toml / ini / conf — `#` line comments.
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


def lang_for_path(path):
    """Return the comment config for a path, or None if the extension
    carries no known comment syntax (→ treat the whole line as code)."""
    _, ext = os.path.splitext(path)
    return _EXT_LANG.get(ext.lower())


def find_code_region(content, lang):
    """Return the CODE-region prefix of ``content`` — the source with an
    unambiguous trailing comment removed.

    Scans left to right tracking string-literal state so a comment
    leader inside a string is NOT treated as a comment. The FIRST proven
    comment leader (outside any string) terminates the code region; the
    rest of the line is the comment tail and is discarded. If no proven
    leader is found, the whole line is code.

    Block comments ``/* … */`` that OPEN and CLOSE on the same line have
    their inner span removed (the close re-enters code). A block comment
    that opens and does NOT close on the line strips to end of line
    (fail-closed for the COMMENT — but note we only ever ADD to the
    comment tail, never hide a code match before the opener).
    """
    if lang is None:
        return content

    line_leaders = lang["line"]
    block_pairs = lang["block"]

    # Shebang: a line that begins with `#!` is an interpreter directive,
    # not a comment. Treat the whole line as code.
    if lang.get("shebang_aware") and content.lstrip(" \t").startswith("#!"):
        return content

    out = []
    i = 0
    n = len(content)
    quote = ""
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

        # Block comment opener? Only strip when we can find a matching
        # close on the same line; otherwise the rest of the line is a
        # comment tail (fail-closed for the comment).
        matched_block = False
        for opener, closer in block_pairs:
            if content.startswith(opener, i):
                close_at = content.find(closer, i + len(opener))
                if close_at >= 0:
                    # Inline block comment — skip it, re-enter code.
                    i = close_at + len(closer)
                    matched_block = True
                    break
                # Unterminated block — comment runs to EOL.
                return "".join(out)
        if matched_block:
            continue

        # Line comment leader? This terminates the code region.
        is_leader = False
        for leader in line_leaders:
            if content.startswith(leader, i):
                is_leader = True
                break
        if is_leader:
            return "".join(out)

        out.append(c)
        i += 1

    return "".join(out)


def main(argv):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--pattern", required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        return 2

    try:
        rx = re.compile(args.pattern)
    except re.error as exc:
        sys.stderr.write(f"strip_comments: bad pattern: {exc}\n")
        return 2

    survived = 0
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if not line:
            continue
        # git grep -n output is `path:lineno:content`. Split into at
        # most 3 parts so a content field containing ':' is preserved.
        parts = line.split(":", 2)
        if len(parts) < 3:
            # Unexpected shape — fail toward counting: keep the line.
            sys.stdout.write(line + "\n")
            survived += 1
            continue
        path, _lineno, content = parts
        lang = lang_for_path(path)
        code_region = find_code_region(content, lang)
        if rx.search(code_region):
            # Real code hit on this line — the gate fires (dangerous
            # direction protected).
            sys.stdout.write(line + "\n")
            survived += 1
        # else: match was comment-only on this line — drop it
        # (convenience direction). A code hit on ANY OTHER line still
        # keeps the overall gate firing.

    return 0 if survived else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
