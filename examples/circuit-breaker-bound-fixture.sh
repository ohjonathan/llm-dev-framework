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

# 7 (B.1 correction): PHASE-ROTATION evasion halts. This is the single most
# important assertion in this corpus — the peer seat rotated one semantically
# identical blocker through B.1/B.2/D.2/D.5/E.1 and the pre-correction
# verifier returned 0 with "next dispatch permitted" for every one-round
# tuple, so the treadmill-wide bound #228 exists to create was defeated.
assert_case "phase-rotation-treadmill-halts" \
  "$FX/treadmill-phase-rotation.yaml" 3 "reason=treadmill-budget"
run "$FX/treadmill-phase-rotation.yaml"
grep -qF "phases_in_streak=['B.1', 'B.2', 'D.2', 'D.5', 'E.1']" <<<"$out" \
  && pass "the halt names the exact rotated phase sequence" \
  || fail "rotation halt did not name the phase sequence"
# Discrimination: the per-tuple counters still (correctly) see nothing wrong;
# the halt comes solely from the treadmill bound.
grep -qF "per-tuple budget permits next dispatch" <<<"$out" \
  && pass "rotation is invisible per-tuple — only the treadmill bound sees it" \
  || fail "expected the per-tuple lines to remain within budget"

# 8: the treadmill bound must not punish legitimate multi-phase progress —
# same five phases, each converging before the next opens.
assert_case "multi-phase-converging-not-flagged" \
  "$FX/treadmill-multi-phase-converging.yaml" 0 "treadmill clear"

# 9: seat rotation (role/family held at one round) halts on the treadmill
# ATTEMPT budget; a realistic 4-seat, 2-round board does not.
assert_case "seat-rotation-treadmill-halts" \
  "$FX/treadmill-seat-rotation.yaml" 3 "reason=treadmill-attempt-budget"
assert_case "realistic-seat-fanout-not-flagged" \
  "$FX/treadmill-seat-fanout-ok.yaml" 0 "treadmill within budget"

# 10: the override is SINGLE-TUPLE — one block no longer broadcasts N × grant.
assert_case "override-does-not-broadcast" \
  "$FX/override-broadcast-blocked.yaml" 3 "tuple=D.2[peer/codex] reason=review-cycle-budget"
run "$FX/override-broadcast-blocked.yaml"
grep -qF "human override active for tuple B.1[peer/codex] ONLY" <<<"$out" \
  && pass "override grant is scoped to the one tuple it names" \
  || fail "override scoping line missing"

# 11: the override is NON-RENEWING IN STATE — the verifier retires it when
# the window it was authorized for closes in recorded history.
assert_case "override-window-self-retires" \
  "$FX/override-window-spent.yaml" 3 "human_override SPENT"

# 12: an override grant is CAPPED (the peer seat's 1,000,000-cycle probe).
assert_case "override-grant-capped" \
  "$FX/override-grant-uncapped-rejected.yaml" 1 "must be ≤ review_cycle_budget"

# 13: an unscoped override is a schema violation, not a manifest-wide grant.
assert_case "override-requires-tuple-scope" \
  "$FX/override-missing-applies-to.yaml" 1 "human_override.applies_to must be a mapping"

# 13b: gate scoping — the pre-spend gate must block the seat it governs
# WITHOUT over-blocking unrelated seats, or operators will route around it.
gate_scope_rc=0
bash "$CB" --gate-phase D.2 --gate-role peer --gate-family codex \
  "$FX/override-broadcast-blocked.yaml" >/dev/null 2>&1 || gate_scope_rc=$?
[[ "$gate_scope_rc" -eq 3 ]] \
  && pass "gate mode blocks the exhausted tuple it governs (exit 3)" \
  || fail "gate mode did not block its own exhausted tuple (exit $gate_scope_rc)"
gate_scope_rc=0
bash "$CB" --gate-phase D.5 --gate-role peer --gate-family codex \
  "$FX/override-broadcast-blocked.yaml" >/dev/null 2>&1 || gate_scope_rc=$?
[[ "$gate_scope_rc" -eq 0 ]] \
  && pass "gate mode does NOT block a seat governed by no exhausted tuple (exit 0)" \
  || fail "gate mode over-blocked an unrelated seat (exit $gate_scope_rc)"
gate_scope_rc=0
bash "$CB" --gate-phase E.1 --gate-role peer --gate-family codex \
  "$FX/treadmill-phase-rotation.yaml" >/dev/null 2>&1 || gate_scope_rc=$?
[[ "$gate_scope_rc" -eq 3 ]] \
  && pass "the deliverable-wide treadmill bound is ALWAYS in gate scope (exit 3)" \
  || fail "treadmill bound escaped the gate (exit $gate_scope_rc)"

# ---------------------------------------------------------------------------
# 14 (B.1 correction, the integration finding): the bound is PRE-SPEND. The
# board established that an exhausted manifest did NOT stop the provider call
# because nothing in dispatch-family-review.sh consulted the verifier. These
# cases drive the REAL wrapper provider-free: the fake CLI touches a marker
# file the instant it is executed, so "the provider was never invoked" is an
# observation, not a claim.
# ---------------------------------------------------------------------------
gate_repo() {
  local repo="$1" manifest_src="$2"
  rm -rf "$repo"; mkdir -p "$repo/review-board/.prompts" "$repo/bin"
  printf 'Review please.\n' > "$repo/review-board/.prompts/p.md"
  cp "$manifest_src" "$repo/review-board/cb-manifest.yaml"
  {
    printf '%s\n' 'manifest_version: "1.13.0"'
    printf '%s\n' 'authoring_session_family: codex'
    printf '%s\n' 'meta_orchestrator_family: codex'
    printf '%s\n' 'deliverable_author_family: codex'
    printf '%s\n' 'artifact_root: review-board'
    printf '%s\n' 'deliverable_id: cbgate'
    printf '%s\n' 'lifecycle_receipt_inventory_path: review-board/receipts.yaml'
    printf '%s\n' 'dispatches:'
    printf '%s\n' '  - dispatch_id: cbgate-B.1-peer'
    printf '%s\n' '    family: claude'
    printf '%s\n' '    role: peer'
    printf '%s\n' '    review_mode: phase-b-spec-review'
    printf '%s\n' '    expected_provider: claude'
    printf '%s\n' '    expected_cli: claude'
    printf '%s\n' '    expected_model: auto'
    printf '%s\n' '    expected_artifact: review-board/cbgate-B.1-peer.md'
    printf '%s\n' '    prompt_path: review-board/.prompts/p.md'
    printf '%s\n' '    evidence_cap: static-inspection'
    printf '%s\n' '    dispatch_method: external-cli'
    printf '%s\n' '    status: pending'
  } > "$repo/review-board/cbgate-dispatch-intent.yaml"
  cat > "$repo/bin/claude" <<'SH'
#!/usr/bin/env bash
# The marker records PROVIDER SPEND, so it is written only on the dispatch
# path. `--version` / `--help` are local capability probes the wrapper runs
# before the gate (no prompt, no provider round-trip); counting those would
# make the assertion below untrue for the wrong reason.
case "${1:-}" in
  --version) echo "claude fake 1.0"; exit 0 ;;
  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
: > "$FIXTURE_PROVIDER_MARKER"
cat > "$FIXTURE_ARTIFACT_ABS" <<'ART'
---
phase: B.1
role: peer
family: claude
deliverable_id: cbgate
status: completed
evidence_labels_used:
  - static-inspection
---

# cb-gate verdict

## Verdict

Approve
ART
exit 0
SH
  chmod +x "$repo/bin/claude"
}

# run_gated <repo> -> sets $grc (wrapper exit), $gout, marker at $repo/PROVIDER-RAN
run_gated() {
  local repo="$1"
  grc=0
  gout="$( cd "$repo" && \
    FIXTURE_ARTIFACT_ABS="$repo/review-board/cbgate-B.1-peer.md" \
    FIXTURE_PROVIDER_MARKER="$repo/PROVIDER-RAN" \
    bash "$bundle/scripts/dispatch-family-review.sh" \
      --family claude --lens peer --phase B.1 --round 1 \
      --template-id 04-review-lens --template-version 1.0.0 \
      --prompt-file "$repo/review-board/.prompts/p.md" --model auto \
      --dispatch-id cbgate-B.1-peer \
      --artifact-path review-board/cbgate-B.1-peer.md \
      --intent-file "$repo/review-board/cbgate-dispatch-intent.yaml" \
      --result-file "$repo/review-board/cbgate-dispatch-result.yaml" \
      --append-receipt "$repo/review-board/receipts.yaml" \
      --artifact-root review-board --adopter-root "$repo" \
      --circuit-breaker-manifest "$repo/review-board/cb-manifest.yaml" \
      --cli-binary "$repo/bin/claude" --test-mode 2>&1 )" || grc=$?
}

gtmp="$(mktemp -d)"
trap 'rm -rf "$gtmp"' EXIT

# 14a — MUST FIRE: an exhausted (phase-rotated) manifest blocks the dispatch
# and the provider binary is never executed.
gate_repo "$gtmp/blocked" "$FX/treadmill-phase-rotation.yaml"
run_gated "$gtmp/blocked"
if [[ "$grc" -eq 3 ]] && grep -qF "CB-GATE=blocked" <<<"$gout"; then
  pass "exhausted manifest BLOCKS the dispatch pre-spend (wrapper exit 3, CB-GATE=blocked)"
else
  fail "exhausted manifest did not block (exit $grc)"; echo "$gout" | sed 's/^/      /' | tail -4
fi
if [[ ! -e "$gtmp/blocked/PROVIDER-RAN" ]]; then
  pass "the provider binary was NEVER executed (no marker) — the bound is pre-spend"
else
  fail "provider marker exists — the gate ran AFTER provider spend"
fi

# 14b — CONTROL (non-vacuity): the identical invocation against a manifest
# that is WITHIN budget dispatches, and the marker proves the provider ran.
# Without this case, 14a would also pass if the wrapper were simply broken.
gate_repo "$gtmp/allowed" "$FX/treadmill-multi-phase-converging.yaml"
run_gated "$gtmp/allowed"
if [[ "$grc" -eq 0 ]] && grep -qF "CB-GATE=passed" <<<"$gout"; then
  pass "within-budget manifest dispatches normally (CB-GATE=passed)"
else
  fail "within-budget manifest was blocked (exit $grc)"; echo "$gout" | sed 's/^/      /' | tail -4
fi
if [[ -e "$gtmp/allowed/PROVIDER-RAN" ]]; then
  pass "control: the provider binary DID execute — 14a's absent marker is meaningful"
else
  fail "control: provider never ran, so the marker assertion in 14a proves nothing"
fi

# 14c — fail closed: a governing manifest that cannot be evaluated (schema
# violation) must refuse the dispatch rather than default to permitting it.
gate_repo "$gtmp/schema" "$FX/override-missing-applies-to.yaml"
run_gated "$gtmp/schema"
if [[ "$grc" -eq 3 ]] && [[ ! -e "$gtmp/schema/PROVIDER-RAN" ]]; then
  pass "schema-invalid governing manifest fails CLOSED (no provider call)"
else
  fail "schema-invalid manifest did not fail closed (exit $grc)"
fi

echo "circuit-breaker-bound-fixture: $((failures == 0)) ok ($failures failure(s))"
[[ "$failures" -eq 0 ]] || exit 1
echo "circuit-breaker-bound-fixture: OK"
exit 0
