#!/usr/bin/env python3
"""Authoring-constraint scanners for lifecycle gate authors.

Subcommands:
  proximity       Detect N tokens within K lines, order-insensitive.
  ac-impl-detail  Detect implementation details inside acceptance criteria.
  token-scope     Check token presence/absence inside an explicit file region.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


DEFAULT_IMPL_DETAIL_RE = re.compile(
    r"\b_?[a-z][a-z0-9]*_[a-z0-9_]*\b"
    r"|\bBEGIN\s+EXCLUSIVE\b"
    r"|\bJSONB\b"
    r"|\b(?:CREATE|ALTER|DROP)\s+TABLE\b"
    r"|\b(?:SELECT|INSERT|UPDATE|DELETE)\s+.+\bFROM\b",
    re.IGNORECASE,
)


def read_text(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"verify-authoring-constraints: cannot read {path}: {exc}", file=sys.stderr)
        sys.exit(2)


def normalized_words(value: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", value.lower())


def contains_word_sequence(words: list[str], needle: list[str]) -> bool:
    if not needle:
        return False
    last_start = len(words) - len(needle)
    if last_start < 0:
        return False
    return any(words[idx : idx + len(needle)] == needle for idx in range(last_start + 1))


def strip_yaml_frontmatter_lines(lines: list[str]) -> list[str]:
    if not lines or not re.match(r"^---\s*$", lines[0]):
        return lines
    for idx in range(1, len(lines)):
        if re.match(r"^---\s*$", lines[idx]):
            return [""] * (idx + 1) + lines[idx + 1 :]
    return lines


def cmd_proximity(args: argparse.Namespace) -> int:
    text = read_text(args.path)
    lines = text.splitlines()
    tokens = [(token, normalized_words(token)) for token in args.tokens if normalized_words(token)]
    if not tokens:
        print("proximity: at least one non-empty --tokens value is required", file=sys.stderr)
        return 64
    hits = []
    window = max(1, args.window_lines)
    for start in range(0, len(lines)):
        chunk = "\n".join(lines[start : start + window])
        words = normalized_words(chunk)
        if all(contains_word_sequence(words, token_words) for _, token_words in tokens):
            hits.append((start + 1, min(len(lines), start + window)))
    if args.expect == "absent" and hits:
        for start, end in hits[:10]:
            print(
                f"proximity: FAIL {args.path}:{start}-{end}: tokens {args.tokens!r} "
                f"all appear within {window} line(s)",
                file=sys.stderr,
            )
        return 1
    if args.expect == "present" and not hits:
        print(
            f"proximity: FAIL {args.path}: tokens {args.tokens!r} never appear "
            f"within {window} line(s)",
            file=sys.stderr,
        )
        return 1
    print(f"proximity: OK ({len(hits)} matching window(s); expect={args.expect})")
    return 0


def markdown_headings(lines: list[str]) -> list[tuple[int, int, int, str]]:
    atx_re = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
    setext_re = re.compile(r"^\s*(=+|-+)\s*$")
    headings: list[tuple[int, int, int, str]] = []
    for idx, line in enumerate(lines):
        m = atx_re.match(line)
        if m:
            headings.append((idx, idx + 1, len(m.group(1)), m.group(2).strip()))
            continue
        if idx + 1 >= len(lines):
            continue
        underline = setext_re.match(lines[idx + 1])
        title = line.strip()
        underline_text = underline.group(1) if underline else ""
        thematic_break_like = (
            underline_text.startswith("-")
            and (
                title.endswith((".", "!", "?", ";", ","))
                or len(normalized_words(title)) > 8
            )
        )
        if (
            underline
            and title
            and not thematic_break_like
            and not title.startswith(("#", "|", "-", "*", "+", "`", ">"))
        ):
            level = 1 if underline.group(1).startswith("=") else 2
            headings.append((idx, idx + 2, level, title))
    return sorted(headings, key=lambda item: item[0])


def acceptance_criteria_ranges(lines: list[str], section_regex: str) -> list[tuple[int, int]]:
    section_re = re.compile(section_regex, re.IGNORECASE)
    headings = markdown_headings(lines)
    ranges: list[tuple[int, int]] = []
    for pos, (heading_idx, content_start, level, title) in enumerate(headings):
        if not section_re.search(title):
            continue
        end = len(lines)
        for next_heading_idx, _, next_level, _ in headings[pos + 1 :]:
            if next_level <= level:
                end = next_heading_idx
                break
        ranges.append((content_start, end))
    return ranges


def cmd_ac_impl_detail(args: argparse.Namespace) -> int:
    text = read_text(args.path)
    lines = strip_yaml_frontmatter_lines(text.splitlines())
    ranges = acceptance_criteria_ranges(lines, args.section_regex)
    allow = {item.lower() for item in args.allow_token}
    failures: list[str] = []
    for start, end in ranges:
        for idx in range(start, end):
            line = lines[idx]
            for match in DEFAULT_IMPL_DETAIL_RE.finditer(line):
                token = match.group(0)
                if token.lower() in allow:
                    continue
                failures.append(f"{args.path}:{idx + 1}: implementation detail in AC: {token!r}")
    if failures:
        for failure in failures[:50]:
            print(f"ac-impl-detail: FAIL {failure}", file=sys.stderr)
        return 1
    print(f"ac-impl-detail: OK ({len(ranges)} acceptance-criteria section(s) scanned)")
    return 0


def strip_ignored(text: str, args: argparse.Namespace) -> str:
    if args.ignore_markdown_code:
        text = re.sub(r"```[\s\S]*?```", "", text)
        text = re.sub(r"~~~[\s\S]*?~~~", "", text)
    if args.ignore_docstrings:
        text = re.sub(r'"""[\s\S]*?"""', "", text)
        text = re.sub(r"'''[\s\S]*?'''", "", text)
    return text


class RegionSelectionError(Exception):
    pass


def select_region(text: str, args: argparse.Namespace) -> str:
    if not args.start_regex and not args.end_regex:
        return text
    start = 0
    end = len(text)
    if args.start_regex:
        m = re.search(args.start_regex, text, re.MULTILINE)
        if not m:
            raise RegionSelectionError(f"start-regex not found: {args.start_regex!r}")
        start = m.end()
    if args.end_regex:
        m = re.search(args.end_regex, text[start:], re.MULTILINE)
        if not m:
            raise RegionSelectionError(f"end-regex not found: {args.end_regex!r}")
        end = start + m.start()
    return text[start:end]


def cmd_token_scope(args: argparse.Namespace) -> int:
    try:
        region = select_region(read_text(args.path), args)
    except RegionSelectionError as exc:
        print(f"token-scope: FAIL {args.path}: {exc}", file=sys.stderr)
        return 1
    text = strip_ignored(region, args)
    token_re = re.compile(args.token if args.regex else re.escape(args.token), re.MULTILINE)
    hits = list(token_re.finditer(text))
    if args.expect == "absent" and hits:
        print(
            f"token-scope: FAIL {args.path}: token {args.token!r} found {len(hits)} time(s)",
            file=sys.stderr,
        )
        return 1
    if args.expect == "present" and not hits:
        print(
            f"token-scope: FAIL {args.path}: token {args.token!r} not found",
            file=sys.stderr,
        )
        return 1
    print(f"token-scope: OK ({len(hits)} hit(s); expect={args.expect})")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("proximity")
    p.add_argument("--path", required=True)
    p.add_argument("--tokens", nargs="+", required=True)
    p.add_argument("--window-lines", type=int, default=5)
    p.add_argument("--expect", choices=["absent", "present"], default="absent")
    p.set_defaults(func=cmd_proximity)

    ac = sub.add_parser("ac-impl-detail")
    ac.add_argument("--path", required=True)
    ac.add_argument("--section-regex", default=r"acceptance criteria|acceptance test")
    ac.add_argument("--allow-token", action="append", default=[])
    ac.set_defaults(func=cmd_ac_impl_detail)

    ts = sub.add_parser("token-scope")
    ts.add_argument("--path", required=True)
    ts.add_argument("--token", required=True)
    ts.add_argument("--expect", choices=["absent", "present"], default="absent")
    ts.add_argument("--regex", action="store_true")
    ts.add_argument("--start-regex")
    ts.add_argument("--end-regex")
    ts.add_argument("--ignore-docstrings", action="store_true")
    ts.add_argument("--ignore-markdown-code", action="store_true")
    ts.set_defaults(func=cmd_token_scope)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
