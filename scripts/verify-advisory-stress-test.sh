#!/usr/bin/env bash
# verify-advisory-stress-test.sh — Phase 6 (v1.4+) mechanical closure
# for retro §9 guard-rail #16 + §5 M1 + §6 S5.
#
# Two-part check that fires when manifest declares non-empty
# `advisory_sidecars[]`:
#
# PART A — meta-consolidator section presence + frozen 4-column shape.
#   Walks the manifest's canonical_verdict template (B.3 / D.3 phases)
#   and asserts each on-disk consolidator artifact carries:
#     1. `## 5. Advisory stress-test section` heading
#     2. The FROZEN 4-column header literal (S5 freeze, Phase 5
#        commit `2b6ca47`, Template 06 line 354):
#          `| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |`
#     3. The two non-cardinality checkbox literals (P16 + retro §9
#        guard-rail #16):
#          `- [ ] No advisory sidecar entry is counted as a 4th`
#          `- [ ] No D.6 \`gate_prerequisites\` entry references an advisory`
#
# PART B — sidecar non-cardinality structural assertion at manifest
#   level. Sidecar entries (family, role) MUST NOT also appear in any
#   model_assignments[].assignments[] — sidecars are declared
#   exclusively in advisory_sidecars[], never in formal model
#   assignments. This guarantees that P3 cardinality math (in
#   verify-p3.sh) cannot accidentally include sidecar lenses as
#   formal seats. Closes the structural side of guard-rail #16
#   ("advisory_sidecars entries are NOT counted in P3 family
#   cardinality math").
#
# Default discovery (bundle-time): validate the two bundled example
# manifests. Missing on-disk consolidator artifacts → Part A no-op
# (Part B still fires on the manifest).
#
# Adopter-time invocation: pass `--manifest <path>`.
#
# Empty / absent advisory_sidecars[] → silent exit 0 (both parts).
#
# Exit codes:
#   0 — all checks pass (including the no-op no-artifacts-on-disk path)
#   1 — FAIL (Part A: section/column/checkbox missing; Part B: sidecar
#       (family, role) collides with model_assignments)
#   2 — prerequisite unavailable (python3 or pyyaml missing)
#
# Dependency: `python3` with pyyaml.
#
# Reference: templates/06-meta-consolidator.md § 5. Advisory stress-
# test section (P16) + manifest schema field `advisory_sidecars`.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    echo "usage: verify-advisory-stress-test.sh [--manifest <path>]" >&2
    exit 1
  fi
  manifests=("$2")
else
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
fi

# ---- prerequisite check ---------------------------------------------

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-advisory-stress-test: SKIP (python3 missing)" >&2
  exit 2
fi

if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-advisory-stress-test: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

# ---- main verification ----------------------------------------------

python3 - "$bundle" "${manifests[@]}" <<'PY'
import sys, os, re, glob, yaml
from pathlib import Path

bundle = Path(sys.argv[1])
repo_root = bundle.parent.parent if bundle.parent.name == "frameworks" else bundle
manifests = sys.argv[2:]

# Consolidator phases: B.3 + D.3 carry the meta-consolidator verdict
# that hosts the Advisory stress-test section per Template 06.
CONSOLIDATOR_PHASES = ("B.3", "D.3")

SECTION_HEADING_RE = re.compile(
    r"^## 5\. Advisory stress-test section\b", re.MULTILINE
)
NEXT_H2_RE = re.compile(r"^## ", re.MULTILINE)

# FROZEN 4-column header literal (S5 freeze, Phase 5 commit 2b6ca47).
# The freeze locks the column shape across deliverables; variance is a
# B.3 / D.3 alignment-review halt per Template 06 § Column stability
# (v1.4+ S5 freeze).
FROZEN_COLUMN_HEADER = (
    "| Advisory signal (fam/role + ID) "
    "| Consolidated disposition "
    "| New formal major? "
    "| Non-preservation rationale (if not promoted) |"
)


def normalize_table_row(line):
    """Collapse interior whitespace in pipe-cell tokens before equality
    check. Markdown renderers tolerate `|  X  |` and `| X |` as the
    same row; the script tolerates the same to avoid false-FAILing on
    cosmetic spacing variance. Strips trailing whitespace too.
    """
    line = line.rstrip()
    cells = line.split("|")
    cells = [c.strip() for c in cells]
    return "| " + " | ".join(cells[1:-1]) + " |" if len(cells) >= 3 else line


NORMALIZED_FROZEN_HEADER = normalize_table_row(FROZEN_COLUMN_HEADER)

# Non-cardinality checkbox literals (presence-only check; check-state
# is human-attested at consolidation time, not mechanical).
CHECKBOX1_RE = re.compile(
    r"^-\s*\[[ xX]\]\s*No advisory sidecar entry is counted",
    re.MULTILINE,
)
CHECKBOX2_RE = re.compile(
    r"^-\s*\[[ xX]\]\s*No D\.6\s+`gate_prerequisites`\s+entry references an advisory",
    re.MULTILINE,
)


def find_consolidator_artifacts(canonical_verdict_tpl, repo_root):
    """Return list of (phase, Path) for each on-disk consolidator
    artifact derived from the manifest's canonical_verdict template.
    """
    candidates = []
    seen = set()
    if not canonical_verdict_tpl:
        return candidates
    for phase in CONSOLIDATOR_PHASES:
        pat = canonical_verdict_tpl.replace("<phase>", phase)
        pat = re.sub(r"<[^>]+>", "*", pat)
        if not os.path.isabs(pat):
            pat = str(repo_root / pat)
        for path_str in glob.glob(pat):
            key = (phase, path_str)
            if key in seen:
                continue
            seen.add(key)
            candidates.append((phase, Path(path_str)))
    return candidates


def check_consolidator_section(text):
    """Return list of failure-reason strings (empty list = PASS).

    Part A check on a single consolidator artifact body.
    """
    failures = []
    m_head = SECTION_HEADING_RE.search(text)
    if not m_head:
        failures.append("missing-section: no `## 5. Advisory stress-test section` heading")
        return failures  # no point checking columns/checkboxes if section is absent

    body_start = m_head.end()
    m_next = NEXT_H2_RE.search(text, body_start)
    body = text[body_start:(m_next.start() if m_next else len(text))]

    # Frozen-column-shape check: walk body lines, normalize each table
    # row, look for the normalized frozen header.
    found_header = False
    for line in body.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        if normalize_table_row(stripped) == NORMALIZED_FROZEN_HEADER:
            found_header = True
            break
    if not found_header:
        failures.append(
            "frozen-shape-violation: section body missing the FROZEN "
            "4-column header (S5 freeze, Template 06 line 354). "
            f"Expected normalized: {NORMALIZED_FROZEN_HEADER!r}"
        )

    # Checkbox presence (non-cardinality attestation).
    if not CHECKBOX1_RE.search(body):
        failures.append(
            "non-cardinality-attestation-missing: checkbox 1 absent "
            "(`- [ ] No advisory sidecar entry is counted as a 4th ...`)"
        )
    if not CHECKBOX2_RE.search(body):
        failures.append(
            "non-cardinality-attestation-missing: checkbox 2 absent "
            "(`- [ ] No D.6 \\`gate_prerequisites\\` entry references an advisory`)"
        )
    return failures


def check_sidecar_non_cardinality(advisory_sidecars, model_assignments):
    """Part B: sidecar (family, role) tuples MUST NOT appear in any
    model_assignments[].assignments[]. Return list of failure strings.
    """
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
                    f"sidecar-cardinality-collision: advisory_sidecars[] entry "
                    f"(family={fam!r}, role={role!r}) ALSO appears in "
                    f"model_assignments[phase={phase!r}]. Sidecars must be "
                    f"declared exclusively in advisory_sidecars[]; appearance "
                    f"in formal model_assignments would cause P3 cardinality "
                    f"math to include the sidecar as a formal seat (retro §9 "
                    f"guard-rail #16 HARD violation). Either remove the "
                    f"sidecar entry OR remove the model_assignments entry."
                )
    return failures


overall_rc = 0
total_artifacts_checked = 0
total_no_op = 0
for mpath in manifests:
    try:
        with open(mpath) as f:
            m = yaml.safe_load(f) or {}
    except Exception as e:
        print(
            f"verify-advisory-stress-test: FAIL — cannot parse {mpath}: {e}",
            file=sys.stderr,
        )
        overall_rc = 1
        continue

    sidecars = m.get("advisory_sidecars") or []
    if not sidecars:
        total_no_op += 1
        continue

    # Part B (always fires when sidecars declared).
    sb_failures = check_sidecar_non_cardinality(sidecars, m.get("model_assignments") or [])
    for f in sb_failures:
        print(f"verify-advisory-stress-test: FAIL {mpath}: {f}", file=sys.stderr)
        overall_rc = 1

    # Part A (fires when consolidator artifact exists on disk).
    artifacts = m.get("artifacts") or {}
    canonical_tpl = artifacts.get("canonical_verdict") or ""
    candidates = find_consolidator_artifacts(canonical_tpl, repo_root)
    for phase, artifact in candidates:
        total_artifacts_checked += 1
        try:
            text = artifact.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            print(
                f"verify-advisory-stress-test: FAIL {mpath}: cannot read "
                f"{artifact}: {e}",
                file=sys.stderr,
            )
            overall_rc = 1
            continue
        try:
            rel = artifact.relative_to(repo_root)
        except ValueError:
            rel = artifact
        for reason in check_consolidator_section(text):
            print(
                f"verify-advisory-stress-test: FAIL {mpath}: consolidator "
                f"artifact {rel} (phase {phase}) {reason}.",
                file=sys.stderr,
            )
            overall_rc = 1

if overall_rc == 0:
    print(
        f"verify-advisory-stress-test: OK ("
        f"{total_artifacts_checked} consolidator artifact(s) Part-A checked, "
        f"{total_no_op} manifest(s) no-op; "
        f"Part-B sidecar non-cardinality assertion held)"
    )

sys.exit(overall_rc)
PY
