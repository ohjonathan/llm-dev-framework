#!/usr/bin/env bash
# verify-p3.sh — confirm the example manifest's `model_assignments` for
# phases B.1, D.2, D.5 each contain ≥3 distinct non-author families.
# Author family is inferred from the phase-A assignment (role:
# spec-author).
#
# Dependency: `python3` with pyyaml (stdlib json + pyyaml).
#
# Exits 0 on success, non-zero with diagnostics otherwise.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
manifest="$bundle/manifest/example-manifest.yaml"

python3 - "$manifest" <<'PY'
import sys, yaml

path = sys.argv[1]
with open(path) as f:
    m = yaml.safe_load(f)

assignments = m.get("model_assignments", [])

# Find the author family(ies) from phase A.
author_families = set()
for entry in assignments:
    if entry.get("phase") == "A":
        for fam, role in entry.get("assignments", {}).items():
            if role == "spec-author":
                author_families.add(fam)

review_phases = {"B.1", "D.2", "D.5"}
rc = 0

for entry in assignments:
    phase = entry.get("phase")
    if phase not in review_phases:
        continue
    fams = set(entry.get("assignments", {}).keys())
    non_author = fams - author_families
    if len(non_author) < 3:
        print(
            f"verify-p3: phase {phase}: {len(non_author)} non-author family "
            f"assignments (need ≥3). Found: {sorted(non_author)}; "
            f"author: {sorted(author_families)}",
            file=sys.stderr,
        )
        rc = 1
    # P10 check: no family appears twice in the same phase's assignments.
    fam_list = list(entry.get("assignments", {}).keys())
    if len(fam_list) != len(set(fam_list)):
        print(f"verify-p3: phase {phase}: duplicate family in assignments", file=sys.stderr)
        rc = 1
    # P3 author-exclusion check.
    overlap = fams & author_families
    if overlap:
        print(
            f"verify-p3: phase {phase}: author family(ies) {sorted(overlap)} "
            f"also review — P3 violation",
            file=sys.stderr,
        )
        rc = 1

if rc == 0:
    print("verify-p3: OK (B.1, D.2, D.5 all have ≥3 distinct non-author families)")
sys.exit(rc)
PY
