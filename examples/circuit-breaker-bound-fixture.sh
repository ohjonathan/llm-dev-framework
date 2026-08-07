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
#   7. (round-2 post-board, P1-A) The budget CANNOT be reset by partitioning
#      receipt history: the maintainer's three-dispatch replay — same seat, same
#      --round 1, a fresh receipt inventory each time, nothing edited — is
#      refused on CB-BIND=round-misdeclared from run 2 onward, and refused again
#      when the result ledger is partitioned too (case 17).
#   8. (round-2 post-board, P1-B) FAILED attempts consume the attempt budget:
#      N consecutive failed same-seat dispatches exhaust it and the next one is
#      refused BEFORE the provider is reached, with both markers absent
#      (case 18), while the same corpus under a larger budget still dispatches.
#   9. (round-4 post-board, R4-P1-1) The transaction lock CANNOT ADMIT TWO OWNERS.
#      Case 22 arranges all three theft interleavings round 3 allowed — empty new
#      lock, stale-read against a live replacement, and a late release from a
#      former owner — deterministically, shows the transcribed round-3 algorithm
#      being fooled by each, and shows the kernel-backed lock refusing each while
#      never unlinking the rendezvous.
#  10. (round-4 post-board, R4-P1-2) TWO REAL DETACHED WORKTREES at one SHA share
#      one budget: case 23 runs the maintainer scenario and admits exactly ONE
#      provider call at attempt_budget 1, refused on the round floor and on the
#      attempt budget in turn, with a two-worktree control at budget 2.
#  11. (round-4 post-board, P1/P2-3) A ZERO-PROVIDER REFUSAL CONSUMES NO BUDGET:
#      case 24 repeats three refusal classes (missing binary, wrong provider stem,
#      later path refusal) and asserts no ledger is written at all, then that the
#      following valid dispatch consumes exactly one attempt and the next is
#      refused.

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
  # The prompt cites the artifact path because the wrapper's round-2+ redispatch
  # guard requires it (prompt-artifact-path-drift). Case 16e dispatches at
  # --round 2 to control the round >= 2 history requirement, and without the
  # citation it would fail for that unrelated reason instead of proving the
  # binding lets a correctly bound repeat round through.
  printf 'Review please. Write the verdict to review-board/cbgate-B.1-peer.md\n' \
    > "$repo/review-board/.prompts/p.md"
  # post-board P1-A: the #228 gate now requires the governing manifest to declare
  # `id` equal to the dispatch's deliverable_id, so a manifest for ANOTHER
  # deliverable (or an anonymous one) can no longer authorize this spend. The
  # breaker fixtures under $FX are deliberately id-less budget shapes, so bind
  # each copy to this fixture repo's deliverable as it is materialized. The
  # exhausted / schema-invalid sources still fail for their OWN reason (14a/14c),
  # not for a binding mismatch — which is what makes those cases meaningful.
  cp "$manifest_src" "$repo/review-board/cb-manifest.yaml"
  printf '%s\n' 'id: cbgate' >> "$repo/review-board/cb-manifest.yaml"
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
# TWO markers, because there are two distinct claims to prove.
#
#   FIXTURE_PROBE_MARKER    — touched by the LOCAL capability probes
#                             (`--version` / `--help`). No prompt and no
#                             provider round-trip, but the untrusted binary
#                             does execute locally. D.2 codex flagged that the
#                             gate sat AFTER these; it now sits above CLI
#                             binary resolution, so this marker must also be
#                             absent whenever the gate refuses.
#   FIXTURE_PROVIDER_MARKER — touched only on the dispatch path, i.e. actual
#                             PROVIDER SPEND.
case "${1:-}" in
  --version) : > "$FIXTURE_PROBE_MARKER"; echo "claude fake 1.0"; exit 0 ;;
  --help) : > "$FIXTURE_PROBE_MARKER"; echo "'opus'"; echo "'sonnet'"; exit 0 ;;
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

# run_gated <repo> [extra wrapper args...] -> sets $grc (wrapper exit), $gout,
# provider marker at $repo/PROVIDER-RAN, local-probe marker at $repo/PROBE-RAN.
# With no extra args the invocation is a normal REVIEW dispatch governed by the
# repo's own cb-manifest.yaml.
run_gated() {
  local repo="$1"; shift
  local -a gov=(--circuit-breaker-manifest "$repo/review-board/cb-manifest.yaml")
  local -a receipt=(--append-receipt "$repo/review-board/receipts.yaml")
  local -a phase=(--phase B.1 --round 1 --template-id 04-review-lens --template-version 1.0.0)
  local -a intent=(--intent-file "$repo/review-board/cbgate-dispatch-intent.yaml")
  local -a result=(--result-file "$repo/review-board/cbgate-dispatch-result.yaml")
  # Case switches let the no-manifest / carve-out cases reuse one invocation.
  # --gov-manifest / --at-round are the post-board P1-A additions: they let a
  # case name a DIFFERENT governing manifest (the unrelated-manifest attack) or
  # declare a later round (the history-less attack) through the same invocation,
  # so every binding case stays byte-identical to the control except the single
  # thing under test.
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --no-governing-manifest) gov=() ;;
      --no-phase)              phase=() ;;
      --no-receipt)            receipt=() ;;
      --gov-manifest)          shift; gov=(--circuit-breaker-manifest "$1") ;;
      --at-round)              shift; phase=(--phase B.1 --round "$1" --template-id 04-review-lens --template-version 1.0.0) ;;
      # ROUND-2 post-board P1-A: name a DIFFERENT receipt inventory per
      # invocation. That is the whole attack — partitioning durable history by
      # choosing an output path — so the fixture has to be able to do it.
      --receipt-at)            shift; receipt=(--append-receipt "$1") ;;
      # ROUND-3 post-board P1-1: dispatch through a DIFFERENT COPY of the same
      # intent. The round-2 head anchored the canonical spend ledger on
      # dirname(--intent-file), so this switch is the whole relocation
      # counterexample (case 19) and the fixture has to be able to express it.
      --intent-at)             shift; intent=(--intent-file "$1") ;;
      --result-at)             shift; result=(--result-file "$1") ;;
      *) break ;;
    esac
    shift
  done
  grc=0
  gout="$( cd "$repo" && \
    FIXTURE_ARTIFACT_ABS="$repo/review-board/cbgate-B.1-peer.md" \
    FIXTURE_PROVIDER_MARKER="$repo/PROVIDER-RAN" \
    FIXTURE_PROBE_MARKER="$repo/PROBE-RAN" \
    bash "$bundle/scripts/dispatch-family-review.sh" \
      --family claude --lens peer \
      "${phase[@]+"${phase[@]}"}" \
      --prompt-file "$repo/review-board/.prompts/p.md" --model auto \
      --dispatch-id cbgate-B.1-peer \
      --artifact-path review-board/cbgate-B.1-peer.md \
      "${intent[@]}" \
      "${result[@]}" \
      "${receipt[@]+"${receipt[@]}"}" \
      --artifact-root review-board --adopter-root "$repo" \
      "${gov[@]+"${gov[@]}"}" \
      --cli-binary "$repo/bin/claude" --test-mode "$@" 2>&1 )" || grc=$?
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
# D.2 correction 2 (codex, capability-probe ordering): the gate used to sit
# AFTER the wrapper's local --version/--help probes, so an exhausted seat still
# executed the untrusted binary locally before being refused. The gate now sits
# above CLI binary resolution, so NEITHER marker may appear.
if [[ ! -e "$gtmp/blocked/PROBE-RAN" ]]; then
  pass "the binary was not even executed LOCALLY (no --version/--help probe) — the gate precedes the capability probe"
else
  fail "local-probe marker exists — the gate still runs after the capability probe"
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
if [[ -e "$gtmp/allowed/PROBE-RAN" ]]; then
  pass "control: the local --version/--help probe DID run — 14a's absent probe marker is meaningful"
else
  fail "control: local probe never ran, so the probe-marker assertion in 14a proves nothing"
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

# ---------------------------------------------------------------------------
# 15 (D.2 correction, codex P1 — the blocking finding): A GOVERNING MANIFEST IS
# MANDATORY ON A REVIEW DISPATCH.
#
# Before this correction, omitting both manifest flags printed
# `CB-GATE=not-enforced` and continued into the provider attempt, so #228 was
# opt-in in practice: any caller could decline the bound, deliberately or
# through stale orchestration. The adversarial seat reproduced the bypass
# through THIS repo's own #246 wrapper fixture. Visibility is not enforcement.
#
# 15a — MUST FIRE: a review dispatch that names no governing manifest is
# REFUSED as a usage error, and NEITHER marker appears: no provider call, and
# the binary is not even executed locally.
# ---------------------------------------------------------------------------
gate_repo "$gtmp/nomanifest" "$FX/treadmill-multi-phase-converging.yaml"
run_gated "$gtmp/nomanifest" --no-governing-manifest
if [[ "$grc" -eq 64 ]] && grep -qF "CB-GATE=no-governing-manifest" <<<"$gout"; then
  pass "review dispatch with NO governing manifest is REFUSED (exit 64, CB-GATE=no-governing-manifest)"
else
  fail "manifestless review dispatch was not refused (exit $grc)"; echo "$gout" | sed 's/^/      /' | tail -4
fi
if [[ ! -e "$gtmp/nomanifest/PROVIDER-RAN" ]]; then
  pass "the refused manifestless review dispatch made NO provider call (no marker)"
else
  fail "manifestless review dispatch reached the provider"
fi
if [[ ! -e "$gtmp/nomanifest/PROBE-RAN" ]]; then
  pass "the refused manifestless review dispatch did not even probe the binary locally"
else
  fail "manifestless review dispatch executed the binary locally before refusing"
fi
if [[ ! -f "$gtmp/nomanifest/review-board/receipts.yaml" ]]; then
  pass "the refused manifestless review dispatch wrote no receipt"
else
  fail "manifestless review dispatch still produced a receipt"
fi
# 15b — CONTROL (non-vacuity): the byte-identical invocation WITH the governing
# manifest dispatches and produces both markers. Without this, 15a would also
# pass if the fixture repo were simply broken.
gate_repo "$gtmp/withmanifest" "$FX/treadmill-multi-phase-converging.yaml"
run_gated "$gtmp/withmanifest"
if [[ "$grc" -eq 0 ]] && [[ -e "$gtmp/withmanifest/PROVIDER-RAN" ]] && grep -qF "CB-GATE=passed" <<<"$gout"; then
  pass "control: the SAME invocation WITH a governing manifest dispatches (exit 0, CB-GATE=passed, provider ran)"
else
  fail "control: manifest-bearing invocation did not dispatch (exit $grc) — 15a proves nothing"
fi

# 15c — THE CARVE-OUT, leg 1. The single manifestless class is
# NON-REVIEW-DISPATCH: no --phase and no --append-receipt. It is unreachable
# from a review dispatch because --append-receipt REQUIRES --phase, and --phase
# REQUIRES a manifest (15a). This leg proves the first half: a receipt cannot be
# appended without a phase, so "drop --phase to dodge the manifest" also drops
# the strict-P3 receipt.
gate_repo "$gtmp/receiptnophase" "$FX/treadmill-multi-phase-converging.yaml"
run_gated "$gtmp/receiptnophase" --no-governing-manifest --no-phase
if [[ "$grc" -eq 64 ]] && grep -qF "requires: --phase" <<<"$gout"; then
  pass "carve-out leg 1: --append-receipt without --phase is a usage error (exit 64) — no receipt without a phase"
else
  fail "carve-out leg 1: receipt append without --phase was not refused (exit $grc)"; echo "$gout" | sed 's/^/      /' | tail -4
fi

# 15d — THE CARVE-OUT, leg 2. A genuine NON-REVIEW-DISPATCH (no --phase, no
# --append-receipt, no manifest) is permitted and says so — but it writes NO
# receipt, so it cannot occupy a strict-P3 review-board seat. Combined with
# 15a + 15c that closes the chain: every route to a strict-P3 receipt passes
# through --phase, and every --phase passes through a governing manifest.
gate_repo "$gtmp/nonreview" "$FX/treadmill-multi-phase-converging.yaml"
run_gated "$gtmp/nonreview" --no-governing-manifest --no-phase --no-receipt
if [[ "$grc" -eq 0 ]] && grep -qF "CB-GATE=not-applicable" <<<"$gout"; then
  pass "carve-out leg 2: a NON-REVIEW-DISPATCH proceeds and is labelled CB-GATE=not-applicable"
else
  fail "carve-out leg 2: non-review dispatch did not proceed as labelled (exit $grc)"; echo "$gout" | sed 's/^/      /' | tail -4
fi
if [[ ! -f "$gtmp/nonreview/review-board/receipts.yaml" ]]; then
  pass "carve-out leg 2: the NON-REVIEW-DISPATCH wrote NO strict-P3 receipt — it cannot occupy a review-board seat"
else
  fail "carve-out leg 2: a manifestless dispatch produced a strict-P3 receipt — the carve-out IS reachable"
fi

# ---------------------------------------------------------------------------
# 16 (POST-BOARD CORRECTION, maintainer falsification pass 2026-07-26, P1-A) —
# THE GOVERNING MANIFEST MUST BE IDENTITY-BOUND AND HISTORY-BOUND.
#
# THE DEFECT: the gate accepted ANY readable manifest. Identity was never
# compared to the dispatched deliverable and review_rounds were never reconciled
# against durable evidence. The maintainer reproduced it with this very harness:
# an EXHAUSTED real history for `cbgate` (independently exit 3 /
# CB-STATE=exhausted) sat in the repo while the dispatch NAMED the within-budget
# example manifest whose id is `currency-converter` — and the wrapper returned 0
# with CB-GATE=passed, ran the provider marker, and wrote a `cbgate` receipt.
# That is strictly worse than the manifest-dishonesty residual the board
# accepted: you did not have to author a false manifest, you could point at an
# unrelated TRUE one.
#
# Each case below asserts BOTH markers absent — no provider round-trip AND no
# local execution of the binary — plus no receipt, so "the spend never happened"
# stays an observation rather than a claim.
#
# NON-VACUITY is carried by 16e/16f: the byte-identical invocation with a
# properly bound manifest still dispatches and still produces both markers, so
# these refusals are the binding firing and not the harness being broken.
# ---------------------------------------------------------------------------
assert_unbound() {   # <label> <expected CB-BIND token> <repo>
  local label="$1" token="$2" repo="$3"
  if [[ "$grc" -eq 3 ]] && grep -qF "CB-GATE=unbound" <<<"$gout" && grep -qF "$token" <<<"$gout"; then
    pass "$label (exit 3, CB-GATE=unbound, $token)"
  else
    fail "$label: exit $grc (want 3 with CB-GATE=unbound + $token)"
    echo "$gout" | sed 's/^/      /' | tail -5
    return
  fi
  [[ ! -e "$repo/PROVIDER-RAN" ]] \
    && pass "  └─ no provider call (marker absent)" \
    || fail "  └─ provider marker exists — spend happened despite an unbound manifest"
  [[ ! -e "$repo/PROBE-RAN" ]] \
    && pass "  └─ the binary was not even executed locally (no --version/--help probe)" \
    || fail "  └─ local-probe marker exists — the binding check runs after the capability probe"
  [[ ! -f "$repo/review-board/receipts.yaml" ]] \
    && pass "  └─ no receipt was written" \
    || fail "  └─ a receipt was written despite an unbound manifest"
}

# 16a — MUST FIRE: MISMATCHED ID. The decoy is a genuinely WITHIN-BUDGET and
# entirely TRUTHFUL manifest — for a different deliverable. Meanwhile the repo's
# own cb-manifest.yaml carries the exhausted `cbgate` history, exactly the
# maintainer's reproduction.
gate_repo "$gtmp/mismatch" "$FX/treadmill-phase-rotation.yaml"
{ printf '%s\n' 'id: currency-converter'; cat "$LEGACY/cb-gate-within-budget.yaml"; } \
  > "$gtmp/mismatch/review-board/decoy.yaml"
# Confirm the decoy really is within budget on its own terms, so 16a proves the
# BINDING refused it and not the budget.
decoy_rc=0
bash "$CB" --gate-phase B.1 --gate-role peer --gate-family claude \
  "$gtmp/mismatch/review-board/decoy.yaml" >/dev/null 2>&1 || decoy_rc=$?
[[ "$decoy_rc" -eq 0 ]] \
  && pass "the decoy manifest is itself WITHIN budget (exit 0) — 16a is a binding refusal, not a budget refusal" \
  || fail "the decoy manifest is not within budget (exit $decoy_rc) — 16a would prove the wrong thing"
# ...and that the deliverable's REAL history independently says exhausted.
real_rc=0
bash "$CB" --gate-phase B.1 --gate-role peer --gate-family claude \
  "$gtmp/mismatch/review-board/cb-manifest.yaml" >/dev/null 2>&1 || real_rc=$?
[[ "$real_rc" -eq 3 ]] \
  && pass "the deliverable's REAL history independently reports exhausted (exit 3) — the spend 16a blocks is unauthorized" \
  || fail "the real history is not exhausted (exit $real_rc) — 16a's premise is gone"
run_gated "$gtmp/mismatch" --gov-manifest "$gtmp/mismatch/review-board/decoy.yaml"
assert_unbound "mismatched-id manifest is REFUSED" "CB-BIND=manifest-identity-mismatch" "$gtmp/mismatch"

# 16b — MUST FIRE: ANONYMOUS manifest. Drop the id from the decoy and it can no
# longer be shown to be ANY deliverable's history. Without this leg the whole
# binding is one `sed` away from being bypassed: the attacker simply deletes the
# id line rather than forging it.
gate_repo "$gtmp/anon" "$FX/treadmill-phase-rotation.yaml"
cp "$LEGACY/cb-gate-within-budget.yaml" "$gtmp/anon/review-board/anon.yaml"
run_gated "$gtmp/anon" --gov-manifest "$gtmp/anon/review-board/anon.yaml"
assert_unbound "anonymous (id-less) manifest is REFUSED" "CB-BIND=manifest-identity-absent" "$gtmp/anon"

# 16c — MUST FIRE: HISTORY-LESS manifest at round >= 2. Correct id, no rounds:
# with nothing on record every round looks like the first, which is the
# unbounded treadmill #228 exists to stop.
gate_repo "$gtmp/nohistory" "$FX/treadmill-multi-phase-converging.yaml"
{
  printf '%s\n' 'id: cbgate'
  printf '%s\n' 'circuit_breaker:'
  printf '%s\n' '  review_cycle_budget: 3'
  printf '%s\n' '  attempt_budget: 6'
  printf '%s\n' 'review_rounds: []'
} > "$gtmp/nohistory/review-board/empty.yaml"
run_gated "$gtmp/nohistory" --gov-manifest "$gtmp/nohistory/review-board/empty.yaml" --at-round 2
assert_unbound "history-less manifest cannot authorize round 2" "CB-BIND=history-absent" "$gtmp/nohistory"

# 16d — MUST FIRE: MANIFEST-vs-RECEIPT-HISTORY DIVERGENCE. The append-only
# receipt inventory already records an executed B.1[peer/claude] attempt for this
# deliverable; the named manifest carries the right id but declares no round
# covering it. The gate trusts the receipts, not the manifest.
gate_repo "$gtmp/divergent" "$FX/treadmill-multi-phase-converging.yaml"
{
  printf '%s\n' 'schema_version: 2'
  printf '%s\n' 'deliverable_id: cbgate'
  printf '%s\n' 'receipts:'
  printf '%s\n' '  - run_id: cbgate-b1-claude-peer'
  printf '%s\n' '    deliverable_id: cbgate'
  printf '%s\n' '    phase: B.1'
  printf '%s\n' '    role: peer'
  printf '%s\n' '    family: claude'
} > "$gtmp/divergent/review-board/receipts.yaml"
{
  printf '%s\n' 'id: cbgate'
  printf '%s\n' 'circuit_breaker:'
  printf '%s\n' '  review_cycle_budget: 3'
  printf '%s\n' '  attempt_budget: 6'
  printf '%s\n' 'review_rounds:'
  printf '%s\n' '  - phase: "D.5"'
  printf '%s\n' '    round: 1'
  printf '%s\n' '    preserved_blocker_ids: []'
} > "$gtmp/divergent/review-board/underreport.yaml"
run_gated "$gtmp/divergent" --gov-manifest "$gtmp/divergent/review-board/underreport.yaml"
if [[ "$grc" -eq 3 ]] && grep -qF "CB-BIND=history-divergence" <<<"$gout"; then
  pass "manifest UNDER-REPORTING receipt-proven history is REFUSED (exit 3, CB-BIND=history-divergence)"
else
  fail "history divergence was not refused (exit $grc)"; echo "$gout" | sed 's/^/      /' | tail -5
fi
[[ ! -e "$gtmp/divergent/PROVIDER-RAN" ]] \
  && pass "  └─ no provider call (marker absent)" \
  || fail "  └─ provider marker exists — spend happened despite divergent history"
[[ ! -e "$gtmp/divergent/PROBE-RAN" ]] \
  && pass "  └─ the binary was not even executed locally" \
  || fail "  └─ local-probe marker exists"

# 16e — CONTROL (non-vacuity): the SAME shape, correctly bound. Same repo layout,
# same flags, a manifest whose id matches AND whose rounds cover the receipt
# history — dispatches, and both markers appear.
gate_repo "$gtmp/bound" "$FX/treadmill-multi-phase-converging.yaml"
{
  printf '%s\n' 'schema_version: 2'
  printf '%s\n' 'deliverable_id: cbgate'
  printf '%s\n' 'receipts:'
  printf '%s\n' '  - run_id: cbgate-b1-claude-peer'
  printf '%s\n' '    deliverable_id: cbgate'
  printf '%s\n' '    phase: B.1'
  printf '%s\n' '    role: peer'
  printf '%s\n' '    family: claude'
} > "$gtmp/bound/review-board/receipts.yaml"
{
  printf '%s\n' 'id: cbgate'
  printf '%s\n' 'circuit_breaker:'
  printf '%s\n' '  review_cycle_budget: 3'
  printf '%s\n' '  attempt_budget: 6'
  printf '%s\n' 'review_rounds:'
  printf '%s\n' '  - phase: "B.1"'
  printf '%s\n' '    round: 1'
  printf '%s\n' '    preserved_blocker_ids: ["cbgate-r1-open"]'
} > "$gtmp/bound/review-board/honest.yaml"
run_gated "$gtmp/bound" --gov-manifest "$gtmp/bound/review-board/honest.yaml" --at-round 2
if [[ "$grc" -eq 0 ]] && grep -qF "CB-BIND=bound" <<<"$gout" && grep -qF "CB-GATE=passed" <<<"$gout"; then
  pass "control: a correctly bound manifest with reconciled history DISPATCHES (exit 0, CB-BIND=bound)"
else
  fail "control: the bound invocation did not dispatch (exit $grc) — 16a-16d prove nothing"
  echo "$gout" | sed 's/^/      /' | tail -6
fi
[[ -e "$gtmp/bound/PROVIDER-RAN" ]] \
  && pass "control: the provider binary DID execute — the absent markers in 16a-16d are meaningful" \
  || fail "control: provider never ran, so the marker assertions above prove nothing"
grep -qF "receipts_reconciled=1" <<<"$gout" \
  && pass "control: the binding line reports the receipt history it reconciled against" \
  || fail "control: binding line did not report reconciled receipts"

# 16f — P2-A: THE GOVERNED BUDGET REPORT IS EMITTED ON THE PASS PATH.
# The reviewed head captured the successful verifier output and DISCARDED it,
# printing only `CB-GATE=passed` — no used/limit counters, no attempt count, no
# blocker count, no target SHA, no next action. #228 asked for mandatory
# pre-dispatch budget reporting; it was absent.
for tok in \
  "CB-BUDGET" "cycles_used=" "cycles_limit=" "attempts_used=" "attempts_limit=" \
  "unresolved_blockers=" "treadmill_used=" "next_action=dispatch-permitted" \
  "CB-REPORT" "deliverable=cbgate" "target_sha=" "round=2"
do
  grep -qF "$tok" <<<"$gout" \
    && pass "budget report carries '$tok'" \
    || fail "budget report is missing '$tok'"
done
# The report must state the REAL counters, not placeholders: this control seat
# has one recorded round against a budget of three.
grep -qE 'CB-BUDGET .*cycles_used=1 cycles_limit=3 ' <<<"$gout" \
  && pass "budget report states the seat's actual 1/3 cycle position" \
  || { fail "budget report counters are not the seat's real position"; grep -F 'CB-BUDGET' <<<"$gout" | sed 's/^/      /'; }

# ---------------------------------------------------------------------------
# 17 (ROUND-2 POST-BOARD CORRECTION, maintainer falsification pass 2026-07-26,
# P1-A) — THE BUDGET CANNOT BE RESET BY PARTITIONING RECEIPT HISTORY.
#
# THE DEFECT that survived round 1: the binding reconciled ONLY the inventory
# named by the CURRENT --append-receipt argument, and the history-less guard (16c)
# ran only for a declared round >= 2. The maintainer dispatched the SAME
# deliverable and the SAME B.1/peer/claude seat THREE times with --round 1,
# naming a FRESH NONEXISTENT receipt inventory each time and editing NOTHING.
# All three exited 0 with CB-BIND=bound / CB-GATE=passed, ran the provider and
# wrote a receipt. The caller made every repeat look like the first by CHOOSING
# WHICH DURABLE HISTORY THE GATE SEES — #228's missing-history false green, with
# nothing forged and no manifest touched.
#
# THIS CASE IS THAT EXACT REPLAY. Same manifest (correct id, empty history), same
# seat, same --round 1, a fresh inventory per invocation. Run 1 must dispatch;
# runs 2 and 3 must REFUSE on the specific token CB-BIND=round-misdeclared, with
# BOTH markers absent and no receipt. Markers are cleared between runs so
# "the provider did not run AGAIN" is an observation about that run, not a stale
# file from run 1.
#
# Run 1 is itself the non-vacuity control: it is byte-identical to runs 2 and 3
# except for the inventory name, and it dispatches. So the refusals are the round
# floor firing, not the harness being broken.
# ---------------------------------------------------------------------------
gate_repo "$gtmp/replay" "$FX/treadmill-multi-phase-converging.yaml"
{
  printf '%s\n' 'id: cbgate'
  printf '%s\n' 'circuit_breaker:'
  printf '%s\n' '  review_cycle_budget: 3'
  printf '%s\n' '  attempt_budget: 6'
  printf '%s\n' 'review_rounds: []'
} > "$gtmp/replay/review-board/empty.yaml"

run_gated "$gtmp/replay" --gov-manifest "$gtmp/replay/review-board/empty.yaml" \
  --receipt-at "$gtmp/replay/review-board/receipts-run1.yaml"
if [[ "$grc" -eq 0 ]] && grep -qF "CB-BIND=bound" <<<"$gout" \
   && grep -qF "CB-GATE=passed" <<<"$gout" \
   && [[ -f "$gtmp/replay/review-board/receipts-run1.yaml" ]]; then
  pass "replay run 1 (the legitimate first round) DISPATCHES and writes its receipt"
else
  fail "replay run 1 did not dispatch (exit $grc) — case 17 would prove nothing"
  echo "$gout" | sed 's/^/      /' | tail -6
fi
grep -qF "CB-SPEND=claimed" <<<"$gout" \
  && pass "  └─ run 1 recorded a PRE-SPEND attempt claim in the canonical spend ledger" \
  || fail "  └─ run 1 recorded no pre-spend attempt claim"
# ROUND-3 POST-BOARD (P1-1): the canonical anchor is the ADOPTER ROOT plus the
# bound deliverable id — `.llm-dev/circuit-breaker/<deliverable_id>.yaml` — and no
# longer the caller-selected intent directory. No flag names it, and case 19 proves
# copying the intent somewhere else cannot move it.
replay_ledger="$gtmp/replay/.llm-dev/circuit-breaker/cbgate.yaml"
[[ -f "$replay_ledger" ]] \
  && pass "  └─ the canonical spend ledger exists under the repo-controlled state root, at a path no flag named" \
  || fail "  └─ no canonical spend ledger was created at $replay_ledger"
[[ ! -f "$gtmp/replay/review-board/cbgate-cb-spend-ledger.yaml" ]] \
  && pass "  └─ and NOT at the round-2 intent-directory anchor — that anchor is gone" \
  || fail "  └─ the ledger is still anchored on the caller-selected intent directory"

for n in 2 3; do
  rm -f "$gtmp/replay/PROVIDER-RAN" "$gtmp/replay/PROBE-RAN"
  run_gated "$gtmp/replay" --gov-manifest "$gtmp/replay/review-board/empty.yaml" \
    --receipt-at "$gtmp/replay/review-board/receipts-run$n.yaml"
  if [[ "$grc" -eq 3 ]] && grep -qF "CB-GATE=unbound" <<<"$gout" \
     && grep -qF "CB-BIND=round-misdeclared" <<<"$gout"; then
    pass "replay run $n with a FRESH inventory is REFUSED (exit 3, CB-BIND=round-misdeclared)"
  else
    fail "replay run $n was not refused: exit $grc (want 3 + CB-BIND=round-misdeclared)"
    echo "$gout" | sed 's/^/      /' | tail -6
  fi
  [[ ! -e "$gtmp/replay/PROVIDER-RAN" ]] \
    && pass "  └─ run $n made NO provider call (marker absent after being cleared)" \
    || fail "  └─ run $n reached the provider despite the reset attempt"
  [[ ! -e "$gtmp/replay/PROBE-RAN" ]] \
    && pass "  └─ run $n did not even execute the binary locally" \
    || fail "  └─ run $n executed the binary locally before refusing"
  [[ ! -f "$gtmp/replay/review-board/receipts-run$n.yaml" ]] \
    && pass "  └─ run $n wrote no receipt" \
    || fail "  └─ run $n wrote a receipt for a reset round"
done
# The refused runs must not have consumed attempt budget either: the claim is
# written pre-spend, and they never got there.
replay_rows="$(python3 -c 'import yaml,sys; print(len((yaml.safe_load(open(sys.argv[1])) or {}).get("attempts") or []))' "$replay_ledger" 2>/dev/null || echo BAD)"
[[ "$replay_rows" == "1" ]] \
  && pass "the canonical spend ledger holds exactly ONE attempt — the refusals spent nothing" \
  || fail "canonical spend ledger holds $replay_rows attempt row(s) (want 1)"
# And the refusal must be reachable EVEN IF the result ledger is partitioned too:
# the spend-ledger path is derived from the intent, not from any flag.
rm -f "$gtmp/replay/PROVIDER-RAN" "$gtmp/replay/PROBE-RAN"
grc=0
gout="$( cd "$gtmp/replay" && \
  FIXTURE_ARTIFACT_ABS="$gtmp/replay/review-board/cbgate-B.1-peer.md" \
  FIXTURE_PROVIDER_MARKER="$gtmp/replay/PROVIDER-RAN" \
  FIXTURE_PROBE_MARKER="$gtmp/replay/PROBE-RAN" \
  bash "$bundle/scripts/dispatch-family-review.sh" \
    --family claude --lens peer \
    --phase B.1 --round 1 --template-id 04-review-lens --template-version 1.0.0 \
    --prompt-file "$gtmp/replay/review-board/.prompts/p.md" --model auto \
    --dispatch-id cbgate-B.1-peer \
    --artifact-path review-board/cbgate-B.1-peer.md \
    --intent-file "$gtmp/replay/review-board/cbgate-dispatch-intent.yaml" \
    --result-file "$gtmp/replay/review-board/partitioned-dispatch-result.yaml" \
    --append-receipt "$gtmp/replay/review-board/receipts-run4.yaml" \
    --artifact-root review-board --adopter-root "$gtmp/replay" \
    --circuit-breaker-manifest "$gtmp/replay/review-board/empty.yaml" \
    --cli-binary "$gtmp/replay/bin/claude" --test-mode 2>&1 )" || grc=$?
if [[ "$grc" -eq 3 ]] && grep -qF "CB-BIND=round-misdeclared" <<<"$gout" \
   && [[ ! -e "$gtmp/replay/PROVIDER-RAN" ]]; then
  pass "partitioning the RESULT ledger as well still refuses — the anchor is derived, not argued"
else
  fail "a fully partitioned replay (fresh inventory AND fresh result ledger) was not refused (exit $grc)"
  echo "$gout" | sed 's/^/      /' | tail -6
fi

# ---------------------------------------------------------------------------
# 18 (ROUND-2 POST-BOARD CORRECTION, maintainer falsification pass 2026-07-26,
# P1-B) — FAILED ATTEMPTS CONSUME THE ATTEMPT BUDGET.
#
# THE DEFECT: three same-seat malformed-artifact dispatches each passed the
# pre-spend gate, each reported attempts_used=0 and each ran the provider. A
# failed wrapper invocation writes NO receipt, so the next invocation again saw no
# attempt. #228 explicitly requires failed, aborted and no-verdict attempts to
# reach a machine-actionable boundary; a success-only receipt inventory cannot
# enforce an attempt budget.
#
# THIS CASE: attempt_budget 2, a fake CLI that writes a NON-verdict-shaped
# artifact so every dispatch FAILS and writes no receipt. Runs 1 and 2 must reach
# the provider; run 3 must REFUSE BEFORE the provider is reached, on the specific
# tokens CB-GATE=blocked / reason=attempt-budget / scope=durable-attempts, with
# BOTH markers absent.
#
# NON-VACUITY: case 18d is the byte-identical corpus with attempt_budget 4, where
# the third failed dispatch DOES reach the provider. That is what proves 18c
# halts on the ATTEMPT BUDGET and not on some unrelated refusal.
# ---------------------------------------------------------------------------
malformed_cli() {   # <repo> — replace the fake CLI with one that fails the shape gate
  cat > "$1/bin/claude" <<'SH'
#!/usr/bin/env bash
case "${1:-}" in
  --version) : > "$FIXTURE_PROBE_MARKER"; echo "claude fake 1.0"; exit 0 ;;
  --help) : > "$FIXTURE_PROBE_MARKER"; echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
: > "$FIXTURE_PROVIDER_MARKER"
printf 'this artifact is not verdict-shaped\n' > "$FIXTURE_ARTIFACT_ABS"
exit 0
SH
  chmod +x "$1/bin/claude"
}
attempt_budget_repo() {   # <repo> <attempt_budget>
  gate_repo "$1" "$FX/treadmill-multi-phase-converging.yaml"
  malformed_cli "$1"
  {
    printf '%s\n' 'id: cbgate'
    printf '%s\n' 'circuit_breaker:'
    printf '%s\n' '  review_cycle_budget: 3'
    printf '%s\n' "  attempt_budget: $2"
    printf '%s\n' 'review_rounds: []'
  } > "$1/review-board/empty.yaml"
}

attempt_budget_repo "$gtmp/attempts" 2
for n in 1 2; do
  rm -f "$gtmp/attempts/PROVIDER-RAN" "$gtmp/attempts/PROBE-RAN"
  run_gated "$gtmp/attempts" --gov-manifest "$gtmp/attempts/review-board/empty.yaml"
  if [[ "$grc" -ne 0 ]] && grep -qF "CB-GATE=passed" <<<"$gout" \
     && [[ -e "$gtmp/attempts/PROVIDER-RAN" ]] \
     && [[ ! -f "$gtmp/attempts/review-board/receipts.yaml" ]]; then
    pass "failed attempt $n reaches the provider, FAILS (exit $grc) and writes NO receipt"
  else
    fail "failed attempt $n did not behave as the defect requires (exit $grc)"
    echo "$gout" | sed 's/^/      /' | tail -4
  fi
  grep -qF "CB-SPEND=claimed" <<<"$gout" \
    && pass "  └─ attempt $n was claimed PRE-SPEND, so it accrues without a receipt" \
    || fail "  └─ attempt $n recorded no pre-spend claim — it would not accrue"
done
# 18c — MUST FIRE: the third failed attempt is refused BEFORE the provider.
rm -f "$gtmp/attempts/PROVIDER-RAN" "$gtmp/attempts/PROBE-RAN"
run_gated "$gtmp/attempts" --gov-manifest "$gtmp/attempts/review-board/empty.yaml"
if [[ "$grc" -eq 3 ]] && grep -qF "CB-GATE=blocked" <<<"$gout" \
   && grep -qF "reason=attempt-budget" <<<"$gout" \
   && grep -qF "scope=durable-attempts" <<<"$gout"; then
  pass "N consecutive FAILED attempts exhaust the attempt budget (exit 3, reason=attempt-budget, scope=durable-attempts)"
else
  fail "the exhausted attempt budget did not refuse: exit $grc"
  echo "$gout" | sed 's/^/      /' | tail -8
fi
[[ ! -e "$gtmp/attempts/PROVIDER-RAN" ]] \
  && pass "  └─ refused BEFORE the provider was reached (marker absent)" \
  || fail "  └─ the provider ran despite an exhausted attempt budget"
[[ ! -e "$gtmp/attempts/PROBE-RAN" ]] \
  && pass "  └─ the binary was not even executed locally" \
  || fail "  └─ local-probe marker exists — the bound runs after the capability probe"
grep -qE 'CB-BUDGET .*durable_attempts=2 ' <<<"$gout" \
  && pass "  └─ the budget report discloses the durable attempt count it refused on" \
  || { fail "  └─ budget report did not disclose durable_attempts=2"; grep -F 'CB-BUDGET' <<<"$gout" | sed 's/^/      /'; }

# 18d — CONTROL (non-vacuity): the same three failed attempts against
# attempt_budget 4. The third one must REACH the provider, proving 18c refused on
# the attempt budget rather than on anything else in this corpus.
attempt_budget_repo "$gtmp/attempts-ok" 4
for n in 1 2; do
  run_gated "$gtmp/attempts-ok" --gov-manifest "$gtmp/attempts-ok/review-board/empty.yaml"
done
rm -f "$gtmp/attempts-ok/PROVIDER-RAN" "$gtmp/attempts-ok/PROBE-RAN"
run_gated "$gtmp/attempts-ok" --gov-manifest "$gtmp/attempts-ok/review-board/empty.yaml"
if grep -qF "CB-GATE=passed" <<<"$gout" && [[ -e "$gtmp/attempts-ok/PROVIDER-RAN" ]]; then
  pass "control: with attempt_budget 4 the THIRD failed attempt still dispatches — 18c is a budget refusal"
else
  fail "control: the third attempt was blocked under a budget of 4 (exit $grc) — 18c proves nothing"
  echo "$gout" | sed 's/^/      /' | tail -6
fi

# ---------------------------------------------------------------------------
# 19 (ROUND-3 POST-BOARD CORRECTION, maintainer instruction 2026-07-26, P1-1) —
# RELOCATED-INTENT RESET: COPYING A VALID INTENT MUST NOT CREATE A SECOND LEDGER.
#
# THE DEFECT this closes. The round-2 head anchored the canonical spend ledger at
#   <dirname(--intent-file)>/<deliverable_id>-cb-spend-ledger.yaml
# and defended that as canonical on the grounds that moving the ledger required
# moving the whole dispatch bundle. It did not. `cp` the IDENTICAL, still-valid
# intent into another in-repository directory and dispatch through the copy:
# nothing is edited, nothing is forged, the identity binding still passes (B1/B2
# compare the manifest id against intent.deliverable_id, and neither mentions a
# path), and dirname() now yields a different directory. A SECOND ledger appears,
# durable_attempts reads 0, and the budget is reset — while the original bundle is
# still sitting untouched in the tree.
#
# THIS CASE IS THAT EXACT ATTACK, at attempt_budget 1: claim one attempt through
# the original intent, copy the intent verbatim into review-board/relocated/, then
# dispatch the SAME deliverable, seat and round through the copy — partitioning the
# receipt inventory and the result ledger too, so every caller-nameable path is
# fresh and only the canonical anchor can catch it. Required: exit 3, NEITHER
# marker, no receipt, and NO SECOND canonical ledger anywhere in the repo.
#
# NON-VACUITY is carried by 19d: the byte-identical relocated-copy invocation
# against a FRESH repo dispatches normally. Without it this case would also pass if
# the wrapper simply rejected a relocated intent for some unrelated reason, which
# would prove nothing about the ledger anchor.
# ---------------------------------------------------------------------------
relocation_repo() {   # <repo> <attempt_budget>
  gate_repo "$1" "$FX/treadmill-multi-phase-converging.yaml"
  {
    printf '%s\n' 'id: cbgate'
    printf '%s\n' 'circuit_breaker:'
    printf '%s\n' '  review_cycle_budget: 3'
    printf '%s\n' "  attempt_budget: $2"
    printf '%s\n' 'review_rounds: []'
  } > "$1/review-board/empty.yaml"
  # The relocated copy: a DIFFERENT valid in-repository directory holding a
  # BYTE-IDENTICAL intent. Byte-identity is asserted below, because "the same
  # intent" is the whole premise — an edited copy would be a different attack.
  mkdir -p "$1/review-board/relocated"
  cp "$1/review-board/cbgate-dispatch-intent.yaml" \
     "$1/review-board/relocated/cbgate-dispatch-intent.yaml"
}
# How many canonical ledgers exist anywhere under the repo, by either the
# round-3 canonical name or the round-2 intent-directory name.
count_ledgers() {   # <repo>
  { find "$1" -type f -name '*-cb-spend-ledger.yaml' 2>/dev/null
    find "$1" -type f -path '*/circuit-breaker/*.yaml' 2>/dev/null; } | sort -u | wc -l | tr -d ' '
}

relocation_repo "$gtmp/relocate" 1
cmp -s "$gtmp/relocate/review-board/cbgate-dispatch-intent.yaml" \
       "$gtmp/relocate/review-board/relocated/cbgate-dispatch-intent.yaml" \
  && pass "19 premise: the relocated intent is BYTE-IDENTICAL to the original" \
  || fail "19 premise: the relocated intent differs from the original — wrong attack"

# 19a — the legitimate first attempt, through the ORIGINAL intent. This is also
# the non-vacuity control for the invocation shape itself.
run_gated "$gtmp/relocate" --gov-manifest "$gtmp/relocate/review-board/empty.yaml"
if [[ "$grc" -eq 0 ]] && grep -qF "CB-SPEND=claimed" <<<"$gout" \
   && [[ -e "$gtmp/relocate/PROVIDER-RAN" ]]; then
  pass "19a: the first attempt through the ORIGINAL intent dispatches and is claimed"
else
  fail "19a: the first attempt did not dispatch (exit $grc) — case 19 would prove nothing"
  echo "$gout" | sed 's/^/      /' | tail -6
fi
reloc_ledger="$gtmp/relocate/.llm-dev/circuit-breaker/cbgate.yaml"
[[ -f "$reloc_ledger" ]] \
  && pass "19a: the claim landed in the canonical ledger under the repo-controlled state root" \
  || fail "19a: no canonical ledger at $reloc_ledger"
[[ "$(count_ledgers "$gtmp/relocate")" == "1" ]] \
  && pass "19a: exactly ONE canonical ledger exists for the deliverable" \
  || fail "19a: $(count_ledgers "$gtmp/relocate") ledger(s) exist after the first attempt (want 1)"

# 19b — MUST FIRE: the same deliverable / seat / round through the RELOCATED copy,
# with the receipt inventory and the result ledger partitioned as well.
rm -f "$gtmp/relocate/PROVIDER-RAN" "$gtmp/relocate/PROBE-RAN"
run_gated "$gtmp/relocate" --gov-manifest "$gtmp/relocate/review-board/empty.yaml" \
  --intent-at "$gtmp/relocate/review-board/relocated/cbgate-dispatch-intent.yaml" \
  --receipt-at "$gtmp/relocate/review-board/receipts-relocated.yaml" \
  --result-at "$gtmp/relocate/review-board/relocated-dispatch-result.yaml"
if [[ "$grc" -eq 3 ]] \
   && { grep -qF "CB-BIND=round-misdeclared" <<<"$gout" \
        || grep -qF "reason=attempt-budget" <<<"$gout"; }; then
  pass "19b: dispatching the SAME seat through a RELOCATED COPY of the intent is REFUSED (exit 3)"
else
  fail "19b: the relocated-intent reset was NOT refused: exit $grc"
  echo "$gout" | sed 's/^/      /' | tail -8
fi
[[ ! -e "$gtmp/relocate/PROVIDER-RAN" ]] \
  && pass "  └─ no provider call (marker absent after being cleared)" \
  || fail "  └─ the provider ran — the relocated intent reset the budget"
[[ ! -e "$gtmp/relocate/PROBE-RAN" ]] \
  && pass "  └─ the binary was not even executed locally (no --version/--help probe)" \
  || fail "  └─ local-probe marker exists — the refusal came after the capability probe"
[[ ! -f "$gtmp/relocate/review-board/receipts-relocated.yaml" ]] \
  && pass "  └─ no receipt was written for the relocated dispatch" \
  || fail "  └─ the relocated dispatch wrote a receipt"

# 19c — THE LOAD-BEARING ASSERTION: no SECOND ledger was created. On the round-2
# head this is exactly what appeared, next to the relocated copy.
[[ "$(count_ledgers "$gtmp/relocate")" == "1" ]] \
  && pass "19c: still exactly ONE canonical ledger — the relocated intent created none" \
  || { fail "19c: $(count_ledgers "$gtmp/relocate") ledgers exist — the relocation partitioned the budget"
       find "$gtmp/relocate" -type f \( -name '*-cb-spend-ledger.yaml' -o -path '*/circuit-breaker/*.yaml' \) | sed "s|$gtmp/relocate|<repo>|;s/^/      /"; }
[[ ! -f "$gtmp/relocate/review-board/relocated/cbgate-cb-spend-ledger.yaml" ]] \
  && pass "19c: nothing was written beside the relocated intent — the anchor ignores dirname(--intent-file)" \
  || fail "19c: a ledger appeared beside the relocated intent — the anchor is still caller-selected"
reloc_rows="$(python3 -c 'import yaml,sys; print(len((yaml.safe_load(open(sys.argv[1])) or {}).get("attempts") or []))' "$reloc_ledger" 2>/dev/null || echo BAD)"
[[ "$reloc_rows" == "1" ]] \
  && pass "19c: the canonical ledger still holds exactly ONE attempt — the relocation spent nothing" \
  || fail "19c: canonical ledger holds $reloc_rows attempt row(s) (want 1)"

# 19d — CONTROL (non-vacuity): the SAME relocated-copy invocation against a FRESH
# repo dispatches. So 19b is the canonical budget refusing, not the wrapper
# rejecting a relocated intent.
relocation_repo "$gtmp/relocate-ok" 1
run_gated "$gtmp/relocate-ok" --gov-manifest "$gtmp/relocate-ok/review-board/empty.yaml" \
  --intent-at "$gtmp/relocate-ok/review-board/relocated/cbgate-dispatch-intent.yaml" \
  --receipt-at "$gtmp/relocate-ok/review-board/receipts-relocated.yaml" \
  --result-at "$gtmp/relocate-ok/review-board/relocated-dispatch-result.yaml"
if [[ "$grc" -eq 0 ]] && [[ -e "$gtmp/relocate-ok/PROVIDER-RAN" ]] \
   && grep -qF "CB-SPEND=claimed" <<<"$gout"; then
  pass "19d control: the relocated intent is itself a VALID dispatch on a fresh repo — 19b is a budget refusal"
else
  fail "19d control: the relocated-copy invocation cannot dispatch at all (exit $grc) — 19b proves nothing"
  echo "$gout" | sed 's/^/      /' | tail -8
fi
[[ -f "$gtmp/relocate-ok/.llm-dev/circuit-breaker/cbgate.yaml" ]] \
  && pass "19d control: dispatching through the COPY writes the SAME canonical location" \
  || fail "19d control: the copy wrote its ledger somewhere else"

# ---------------------------------------------------------------------------
# 20 (ROUND-3 POST-BOARD CORRECTION, maintainer instruction 2026-07-26, P1-2) —
# CONCURRENT BUDGET RACE: THE GATE DECISION AND THE CLAIM ARE ONE TRANSACTION.
#
# THE DEFECT this closes. Round 2 ran: read ledger -> compute durable history ->
# run the budget gate -> [~2300 lines of unrelated wrapper work] -> acquire lock ->
# append claim. The lock guarded the WRITE but not the DECISION, so two callers
# could both pass the gate before either took the lock. With attempt_budget 1 that
# means two provider calls against a budget of one.
#
# DETERMINISM. The two invocations do not race on scheduler luck: each one touches
# a READY file and then spins on a GO file, so the harness releases BOTH at the
# same instant and they enter the gate together. The loop runs the whole race
# several times over fresh repos, so a single lucky serialization cannot make the
# case pass by accident. Per-invocation markers, receipt inventories and result
# ledgers mean each side can only learn about the other through the CANONICAL
# ledger — which is the thing under test.
#
# REQUIRED: exactly ONE pre-spend claim, AT MOST ONE provider marker, and the loser
# exits 3 BEFORE provider execution.
# ---------------------------------------------------------------------------
race_launch() {   # <repo> <idx> <manifest>
  # ROUND-4 mechanical gate item: this parameter used to be named `gov`, which is
  # the name run_gated() uses for an ARRAY (`local -a gov=(--circuit-breaker-manifest
  # ...)`). Two functions in one file giving one name two shapes is a reading trap,
  # so the scalar is named for what it holds.
  local repo="$1" idx="$2" gov_manifest="$3"
  (
    : > "$repo/READY-$idx"
    while [[ ! -e "$repo/GO" ]]; do sleep 0.01; done
    cd "$repo" || exit 111
    FIXTURE_ARTIFACT_ABS="$repo/review-board/cbgate-B.1-peer.md" \
    FIXTURE_PROVIDER_MARKER="$repo/PROVIDER-RAN-$idx" \
    FIXTURE_PROBE_MARKER="$repo/PROBE-RAN-$idx" \
    bash "$bundle/scripts/dispatch-family-review.sh" \
      --family claude --lens peer \
      --phase B.1 --round 1 --template-id 04-review-lens --template-version 1.0.0 \
      --prompt-file "$repo/review-board/.prompts/p.md" --model auto \
      --dispatch-id cbgate-B.1-peer \
      --artifact-path review-board/cbgate-B.1-peer.md \
      --intent-file "$repo/review-board/cbgate-dispatch-intent.yaml" \
      --result-file "$repo/review-board/race$idx-dispatch-result.yaml" \
      --append-receipt "$repo/review-board/receipts-$idx.yaml" \
      --artifact-root review-board --adopter-root "$repo" \
      --circuit-breaker-manifest "$gov_manifest" \
      --cli-binary "$repo/bin/claude" --test-mode > "$repo/log-$idx.txt" 2>&1
    echo "$?" > "$repo/rc-$idx"
  ) &
}

race_iters=3
for i in $(seq 1 "$race_iters"); do
  rrepo="$gtmp/race$i"
  relocation_repo "$rrepo" 1          # attempt_budget 1, same seat, round 1
  race_launch "$rrepo" 1 "$rrepo/review-board/empty.yaml"
  race_launch "$rrepo" 2 "$rrepo/review-board/empty.yaml"
  # Deterministic barrier: both children are parked on GO before either can reach
  # the gate, so the race is arranged rather than hoped for.
  bwait=0
  while [[ ! -e "$rrepo/READY-1" || ! -e "$rrepo/READY-2" ]]; do
    sleep 0.01; bwait=$((bwait+1)); [[ "$bwait" -gt 2000 ]] && break
  done
  if [[ -e "$rrepo/READY-1" && -e "$rrepo/READY-2" ]]; then
    : > "$rrepo/GO"
  else
    fail "20/$i: barrier never armed — both invocations did not reach the start line"
    : > "$rrepo/GO"
  fi
  wait

  rc1="$(cat "$rrepo/rc-1" 2>/dev/null || echo MISSING)"
  rc2="$(cat "$rrepo/rc-2" 2>/dev/null || echo MISSING)"
  rledger="$rrepo/.llm-dev/circuit-breaker/cbgate.yaml"
  rows="$(python3 -c 'import yaml,sys; print(len((yaml.safe_load(open(sys.argv[1])) or {}).get("attempts") or []))' "$rledger" 2>/dev/null || echo BAD)"
  provider_marks=0
  [[ -e "$rrepo/PROVIDER-RAN-1" ]] && provider_marks=$((provider_marks+1))
  [[ -e "$rrepo/PROVIDER-RAN-2" ]] && provider_marks=$((provider_marks+1))

  # THE load-bearing assertion: one claim, whatever the interleaving.
  [[ "$rows" == "1" ]] \
    && pass "20/$i: exactly ONE pre-spend claim in the canonical ledger (rc=$rc1/$rc2)" \
    || { fail "20/$i: canonical ledger holds $rows pre-spend claim(s) against attempt_budget 1 — both callers passed the gate"
         sed 's/^/      1| /' "$rrepo/log-1.txt" 2>/dev/null | tail -3
         sed 's/^/      2| /' "$rrepo/log-2.txt" 2>/dev/null | tail -3; }
  [[ "$provider_marks" -le 1 ]] \
    && pass "20/$i: at most ONE provider marker ($provider_marks) — the budget of one authorized one spend" \
    || fail "20/$i: $provider_marks provider markers — attempt_budget 1 was spent twice"
  # Non-vacuity for the line above: the WINNER must actually have reached the
  # provider. If neither side did, "at most one marker" would hold trivially and
  # the case would prove nothing about spend.
  [[ "$provider_marks" -eq 1 ]] \
    && pass "  └─ and the winner DID reach the provider — the marker bound is not vacuous" \
    || { fail "  └─ no invocation reached the provider ($provider_marks markers) — the marker assertion is vacuous"
         sed 's/^/      1| /' "$rrepo/log-1.txt" 2>/dev/null | tail -4
         sed 's/^/      2| /' "$rrepo/log-2.txt" 2>/dev/null | tail -4; }

  # Exactly one loser, refused with exit 3, and refused BEFORE its own provider
  # marker could appear.
  losers=0; loser_idx=""
  for idx in 1 2; do
    if [[ "$(cat "$rrepo/rc-$idx" 2>/dev/null || echo 0)" == "3" ]]; then
      losers=$((losers+1)); loser_idx="$idx"
    fi
  done
  if [[ "$losers" -eq 1 ]]; then
    pass "20/$i: exactly one invocation was refused with exit 3 (invocation $loser_idx)"
    if grep -qF "CB-GATE=blocked" "$rrepo/log-$loser_idx.txt" 2>/dev/null \
       || grep -qF "CB-BIND=round-misdeclared" "$rrepo/log-$loser_idx.txt" 2>/dev/null; then
      pass "  └─ refused by the #228 bound (CB-GATE=blocked / CB-BIND=round-misdeclared), not by an unrelated error"
    else
      fail "  └─ invocation $loser_idx exited 3 for some other reason"
      sed 's/^/      /' "$rrepo/log-$loser_idx.txt" | tail -5
    fi
    [[ ! -e "$rrepo/PROVIDER-RAN-$loser_idx" ]] \
      && pass "  └─ the loser exited BEFORE provider execution (its marker is absent)" \
      || fail "  └─ the loser reached the provider before being refused"
  else
    fail "20/$i: $losers invocation(s) exited 3 (want exactly 1); rc=$rc1/$rc2"
    sed 's/^/      1| /' "$rrepo/log-1.txt" 2>/dev/null | tail -4
    sed 's/^/      2| /' "$rrepo/log-2.txt" 2>/dev/null | tail -4
  fi
done

# 20e — CONTROL (non-vacuity): the SAME barrier-synchronized pair against
# attempt_budget 2. BOTH must be claimed, proving the single-claim assertions above
# are the transaction serializing two admissible callers and not the harness
# failing to run two dispatches concurrently.
rrepo="$gtmp/race-ok"
relocation_repo "$rrepo" 2
race_launch "$rrepo" 1 "$rrepo/review-board/empty.yaml"
race_launch "$rrepo" 2 "$rrepo/review-board/empty.yaml"
bwait=0
while [[ ! -e "$rrepo/READY-1" || ! -e "$rrepo/READY-2" ]]; do
  sleep 0.01; bwait=$((bwait+1)); [[ "$bwait" -gt 2000 ]] && break
done
: > "$rrepo/GO"
wait
rows="$(python3 -c 'import yaml,sys; print(len((yaml.safe_load(open(sys.argv[1])) or {}).get("attempts") or []))' "$rrepo/.llm-dev/circuit-breaker/cbgate.yaml" 2>/dev/null || echo BAD)"
[[ "$rows" == "2" ]] \
  && pass "20e control: under attempt_budget 2 the same concurrent pair records BOTH claims — the race really is concurrent" \
  || { fail "20e control: $rows claim(s) recorded under attempt_budget 2 (want 2) — case 20 may be passing vacuously"
       sed 's/^/      1| /' "$rrepo/log-1.txt" 2>/dev/null | tail -4
       sed 's/^/      2| /' "$rrepo/log-2.txt" 2>/dev/null | tail -4; }

# ---------------------------------------------------------------------------
# 21 (ROUND-3 POST-BOARD CORRECTION, maintainer instruction 2026-07-26, P1-3) —
# CONCURRENT OUTCOME FINALIZATION MUST NOT LOSE A WRITE.
#
# THE DEFECT this closes. The round-2 finalizer read the ledger, mutated it in
# memory and replaced the file with NO lock. Two concurrent finalizers each read the
# same base document and each wrote back their own view of it, so the second
# os.replace silently DISCARDED the first outcome stamp. That loss is permissive:
# an `outcome: completed` row is what stops a seat re-declaring a round it already
# completed, so losing one re-opens the round.
#
# THIS CASE drives the PRODUCTION finalizer (scripts/_lib/cb_spend_ledger.py
# finalize — the same entry point the wrapper calls) twice concurrently, one per
# valid claim, behind the same READY/GO barrier. The ledger is padded with filler
# claims first, which is both realistic (a real deliverable accumulates rows) and
# widens the read-modify-write window so an unlocked finalizer would reliably lose
# one stamp rather than only occasionally.
#
# REQUIRED: both rows AND both outcomes present afterwards; neither write discards
# the other; every filler row survives too.
# ---------------------------------------------------------------------------
CBL="$bundle/scripts/_lib/cb_spend_ledger.py"
frepo="$gtmp/finalize"
mkdir -p "$frepo"
# Build the ledger through the PRODUCTION write path (append_claim + write_durable),
# so this case cannot pass against a document shape the wrapper would never write.
python3 - "$bundle" "$frepo" <<'PY'
import sys, os
bundle, repo = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(bundle, "scripts", "_lib"))
import cb_spend_ledger as cbl
# ROUND-4 (R4-P1-2): build through the ENFORCEMENT ref, which is the surface the
# finalizer stamps first and the budget is enforced from. This fixture repo is a
# plain temporary directory rather than a git worktree top, so the enforcement root
# falls back to the adopter root and the two surfaces coincide — asserted below, so
# the case cannot silently start testing only one of them.
ref = cbl.enforcement_ledger_path(repo, "cbfinal", create_root=True)
mir = cbl.mirror_ledger_path(repo, "cbfinal", create_root=True)
assert ref.path == mir.path, (ref.path, mir.path)
doc = cbl.load_verified(ref, "cbfinal")
def row(cid, n):
    return {"capture_id": cid, "deliverable_id": "cbfinal",
            "dispatch_id": "cbfinal-B.1-peer", "phase": "B.1", "role": "peer",
            "family": "claude", "round": 1, "claimed_at": f"2026-07-26T00:00:{n:02d}Z",
            "claimed_by_pid": 1, "claim_stage": "pre-spend"}
# Filler rows widen the read-modify-write window an unlocked finalizer would lose.
for n in range(200):
    cbl.append_claim(doc, row(f"filler-{n:04d}", n % 60))
cbl.append_claim(doc, row("capture-alpha", 1))
cbl.append_claim(doc, row("capture-beta", 2))
cbl.write_durable(ref, doc)
PY
fledger="$frepo/.llm-dev/circuit-breaker/cbfinal.yaml"
[[ -f "$fledger" ]] \
  && pass "21 premise: a canonical ledger with two finalizable claims exists" \
  || fail "21 premise: could not build the ledger at $fledger"

finalize_launch() {   # <capture_id> <outcome> <idx>
  (
    : > "$frepo/FREADY-$3"
    while [[ ! -e "$frepo/FGO" ]]; do sleep 0.01; done
    python3 "$CBL" finalize "$frepo" cbfinal "$1" "$2" "$2" 0 \
      "2026-07-26T01:00:0$3Z" "$$" > "$frepo/flog-$3.txt" 2>&1
    echo "$?" > "$frepo/frc-$3"
  ) &
}
finalize_launch capture-alpha completed 1
finalize_launch capture-beta  completed 2
bwait=0
while [[ ! -e "$frepo/FREADY-1" || ! -e "$frepo/FREADY-2" ]]; do
  sleep 0.01; bwait=$((bwait+1)); [[ "$bwait" -gt 2000 ]] && break
done
: > "$frepo/FGO"
wait
frc1="$(cat "$frepo/frc-1" 2>/dev/null || echo MISSING)"
frc2="$(cat "$frepo/frc-2" 2>/dev/null || echo MISSING)"
[[ "$frc1" == "0" && "$frc2" == "0" ]] \
  && pass "21a: both concurrent finalizers succeeded (exit 0/0)" \
  || { fail "21a: concurrent finalizers exited $frc1/$frc2"
       sed 's/^/      1| /' "$frepo/flog-1.txt" 2>/dev/null | tail -4
       sed 's/^/      2| /' "$frepo/flog-2.txt" 2>/dev/null | tail -4; }

fstate="$(python3 - "$fledger" <<'PY'
import sys, yaml
doc = yaml.safe_load(open(sys.argv[1])) or {}
rows = doc.get("attempts") or []
by = {r.get("capture_id"): r for r in rows if isinstance(r, dict)}
a, b = by.get("capture-alpha"), by.get("capture-beta")
print("rows=%d alpha_present=%s beta_present=%s alpha_outcome=%s beta_outcome=%s"
      % (len(rows), a is not None, b is not None,
         (a or {}).get("outcome"), (b or {}).get("outcome")))
PY
)" || fstate="UNREADABLE"
# BOTH rows and BOTH outcomes must survive. On the round-2 finalizer one of the two
# outcomes came back None: the losing replace had been overwritten wholesale.
grep -qF "rows=202" <<<"$fstate" \
  && pass "21b: every row survived concurrent finalization (202 rows: 200 filler + 2 claims)" \
  || { fail "21b: row count changed under concurrent finalization — a write was discarded"; echo "      $fstate"; }
grep -qF "alpha_present=True" <<<"$fstate" && grep -qF "beta_present=True" <<<"$fstate" \
  && pass "21c: both finalized claims are still present" \
  || { fail "21c: a finalized claim row vanished"; echo "      $fstate"; }
grep -qF "alpha_outcome=completed" <<<"$fstate" && grep -qF "beta_outcome=completed" <<<"$fstate" \
  && pass "21d: BOTH outcomes are recorded — neither concurrent write discarded the other" \
  || { fail "21d: an outcome stamp was LOST to the concurrent finalizer"; echo "      $fstate"; }

# 21e — the append-only guarantee under the lock: a REPLAYED finalize must not
# relabel an already-stamped row. Without this, "both outcomes present" could be
# satisfied by a finalizer that simply overwrites whatever it finds.
replay_out="$(python3 "$CBL" finalize "$frepo" cbfinal capture-alpha failed failed 1 \
  "2026-07-26T02:00:00Z" "$$" 2>&1)"; replay_rc=$?
if [[ "$replay_rc" -eq 0 ]] && grep -qF "finalize-already-stamped" <<<"$replay_out"; then
  pass "21e: a replayed finalize is refused as already-stamped — a failed retry cannot relabel a completed round"
else
  fail "21e: replayed finalize was not recognized as already-stamped (exit $replay_rc): $replay_out"
fi
still="$(python3 -c 'import yaml,sys; d=yaml.safe_load(open(sys.argv[1])) or {}; print(next(r.get("outcome") for r in d["attempts"] if r.get("capture_id")=="capture-alpha"))' "$fledger" 2>/dev/null || echo BAD)"
[[ "$still" == "completed" ]] \
  && pass "21e: the completed outcome is intact after the replay attempt" \
  || fail "21e: the completed outcome became '$still' after a replayed failed finalize"

# ---------------------------------------------------------------------------
# 22 (ROUND-4 POST-BOARD CORRECTION, maintainer instruction 2026-07-26, R4-P1-1) —
# THE LOCK MUST NOT ADMIT TWO OWNERS: THREE DETERMINISTIC THEFT BARRIERS.
#
# WHAT ROUND 3 GOT WRONG, and how its own fixtures proved it. The round-3 lock was
# a pathname plus a PID token: create `<ledger>.lock` O_CREAT|O_EXCL, write the
# owner pid, "reap" a lock whose recorded pid is provably gone, release by
# `unlink`. The maintainer forced the stale-replacement interleaving and BOTH
# contenders returned successfully from acquire(); contender 1 then deleted
# contender 2's live lock, cases 20/2 and 20/3 entered write_durable concurrently
# and collided on `.tmp`, and a focused run lost a finalization outcome.
#
# THREE UNSAFE TRANSITIONS, each given its own barrier below:
#   T1 EMPTY-NEW-LOCK THEFT — the lock exists but is still EMPTY (the pid is
#      written after O_EXCL returns). Round 3 read an empty owner as
#      "unattributable" -> stale -> unlink, so a contender deleted a lock that had
#      just been legitimately taken.
#   T2 STALE-READ / LIVE-REPLACEMENT THEFT — the reaper read an owner pid, decided
#      it was dead, and unlinked. Read and unlink are two syscalls on a PATHNAME:
#      between them the lock instance can be a different, LIVE one.
#   T3 OLD-OWNER RELEASE — release() unlinked the pathname unconditionally, so a
#      late or replayed release from a former owner deleted its successor's lock.
#
# THIS CASE IS DETERMINISTIC, NOT A RACE. Each barrier arranges the exact hostile
# state by construction (an empty lock file; a lock file containing a provably dead
# pid; a lock already handed from one owner to the next) and then asserts what the
# PRODUCTION primitive does with it. No sleeps, no scheduler dependence.
#
# NON-VACUITY IS BUILT IN. Every barrier is first run against `legacy_acquire` /
# `legacy_release` — a faithful transcription of the round-3 algorithm — which MUST
# be fooled, and then against the production `flock_fd` / `release`, which MUST
# refuse. A barrier that only showed the new code refusing would not show that the
# scenario was ever dangerous.
# ---------------------------------------------------------------------------
# The driver is written to a FILE and then run, rather than fed through a heredoc
# inside a command substitution. bash 3.2 (the system bash on macOS) scans for the
# closing paren of $( ... ) without honouring `#` comments, so an apostrophe in a
# python comment can hide the matching paren and report a syntax error pointing at
# an unrelated line. A file has no such interaction.
mkdir -p "$gtmp/theft"
cat > "$gtmp/theft-barriers.py" <<'PY'
import errno, fcntl, os, subprocess, sys

bundle, root = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(bundle, "scripts", "_lib"))
import cb_spend_ledger as cbl

os.makedirs(root, exist_ok=True)
lock = cbl.enforcement_lock_path(root, create_root=True)

results = []
def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))

# Wave 0 portability (umbrella issue, cause 4). THIS IS A FIXTURE-WITNESS
# DEFECT, NOT A PRODUCTION LOCKING DEFECT: the production path is a kernel
# flock and is unaffected. What was wrong is how this fixture *observed*
# replacement.
#
# The previous witness was `(st_dev, st_ino)`. That is not a sound
# "was this file replaced?" test on Linux: Linux filesystems recycle an inode
# number immediately on unlink+recreate, so a stolen-and-recreated lock can
# present the SAME (dev, ino) as the original. Measured on identical code:
#     Linux  45803    -> 45803      (recycled)
#     macOS  34449879 -> 34449880   (not recycled)
#
# It was unsound in BOTH directions:
#   * "must HAVE been replaced" (T1/T2/T3 legacy-was-fooled) -> false NEGATIVE.
#     The theft really happened, `legacy_acquire` really was fooled, but the
#     witness could not see it. This is the visible Linux failure.
#   * "must NOT have been replaced" (T*-lock-not-unlinked) -> false POSITIVE.
#     A genuine replacement could read as untouched and pass SILENTLY. Not
#     currently firing, but unsound for exactly the same reason, so it is
#     fixed here too rather than left as a latent hole.
#
# The replacement witness holds an open fd to the file it is watching. If that
# inode is unlinked its link count drops to zero, which is observable through
# the fd no matter what any later file does with the inode NUMBER. And while
# the link count is non-zero the inode cannot have been freed, so its number
# cannot have been recycled — which makes an (dev, ino) comparison sound again
# in that branch. No extra filesystem objects are created, and an O_RDONLY fd
# neither blocks unlink nor perturbs flock, so the protocol under test is
# unchanged.
class Witness:
    """Detects replacement of the file at `path`, inode reuse notwithstanding."""

    def __init__(self, path):
        self.path = str(path)
        self.fd = os.open(self.path, os.O_RDONLY)

    def replaced(self):
        if os.fstat(self.fd).st_nlink == 0:
            return True                      # our inode was unlinked
        try:
            return not os.path.samestat(os.fstat(self.fd), os.lstat(self.path))
        except FileNotFoundError:
            return True                      # path is gone entirely

    def intact(self):
        return not self.replaced()

    def close(self):
        try:
            os.close(self.fd)
        except OSError:
            pass

def dead_pid():
    """A pid that is provably not running: spawn, reap, reuse the number."""
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid

# ---------------------------------------------------------------------------
# The ROUND-3 protocol, transcribed. This is the code under indictment; it is
# here so each barrier can demonstrate the theft actually worked before showing
# that it no longer can.
# ---------------------------------------------------------------------------
def legacy_owner_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True

def legacy_acquire(path, owner_pid, tries=3):
    """Returns True if this caller believes it now owns the lock."""
    for _ in range(tries):
        try:
            fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            pass
        else:
            with os.fdopen(fd, "w") as f:
                f.write(f"{int(owner_pid)}\n")
            return True
        try:
            with open(str(path)) as f:
                owner = f.read().strip()
        except OSError:
            owner = ""
        stale = True
        if owner:
            try:
                stale = not legacy_owner_alive(int(owner.split()[0]))
            except (TypeError, ValueError):
                stale = False
        if stale:
            try:
                os.unlink(str(path))          # <-- the theft
            except OSError:
                pass
            continue
        return False
    return False

def legacy_release(path):
    try:
        os.unlink(str(path))                  # <-- the theft (T3)
    except OSError:
        pass

def production_contender(timeout=0.15):
    """A SEPARATE PROCESS attempting the production acquisition, so the attempt is
    a genuine second owner and not this process re-locking its own descriptor
    (flock is per open file description, so a same-process retry would be
    meaningless)."""
    code = (
        "import os,sys;"
        f"sys.path.insert(0, {os.path.join(bundle, 'scripts', '_lib')!r});"
        "import cb_spend_ledger as cbl;"
        f"lp={str(lock)!r};"
        "fd=cbl.open_lock_fd(lp);"
        "\ntry:\n"
        f"    cbl.flock_fd(fd, lp, os.getpid(), {timeout!r})\n"
        "except cbl.LedgerError as exc:\n"
        "    print('REFUSED:' + exc.token); raise SystemExit(0)\n"
        "print('ACQUIRED')\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True,
                         text=True)
    return (out.stdout or "").strip() + (out.stderr or "").strip()

# ===========================================================================
# T0 — THE WITNESS ITSELF (Wave 0 portability, cause 4)
# ===========================================================================
# Every T1/T2/T3 barrier below depends on Witness telling the truth about
# replacement. If the witness is blind, the barriers are vacuous — which is
# exactly what the old (st_dev, st_ino) witness became on Linux. So the witness
# is tested first, against a deliberately forced unlink/recreate.
#
# The old witness is evaluated side by side on the SAME event. Where the
# platform recycles the inode number, this records the old witness failing and
# the new one succeeding; where it does not recycle, both agree. Either way the
# new witness must be right.
_t0 = os.path.join(os.path.dirname(str(lock)), "t0-witness-probe")
with open(_t0, "w") as f:
    f.write("original\n")
_t0_old_ident = (os.lstat(_t0).st_dev, os.lstat(_t0).st_ino)
_t0_w = Witness(_t0)

os.unlink(_t0)                                  # the deliberate substitution:
with open(_t0, "w") as f:                       # unlink + recreate at same path
    f.write("substituted\n")

_t0_new_ident = (os.lstat(_t0).st_dev, os.lstat(_t0).st_ino)
_t0_recycled = (_t0_new_ident == _t0_old_ident)
_t0_old_would_detect = (_t0_new_ident != _t0_old_ident)

# The assertion that actually matters, and it is unconditional: the new witness
# must see the swap on every platform, recycling or not.
check("T0-witness-detects-substitution", _t0_w.replaced(),
      f"inode_recycled_here={_t0_recycled}")

# Pin the divergence itself. The old (st_dev, st_ino) witness can detect the
# substitution IF AND ONLY IF the platform did not recycle the inode number.
# True on macOS (fresh inode -> detects) and on Linux (recycled -> blind), so
# this is a real assertion on both, and it is what makes the bug legible.
check("T0-old-witness-blind-iff-inode-recycled",
      _t0_old_would_detect == (not _t0_recycled),
      f"recycled={_t0_recycled} old_witness_detects={_t0_old_would_detect}")
_t0_w.close()

# Control: an UNTOUCHED file must not read as replaced, or `replaced()` would be
# trivially true and every barrier vacuous in the other direction.
with open(_t0, "w") as f:
    f.write("stable\n")
_t0_w2 = Witness(_t0)
with open(_t0, "a") as f:                       # content churn, same inode
    f.write("appended\n")
check("T0-witness-ignores-content-change", _t0_w2.intact(),
      "rewriting contents must NOT read as replacement")
_t0_w2.close()
os.unlink(_t0)

# ===========================================================================
# T1 — EMPTY-NEW-LOCK THEFT
# ===========================================================================
# Arrange the exact window round 3 left open: the lock file exists and is EMPTY.
for p in (lock,):
    try:
        os.unlink(str(p))
    except FileNotFoundError:
        pass

# (a) legacy: a contender facing an EMPTY lock steals it.
open(str(lock), "w").close()                  # empty, "just created by owner A"
w = Witness(lock)
stolen = legacy_acquire(lock, os.getpid())
check("T1-legacy-was-fooled", stolen and w.replaced(),
      f"legacy_acquire returned {stolen}, file replaced={w.replaced()}")
w.close()

# (b) production: owner A holds the flock on an EMPTY rendezvous; a contender must
#     be REFUSED and the file must NOT be unlinked.
try:
    os.unlink(str(lock))
except FileNotFoundError:
    pass
fd_a = cbl.open_lock_fd(lock)
cbl.flock_fd(fd_a, lock, None, 5.0)           # owner_pid=None -> file stays EMPTY
os.ftruncate(fd_a, 0)
check("T1-rendezvous-is-empty", os.path.getsize(str(lock)) == 0)
w = Witness(lock)
verdict = production_contender()
check("T1-contender-refused", verdict.startswith("REFUSED:ledger-lock-timeout"),
      verdict)
check("T1-lock-not-unlinked", os.path.exists(str(lock)) and w.intact())
w.close()
cbl.release(fd_a)

# ===========================================================================
# T2 — STALE-READ / LIVE-REPLACEMENT THEFT
# ===========================================================================
# Arrange: the lock file records a provably DEAD pid, but the lock instance is
# held LIVE. Round 3 read the pid, believed the owner was gone, and unlinked.
try:
    os.unlink(str(lock))
except FileNotFoundError:
    pass
gone = dead_pid()

# (a) legacy: contender reads the dead pid and steals a lock that is live.
with open(str(lock), "w") as f:
    f.write(f"{gone}\n")
w = Witness(lock)
stolen = legacy_acquire(lock, os.getpid())
check("T2-legacy-was-fooled", stolen and w.replaced(),
      f"legacy_acquire returned {stolen}, file replaced={w.replaced()}")
w.close()

# (b) production: same dead pid in the file, but the flock is HELD. The contender
#     must be refused, and the inode must survive: staleness is the kernel's job,
#     so the recorded pid is not consulted for any decision.
try:
    os.unlink(str(lock))
except FileNotFoundError:
    pass
fd_a = cbl.open_lock_fd(lock)
cbl.flock_fd(fd_a, lock, gone, 5.0)           # writes the DEAD pid as diagnostics
with open(str(lock)) as f:
    recorded = f.read().strip()
check("T2-dead-pid-recorded", recorded == str(gone), recorded)
w = Witness(lock)
verdict = production_contender()
check("T2-contender-refused", verdict.startswith("REFUSED:ledger-lock-timeout"),
      verdict)
check("T2-lock-not-unlinked", os.path.exists(str(lock)) and w.intact())
w.close()
cbl.release(fd_a)

# ===========================================================================
# T3 — OLD-OWNER RELEASE MUST NOT DELETE A REPLACEMENT LOCK
# ===========================================================================
# Arrange: owner A takes the lock and releases it; owner B takes it; owner A then
# performs a LATE / REPLAYED release. Round 3 released by unlinking a pathname, so
# A deleted B's lock and a third caller could then create its own.
try:
    os.unlink(str(lock))
except FileNotFoundError:
    pass

# (a) legacy: A releases late, and a third caller walks in while B still "holds".
assert legacy_acquire(lock, os.getpid())      # A
legacy_release(lock)                          # A releases normally
assert legacy_acquire(lock, os.getpid())      # B now holds
w = Witness(lock)                             # pins B's lock for observation
legacy_release(lock)                          # A's LATE release — deletes B's lock
c_took = legacy_acquire(lock, os.getpid())    # C acquires while B thinks it holds
check("T3-legacy-was-fooled",
      c_took and w.replaced(),
      f"C acquired={c_took}, B's lock replaced={w.replaced()}")
w.close()

# (b) production: A releases, B acquires, A replays BOTH release forms (the fd it
#     no longer owns and the round-3 pathname form). B must still hold the lock,
#     the inode must be unchanged, and a third contender must still be refused.
try:
    os.unlink(str(lock))
except FileNotFoundError:
    pass
fd_a = cbl.open_lock_fd(lock)
cbl.flock_fd(fd_a, lock, os.getpid(), 5.0)
cbl.release(fd_a)                             # A releases properly
fd_b = cbl.open_lock_fd(lock)
cbl.flock_fd(fd_b, lock, os.getpid(), 5.0)    # B is now the owner
w = Witness(lock)
cbl.release(lock)                             # A's LATE release, pathname form
cbl.release(str(lock))                        # and again, as a string
check("T3-late-release-did-not-unlink",
      os.path.exists(str(lock)) and w.intact())
w.close()
verdict = production_contender()
check("T3-successor-still-holds",
      verdict.startswith("REFUSED:ledger-lock-timeout"), verdict)
# And the lock is genuinely releasable — the barrier is not "nobody can ever lock".
cbl.release(fd_b)
verdict = production_contender(timeout=5.0)
check("T3-lock-is-releasable", verdict.startswith("ACQUIRED"), verdict)

for name, ok, detail in results:
    print(f"{'OK' if ok else 'BAD'} {name} {detail}".rstrip())
PY
theft_rc=0
theft_out="$(python3 "$gtmp/theft-barriers.py" "$bundle" "$gtmp/theft" 2>&1)" || theft_rc=$?
# NOTE: this list is an ALLOWLIST — a check the Python driver emits but that is
# not named here is silently dropped, never asserted, and never reported. Any
# new check() above MUST be added here or it does nothing. (The T0 witness
# self-tests were added with the Wave 0 portability fix and were invisible until
# they were registered here.)
for t in T0-witness-detects-substitution T0-old-witness-blind-iff-inode-recycled \
         T0-witness-ignores-content-change \
         T1-legacy-was-fooled T1-rendezvous-is-empty T1-contender-refused T1-lock-not-unlinked \
         T2-legacy-was-fooled T2-dead-pid-recorded T2-contender-refused T2-lock-not-unlinked \
         T3-legacy-was-fooled T3-late-release-did-not-unlink T3-successor-still-holds T3-lock-is-releasable; do
  if grep -qE "^OK $t( |\$)" <<<"$theft_out"; then
    pass "22 $t"
  else
    fail "22 $t"
    grep -E "^(OK|BAD) $t" <<<"$theft_out" | sed 's/^/      /'
  fi
done
[[ "$theft_rc" -eq 0 ]] \
  && pass "22: the theft-barrier driver ran to completion" \
  || { fail "22: the theft-barrier driver exited $theft_rc"; sed 's/^/      /' <<<"$theft_out" | tail -12; }

# ---------------------------------------------------------------------------
# 23 (ROUND-4 POST-BOARD CORRECTION, maintainer instruction 2026-07-26, R4-P1-2) —
# TWO REAL DETACHED WORKTREES AT THE SAME SHA SHARE ONE BUDGET.
#
# THE DEFECT this closes. The maintainer created two protocol-compliant DETACHED
# WORKTREES at the exact same commit, same deliverable id, and wrote one claim in
# worktree A: A reported ONE attempt and B reported ZERO, because the round-3
# anchor was `<adopter root>/.llm-dev/circuit-breaker/<id>.yaml` and the mandatory
# per-seat isolation protocol guarantees every worktree is its OWN adopter root.
# So spinning up a fresh per-seat worktree reset the very bound later review waves
# depend on.
#
# THIS CASE IS THE MAINTAINER SCENARIO, EXECUTED. A real `git init` repository, one
# commit, then `git worktree add --detach <sha>` TWICE, so both worktrees are at
# the same SHA and share one git common directory. attempt_budget 1. Dispatch the
# same deliverable/seat/round through A, then through B, each with its OWN
# --adopter-root, its own receipt inventory and its own result ledger, so nothing
# but the SHARED ENFORCEMENT LEDGER can connect them.
#
# REQUIRED, at attempt_budget 1: exactly ONE invocation reaches the provider; the
# other observes the first claim and stops before executing the binary. BOTH #228
# counters are exercised through the shared surface, because they are enforced
# separately and a per-seat worktree used to reset both:
#   23b A SUCCEEDS, so B at the same round sees the COMPLETED ROUND A stamped in a
#       file A wrote in a DIFFERENT worktree, and is refused on the round floor.
#   23c A FAILS (a fake CLI that writes a non-verdict-shaped artifact), so there is
#       no completed round to bar B — and B is refused on the ATTEMPT BUDGET,
#       scope=durable-attempts, purely because it can see the ATTEMPT A CLAIMED.
#       This is the leg that isolates `attempt_budget: 1`.
#
# NON-VACUITY: case 23e is the byte-identical failing pair at attempt_budget 2,
# where BOTH worktrees reach the provider. Without it, "B was refused" could be B
# failing for any unrelated worktree-specific reason.
# ---------------------------------------------------------------------------
worktree_pair() {   # <root> <attempt_budget> [malformed] ; sets $wt_a $wt_b $wt_common
  local root="$1" budget="$2" cli_mode="${3:-ok}"
  rm -rf "$root"; mkdir -p "$root/src"
  gate_repo "$root/src" "$FX/treadmill-multi-phase-converging.yaml"
  # `malformed` swaps in the fake CLI that writes a NON-verdict-shaped artifact, so
  # the dispatch reaches the provider, FAILS, and writes no receipt and no
  # completed-round stamp. That is what lets 23c isolate the attempt budget from the
  # round floor.
  [[ "$cli_mode" == "malformed" ]] && malformed_cli "$root/src"
  # review_rounds stays EMPTY: with attempt_budget 1 a single recorded round would
  # itself count as the one permitted attempt and exhaust the seat before any
  # dispatch, so the budget under test has to start unspent.
  {
    printf '%s\n' 'id: cbgate'
    printf '%s\n' 'circuit_breaker:'
    printf '%s\n' '  review_cycle_budget: 3'
    printf '%s\n' "  attempt_budget: $budget"
    printf '%s\n' 'review_rounds: []'
  } > "$root/src/review-board/empty.yaml"
  ( cd "$root/src" \
    && git init -q . \
    && git add -A . \
    && git -c user.name=cbfixture -c user.email=cbfixture@example.invalid \
         commit -q -m "cb worktree fixture base" ) >/dev/null 2>&1 \
    || return 1
  local sha
  sha="$(git -C "$root/src" rev-parse HEAD)" || return 1
  git -C "$root/src" worktree add --detach "$root/wtA" "$sha" >/dev/null 2>&1 || return 1
  git -C "$root/src" worktree add --detach "$root/wtB" "$sha" >/dev/null 2>&1 || return 1
  wt_a="$root/wtA"; wt_b="$root/wtB"
  wt_common="$(git -C "$root/wtA" rev-parse --path-format=absolute --git-common-dir 2>/dev/null \
               || git -C "$root/wtA" rev-parse --git-common-dir)"
  # The worktrees are checkouts, so bin/claude comes back without the exec bit on
  # some filesystems; and they need the marker-writing CLI to be runnable.
  chmod +x "$wt_a/bin/claude" "$wt_b/bin/claude"
  [[ "$(git -C "$wt_a" rev-parse HEAD)" == "$(git -C "$wt_b" rev-parse HEAD)" ]]
}
# Dispatch inside ONE worktree, with every caller-nameable path local to it.
run_in_worktree() {   # <worktree> <tag> [round]
  local wt="$1" tag="$2" rnd="${3:-1}"
  rm -f "$wt/PROVIDER-RAN" "$wt/PROBE-RAN"
  grc=0
  gout="$( cd "$wt" && \
    FIXTURE_ARTIFACT_ABS="$wt/review-board/cbgate-B.1-peer.md" \
    FIXTURE_PROVIDER_MARKER="$wt/PROVIDER-RAN" \
    FIXTURE_PROBE_MARKER="$wt/PROBE-RAN" \
    bash "$bundle/scripts/dispatch-family-review.sh" \
      --family claude --lens peer \
      --phase B.1 --round "$rnd" --template-id 04-review-lens --template-version 1.0.0 \
      --prompt-file "$wt/review-board/.prompts/p.md" --model auto \
      --dispatch-id cbgate-B.1-peer \
      --artifact-path review-board/cbgate-B.1-peer.md \
      --intent-file "$wt/review-board/cbgate-dispatch-intent.yaml" \
      --result-file "$wt/review-board/$tag-dispatch-result.yaml" \
      --append-receipt "$wt/review-board/receipts-$tag.yaml" \
      --artifact-root review-board --adopter-root "$wt" \
      --circuit-breaker-manifest "$wt/review-board/empty.yaml" \
      --cli-binary "$wt/bin/claude" --test-mode 2>&1 )" || grc=$?
}
rows_in() {   # <ledger path> -> row count, or ABSENT / BAD
  [[ -f "$1" ]] || { echo ABSENT; return; }
  python3 -c 'import yaml,sys; print(len((yaml.safe_load(open(sys.argv[1])) or {}).get("attempts") or []))' \
    "$1" 2>/dev/null || echo BAD
}

if ! command -v git >/dev/null 2>&1; then
  pass "23: SKIP — git is unavailable, so the two-worktree scenario cannot be built"
elif ! worktree_pair "$gtmp/wt1" 1; then
  fail "23 premise: could not build two detached worktrees at one SHA"
else
  pass "23 premise: two DETACHED worktrees at the SAME SHA, each its own adopter root"
  enf_ledger="$wt_common/llm-dev-circuit-breaker/cbgate.yaml"
  [[ "$(git -C "$wt_a" rev-parse --git-common-dir)" == "$(git -C "$wt_b" rev-parse --git-common-dir)" ]] \
    && pass "  └─ and ONE shared git common directory — the repository-wide identity the bound is derived from" \
    || fail "  └─ the two worktrees do not share a git common directory"

  # 23a — worktree A spends the single attempt.
  run_in_worktree "$wt_a" a
  if [[ "$grc" -eq 0 ]] && grep -qF "CB-SPEND=claimed" <<<"$gout" \
     && [[ -e "$wt_a/PROVIDER-RAN" ]]; then
    pass "23a: worktree A dispatches and claims the single attempt"
  else
    fail "23a: worktree A did not dispatch (exit $grc) — case 23 would prove nothing"
    sed 's/^/      /' <<<"$gout" | tail -8
  fi
  [[ "$(rows_in "$enf_ledger")" == "1" ]] \
    && pass "  └─ the SHARED enforcement ledger under the git common dir holds ONE claim" \
    || fail "  └─ shared enforcement ledger holds $(rows_in "$enf_ledger") claim(s) at $enf_ledger (want 1)"
  [[ "$(rows_in "$wt_a/.llm-dev/circuit-breaker/cbgate.yaml")" == "1" ]] \
    && pass "  └─ and A's in-tree COMMITTABLE evidence mirror holds the same one claim" \
    || fail "  └─ A's evidence mirror holds $(rows_in "$wt_a/.llm-dev/circuit-breaker/cbgate.yaml") claim(s)"
  # THE LOAD-BEARING SEPARATION: B has NO mirror of its own, which is exactly why
  # round 3 read zero attempts there.
  [[ "$(rows_in "$wt_b/.llm-dev/circuit-breaker/cbgate.yaml")" == "ABSENT" ]] \
    && pass "  └─ worktree B has NO evidence mirror — the round-3 anchor really would read 0 attempts here" \
    || fail "  └─ worktree B unexpectedly has its own mirror; the scenario is not the maintainer's"

  # 23b — worktree B at the SAME round must observe the COMPLETED round A stamped
  # in the shared enforcement ledger and stop on the round floor.
  run_in_worktree "$wt_b" b 1
  if [[ "$grc" -eq 3 ]] && grep -qF "CB-BIND=round-misdeclared" <<<"$gout"; then
    pass "23b: worktree B at round 1 is REFUSED (exit 3, CB-BIND=round-misdeclared) — it read a completed round written by ANOTHER worktree"
  else
    fail "23b: worktree B was not refused on the round floor: exit $grc"
    sed 's/^/      /' <<<"$gout" | tail -10
  fi
  [[ ! -e "$wt_b/PROVIDER-RAN" ]] \
    && pass "  └─ B did not reach the provider" \
    || fail "  └─ BOTH worktrees reached the provider against attempt_budget 1"
  [[ ! -e "$wt_b/PROBE-RAN" ]] \
    && pass "  └─ B did not even execute the binary locally" \
    || fail "  └─ B executed the binary locally before refusing"

  # 23c — THE LOAD-BEARING LEG for attempt_budget: 1. A fresh pair whose fake CLI
  # makes the dispatch FAIL, so A consumes its attempt WITHOUT stamping a completed
  # round. The round floor therefore cannot refuse B; only the ATTEMPT budget can,
  # and the single attempt it sees is the one A claimed in another worktree.
  if ! worktree_pair "$gtmp/wt3" 1 malformed; then
    fail "23c premise: could not build the failing-dispatch worktree pair"
  else
    enf3="$wt_common/llm-dev-circuit-breaker/cbgate.yaml"
    run_in_worktree "$wt_a" a 1
    if [[ "$grc" -ne 0 ]] && [[ -e "$wt_a/PROVIDER-RAN" ]] \
       && grep -qF "CB-SPEND=claimed" <<<"$gout" \
       && [[ ! -f "$wt_a/review-board/receipts-a.yaml" ]]; then
      pass "23c premise: worktree A reaches the provider, FAILS (exit $grc), claims its attempt and writes NO receipt"
    else
      fail "23c premise: worktree A did not produce a claimed-but-failed attempt (exit $grc)"
      sed 's/^/      /' <<<"$gout" | tail -8
    fi
    run_in_worktree "$wt_b" b 1
    if [[ "$grc" -eq 3 ]] && grep -qF "CB-GATE=blocked" <<<"$gout" \
       && grep -qF "reason=attempt-budget" <<<"$gout" \
       && grep -qF "scope=durable-attempts" <<<"$gout"; then
      pass "23c: worktree B is REFUSED on the ATTEMPT BUDGET (exit 3, reason=attempt-budget, scope=durable-attempts) — attempt_budget 1 admits exactly ONE provider call across BOTH worktrees"
    else
      fail "23c: worktree B was not refused on the attempt budget: exit $grc"
      sed 's/^/      /' <<<"$gout" | tail -10
    fi
    [[ ! -e "$wt_b/PROVIDER-RAN" ]] \
      && pass "  └─ exactly ONE invocation reached the provider across the two worktrees" \
      || fail "  └─ B reached the provider despite an exhausted shared attempt budget"
    [[ ! -e "$wt_b/PROBE-RAN" ]] \
      && pass "  └─ and it did not execute the binary locally either" \
      || fail "  └─ B executed the binary locally before refusing"
    [[ ! -f "$wt_b/review-board/receipts-b.yaml" ]] \
      && pass "  └─ B wrote no receipt" \
      || fail "  └─ B wrote a receipt for an attempt it was not granted"
    [[ "$(rows_in "$enf3")" == "1" ]] \
      && pass "  └─ and the shared enforcement ledger holds exactly ONE claim — B spent nothing" \
      || fail "  └─ shared enforcement ledger holds $(rows_in "$enf3") claim(s) (want 1)"

    # 23e — CONTROL (non-vacuity): the byte-identical failing pair at
    # attempt_budget 2. BOTH worktrees must reach the provider, so 23c is the
    # SHARED attempt budget refusing and not something worktree-specific about B.
    if ! worktree_pair "$gtmp/wt4" 2 malformed; then
      fail "23e control: could not build the control worktree pair"
    else
      run_in_worktree "$wt_a" a 1
      a_ok=$([[ -e "$wt_a/PROVIDER-RAN" ]] && echo 1 || echo 0)
      run_in_worktree "$wt_b" b 1
      b_ok=$([[ -e "$wt_b/PROVIDER-RAN" ]] && echo 1 || echo 0)
      if [[ "$a_ok" == "1" && "$b_ok" == "1" ]]; then
        pass "23e control: at attempt_budget 2 BOTH worktrees reach the provider — 23c is the shared budget refusing, not the worktree"
      else
        fail "23e control: A=$a_ok B=$b_ok reached the provider under attempt_budget 2 — 23c proves nothing"
        sed 's/^/      /' <<<"$gout" | tail -8
      fi
      [[ "$(rows_in "$wt_common/llm-dev-circuit-breaker/cbgate.yaml")" == "2" ]] \
        && pass "  └─ and the shared enforcement ledger accumulated BOTH worktree claims in ONE file" \
        || fail "  └─ shared enforcement ledger holds $(rows_in "$wt_common/llm-dev-circuit-breaker/cbgate.yaml") claim(s) (want 2)"
    fi
  fi
fi

# ---------------------------------------------------------------------------
# 24 (ROUND-4 POST-BOARD CORRECTION, maintainer instruction 2026-07-26, P1/P2-3) —
# A ZERO-PROVIDER REFUSAL MUST CONSUME NO BUDGET.
#
# THE DEFECT this closes. Round 3 put the claim ABOVE pure CLI resolution and above
# every later usage check, so a missing binary, a wrong provider stem or a later
# path refusal consumed attempt budget with no provider call and no capability
# probe. Round 3 disclosed that as "the fail-closed direction"; it is a
# DENIAL-OF-BUDGET surface — anyone able to trigger three malformed invocations
# could exhaust a budget of three without a single provider round-trip.
#
# THIS CASE, at attempt_budget 1: three refusal classes, each repeated, each of
# which must leave BOTH ledger surfaces untouched —
#   24a MISSING BINARY      (--cli-binary naming a path that does not exist)
#   24b WRONG PROVIDER STEM (--cli-binary resolving to a non-allowlisted basename)
#   24c LATER PATH REFUSAL  (an --artifact-path the dispatch intent does not
#                            declare, caught by the intent cross-check)
# and then, on the SAME repo whose budget is still intact:
#   24d one VALID dispatch consumes EXACTLY ONE attempt;
#   24e the next VALID dispatch is refused, so the budget really was 1 all along.
#
# Without 24d/24e this case would pass against a wrapper that had simply stopped
# enforcing anything.
# ---------------------------------------------------------------------------
relocation_repo "$gtmp/refusal" 1
ref_repo="$gtmp/refusal"
ref_enf="$ref_repo/.llm-dev/circuit-breaker/cbgate.yaml"
# This repo is a plain temp directory, not a git worktree top, so enforcement and
# mirror coincide here (asserted, so the case cannot drift into checking one file
# while the wrapper writes another).
ref_paths="$(python3 - "$bundle" "$ref_repo" <<'PY'
import os, sys
bundle, repo = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(bundle, "scripts", "_lib"))
import cb_spend_ledger as cbl
print(cbl.enforcement_ledger_path(repo, "cbgate").path)
print(cbl.mirror_ledger_path(repo, "cbgate").path)
PY
)"
[[ "$(head -1 <<<"$ref_paths")" == "$(tail -1 <<<"$ref_paths")" ]] \
  && pass "24 premise: in a non-worktree adopter root the two surfaces coincide, so one path is the whole budget" \
  || fail "24 premise: enforcement and mirror differ in a non-git tree: $ref_paths"
[[ ! -f "$ref_enf" ]] \
  && pass "24 premise: no ledger exists before any dispatch" \
  || fail "24 premise: a ledger already exists at $ref_enf"

refuse_and_assert() {   # <label> <want_rc_regex> <extra run_gated args...>
  local label="$1" want="$2"; shift 2
  local n
  for n in 1 2 3; do
    rm -f "$ref_repo/PROVIDER-RAN" "$ref_repo/PROBE-RAN"
    run_gated "$ref_repo" --gov-manifest "$ref_repo/review-board/empty.yaml" "$@"
    if [[ ! "$grc" =~ $want ]]; then
      fail "$label attempt $n: exit $grc does not match /$want/"
      sed 's/^/      /' <<<"$gout" | tail -6
      return
    fi
    if [[ -e "$ref_repo/PROVIDER-RAN" ]]; then
      fail "$label attempt $n reached the provider"; return
    fi
    if [[ -f "$ref_enf" ]]; then
      fail "$label attempt $n CREATED a spend ledger — the refusal consumed budget"
      sed 's/^/      /' <<<"$(cat "$ref_enf")" | head -12
      return
    fi
  done
  pass "$label refused 3x (exit $grc) with NO ledger written — zero-provider refusals consume no budget"
}

# 24a — a dependency refusal: the named CLI binary does not exist.
refuse_and_assert "24a missing-binary" '^(1|2)$' --cli-binary "$ref_repo/bin/absent-claude"
# 24b — a dependency refusal: the binary exists but is not a provider stem.
cp "$ref_repo/bin/claude" "$ref_repo/bin/notaprovider"
chmod +x "$ref_repo/bin/notaprovider"
refuse_and_assert "24b wrong-provider-stem" '^1$' --cli-binary "$ref_repo/bin/notaprovider"
# 24c — a LATER path refusal: an artifact path the intent does not declare.
refuse_and_assert "24c later-path-refusal" '^(1|64)$' --artifact-path review-board/not-declared.md

# 24d — the budget is still intact: one VALID dispatch, exactly one attempt.
rm -f "$ref_repo/PROVIDER-RAN" "$ref_repo/PROBE-RAN"
run_gated "$ref_repo" --gov-manifest "$ref_repo/review-board/empty.yaml"
if [[ "$grc" -eq 0 ]] && grep -qF "CB-SPEND=claimed" <<<"$gout" \
   && [[ -e "$ref_repo/PROVIDER-RAN" ]]; then
  pass "24d: after 9 refusals the VALID dispatch still has its attempt and reaches the provider"
else
  fail "24d: the valid dispatch was refused (exit $grc) — the refusals did consume budget after all"
  sed 's/^/      /' <<<"$gout" | tail -8
fi
[[ "$(rows_in "$ref_enf")" == "1" ]] \
  && pass "  └─ and it consumed EXACTLY ONE attempt (1 claim row)" \
  || fail "  └─ the ledger holds $(rows_in "$ref_enf") claim row(s) after one valid dispatch (want 1)"

# 24e — and the budget of one is real: the next valid dispatch is refused.
rm -f "$ref_repo/PROVIDER-RAN" "$ref_repo/PROBE-RAN"
run_gated "$ref_repo" --gov-manifest "$ref_repo/review-board/empty.yaml" \
  --receipt-at "$ref_repo/review-board/receipts-2.yaml"
if [[ "$grc" -eq 3 ]] \
   && { grep -qF "CB-GATE=blocked" <<<"$gout" || grep -qF "CB-BIND=round-misdeclared" <<<"$gout"; }; then
  pass "24e: the SECOND valid dispatch is refused — attempt_budget 1 was enforced, not merely un-consumed"
else
  fail "24e: a second valid dispatch was permitted under attempt_budget 1 (exit $grc)"
  sed 's/^/      /' <<<"$gout" | tail -8
fi
[[ ! -e "$ref_repo/PROVIDER-RAN" ]] \
  && pass "  └─ and it did not reach the provider" \
  || fail "  └─ the second dispatch reached the provider"

echo "circuit-breaker-bound-fixture: $((failures == 0)) ok ($failures failure(s))"
[[ "$failures" -eq 0 ]] || exit 1
echo "circuit-breaker-bound-fixture: OK"
exit 0
