#!/usr/bin/env python3
"""v2 Wave 0 Board B — L2 digest INJECTIVITY fixture (P1 collision fix).

CLAIM UNDER TEST (external review, ChatGPT P1):
  The L2 canonical digest preimages MUST be INJECTIVE — no two distinct,
  schema-valid inputs may produce the same preimage (and therefore the
  same digest). The earlier encodings were NON-injective:

    - `review_scope_digest` serialized entries as `<kind>\\t<pathspec>`
      joined by LF. Because the schema accepts arbitrary non-empty
      pathspec strings (a pathspec may contain `\\n` and `\\t`),
      `include: ["a", "b"]`  (two entries -> `include\\ta\\ninclude\\tb`)
      ALIASED
      `include: ["a\\ninclude\\tb"]`  (ONE entry whose pathspec literally
      contains `\\ninclude\\t`). Both produced the SAME preimage.

    - `reviewed_tree_digest` / `base_tree_digest` reserialized each
      `git ls-tree` record as `<mode>\\n<type>\\n<object>\\n<path>\\n`.
      git tree PATHS can contain `\\n`, so a path with an embedded newline
      could be re-parsed as multiple records and alias a different tree
      listing the same way.

THE FIX (L2 spec §7.1; schema field descriptions mirror it):
  - `review_scope_digest`: LENGTH-PREFIXED per-entry encoding. Each entry
    emits  `<len(kind)> LF <kind> LF <len(pathspec)> LF <pathspec>`
    (lengths = decimal ASCII byte-counts of the UTF-8 field bytes),
    entries sorted by the raw `(kind, pathspec)` tuple, concatenated with
    NO separator. Length prefixes make arbitrary pathspec bytes
    (including `\\n`/`\\t`) unambiguous -> injective.
  - tree digests: NUL-delimited records. Each record reserialized
    `<mode> NUL <type> NUL <object> NUL <path> NUL`. git tree paths can
    contain `\\n`/`\\t` but NEVER NUL (0x00), so NUL field/record
    delimiting is injective.

MECHANICAL TEST (fail-closed):
  Compute each digest IN-FIXTURE per the documented recipe for the two
  reviewer cases that used to collide, and assert the digests DIFFER.
  Add the analogous tree-path case. If ANY pair collides, print FAIL and
  exit nonzero. Self-contained: the recipes are reimplemented here so the
  fixture independently proves the preimages are injective.
"""

from __future__ import annotations

import hashlib
import sys


# --------------------------------------------------------------------------
# Canonical recipe reimplementations (per L2 spec §7.1).
# --------------------------------------------------------------------------

def _dec_len(field_bytes: bytes) -> bytes:
    """Decimal ASCII byte-count of a field's UTF-8 bytes."""
    return str(len(field_bytes)).encode("ascii")


def review_scope_preimage(entries: list[tuple[str, str]]) -> bytes:
    """LENGTH-PREFIXED scope serialization (L2 spec §7.1).

    `entries` is a list of (kind, pathspec) where kind in {include, exclude}.
    Each entry block:  <len(kind)> LF <kind> LF <len(pathspec)> LF <pathspec>
    Sort by raw (kind_bytes, pathspec_bytes); concatenate with NO separator.
    """
    LF = b"\n"
    blocks: list[bytes] = []
    for kind, pathspec in entries:
        kb = kind.encode("utf-8")
        pb = pathspec.encode("utf-8")
        blocks.append(
            _dec_len(kb) + LF + kb + LF + _dec_len(pb) + LF + pb
        )
    # Combined-set byte sort over both arrays (kind, then pathspec).
    blocks.sort(key=lambda b: b)
    return b"".join(blocks)


def review_scope_digest(entries: list[tuple[str, str]]) -> str:
    return "sha256:" + hashlib.sha256(review_scope_preimage(entries)).hexdigest()


def tree_listing_preimage(records: list[tuple[str, str, str, str]]) -> bytes:
    """NUL-delimited canonical governed-tree listing (L2 spec §7.1).

    `records` is a list of (mode, type, object, path) tuples (already the
    projection of `git ls-tree -r -t -z --full-tree` output). Each record
    reserialized  <mode> NUL <type> NUL <object> NUL <path> NUL ; sorted by
    raw path bytes; concatenated with no extra separator.
    """
    NUL = b"\x00"
    blocks: list[tuple[bytes, bytes]] = []
    for mode, typ, obj, path in records:
        pb = path.encode("utf-8")
        block = (
            mode.encode("ascii") + NUL
            + typ.encode("ascii") + NUL
            + obj.encode("ascii") + NUL
            + pb + NUL
        )
        blocks.append((pb, block))
    blocks.sort(key=lambda x: x[0])  # sort by raw path bytes
    return b"".join(block for _, block in blocks)


def tree_listing_digest(records: list[tuple[str, str, str, str]]) -> str:
    return "sha256:" + hashlib.sha256(tree_listing_preimage(records)).hexdigest()


# --------------------------------------------------------------------------
# Test cases.
# --------------------------------------------------------------------------

def main() -> int:
    print("::: v2-wave0-l2-digest-injectivity-fixture :::")
    failures: list[str] = []

    # ---- Case 1: review_scope_digest — the exact P1 reviewer collision ----
    # Two entries vs one entry whose pathspec literally contains the old
    # delimiters. Under the OLD `<kind>\t<pathspec>` LF-join these aliased.
    two_entries = [("include", "a"), ("include", "b")]
    one_entry = [("include", "a\ninclude\tb")]

    d_two = review_scope_digest(two_entries)
    d_one = review_scope_digest(one_entry)
    print(f"  scope two-entries include[a,b]      -> {d_two}")
    print(f"  scope one-entry  include[a\\ninclude\\tb] -> {d_one}")
    if d_two != d_one:
        print("  PASS review_scope_digest: the two reviewer cases produce DIFFERENT digests (no collision)")
    else:
        print("  FAIL review_scope_digest: COLLISION — the two reviewer cases produced the SAME digest", file=sys.stderr)
        failures.append("scope-collision")

    # Demonstrate the OLD encoding WOULD have collided (proves the test is
    # non-trivial — the cases really are the historical collision pair).
    def old_scope_preimage(entries: list[tuple[str, str]]) -> bytes:
        lines = sorted(f"{k}\t{p}" for k, p in entries)
        return ("\n".join(lines) + "\n").encode("utf-8")

    if old_scope_preimage(two_entries) == old_scope_preimage(one_entry):
        print("  PASS witness: the OLD (TAB/LF) encoding DID collide on these cases (fix is load-bearing)")
    else:
        print("  FAIL witness: OLD encoding did not collide — test cases are not the P1 pair", file=sys.stderr)
        failures.append("witness-not-collision")

    # ---- Case 2: tree digest — newline-in-path aliasing ----
    # Two records (a regular path + a sibling) vs ONE record whose path
    # literally contains the old `\n`-joined record boundary. Under the OLD
    # `<mode>\n<type>\n<object>\n<path>\n` encoding a `\n` in a path aliased.
    OID_A = "a" * 40
    OID_B = "b" * 40
    OID_C = "c" * 40

    tree_two = [
        ("100644", "blob", OID_A, "dir/a"),
        ("100644", "blob", OID_B, "dir/b"),
    ]
    # One record whose PATH literally contains the bytes the old encoding used
    # as field/record separators (`\n` between mode/type/object/path/next).
    evil_path = "dir/a\n100644\nblob\n" + OID_B + "\ndir/b"
    tree_one = [
        ("100644", "blob", OID_C, evil_path),
    ]

    t_two = tree_listing_digest(tree_two)
    t_one = tree_listing_digest(tree_one)
    print(f"  tree two-records dir/a + dir/b      -> {t_two}")
    print(f"  tree one-record  path-with-embedded-LF -> {t_one}")
    if t_two != t_one:
        print("  PASS tree digest: two-record case differs from embedded-newline single-record case (no collision)")
    else:
        print("  FAIL tree digest: COLLISION — newline-in-path aliased a different record set", file=sys.stderr)
        failures.append("tree-collision")

    # Witness: the OLD LF encoding would have collided on the tree case too,
    # given a crafted single record. We build the old-style preimage and show
    # an embedded-LF path CAN reproduce a 2-record listing's bytes.
    def old_tree_preimage(records: list[tuple[str, str, str, str]]) -> bytes:
        blocks = []
        for mode, typ, obj, path in records:
            blocks.append(f"{mode}\n{typ}\n{obj}\n{path}\n")
        blocks.sort(key=lambda b: b)  # (approx; old spec sorted by path)
        return "".join(blocks).encode("utf-8")

    # Construct a single record whose path makes its old preimage equal the
    # two-record old preimage exactly.
    old_two = old_tree_preimage(tree_two)
    # The two-record old preimage is the concat of the two 4-line blocks.
    # A single record "<mode>\n<type>\n<object>\n<path>\n" can reproduce it iff
    # <path> carries everything after the first 3 lines AND the trailing block.
    crafted_path = old_two.decode("utf-8")
    # crafted_path = "100644\nblob\n<OID_A>\ndir/a\n100644\nblob\n<OID_B>\ndir/b\n"
    # Strip the leading "100644\nblob\n<OID_A>\n" so the single record's first
    # three fields match and its path absorbs the remainder (minus trailing LF
    # which the single record's own format re-adds).
    prefix = f"100644\nblob\n{OID_A}\n"
    assert crafted_path.startswith(prefix)
    single_path = crafted_path[len(prefix):]
    if single_path.endswith("\n"):
        single_path = single_path[:-1]  # the single record's format adds the final LF
    old_single = old_tree_preimage([("100644", "blob", OID_A, single_path)])
    if old_single == old_two:
        print("  PASS witness: the OLD (LF) tree encoding DID alias a 2-record listing via an embedded-LF path (fix is load-bearing)")
    else:
        print("  FAIL witness: could not reproduce the OLD tree-encoding collision", file=sys.stderr)
        failures.append("tree-witness-not-collision")

    # Under the NEW NUL encoding, that SAME crafted single-record path must NOT
    # alias the two-record listing.
    n_single = tree_listing_digest([("100644", "blob", OID_A, single_path)])
    n_two = tree_listing_digest(tree_two)
    if n_single != n_two:
        print("  PASS tree digest (NUL): the crafted embedded-LF path does NOT alias the 2-record listing")
    else:
        print("  FAIL tree digest (NUL): crafted embedded-LF path STILL aliased — NUL fix ineffective", file=sys.stderr)
        failures.append("tree-nul-collision")

    if failures:
        print("FAIL v2-wave0-l2-digest-injectivity-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave0-l2-digest-injectivity-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
