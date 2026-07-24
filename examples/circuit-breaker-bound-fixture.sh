#!/usr/bin/env bash
# circuit-breaker-bound-fixture.sh — deterministic must-fire/must-pass corpus
# for the V2-I228 (#228) bounded circuit breaker.
#
# Drives the REAL production verifier (scripts/verify-circuit-breaker.sh)
# against synthetic manifest-shaped fixtures and asserts, for each, both the
# exit code AND a load-bearing diagnostic token. Provider-free and fully
# deterministic (no network, no timestamps). Exits 0 iff every assertion holds.
#
# Proves:
#   1. An UNBOUNDED new-blocker treadmill is DETECTED and halts (exit 3)
#      instead of silently "converging" — the core #228 bug.
#   2. New blocker IDs do NOT reset the budget (the treadmill fixture has
#      all-new IDs every round yet still exhausts).
#   3. The attempt budget (failed / aborted / no-verdict) exhausts
#      independently of the review-cycle budget.
#   4. Exactly ONE narrow, attributable, non-renewing human override: a
#      valid single override extends the budget by exactly its grant; a
#      CONSUMED override grants nothing (non-renewing); a LIST of overrides
#      is a schema violation.
#   5. Genuine convergence past the ceiling is never mislabeled exhausted.
#   6. Legacy behavior is preserved (within-budget stagnation / no-carry-
#      forward stay exit 0).

set -uo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CB="$bundle/scripts/verify-circuit-breaker.sh"
FX="$bundle/examples/circuit-breaker-bound-fixtures"
LEGACY="$bundle/examples"

failures=0
pass() { echo "  PASS $*"; }
fail() { echo "  FAIL $*"; failures=$((failures+1)); }

if ! command -v python3 >/dev/null 2>&1; then echo "circuit-breaker-bound-fixture: SKIP (python3 missing)"; exit 0; fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then echo "circuit-breaker-bound-fixture: SKIP (pyyaml missing)"; exit 0; fi

# run <fixture> -> sets $rc, $out
run() {
  out="$(bash "$CB" "$1" 2>&1)"; rc=$?
}

# assert_case <label> <fixture> <expected-rc> <expected-substring>
assert_case() {
  local label="$1" fixture="$2" want_rc="$3" want_sub="$4"
  run "$fixture"
  if [[ "$rc" -ne "$want_rc" ]]; then
    fail "$label: exit $rc (want $want_rc)"; echo "$out" | sed 's/^/      /' | tail -4; return
  fi
  if [[ -n "$want_sub" ]] && ! grep -qF -- "$want_sub" <<<"$out"; then
    fail "$label: missing diagnostic '$want_sub'"; echo "$out" | sed 's/^/      /' | tail -4; return
  fi
  pass "$label (exit $rc; '$want_sub')"
}

echo "circuit-breaker-bound-fixture: V2-I228 bounded circuit breaker"

# 1 + 2: unbounded all-new treadmill halts on the review-cycle budget.
assert_case "unbounded-new-id-treadmill-exhausts" \
  "$FX/treadmill-unbounded-new-ids.yaml" 3 "CB-STATE=exhausted"
run "$FX/treadmill-unbounded-new-ids.yaml"
grep -qF "reason=review-cycle-budget" <<<"$out" \
  && pass "treadmill exhausts on review-cycle-budget (new IDs did not reset it)" \
  || fail "treadmill wrong reason token"

# 3: attempt budget exhausts on failed/aborted/no-verdict accounting.
assert_case "attempt-budget-exhausts" \
  "$FX/treadmill-attempt-budget.yaml" 3 "reason=attempt-budget"

# 4a: a valid single override extends the budget by exactly its grant.
assert_case "single-override-extends-once" \
  "$FX/override-extends-once.yaml" 0 "human override active"

# 4b: a CONSUMED override is non-renewing (grants 0) -> still exhausts.
assert_case "consumed-override-non-renewing" \
  "$FX/override-consumed-non-renewing.yaml" 3 "reason=review-cycle-budget"
run "$FX/override-consumed-non-renewing.yaml"
grep -qF "already consumed" <<<"$out" \
  && pass "consumed override reported non-renewing" \
  || fail "consumed override missing non-renewing note"

# 4c: a LIST of overrides is a schema violation (exactly ONE permitted).
assert_case "multiple-overrides-rejected" \
  "$FX/override-multiple-rejected.yaml" 1 "must be a single mapping, not a list"

# 5: genuine convergence past the ceiling is not exhausted.
assert_case "converged-past-ceiling-clean" \
  "$FX/converged-past-ceiling.yaml" 0 "CONVERGED"

# 6: legacy behavior preserved — within-budget states stay exit 0.
assert_case "legacy-stagnation-within-budget" \
  "$LEGACY/cb-fixture-same-ids.yaml" 0 "CB FIRES (stagnation)"
assert_case "legacy-no-carry-forward-within-budget" \
  "$LEGACY/cb-fixture-new-ids.yaml" 0 "no carry-forward"
assert_case "legacy-missing-field-schema" \
  "$LEGACY/cb-fixture-missing-field.yaml" 1 "missing required field"

echo "circuit-breaker-bound-fixture: $((failures == 0)) ok ($failures failure(s))"
[[ "$failures" -eq 0 ]] || exit 1
echo "circuit-breaker-bound-fixture: OK"
exit 0
