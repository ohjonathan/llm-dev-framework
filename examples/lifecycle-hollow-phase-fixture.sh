#!/usr/bin/env bash
# Regression coverage for the v1.11.1 verify-lifecycle.sh hollow-phase
# fail-closed fix.
#
# Pre-v1.11.1, a strict-p3 manifest (>= 1.7.1) that DECLARED phase B.1
# or D.2 but assigned it no engineering role passed the hard-required
# phase presence checks while contributing zero expected receipts —
# a standalone verify-lifecycle run then never demanded that phase's
# evidence. (verify-p3 catches the same manifest on family cardinality
# in the documented four-check flow; the lifecycle gate must fail
# closed on its own.) The fix fires a named "present but hollow"
# diagnostic inside the v1.7.1 required-phase-clarity branch only;
# pre-1.7.1 manifests keep the byte-pinned collapsed diagnostic path.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/verify-lifecycle.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  # exit 2 so the verify-all.sh ledger records a skip, not a pass
  # (D.2 review PEER-3).
  echo "lifecycle-hollow-phase-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi

failures=0

write_manifest() {
  local path="$1" version="$2" hollow_phase="$3"
  local b1_roles d2_roles
  if [[ "$hollow_phase" == "B.1" ]]; then
    b1_roles="      codex-cli: spec-author"
  else
    b1_roles="      claude-sonnet: peer
      gemini-cli: adversarial
      mistral-large: alignment"
  fi
  if [[ "$hollow_phase" == "D.2" ]]; then
    d2_roles="      codex-cli: spec-author"
  else
    d2_roles="      claude-sonnet: peer
      gemini-cli: adversarial
      mistral-large: alignment"
  fi
  cat >"$path" <<YAML
manifest_version: "$version"
id: lifecycle-hollow-phase-fixture
model_assignments:
  - phase: A
    assignments:
      codex-cli: spec-author
  - phase: B.1
    assignments:
$b1_roles
  - phase: D.2
    assignments:
$d2_roles
  - phase: D.5
    assignments:
      claude-sonnet: verifier
YAML
}

# Case 1: hollow B.1 at 1.7.1 — named diagnostic, exit 1.
write_manifest "$tmp/hollow-b1.yaml" "1.7.1" "B.1"
rc=0
out="$(bash "$script" "$tmp/hollow-b1.yaml" --mode strict-p3 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "B.1 present but hollow for strict-P3" <<<"$out"; then
  echo "  PASS hollow B.1 fails closed with the named diagnostic at >= 1.7.1"
else
  echo "  FAIL expected exit 1 + hollow-B.1 diagnostic, got exit $rc"
  failures=$((failures + 1))
fi

# Case 2: hollow D.2 at 1.7.1 — named diagnostic, exit 1.
write_manifest "$tmp/hollow-d2.yaml" "1.7.1" "D.2"
rc=0
out="$(bash "$script" "$tmp/hollow-d2.yaml" --mode strict-p3 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "D.2 present but hollow for strict-P3" <<<"$out"; then
  echo "  PASS hollow D.2 fails closed with the named diagnostic at >= 1.7.1"
else
  echo "  FAIL expected exit 1 + hollow-D.2 diagnostic, got exit $rc"
  failures=$((failures + 1))
fi

# Case 3: pre-1.7.1 manifest takes the legacy path unchanged — the
# hollow check must NOT fire; the run proceeds to inventory resolution
# (inventory missing here, so status=review_pending) without any
# "present but hollow" diagnostic.
write_manifest "$tmp/pre171.yaml" "1.7.0" "B.1"
rc=0
out="$(bash "$script" "$tmp/pre171.yaml" --mode strict-p3 2>&1)" || rc=$?
if ! grep -q "present but hollow" <<<"$out" && grep -q "status=review_pending" <<<"$out"; then
  echo "  PASS pre-1.7.1 manifest keeps the legacy diagnostic path (no hollow check)"
else
  echo "  FAIL pre-1.7.1 path changed; exit $rc, output was:"
  printf '%s\n' "$out" | sed 's/^/    /'
  failures=$((failures + 1))
fi

# Case 4: non-hollow manifest at 1.7.1 passes the phase gates (proceeds
# to inventory resolution).
write_manifest "$tmp/full.yaml" "1.7.1" "none"
rc=0
out="$(bash "$script" "$tmp/full.yaml" --mode strict-p3 2>&1)" || rc=$?
if ! grep -q "present but hollow" <<<"$out" && grep -q "status=review_pending" <<<"$out"; then
  echo "  PASS fully-assigned manifest clears the hollow checks"
else
  echo "  FAIL fully-assigned manifest tripped the hollow check; exit $rc"
  failures=$((failures + 1))
fi

# Case 5 (D.2 review ADV-1): an engineering role keyed by an EMPTY
# family ({"": peer}) must not satisfy the hollow check — empty
# families contribute no expected receipt tuples downstream.
cat >"$tmp/empty-family.yaml" <<'YAML'
manifest_version: "1.7.1"
id: lifecycle-hollow-phase-fixture
model_assignments:
  - phase: A
    assignments:
      codex-cli: spec-author
  - phase: B.1
    assignments:
      "": peer
  - phase: D.2
    assignments:
      claude-sonnet: peer
      gemini-cli: adversarial
      mistral-large: alignment
  - phase: D.5
    assignments:
      claude-sonnet: verifier
YAML
rc=0
out="$(bash "$script" "$tmp/empty-family.yaml" --mode strict-p3 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "B.1 present but hollow for strict-P3" <<<"$out"; then
  echo "  PASS empty-family engineering role does not satisfy the hollow check"
else
  echo "  FAIL expected exit 1 + hollow-B.1 diagnostic for empty-family role, got exit $rc"
  failures=$((failures + 1))
fi

if [[ $failures -gt 0 ]]; then
  echo "lifecycle-hollow-phase-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "lifecycle-hollow-phase-fixture: PASS"
