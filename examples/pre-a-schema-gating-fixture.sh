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
  echo "pre-a-schema-gating-fixture: SKIP (check-jsonschema missing)"
  exit 0
fi
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "pre-a-schema-gating-fixture: SKIP (python3/pyyaml missing)"
  exit 0
fi

# Derive the three cases from the bundled user-facing example (which
# declares pre_a.entry: proposal AND artifacts.proposal_verdict) so the
# fixture tracks the example's shape instead of duplicating it.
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

c1 = copy.deepcopy(base)
c1["manifest_version"] = "1.11.1"
c1["artifacts"].pop("proposal_verdict", None)
with open(f"{tmp}/new-missing.yaml", "w") as f:
    yaml.safe_dump(c1, f)

c2 = copy.deepcopy(base)
c2["manifest_version"] = "1.11.0"
c2["artifacts"].pop("proposal_verdict", None)
with open(f"{tmp}/old-missing.yaml", "w") as f:
    yaml.safe_dump(c2, f)

c3 = copy.deepcopy(base)
c3["manifest_version"] = "1.11.1"
with open(f"{tmp}/new-present.yaml", "w") as f:
    yaml.safe_dump(c3, f)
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

expect new-missing.yaml fail "1.11.1 + pre_a proposal without proposal_verdict is rejected"
expect old-missing.yaml pass "identical manifest stamped 1.11.0 still validates (additive compat)"
expect new-present.yaml pass "1.11.1 with proposal_verdict declared validates"

if [[ $failures -gt 0 ]]; then
  echo "pre-a-schema-gating-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "pre-a-schema-gating-fixture: PASS"
