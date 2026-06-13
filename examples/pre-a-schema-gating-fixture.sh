#!/usr/bin/env bash
# Regression coverage for the v1.11.1 pre-A artifact schema gating
# (deliverable-manifest.schema.yaml allOf if/then blocks).
#
# verify-pre-a.sh has always enforced pre_a.entry → artifacts pairing;
# the schema layer closes the check-jsonschema-only false-green gap,
# version-gated so wild pre-1.11.1 manifests keep validating:
#   - manifest_version 1.11.1 + pre_a.entry=proposal without
#     artifacts.proposal_verdict — schema REJECTS;
#   - identical manifest stamped 1.11.0 — schema accepts (additive);
#   - 1.11.1 with the artifact declared — schema accepts.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
schema="$bundle/manifest/deliverable-manifest.schema.yaml"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v check-jsonschema >/dev/null 2>&1; then
  # exit 2 so the verify-all.sh ledger records a skip, not a pass
  # (D.2 review PEER-3).
  echo "pre-a-schema-gating-fixture: SKIP (check-jsonschema missing)"
  exit 2
fi
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "pre-a-schema-gating-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi

# Derive the cases from the bundled user-facing example (which declares
# pre_a.entry: proposal AND artifacts.proposal_verdict) so the fixture
# tracks the example's shape instead of duplicating it. All three pre-A
# entry variants are pinned (D.2 review PEER-1 / ALIGN-1): for each of
# proposal/triage/validation, the matching artifact field is required
# at 1.11.1, not required at 1.11.0, and accepted when present.
python3 - "$bundle" "$tmp" <<'PY'
import copy
import sys

import yaml

bundle, tmp = sys.argv[1], sys.argv[2]
with open(f"{bundle}/manifest/example-user-facing-manifest.yaml") as f:
    base = yaml.safe_load(f)
entry = (base.get("pre_a") or {}).get("entry")
if entry != "proposal":
    raise SystemExit(
        f"fixture assumption broken: example-user-facing-manifest.yaml "
        f"pre_a.entry is {entry!r}, expected 'proposal'"
    )

PAIRS = {
    "proposal": "proposal_verdict",
    "triage": "triage_report",
    "validation": "validation_run_report",
}

for entry_name, artifact_field in PAIRS.items():
    stem = copy.deepcopy(base)
    stem["pre_a"]["entry"] = entry_name
    # Strip all three pre-A artifact fields, then add back only what
    # each case needs.
    for f_ in PAIRS.values():
        stem["artifacts"].pop(f_, None)

    c1 = copy.deepcopy(stem)
    c1["manifest_version"] = "1.11.1"
    with open(f"{tmp}/{entry_name}-new-missing.yaml", "w") as fh:
        yaml.safe_dump(c1, fh)

    c2 = copy.deepcopy(stem)
    c2["manifest_version"] = "1.11.0"
    with open(f"{tmp}/{entry_name}-old-missing.yaml", "w") as fh:
        yaml.safe_dump(c2, fh)

    c3 = copy.deepcopy(stem)
    c3["manifest_version"] = "1.11.1"
    c3["artifacts"][artifact_field] = f"docs/reviews/pre-a-{entry_name}-artifact.md"
    with open(f"{tmp}/{entry_name}-new-present.yaml", "w") as fh:
        yaml.safe_dump(c3, fh)
PY

failures=0

expect() {
  local file="$1" want="$2" label="$3"
  local rc=0
  check-jsonschema --schemafile "$schema" "$tmp/$file" >/dev/null 2>&1 || rc=$?
  if [[ "$want" == "pass" && $rc -eq 0 ]] || [[ "$want" == "fail" && $rc -ne 0 ]]; then
    echo "  PASS $label"
  else
    echo "  FAIL $label (validation rc=$rc, wanted $want)"
    failures=$((failures + 1))
  fi
}

for entry_name in proposal triage validation; do
  expect "$entry_name-new-missing.yaml" fail "1.11.1 + pre_a $entry_name without its artifact is rejected"
  expect "$entry_name-old-missing.yaml" pass "pre_a $entry_name stamped 1.11.0 without artifact still validates (additive compat)"
  expect "$entry_name-new-present.yaml" pass "1.11.1 + pre_a $entry_name with its artifact validates"
done

if [[ $failures -gt 0 ]]; then
  echo "pre-a-schema-gating-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "pre-a-schema-gating-fixture: PASS"
