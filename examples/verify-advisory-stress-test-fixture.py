"""Phase 6 (v1.4+) fixture — verify-advisory-stress-test.sh logic port.

Reproduces both Part A (consolidator section + frozen 4-column header
+ non-cardinality checkbox grep) and Part B (sidecar (family, role)
collision with model_assignments) checks from
scripts/verify-advisory-stress-test.sh.

Cases:

  case 1: manifest without advisory_sidecars[] (empty array) →
          neither Part A nor Part B fires; no_op.

  case 2: consolidator artifact carrying valid section + frozen
          4-column header + both checkboxes → Part A returns []
          (PASS).

  case 3: consolidator missing the section heading entirely →
          Part A returns ['missing-section: ...'].

  case 4: section present but frozen header altered (column renamed,
          extra column, missing column) → Part A returns
          ['frozen-shape-violation: ...'].

  case 5: section + frozen header present but checkbox 1 absent →
          Part A returns ['non-cardinality-attestation-missing: ...
          checkbox 1 absent ...'].

  case 5b: section + frozen header present but checkbox 2 absent →
          symmetric failure mode.

  case 6: Part B PASS — sidecar (codex, adversarial-advisory) +
          model_assignments where codex appears as peer / alignment /
          adversarial / meta-consolidator / verifier (formal roles
          only). No collision; check_sidecar_non_cardinality returns [].

  case 7: Part B FAIL — sidecar (codex, adversarial-advisory) +
          model_assignments[B.1].assignments[codex] = adversarial-
          advisory. Collision detected; failure list non-empty.

  case 8: column-shape tolerance — extra interior whitespace in pipe
          cells (`|  X  |`) ACCEPTED via normalize_table_row.
          Trailing whitespace tolerance also tested.

  case 9: checkbox state tolerance — `- [x]` (checked) MUST be
          accepted (presence-only check; check-state is human-
          attested). Negative: missing the brackets entirely → fails.

  case 10: Part A heading anchor — match the exact `## 5. Advisory
           stress-test section` prefix. Negative: `## 5. Advisory
           stress test section` (space instead of hyphen) fails.

  case 11: Part B with multiple sidecars + multiple model_assignments
           phases — collision in any one phase produces a failure
           entry; PASS requires NO collision in ALL phases.

Pure-logic fixture — no subprocess, no tmp files.

Runs as a self-test under verify-all.sh.
"""

import re
import sys


# ---- Logic ports (mirror verify-advisory-stress-test.sh exactly) -----

SECTION_HEADING_RE = re.compile(
    r"^## 5\. Advisory stress-test section\b", re.MULTILINE
)
NEXT_H2_RE = re.compile(r"^## ", re.MULTILINE)

FROZEN_COLUMN_HEADER = (
    "| Advisory signal (fam/role + ID) "
    "| Consolidated disposition "
    "| New formal major? "
    "| Non-preservation rationale (if not promoted) |"
)


def normalize_table_row(line):
    line = line.rstrip()
    cells = line.split("|")
    cells = [c.strip() for c in cells]
    return "| " + " | ".join(cells[1:-1]) + " |" if len(cells) >= 3 else line


NORMALIZED_FROZEN_HEADER = normalize_table_row(FROZEN_COLUMN_HEADER)

CHECKBOX1_RE = re.compile(
    r"^-\s*\[[ xX]\]\s*No advisory sidecar entry is counted",
    re.MULTILINE,
)
CHECKBOX2_RE = re.compile(
    r"^-\s*\[[ xX]\]\s*No D\.6\s+`gate_prerequisites`\s+entry references an advisory",
    re.MULTILINE,
)


def check_consolidator_section(text):
    failures = []
    m_head = SECTION_HEADING_RE.search(text)
    if not m_head:
        failures.append("missing-section")
        return failures

    body_start = m_head.end()
    m_next = NEXT_H2_RE.search(text, body_start)
    body = text[body_start:(m_next.start() if m_next else len(text))]

    found_header = False
    for line in body.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        if normalize_table_row(stripped) == NORMALIZED_FROZEN_HEADER:
            found_header = True
            break
    if not found_header:
        failures.append("frozen-shape-violation")

    if not CHECKBOX1_RE.search(body):
        failures.append("checkbox1-missing")
    if not CHECKBOX2_RE.search(body):
        failures.append("checkbox2-missing")
    return failures


def check_sidecar_non_cardinality(advisory_sidecars, model_assignments):
    failures = []
    sidecar_pairs = set()
    for s in advisory_sidecars:
        if not isinstance(s, dict):
            continue
        fam = s.get("family")
        role = s.get("role")
        if fam and role:
            sidecar_pairs.add((fam, role))
    if not sidecar_pairs:
        return failures
    for entry in model_assignments or []:
        phase = entry.get("phase")
        assigns = entry.get("assignments") or {}
        for fam, role in assigns.items():
            if (fam, role) in sidecar_pairs:
                failures.append(
                    f"sidecar-cardinality-collision: ({fam}, {role}) at phase {phase}"
                )
    return failures


# ---- Test cases ------------------------------------------------------

VALID_SECTION = """## 5. Advisory stress-test section (v1.4+)

Required whenever the manifest declares a non-empty top-level
`advisory_sidecars[]` array.

**Non-gating cardinality attestation:**

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.
- [ ] No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

**Per-finding disposition table (column set FROZEN v1.4.0 per S5):**

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
| codex/adversarial-advisory + ADV-001 | corroborate-existing | no | same finding as MB-01 (formal) |

## Verdict
"""


def main():
    failures = []

    # case 1: empty advisory_sidecars[] no-op decision predicate.
    m_no_sidecars = {"advisory_sidecars": []}
    if m_no_sidecars.get("advisory_sidecars"):
        failures.append("case 1a: empty list should be falsy")
    if (m_no_sidecars.get("advisory_sidecars") or []):
        failures.append("case 1b: empty list should not enter check loop")

    # case 2: valid consolidator section.
    out = check_consolidator_section(VALID_SECTION)
    if out:
        failures.append(f"case 2 (valid): expected [], got {out}")

    # case 3: missing section heading.
    text_no_section = """## Verdict

Approve.

## Some other section
"""
    out = check_consolidator_section(text_no_section)
    if out != ["missing-section"]:
        failures.append(f"case 3 (no section): expected ['missing-section'], got {out}")

    # case 4: header altered — extra column.
    text_extra_col = """## 5. Advisory stress-test section (v1.4+)

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.
- [ ] No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) | Extra |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|-------|
"""
    out = check_consolidator_section(text_extra_col)
    if "frozen-shape-violation" not in out:
        failures.append(f"case 4 (extra column): expected frozen-shape-violation, got {out}")

    # case 4b: header altered — column renamed.
    text_renamed_col = """## 5. Advisory stress-test section (v1.4+)

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.
- [ ] No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

| Advisory finding | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|------------------|--------------------------|-------------------|----------------------------------------------|
"""
    out = check_consolidator_section(text_renamed_col)
    if "frozen-shape-violation" not in out:
        failures.append(f"case 4b (renamed column): expected frozen-shape-violation, got {out}")

    # case 5: checkbox 1 absent.
    text_no_cb1 = """## 5. Advisory stress-test section (v1.4+)

- [ ] No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
"""
    out = check_consolidator_section(text_no_cb1)
    if "checkbox1-missing" not in out:
        failures.append(f"case 5 (no cb1): expected checkbox1-missing, got {out}")
    if "checkbox2-missing" in out:
        failures.append(f"case 5 (no cb1): cb2 should be present, got {out}")

    # case 5b: checkbox 2 absent.
    text_no_cb2 = """## 5. Advisory stress-test section (v1.4+)

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
"""
    out = check_consolidator_section(text_no_cb2)
    if "checkbox2-missing" not in out:
        failures.append(f"case 5b (no cb2): expected checkbox2-missing, got {out}")
    if "checkbox1-missing" in out:
        failures.append(f"case 5b (no cb2): cb1 should be present, got {out}")

    # case 6: Part B PASS — sidecar formal-roles don't collide.
    sidecars = [{"family": "codex", "role": "adversarial-advisory"}]
    assignments = [
        {"phase": "B.1", "assignments": {"codex": "peer", "gemini": "alignment"}},
        {"phase": "D.2", "assignments": {"codex": "adversarial"}},
        {"phase": "D.3", "assignments": {"codex": "meta-consolidator"}},
    ]
    out = check_sidecar_non_cardinality(sidecars, assignments)
    if out:
        failures.append(f"case 6 (no collision): expected [], got {out}")

    # case 7: Part B FAIL — sidecar role collides with model assignment.
    bad_assignments = [
        {"phase": "B.1", "assignments": {"codex": "adversarial-advisory"}},
    ]
    out = check_sidecar_non_cardinality(sidecars, bad_assignments)
    if not out or "sidecar-cardinality-collision" not in out[0]:
        failures.append(f"case 7 (collision): expected collision, got {out}")

    # case 8: column-shape tolerance — extra interior whitespace.
    text_loose_spaces = """## 5. Advisory stress-test section (v1.4+)

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.
- [ ] No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

|   Advisory signal (fam/role + ID)   |   Consolidated disposition   |   New formal major?   |   Non-preservation rationale (if not promoted)   |
|---|---|---|---|
"""
    out = check_consolidator_section(text_loose_spaces)
    if out:
        failures.append(f"case 8 (loose spaces): expected [], got {out}")

    # case 8b: trailing whitespace tolerance.
    line_trailing = "| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |   "
    if normalize_table_row(line_trailing) != NORMALIZED_FROZEN_HEADER:
        failures.append(
            f"case 8b (trailing ws): expected normalized match, got "
            f"{normalize_table_row(line_trailing)!r}"
        )

    # case 9: checkbox state tolerance — checked `[x]` accepted.
    text_checked = """## 5. Advisory stress-test section (v1.4+)

- [x] No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.
- [X] No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
"""
    out = check_consolidator_section(text_checked)
    if out:
        failures.append(f"case 9 ([x]/[X] checked): expected [], got {out}")

    # case 9b: checkbox without brackets entirely → fails.
    text_no_brackets = """## 5. Advisory stress-test section (v1.4+)

- No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.
- No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
"""
    out = check_consolidator_section(text_no_brackets)
    if "checkbox1-missing" not in out or "checkbox2-missing" not in out:
        failures.append(
            f"case 9b (no brackets): expected both checkboxes missing, got {out}"
        )

    # case 10: heading near-miss — space instead of hyphen.
    text_typo = """## 5. Advisory stress test section (v1.4+)

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3 formal seat.
- [ ] No D.6 `gate_prerequisites` entry references an advisory sidecar verdict artifact.

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
"""
    out = check_consolidator_section(text_typo)
    if out != ["missing-section"]:
        failures.append(f"case 10 (heading typo): expected missing-section, got {out}")

    # case 10b: missing the `5.` prefix.
    text_no_5 = """## Advisory stress-test section (v1.4+)
"""
    out = check_consolidator_section(text_no_5)
    if out != ["missing-section"]:
        failures.append(f"case 10b (no 5.): expected missing-section, got {out}")

    # case 11: Part B with multiple sidecars + collision in one phase.
    multi_sidecars = [
        {"family": "codex", "role": "adversarial-advisory"},
        {"family": "gemini", "role": "second-opinion-advisory"},
    ]
    multi_assignments_safe = [
        {"phase": "B.1", "assignments": {"codex": "peer", "gemini": "alignment"}},
        {"phase": "D.2", "assignments": {"codex": "adversarial"}},
    ]
    out = check_sidecar_non_cardinality(multi_sidecars, multi_assignments_safe)
    if out:
        failures.append(f"case 11a (no collision multi): expected [], got {out}")
    multi_assignments_collide = [
        {"phase": "B.1", "assignments": {"codex": "peer"}},
        {"phase": "D.5", "assignments": {"gemini": "second-opinion-advisory"}},
    ]
    out = check_sidecar_non_cardinality(multi_sidecars, multi_assignments_collide)
    if not out or "second-opinion-advisory" not in out[0]:
        failures.append(
            f"case 11b (collision in second sidecar): expected collision, got {out}"
        )

    # case 11c: empty sidecars + populated assignments → no collision possible.
    out = check_sidecar_non_cardinality([], multi_assignments_collide)
    if out:
        failures.append(f"case 11c (no sidecars): expected [], got {out}")

    # case 11d: non-dict sidecar entries skipped without crashing.
    out = check_sidecar_non_cardinality(
        ["string-not-dict", None, {"family": "codex", "role": "adv"}],
        [{"phase": "B.1", "assignments": {"codex": "adv"}}],
    )
    if not out:
        failures.append(f"case 11d (skip non-dict): expected collision on dict entry, got {out}")

    if failures:
        print("verify-advisory-stress-test-fixture: FAIL", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print("verify-advisory-stress-test-fixture: OK (15 cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
