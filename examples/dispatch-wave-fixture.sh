#!/usr/bin/env bash
# dispatch-wave-fixture.sh — deterministic corpus for V2-I246 (#246):
# concurrency-by-construction + the auto batch-id collision fix.
#
# Part A drives the REAL verifier (scripts/verify-dispatch-wave.sh) over
# synthetic wave-ledger fixtures and asserts exit code + a load-bearing
# diagnostic for each: a claimed concurrent wave that ACTUALLY overlapped
# passes; a label-only "concurrent" claim that did not overlap FIRES; a
# batch-id collision across separate waves FIRES; authorized-sequential,
# one-seat-retry, and legacy-unknown are distinguished; seat / parent-window /
# receipt reconciliation gaps FIRE.
#
# Part B drives the REAL production wrapper (scripts/dispatch-family-review.sh)
# provider-free (--test-mode + a fake --cli-binary) to prove the SOURCE fix:
# two SEPARATE sequential invocations of the same deliverable/phase/round
# auto-derive DISTINCT dispatch_batch_ids (no collision), while two invocations
# pinned to the SAME wave nonce collide — proving the per-invocation nonce is
# exactly what prevents separate sequential runs from masquerading as one
# concurrent wave.
#
# Fully deterministic, no network. Exits 0 iff every assertion holds.

set -uo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WAVE="$bundle/scripts/verify-dispatch-wave.sh"
DISPATCH="$bundle/scripts/dispatch-family-review.sh"
FX="$bundle/examples/dispatch-wave-fixtures"

failures=0
pass() { echo "  PASS $*"; }
fail() { echo "  FAIL $*"; failures=$((failures+1)); }

if ! command -v python3 >/dev/null 2>&1; then echo "dispatch-wave-fixture: SKIP (python3 missing)"; exit 0; fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then echo "dispatch-wave-fixture: SKIP (pyyaml missing)"; exit 0; fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "dispatch-wave-fixture: V2-I246 concurrency-by-construction"

# ---------------------------------------------------------------------------
# Part A — verifier corpus.
# assert_wave <label> <ledger> [receipts] -- <expected-rc> <expected-substring>
# ---------------------------------------------------------------------------
assert_wave() {
  local label="$1" ledger="$2"; shift 2
  local receipts=""
  if [[ "${1:-}" != "--" ]]; then receipts="$1"; shift; fi
  shift # drop the "--"
  local want_rc="$1" want_sub="$2"
  local out rc
  if [[ -n "$receipts" ]]; then
    out="$(bash "$WAVE" --ledger "$FX/$ledger" --receipts "$FX/$receipts" 2>&1)"; rc=$?
  else
    out="$(bash "$WAVE" --ledger "$FX/$ledger" 2>&1)"; rc=$?
  fi
  if [[ "$rc" -ne "$want_rc" ]]; then
    fail "$label: exit $rc (want $want_rc)"; echo "$out" | sed 's/^/      /' | tail -3; return
  fi
  if ! grep -qF -- "$want_sub" <<<"$out"; then
    fail "$label: missing diagnostic '$want_sub'"; echo "$out" | sed 's/^/      /' | tail -3; return
  fi
  pass "$label (exit $rc; '$want_sub')"
}

assert_wave "concurrent-proven"           concurrent-proven.yaml                 -- 0 "CONCURRENT proven"
assert_wave "false-concurrency-fires"     false-concurrency.yaml                 -- 3 "wave-concurrency-unproven"
assert_wave "batch-id-collision-fires"    batch-id-collision.yaml                -- 3 "batch-id-collision"
assert_wave "authorized-sequential-ok"    authorized-sequential.yaml             -- 0 "AUTHORIZED-SEQUENTIAL"
assert_wave "sequential-caveat-missing"   authorized-sequential-missing-caveat.yaml -- 3 "sequential-caveat-missing"
assert_wave "one-seat-retry-ok"           one-seat-retry.yaml                    -- 0 "ONE-SEAT-RETRY"
assert_wave "one-seat-retry-multi-fires"  one-seat-retry-multi-seat.yaml         -- 3 "one-seat-retry-multi-seat"
assert_wave "legacy-unknown-advisory"     legacy-unknown.yaml                    -- 0 "LEGACY-UNKNOWN"
assert_wave "seat-mismatch-fires"         seat-mismatch.yaml                     -- 3 "wave-seat-mismatch"
assert_wave "parent-window-fires"         parent-window-violation.yaml           -- 3 "wave-parent-window-violation"
assert_wave "receipts-reconcile-ok"       receipts-recon-ledger.yaml receipts-recon-happy.yaml    -- 0 "receipts reconciled"
assert_wave "receipts-reconcile-fires"    receipts-recon-ledger.yaml receipts-recon-mismatch.yaml -- 3 "wave-receipt-reconciliation"

# ---------------------------------------------------------------------------
# Part B — source-fix proof through the real wrapper (provider-free).
# ---------------------------------------------------------------------------
make_repo() {
  local repo="$1"
  rm -rf "$repo"; mkdir -p "$repo/review-board/.prompts" "$repo/bin"
  printf 'Review please.\n' > "$repo/review-board/.prompts/p.md"
  {
    printf '%s\n' 'manifest_version: "1.13.0"'
    printf '%s\n' 'authoring_session_family: codex'
    printf '%s\n' 'meta_orchestrator_family: codex'
    printf '%s\n' 'deliverable_author_family: codex'
    printf '%s\n' 'artifact_root: review-board'
    printf '%s\n' 'deliverable_id: wavedemo'
    printf '%s\n' 'lifecycle_receipt_inventory_path: review-board/receipts.yaml'
    printf '%s\n' 'dispatches:'
    printf '%s\n' '  - dispatch_id: wavedemo-B.1-peer'
    printf '%s\n' '    family: claude'
    printf '%s\n' '    role: peer'
    printf '%s\n' '    review_mode: phase-b-spec-review'
    printf '%s\n' '    expected_provider: claude'
    printf '%s\n' '    expected_cli: claude'
    printf '%s\n' '    expected_model: auto'
    printf '%s\n' '    expected_artifact: review-board/wavedemo-B.1-peer.md'
    printf '%s\n' '    prompt_path: review-board/.prompts/p.md'
    printf '%s\n' '    evidence_cap: static-inspection'
    printf '%s\n' '    dispatch_method: external-cli'
    printf '%s\n' '    status: pending'
  } > "$repo/review-board/wavedemo-dispatch-intent.yaml"
  cat > "$repo/bin/claude" <<'SH'
#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "claude fake 1.0"; exit 0 ;;
  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
cat > "$FIXTURE_ARTIFACT_ABS" <<'ART'
---
phase: B.1
role: peer
family: claude
deliverable_id: wavedemo
status: completed
evidence_labels_used:
  - static-inspection
---

# wave-demo verdict

## Verdict

Approve
ART
exit 0
SH
  chmod +x "$repo/bin/claude"
}

# One completed B.1 dispatch with NO --dispatch-batch-id (auto-derivation path).
run_auto_dispatch() {
  local repo="$1"
  ( cd "$repo" && FIXTURE_ARTIFACT_ABS="$repo/review-board/wavedemo-B.1-peer.md" \
    bash "$DISPATCH" \
      --family claude --lens peer --phase B.1 --round 1 \
      --template-id 04-review-lens --template-version 1.0.0 \
      --prompt-file "$repo/review-board/.prompts/p.md" --model auto \
      --dispatch-id wavedemo-B.1-peer \
      --artifact-path review-board/wavedemo-B.1-peer.md \
      --intent-file "$repo/review-board/wavedemo-dispatch-intent.yaml" \
      --result-file "$repo/review-board/wavedemo-dispatch-result.yaml" \
      --append-receipt "$repo/review-board/receipts.yaml" \
      --artifact-root review-board --adopter-root "$repo" \
      --cli-binary "$repo/bin/claude" --test-mode ) >/dev/null 2>&1
}

batch_id_of() {
  python3 -c 'import sys,yaml; recs=(yaml.safe_load(open(sys.argv[1]))or{}).get("receipts",[]); print((recs[-1] if recs else {}).get("dispatch_batch_id","<NONE>"))' "$1"
}

# Two SEPARATE invocations (separate processes -> distinct PIDs/nonces).
A="$tmp/invA"; make_repo "$A"; run_auto_dispatch "$A"; bidA="$(batch_id_of "$A/review-board/receipts.yaml")"
B="$tmp/invB"; make_repo "$B"; run_auto_dispatch "$B"; bidB="$(batch_id_of "$B/review-board/receipts.yaml")"

case "$bidA" in
  auto-wavedemo-B.1-round-1-inv-*) pass "auto batch id keeps the deliverable/phase/round prefix ($bidA)" ;;
  *) fail "unexpected auto batch id shape: $bidA" ;;
esac
if [[ "$bidA" != "<NONE>" && "$bidB" != "<NONE>" && "$bidA" != "$bidB" ]]; then
  pass "separate sequential invocations do NOT share an auto batch id ($bidA != $bidB)"
else
  fail "separate invocations collided or missing (A=$bidA B=$bidB)"
fi

# Control (non-vacuity): pin BOTH invocations to the same wave nonce -> they
# collide, proving the nonce is exactly the collision discriminator.
C="$tmp/invC"; make_repo "$C"; ( export LLM_DEV_WAVE_NONCE_OVERRIDE=pinnednonce; run_auto_dispatch "$C" ); bidC="$(batch_id_of "$C/review-board/receipts.yaml")"
D="$tmp/invD"; make_repo "$D"; ( export LLM_DEV_WAVE_NONCE_OVERRIDE=pinnednonce; run_auto_dispatch "$D" ); bidD="$(batch_id_of "$D/review-board/receipts.yaml")"
if [[ "$bidC" == "$bidD" && "$bidC" != "<NONE>" ]]; then
  pass "same pinned nonce reproduces a shared id ($bidC) — the nonce is the discriminator"
else
  fail "pinned-nonce control did not collide (C=$bidC D=$bidD)"
fi

echo "dispatch-wave-fixture: $failures failure(s)"
[[ "$failures" -eq 0 ]] || exit 1
echo "dispatch-wave-fixture: OK"
exit 0
