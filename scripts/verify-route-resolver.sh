#!/usr/bin/env bash
# verify-route-resolver.sh — V2-RP-3 route-resolution FSM verifier (Board-C
# acceptance surface for scripts/_lib/route_resolver.py).
#
# Self-contained, runnable from the repo root. It asserts the frozen S2 / S3
# contracts and the two Wave-3 non-negotiables WITHOUT modifying any engine or
# schema:
#
#   1. The resolver fixture corpus (examples/route-resolver-fixture.py) passes:
#      the S2 §6 nine dispatch-failure / certifying-fallback negatives, the S3
#      WF-2 FORBIDDEN_KEYS backstop + §11.9 invariant walk, the RP-3
#      one-directionality wall (a lifecycle write into route_resolutions is
#      REJECTED by the verifier, not by convention — addendum §10), Falsifier-B
#      (RP-3 does not change strict_p3_core accept/reject meaning), and the
#      copy-step AC-CP-1..4 + §4.4 certifying-fallback happy-path positives.
#
#   2. The S3 route-profile wall / clamp fixtures replay through
#      verify-route-profile.sh at the layer that actually fires them:
#        - WF-1  invalid-evidence-trust-tier.yaml          -> structural FAIL
#        - WF-3  invalid-capability-promotes-strict-p3.yaml -> structural FAIL
#        - clamp invalid-semantic-broad-execution-risk.yaml -> semantic FAIL
#        - clamp-scope  valid-clamp-scope-3-of-5.yaml       -> PASS (3-of-5 gap)
#        - template     .llm-dev/routes.yaml                -> PASS (conservative)
#
# Exit convention (house style):
#   0  = all checks passed
#   !0 = FAIL
#
# Hard dependencies (FAIL, not SKIP, if absent): python3, check-jsonschema.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

resolver_lib="$bundle/scripts/_lib/route_resolver.py"
resolver_fixture="$bundle/examples/route-resolver-fixture.py"
verify_profile="$bundle/scripts/verify-route-profile.sh"
routes_template="$bundle/.llm-dev/routes.yaml"
profile_fixtures="$bundle/examples/route-profile-fixtures"

# ---- Hard deps -----------------------------------------------------------
if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-route-resolver: FAILED — python3 is required." >&2
  exit 1
fi
if ! command -v check-jsonschema >/dev/null 2>&1; then
  echo "verify-route-resolver: FAILED — check-jsonschema is not installed." >&2
  echo "install:  pip install check-jsonschema   (or pipx install check-jsonschema)" >&2
  exit 1
fi

for f in "$resolver_lib" "$resolver_fixture" "$verify_profile" \
         "$routes_template"; do
  if [[ ! -r "$f" ]]; then
    echo "verify-route-resolver: FAILED — required artifact missing: $f" >&2
    exit 1
  fi
done

failed=()

# ---- 1. Resolver fixture corpus -----------------------------------------
echo "::: route-resolver-fixture.py (S2 §6 negatives + S3 walls + RP-3 + Falsifier-B) :::"
if python3 "$resolver_fixture"; then
  :
else
  failed+=("route-resolver-fixture.py")
fi

# ---- 2. S3 route-profile wall / clamp fixtures (replay at the firing layer) --
# A helper: run verify-route-profile.sh on a fixture, expect rc == want.
expect_profile() {
  local fixture="$1" want="$2" label="$3"
  local rc=0
  bash "$verify_profile" "$profile_fixtures/$fixture" >/dev/null 2>&1 || rc=$?
  if [[ "$rc" -eq "$want" ]]; then
    echo "  PASS $label (rc=$rc)"
  else
    echo "  FAIL $label (rc=$rc wanted $want)"
    failed+=("$label")
  fi
}

echo "::: S3 route-profile wall / clamp fixtures :::"
# WF-1 / WF-3 structural rejection (additionalProperties:false fires first).
expect_profile "invalid-evidence-trust-tier.yaml" 1 \
  "WF-1 evidence_trust_tier key -> structural FAIL"
expect_profile "invalid-capability-promotes-strict-p3.yaml" 1 \
  "WF-3 capability/run-state key -> structural FAIL"
# Semantic clamp negatives (Layer-2 fires).
expect_profile "invalid-semantic-broad-execution-risk.yaml" 1 \
  "clamp advisory route + broad privilege -> semantic FAIL"
# Clamp-scope POSITIVE (proves the 3-of-5 OQ-4 gap).
expect_profile "valid-clamp-scope-3-of-5.yaml" 0 \
  "clamp-scope advisory + secret-store-refs/sandbox:none -> PASS (3-of-5 gap)"

# ---- 3. Template-default POSITIVE (conservative adopter routes.yaml) -----
echo "::: template-default (.llm-dev/routes.yaml conservative least-privilege) :::"
tmpl_rc=0
bash "$verify_profile" "$routes_template" >/dev/null 2>&1 || tmpl_rc=$?
if [[ "$tmpl_rc" -eq 0 ]]; then
  echo "  PASS template-default routes.yaml validates (S3 §4.1 conservative)"
else
  echo "  FAIL template-default routes.yaml (rc=$tmpl_rc)"
  failed+=("template-default")
fi

# ---- Verdict -------------------------------------------------------------
echo
if [[ "${#failed[@]}" -ne 0 ]]; then
  echo "verify-route-resolver: FAILED — ${#failed[@]} check(s):" >&2
  for f in "${failed[@]}"; do
    echo "  - $f" >&2
  done
  exit 1
fi
echo "verify-route-resolver: OK"
