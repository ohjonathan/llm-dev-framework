"""S8 (v1.4+) fixture — Phase-A anchor-to-file parity opt-in check.

Reproduces the extract_spec_section_anchors + parity comparison
in scripts/verify-p3.sh under the top-level `anchor_parity_strict:
true` opt-in mode.

Cases:

  case 1: parity match — spec §11 + §18 name the same anchor set.
          Expected: parity OK (no mismatch).

  case 2: §18 missing an anchor present in §11 — the "silent anchor
          omission" pattern (Template 13 § 11 forbidden state).
          Expected: parity FAIL with the anchor listed as
          "§11 but NOT §18".

  case 3: §11 missing an anchor present in §18 — symmetric failure
          mode: §18 declares a test anchor that §11's contract
          enumeration does not cover. Expected: FAIL with the
          anchor listed as "§18 but NOT §11".

  case 4: section heading absent — spec does not carry a §11 or
          a §18 heading at all. Expected: extractor returns None;
          verify-p3.sh reports missing-heading (caller-level).

  case 5: noise filtering — table header tokens ("ANCHOR",
          "EVIDENCE", "RESOLVED") and markdown-separator rows
          (`| --- | --- |`) must not be admitted as anchors.
          Prose outside tables must not be scanned.

  case 6: mixed anchor shapes — pytest-style `test_foo`, dashed
          IDs like `AM-001`, and CONSTANT_CASE names coexist in
          both sections. All three shapes survive extraction.

Pure-logic fixture — no subprocess, no tmp files. Ports the
verify-p3.sh extractor directly into Python and asserts the
same set semantics.

Runs as a self-test under verify-all.sh.
"""

import re
import sys


_ANCHOR_PATTERNS = (
    re.compile(r"\b(test_[a-z][a-z0-9_]+)\b"),
    re.compile(r"\b([A-Z]{2,}-\d{2,})\b"),
    re.compile(r"\b([A-Z][A-Z0-9_]{3,}[A-Z0-9])\b"),
)
_HEADER_NOISE = {
    "ANCHOR", "EVIDENCE", "RESOLVED", "FILE", "LINE", "TEST",
    "NAME", "VALUE", "ENUM", "NOTES", "STATUS", "ROW",
}


def extract_spec_section_anchors(spec_text, section_num):
    heading_re = re.compile(
        rf"^##\s*(?:§|&sect;|&#167;|&#xa7;)\s*{section_num}\b.*$",
        re.MULTILINE | re.IGNORECASE,
    )
    next_h2_re = re.compile(r"^##\s", re.MULTILINE)
    m1 = heading_re.search(spec_text)
    if not m1:
        return None
    start = m1.end()
    m2 = next_h2_re.search(spec_text, start)
    end = m2.start() if m2 else len(spec_text)
    body = spec_text[start:end]
    anchors = set()
    sep_re = re.compile(r"^\s*\|[\s\-|:]+\|\s*$")
    for line in body.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        if sep_re.match(stripped):
            continue
        for pat in _ANCHOR_PATTERNS:
            for tok in pat.findall(line):
                if tok.upper() in _HEADER_NOISE:
                    continue
                anchors.add(tok)
    return anchors


def parity_mismatch(a11, a18):
    """Return (in_11_not_18, in_18_not_11) as sorted lists; empty on parity."""
    if a11 is None or a18 is None:
        return None
    return (sorted(a11 - a18), sorted(a18 - a11))


def main():
    failures = []

    # case 1: parity match
    spec_ok = """
# Foo

## § 11 Contract enumeration

| Row | Anchor | Notes |
|-----|--------|-------|
| 1   | test_happy_path | baseline |
| 2   | test_timeout_branch | regression |

## § 18 Test plan

| Row | Anchor | File:line |
|-----|--------|-----------|
| 1   | test_happy_path | tests/foo.py:10 |
| 2   | test_timeout_branch | tests/foo.py:42 |
"""
    a11 = extract_spec_section_anchors(spec_ok, 11)
    a18 = extract_spec_section_anchors(spec_ok, 18)
    diff = parity_mismatch(a11, a18)
    if diff is None or diff[0] or diff[1]:
        failures.append(f"case 1 (parity match): expected empty diff, got {diff} "
                        f"(a11={sorted(a11 or [])}, a18={sorted(a18 or [])})")

    # case 2: §18 missing an anchor
    spec_18_missing = """
## § 11

| Row | Anchor |
|-----|--------|
| 1 | test_alpha |
| 2 | test_beta |

## § 18

| Row | Anchor |
|-----|--------|
| 1 | test_alpha |
"""
    a11 = extract_spec_section_anchors(spec_18_missing, 11)
    a18 = extract_spec_section_anchors(spec_18_missing, 18)
    diff = parity_mismatch(a11, a18)
    if diff is None or diff[0] != ["test_beta"] or diff[1]:
        failures.append(f"case 2 (§18 missing): expected ['test_beta'] in-11-not-18, "
                        f"got {diff}")

    # case 3: §11 missing an anchor
    spec_11_missing = """
## § 11

| Row | Anchor |
|-----|--------|
| 1 | test_alpha |

## § 18

| Row | Anchor |
|-----|--------|
| 1 | test_alpha |
| 2 | test_gamma |
"""
    a11 = extract_spec_section_anchors(spec_11_missing, 11)
    a18 = extract_spec_section_anchors(spec_11_missing, 18)
    diff = parity_mismatch(a11, a18)
    if diff is None or diff[0] or diff[1] != ["test_gamma"]:
        failures.append(f"case 3 (§11 missing): expected ['test_gamma'] in-18-not-11, "
                        f"got {diff}")

    # case 4: missing heading
    spec_no_18 = """
## § 11

| Row | Anchor |
|-----|--------|
| 1 | test_solo |

## Other
No section 18 here.
"""
    a11 = extract_spec_section_anchors(spec_no_18, 11)
    a18 = extract_spec_section_anchors(spec_no_18, 18)
    if a11 != {"test_solo"}:
        failures.append(f"case 4 (§11 present): expected {{'test_solo'}}, got {a11}")
    if a18 is not None:
        failures.append(f"case 4 (§18 missing): expected None, got {a18}")

    # case 5: noise filtering
    spec_noisy = """
## § 11

| Anchor | Evidence | Resolved |
|--------|----------|----------|
| test_real_anchor | tests/foo.py:1 | yes |
| --- | --- | --- |

This is prose mentioning test_prose_anchor outside any table.
Another prose line with AM-99 should not match either.

## § 18

| Anchor | File:line |
|--------|-----------|
| test_real_anchor | tests/foo.py:1 |
"""
    a11 = extract_spec_section_anchors(spec_noisy, 11)
    a18 = extract_spec_section_anchors(spec_noisy, 18)
    if a11 != {"test_real_anchor"}:
        failures.append(f"case 5 (noise filtering §11): expected "
                        f"{{'test_real_anchor'}}, got {a11}")
    if a18 != {"test_real_anchor"}:
        failures.append(f"case 5 (noise filtering §18): expected "
                        f"{{'test_real_anchor'}}, got {a18}")
    diff = parity_mismatch(a11, a18)
    if diff is None or diff[0] or diff[1]:
        failures.append(f"case 5 (parity after noise filter): expected empty diff, "
                        f"got {diff}")

    # case 6: mixed anchor shapes
    spec_mixed = """
## § 11

| Row | Anchor |
|-----|--------|
| 1 | test_snake_case |
| 2 | AM-001 |
| 3 | TIMEOUT_SECONDS |

## § 18

| Row | Anchor |
|-----|--------|
| 1 | test_snake_case |
| 2 | AM-001 |
| 3 | TIMEOUT_SECONDS |
"""
    a11 = extract_spec_section_anchors(spec_mixed, 11)
    a18 = extract_spec_section_anchors(spec_mixed, 18)
    expected = {"test_snake_case", "AM-001", "TIMEOUT_SECONDS"}
    if a11 != expected:
        failures.append(f"case 6 (mixed shapes §11): expected {expected}, got {a11}")
    if a18 != expected:
        failures.append(f"case 6 (mixed shapes §18): expected {expected}, got {a18}")
    diff = parity_mismatch(a11, a18)
    if diff is None or diff[0] or diff[1]:
        failures.append(f"case 6 (parity on mixed shapes): expected empty diff, "
                        f"got {diff}")

    if failures:
        print("s8-anchor-parity-fixture: FAIL", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print("s8-anchor-parity-fixture: OK (6 cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
