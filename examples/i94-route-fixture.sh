#!/usr/bin/env bash
# Fixture for V2-I94 route-resolution binding carryover (Move 6, W0-L4).
#
# Proves, deterministically and provider-free, through the REAL production
# entrypoints (scripts/dispatch-family-review.sh + scripts/verify-family-
# dispatch.sh) and the REAL read-only run-state store, that an OPTIONAL
# route_resolution_sha256 content-address binding is:
#
#   A. read verbatim from the dispatch intent and validated BEFORE any provider
#      invocation (present-but-malformed fails closed; absent stays legacy);
#   B. copied verbatim into the dispatch-result row (ordinary completion AND the
#      timeout/failure writer) and into an appended lifecycle receipt;
#   C. cross-checked by the verifier (malformed / intent<->result / result<->
#      receipt / invention are hard failures);
#   D. resolved read-only against L1 run-state under W0-L4 (resolved is silent;
#      dangling / unavailable are NON-GATING warnings; malformed still FAILs);
#   E. bound by CONTENT hash only — never via run_id (legacy receipt run_id and
#      v2 run-state run_id are never equated);
#
# and that the propagation assertion is NON-VACUOUS (a mutated production writer
# is caught).
#
# Acceptance points (prompt §6) are annotated inline as [P1]..[P17], hardened per
# the PR #239 correction rounds: present-but-falsey intent values are rejected [P3];
# complete intent→result→receipt propagation is enforced [PB1][PB2]; the mutation
# test is caught by the VERIFIER, not merely observed [P15b]; the store path is
# proven genuinely read-only under DELETE-journal mode (byte-identical, no trigger
# restore/sidecar) [P16]; under WAL-journal mode the immutable read creates NO
# -wal/-shm sidecar and a pre-existing WAL sidecar is treated unavailable [P17];
# a pre-existing rollback -journal is unavailable [P18]; and a symlinked store
# path resolves target-side sidecars (no stale-read bypass) [P19].

set -uo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DISPATCH="$bundle/scripts/dispatch-family-review.sh"
VERIFY="$bundle/scripts/verify-family-dispatch.sh"
LIB="$bundle/scripts/_lib"
# V2-I228 (#228), D.2 board correction: a review dispatch (one declaring
# --phase / --append-receipt) MUST name the manifest governing its review-cycle
# budget. Every wrapper invocation below names this real within-budget one, so
# this fixture no longer demonstrates the opt-in bypass.
CBGATE="$bundle/examples/cb-gate-manifests/i94route.yaml"
tmp="$(mktemp -d)"
# The mutation test ([P15]) needs a copy of the wrapper that still resolves its
# OWN bundle (dispatch-family-review.sh derives `bundle` from its own path), so
# the mutant lives transiently inside the real scripts/ dir and is cleaned up.
MUT="$bundle/scripts/.i94-route-mutant.$$.sh"
trap 'rm -rf "$tmp"; rm -f "$MUT"' EXIT
failures=0

pass() { echo "  PASS $*"; }
fail() { echo "  FAIL $*"; failures=$((failures+1)); }

if ! command -v python3 >/dev/null 2>&1; then echo "i94-route-fixture: SKIP (python3 missing)"; exit 0; fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then echo "i94-route-fixture: SKIP (pyyaml missing)"; exit 0; fi
if ! python3 -c "import sqlite3" >/dev/null 2>&1; then echo "i94-route-fixture: SKIP (sqlite3 missing)"; exit 0; fi

VALID_A="sha256:$(printf 'a%.0s' $(seq 1 64))"   # well-formed, not in the store
VALID_B="sha256:$(printf 'b%.0s' $(seq 1 64))"   # well-formed, not in the store (forged/dangling)

# ---------------------------------------------------------------------------
# Seed a real run-state store with one committed route_resolution and capture
# its content-addressed hash (the ONLY hash that will "resolve").
# ---------------------------------------------------------------------------
STORE="$tmp/run-state.sqlite"
RESOLVED_HASH="$(python3 - "$LIB" "$STORE" <<'PY'
import sys, os
sys.path.insert(0, sys.argv[1])
from run_state_store import RunStateStore, compute_route_resolution_sha256
res = {
    "route_resolution_id": "rr.i94", "run_id": "run.i94",
    "dispatch_id": "disp.i94", "attempt_id": "att.i94",
    "plan_digest": "sha256:" + ("a" * 64), "policy_digest": "sha256:" + ("b" * 64),
    "catalog_snapshot_hash": "sha256:" + ("c" * 64), "resolver_version": "resolver.v1",
    "requested_model_id": "claude-opus", "selected_catalog_model_id": "claude-opus-4",
    "provider_returned_model_id": "claude-opus-4",
    "execution_policy": {"workspace_access": "read-only", "network_access": "provider-egress",
                          "shell_permissions": "none", "secret_path_access": "env-refs-only",
                          "sandbox_policy": "local-sandbox"},
}
res["route_resolution_sha256"] = compute_route_resolution_sha256(res)
with RunStateStore(sys.argv[2]) as s:
    s.init_run("run.i94", "2026-07-18T00:00:00Z")
    s.add_dispatch("disp.i94", "run.i94", "2026-07-18T00:00:00Z")
    s.add_attempt("att.i94", "disp.i94", "run.i94", "2026-07-18T00:00:00Z")
    s.put_route_resolution(res)
print(res["route_resolution_sha256"])
PY
)"
if [[ -z "$RESOLVED_HASH" || ! -s "$STORE" ]]; then
  echo "i94-route-fixture: SKIP (could not seed run-state store)"; exit 0
fi

# ---------------------------------------------------------------------------
# Build a throwaway adopter repo whose fake `claude` writes a verdict artifact.
# $2 is the RAW YAML for the route_resolution field line (empty => field absent).
# ---------------------------------------------------------------------------
make_repo() {
  local repo="$1" field_line="$2"
  rm -rf "$repo"; mkdir -p "$repo/review-board/.prompts" "$repo/bin"
  printf 'Review please.\n' > "$repo/review-board/.prompts/p.md"
  {
    printf '%s\n' 'manifest_version: "1.13.0"'
    printf '%s\n' 'authoring_session_family: codex'
    printf '%s\n' 'meta_orchestrator_family: codex'
    printf '%s\n' 'deliverable_author_family: codex'
    printf '%s\n' 'artifact_root: review-board'
    printf '%s\n' 'deliverable_id: i94route'
    printf '%s\n' 'lifecycle_receipt_inventory_path: review-board/receipts.yaml'
    printf '%s\n' 'dispatches:'
    printf '%s\n' '  - dispatch_id: i94route-B.1-peer'
    printf '%s\n' '    family: claude'
    printf '%s\n' '    role: peer'
    printf '%s\n' '    review_mode: phase-b-spec-review'
    printf '%s\n' '    expected_provider: claude'
    printf '%s\n' '    expected_cli: claude'
    printf '%s\n' '    expected_model: auto'
    printf '%s\n' '    expected_artifact: review-board/i94route-B.1-peer.md'
    printf '%s\n' '    prompt_path: review-board/.prompts/p.md'
    printf '%s\n' '    evidence_cap: static-inspection'
    printf '%s\n' '    dispatch_method: external-cli'
    [[ -n "$field_line" ]] && printf '    %s\n' "$field_line"
    printf '%s\n' '    status: pending'
  } > "$repo/review-board/i94route-dispatch-intent.yaml"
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
deliverable_id: i94route
status: completed
evidence_labels_used:
  - static-inspection
---

# i94-route fixture verdict

## Verdict

Approve

Static fixture verdict for route_resolution_sha256 propagation.
ART
exit 0
SH
  chmod +x "$repo/bin/claude"
}

# Run one completed claude dispatch through the real wrapper (+ append-receipt).
run_dispatch() {
  local repo="$1"; shift
  ( cd "$repo" && FIXTURE_ARTIFACT_ABS="$repo/review-board/i94route-B.1-peer.md" \
    bash "$DISPATCH" \
      --family claude --lens peer --phase B.1 --round 1 \
      --template-id 04-review-lens --template-version 1.0.0 \
      --prompt-file "$repo/review-board/.prompts/p.md" --model auto \
      --dispatch-id i94route-B.1-peer \
      --artifact-path review-board/i94route-B.1-peer.md \
      --intent-file "$repo/review-board/i94route-dispatch-intent.yaml" \
      --result-file "$repo/review-board/i94route-dispatch-result.yaml" \
      --append-receipt "$repo/review-board/receipts.yaml" \
      --artifact-root review-board --adopter-root "$repo" \
      --circuit-breaker-manifest "$CBGATE" \
      --cli-binary "$repo/bin/claude" --test-mode "$@" )
}

# Run the real verifier over a repo's intent/result/receipt set (--manifest
# declares the receipt inventory so the receipt-consistency block runs).
run_verify() {
  local repo="$1"; shift
  bash "$VERIFY" \
    --intent "$repo/review-board/i94route-dispatch-intent.yaml" \
    --result "$repo/review-board/i94route-dispatch-result.yaml" \
    --manifest "$repo/review-board/i94route-dispatch-intent.yaml" \
    --adopter-root "$repo" "$@"
}

# Verifier over ONLY intent + result (no --manifest, so the fail-closed
# receipt-inventory block is skipped) — for repos with no receipts.yaml.
run_verify_core() {
  local repo="$1"; shift
  bash "$VERIFY" \
    --intent "$repo/review-board/i94route-dispatch-intent.yaml" \
    --result "$repo/review-board/i94route-dispatch-result.yaml" \
    --adopter-root "$repo" "$@"
}

# result/receipt field extraction helpers.
result_field() { python3 -c 'import sys,yaml; rows=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[]); print(next((r.get("route_resolution_sha256","<ABSENT>") for r in rows if r.get("dispatch_id")==sys.argv[2]),"<NOROW>"))' "$1" "$2"; }
receipt_field() { python3 -c 'import sys,yaml,os; recs=(yaml.safe_load(open(sys.argv[1]))or{}).get("receipts",[]) if os.path.exists(sys.argv[1]) else []; print(next((r.get("route_resolution_sha256","<ABSENT>") for r in recs),"<NORECEIPT>"))' "$1"; }

echo "i94-route-fixture: resolved-hash=$RESOLVED_HASH"

# ===========================================================================
# [P2][P14-completed] valid field: exact intent -> result -> receipt propagation
# Uses the store-resolvable hash so [P7] can resolve it later.
# ===========================================================================
G="$tmp/good"
make_repo "$G" "route_resolution_sha256: \"$RESOLVED_HASH\""
run_dispatch "$G" > "$G/out" 2>&1; rc=$?
if [[ $rc -eq 0 ]]; then pass "[P2] valid completed dispatch rc=0"; else fail "[P2] completed dispatch rc=$rc"; tail -4 "$G/out"; fi
rf="$(result_field "$G/review-board/i94route-dispatch-result.yaml" i94route-B.1-peer)"
[[ "$rf" == "$RESOLVED_HASH" ]] && pass "[P2] result row carries the hash verbatim (prefix preserved)" || fail "[P2] result field=$rf"
cf="$(receipt_field "$G/review-board/receipts.yaml")"
[[ "$cf" == "$RESOLVED_HASH" ]] && pass "[P2] receipt carries the hash verbatim" || fail "[P2] receipt field=$cf"

# ===========================================================================
# [P1][P12-accepted] field absent: legacy intent -> result -> receipt accepted
# ===========================================================================
A="$tmp/absent"
make_repo "$A" ""
run_dispatch "$A" > "$A/out" 2>&1; rc=$?
[[ $rc -eq 0 ]] && pass "[P1] absent-field completed dispatch rc=0" || { fail "[P1] rc=$rc"; tail -4 "$A/out"; }
rf="$(result_field "$A/review-board/i94route-dispatch-result.yaml" i94route-B.1-peer)"
[[ "$rf" == "<ABSENT>" ]] && pass "[P1] result row omits the field (legacy byte-compatible)" || fail "[P1] result field present: $rf"
cf="$(receipt_field "$A/review-board/receipts.yaml")"
[[ "$cf" == "<ABSENT>" ]] && pass "[P1] receipt omits the field" || fail "[P1] receipt field present: $cf"
run_verify "$A" > "$A/verify.out" 2>&1 && pass "[P1] verifier accepts absent-throughout" || { fail "[P1] verifier rejected absent"; tail -4 "$A/verify.out"; }

# ===========================================================================
# [P3] malformed values are rejected BEFORE provider execution (exit 64, no result)
# ===========================================================================
# A rejected value must produce NO provider invocation (fake CLI never writes the
# artifact), NO result row, and NO receipt — and fail closed with exit 64.
malformed_case() {
  local label="$1" field_line="$2"
  local d="$tmp/mal_${label}"
  make_repo "$d" "$field_line"
  run_dispatch "$d" > "$d/out" 2>&1; local rc=$?
  local no_result=yes;   [[ -f "$d/review-board/i94route-dispatch-result.yaml" ]] && no_result=no
  local no_artifact=yes; [[ -f "$d/review-board/i94route-B.1-peer.md" ]]         && no_artifact=no
  local no_receipt=yes;  [[ -f "$d/review-board/receipts.yaml" ]]                && no_receipt=no
  if [[ $rc -eq 64 && "$no_result" == yes && "$no_artifact" == yes && "$no_receipt" == yes ]] \
     && grep -q "not a valid content address" "$d/out"; then
    pass "[P3] malformed ($label) fails closed (exit 64; no provider call / result / receipt / artifact)"
  else
    fail "[P3] malformed ($label) rc=$rc no_result=$no_result no_artifact=$no_artifact no_receipt=$no_receipt"; tail -3 "$d/out"
  fi
}
# Present-but-invalid string shapes.
malformed_case uppercase   "route_resolution_sha256: \"sha256:$(printf 'A%.0s' $(seq 1 64))\""
malformed_case no-prefix   "route_resolution_sha256: \"$(printf 'a%.0s' $(seq 1 64))\""
malformed_case short       "route_resolution_sha256: \"sha256:$(printf 'a%.0s' $(seq 1 63))\""
malformed_case long        "route_resolution_sha256: \"sha256:$(printf 'a%.0s' $(seq 1 65))\""
malformed_case whitespace  "route_resolution_sha256: \"sha256:$(printf 'a%.0s' $(seq 1 64)) \""
malformed_case yaml-int    "route_resolution_sha256: 1234567890"
malformed_case yaml-list   'route_resolution_sha256: ["a", "b"]'
# Present-but-FALSEY / non-string values — must NOT collapse to "absent" (the
# earlier `or ""` bug); each is a present key with an invalid value -> exit 64.
malformed_case yaml-false    "route_resolution_sha256: false"
malformed_case yaml-zero     "route_resolution_sha256: 0"
malformed_case yaml-null     "route_resolution_sha256: null"
malformed_case empty-string  'route_resolution_sha256: ""'
malformed_case empty-list    "route_resolution_sha256: []"
malformed_case empty-mapping "route_resolution_sha256: {}"

# ===========================================================================
# Verifier negative cases — mutate ONE field of the clean golden set so only the
# route_resolution_sha256 rule fires (baseline is otherwise verifier-clean).
# ===========================================================================
mutate_yaml() { # file  py-expr-mutating-`doc`
  python3 - "$1" "$2" <<'PY'
import sys, yaml
p, expr = sys.argv[1], sys.argv[2]
doc = yaml.safe_load(open(p)) or {}
exec(expr)
yaml.safe_dump(doc, open(p, "w"), sort_keys=False)
PY
}

# [P4] intent/result mismatch -> hard failure
M4="$tmp/mismatch_ir"; cp -R "$G" "$M4"
mutate_yaml "$M4/review-board/i94route-dispatch-result.yaml" "doc['results'][0]['route_resolution_sha256']='$VALID_A'"
run_verify "$M4" > "$M4/v" 2>&1 && { fail "[P4] intent/result mismatch not caught"; } || \
  { grep -q "!= intent" "$M4/v" && pass "[P4] intent/result mismatch -> hard fail" || { fail "[P4] wrong diagnostic"; tail -3 "$M4/v"; }; }

# [P5] result/receipt mismatch -> hard failure (receipt exists)
M5="$tmp/mismatch_rr"; cp -R "$G" "$M5"
mutate_yaml "$M5/review-board/receipts.yaml" "doc['receipts'][0]['route_resolution_sha256']='$VALID_A'"
run_verify "$M5" > "$M5/v" 2>&1 && { fail "[P5] result/receipt mismatch not caught"; } || \
  { grep -q "!= intent" "$M5/v" && pass "[P5] result/receipt mismatch -> hard fail" || { fail "[P5] wrong diagnostic"; tail -3 "$M5/v"; }; }

# [P6a] result invents the field when the bound intent omits it
M6="$tmp/invent_result"; cp -R "$G" "$M6"
mutate_yaml "$M6/review-board/i94route-dispatch-intent.yaml" "doc['dispatches'][0].pop('route_resolution_sha256',None)"
run_verify "$M6" > "$M6/v" 2>&1 && { fail "[P6a] result invention not caught"; } || \
  { grep -q "invention is refused" "$M6/v" && pass "[P6a] result-invention (intent omits) -> hard fail" || { fail "[P6a] wrong diagnostic"; tail -3 "$M6/v"; }; }

# [P6b] receipt invents the field when neither intent nor result declares it
M6b="$tmp/invent_receipt"; cp -R "$G" "$M6b"
mutate_yaml "$M6b/review-board/i94route-dispatch-intent.yaml" "doc['dispatches'][0].pop('route_resolution_sha256',None)"
mutate_yaml "$M6b/review-board/i94route-dispatch-result.yaml" "doc['results'][0].pop('route_resolution_sha256',None)"
run_verify "$M6b" > "$M6b/v" 2>&1 && { fail "[P6b] receipt invention not caught"; } || \
  { grep -q "is invented" "$M6b/v" && pass "[P6b] receipt-invention (intent+result omit) -> hard fail" || { fail "[P6b] wrong diagnostic"; tail -3 "$M6b/v"; }; }

# [P3-verifier] a malformed hash surviving into a committed result is a hard fail
M3v="$tmp/mal_result"; cp -R "$G" "$M3v"
mutate_yaml "$M3v/review-board/i94route-dispatch-result.yaml" "doc['results'][0]['route_resolution_sha256']='sha256:NOTHEX'"
run_verify "$M3v" > "$M3v/v" 2>&1 && { fail "[P3v] malformed result hash not caught"; } || \
  { grep -q "not a valid content address" "$M3v/v" && pass "[P3] verifier rejects a malformed committed result hash" || { fail "[P3v] wrong diagnostic"; tail -3 "$M3v/v"; }; }

# [P3f] a present FALSEY (non-string) value in the result is a hard fail — proves
# the verifier uses explicit KEY PRESENCE, not `.get()`-truthiness.
MF="$tmp/falsey_result"; cp -R "$G" "$MF"
mutate_yaml "$MF/review-board/i94route-dispatch-result.yaml" "doc['results'][0]['route_resolution_sha256']=False"
run_verify "$MF" > "$MF/v" 2>&1 && { fail "[P3f] present falsey result value not caught"; } || \
  { grep -q "not a valid content address" "$MF/v" && pass "[P3f] verifier rejects a present falsey (non-string) result value" || { fail "[P3f] wrong diagnostic"; tail -3 "$MF/v"; }; }

# [PB1] intent declares a valid hash but the RESULT omits it -> incomplete
# propagation -> hard fail (previously accepted; now required — blocker B).
MB1="$tmp/result_omits"; cp -R "$G" "$MB1"
mutate_yaml "$MB1/review-board/i94route-dispatch-result.yaml" "doc['results'][0].pop('route_resolution_sha256', None)"
run_verify "$MB1" > "$MB1/v" 2>&1 && { fail "[PB1] intent-valid + result-omits not caught"; } || \
  { grep -q "result OMITS it" "$MB1/v" && pass "[PB1] intent-valid + result-omits -> hard fail (complete propagation)" || { fail "[PB1] wrong diagnostic"; tail -3 "$MB1/v"; }; }

# [PB2] intent + result carry the hash but the existing RECEIPT omits it ->
# incomplete propagation -> hard fail (blocker B).
MB2="$tmp/receipt_omits"; cp -R "$G" "$MB2"
mutate_yaml "$MB2/review-board/receipts.yaml" "doc['receipts'][0].pop('route_resolution_sha256', None)"
run_verify "$MB2" > "$MB2/v" 2>&1 && { fail "[PB2] intent+result-valid + receipt-omits not caught"; } || \
  { grep -q "receipt OMITS it" "$MB2/v" && pass "[PB2] receipt-omits (intent+result valid) -> hard fail (complete propagation)" || { fail "[PB2] wrong diagnostic"; tail -3 "$MB2/v"; }; }

# ===========================================================================
# [P7] matching store record resolves (silent — no dangling/unchecked warning)
# [P10] a resolved/dangling/forged binding NEVER changes the verdict (exit 0)
# ===========================================================================
run_verify "$G" --run-state-store "$STORE" > "$G/v7" 2>&1; rc=$?
if [[ $rc -eq 0 ]] && ! grep -q "route-resolution-binding" "$G/v7"; then
  pass "[P7] matching store record resolves (no warning, exit 0)"
else
  fail "[P7] resolve rc=$rc / unexpected warning"; grep "route-resolution-binding" "$G/v7" || true
fi

# ===========================================================================
# [P8] available store with NO matching record -> dangling warning, non-gating
# [P10] dangling does not alter the verdict
# ===========================================================================
D8="$tmp/dangling"; cp -R "$G" "$D8"
mutate_yaml "$D8/review-board/i94route-dispatch-intent.yaml" "doc['dispatches'][0]['route_resolution_sha256']='$VALID_B'"
mutate_yaml "$D8/review-board/i94route-dispatch-result.yaml" "doc['results'][0]['route_resolution_sha256']='$VALID_B'"
mutate_yaml "$D8/review-board/receipts.yaml" "doc['receipts'][0]['route_resolution_sha256']='$VALID_B'"
run_verify "$D8" --run-state-store "$STORE" > "$D8/v" 2>&1; rc=$?
if [[ $rc -eq 0 ]] && grep -q "route-resolution-binding-dangling" "$D8/v"; then
  pass "[P8][P10] available store, no record -> dangling warning, exit 0 (verdict unchanged)"
else
  fail "[P8] rc=$rc / missing dangling warning"; tail -4 "$D8/v"
fi

# ===========================================================================
# [P9] unavailable / out-of-band store -> truthful unchecked warning (never resolved)
# ===========================================================================
# (a) no --run-state-store supplied
run_verify "$G" > "$G/v9a" 2>&1; rc=$?
if [[ $rc -eq 0 ]] && grep -q "route-resolution-binding-unchecked" "$G/v9a"; then
  pass "[P9] no store supplied -> unchecked warning (not a false 'resolved')"
else
  fail "[P9a] rc=$rc / missing unchecked warning"; tail -4 "$G/v9a"
fi
# (b) a supplied-but-missing store path is reported truthfully, never resolved, never fatal
run_verify "$G" --run-state-store "$tmp/does-not-exist.sqlite" > "$G/v9b" 2>&1; rc=$?
if [[ $rc -eq 0 ]] && grep -q "route-resolution-binding-unchecked" "$G/v9b"; then
  pass "[P9] missing store path -> unchecked warning, exit 0 (never mandatory)"
else
  fail "[P9b] rc=$rc / missing unchecked warning"; tail -4 "$G/v9b"
fi

# ===========================================================================
# [P11] the verifier never modifies a historical receipt (read-only)
# ===========================================================================
pre="$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$G/review-board/receipts.yaml")"
run_verify "$G" --run-state-store "$STORE" > /dev/null 2>&1 || true
post="$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$G/review-board/receipts.yaml")"
[[ "$pre" == "$post" ]] && pass "[P11] verifier left the receipt inventory byte-identical" || fail "[P11] receipt inventory mutated by the verifier"

# ===========================================================================
# [P12] no receipt is emitted on an existing receipt-withholding path
# A FAILED dispatch (unshaped artifact) that still declares the hash must NOT
# gain a receipt — the append gate is unchanged; presence never forces a receipt.
# ===========================================================================
W="$tmp/withhold"
make_repo "$W" "route_resolution_sha256: \"$VALID_A\""
# make the fake CLI produce an UNSHAPED artifact so status stays failed
cat > "$W/bin/claude" <<'SH'
#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "claude fake 1.0"; exit 0 ;;
  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
printf 'not a verdict-shaped artifact\n' > "$FIXTURE_ARTIFACT_ABS"
exit 0
SH
chmod +x "$W/bin/claude"
run_dispatch "$W" > "$W/out" 2>&1 || true
rf="$(result_field "$W/review-board/i94route-dispatch-result.yaml" i94route-B.1-peer)"
recs_missing="no"; [[ ! -f "$W/review-board/receipts.yaml" ]] && recs_missing="yes"
if [[ "$recs_missing" == "yes" ]]; then
  pass "[P12] withholding path emits NO receipt even though the hash is present"
else
  # a receipts file may pre-exist only if a prior append succeeded — here none should
  n="$(python3 -c 'import sys,yaml,os;print(len((yaml.safe_load(open(sys.argv[1]))or{}).get("receipts",[])) if os.path.exists(sys.argv[1]) else 0)' "$W/review-board/receipts.yaml")"
  [[ "$n" == "0" ]] && pass "[P12] withholding path emits no receipt (empty inventory)" || fail "[P12] a receipt was emitted on a withholding path (n=$n)"
fi
# and the failed result still carries the binding verbatim (never a status flip)
[[ "$rf" == "$VALID_A" ]] && pass "[P12] failed result still carries the binding (no status flip)" || fail "[P12] failed result field=$rf"

# ===========================================================================
# [P13] legacy receipt run_id is neither required nor used as the binding
# ===========================================================================
# (a) a mismatching run_id does NOT invalidate a valid content-hash binding
R13="$tmp/runid_mismatch"; cp -R "$G" "$R13"
mutate_yaml "$R13/review-board/receipts.yaml" "doc['receipts'][0]['run_id']='totally-unrelated-run-id-2026'"
run_verify "$R13" --run-state-store "$STORE" > "$R13/v" 2>&1 && \
  pass "[P13] a mismatching receipt run_id does not invalidate a valid content-hash binding" || \
  { fail "[P13a] run_id mismatch wrongly failed"; tail -3 "$R13/v"; }
# (b) a matching-looking run_id does NOT substitute for the hash: a wrong hash
#     still fails even when run_id lines up.
R13b="$tmp/runid_substitute"; cp -R "$G" "$R13b"
mutate_yaml "$R13b/review-board/receipts.yaml" "doc['receipts'][0]['route_resolution_sha256']='$VALID_A'"
run_verify "$R13b" --run-state-store "$STORE" > "$R13b/v" 2>&1 && \
  { fail "[P13b] a matching run_id wrongly substituted for the content hash"; } || \
  { grep -q "!= intent" "$R13b/v" && pass "[P13] run_id never substitutes for the content-hash binding" || { fail "[P13b] wrong diagnostic"; tail -3 "$R13b/v"; }; }

# ===========================================================================
# [P14] the timeout/failure result writer ALSO preserves the field verbatim.
# A wedged OpenCode/glm advisory dispatch under --timeout persists a truthful
# timed_out result via the SEPARATE (duplicated) failure writer; that writer
# must carry the intent's route_resolution_sha256 (sibling-writer coverage).
# ===========================================================================
T="$tmp/timeout"; mkdir -p "$T/review-board/.prompts" "$T/bin"
printf 'Review.\n' > "$T/review-board/.prompts/p.md"
cat > "$T/review-board/i94route-dispatch-intent.yaml" <<YAML
manifest_version: "1.13.0"
authoring_session_family: codex
meta_orchestrator_family: codex
deliverable_author_family: codex
artifact_root: review-board
# post-board P1-A: this is a REVIEW dispatch (it declares --phase), and the #228
# gate now binds the governing manifest to the dispatched deliverable. The intent
# must therefore declare that deliverable; before the correction it carried no
# deliverable_id at all and nothing noticed.
deliverable_id: i94route
dispatches:
  - dispatch_id: i94route-glm-peer
    family: glm
    role: peer
    review_mode: focused-adversarial
    expected_provider: glm
    expected_cli: opencode
    expected_model: glm-5.2
    expected_artifact: review-board/i94route-glm-peer.md
    prompt_path: review-board/.prompts/p.md
    evidence_cap: static-inspection
    dispatch_method: external-cli
    advisory_only: true
    advisory_mode: route
    advisory_reason: fixture pins opencode timeout result field carry
    serving_provider: zai
    wire_protocol: openai-compatible
    evidence_trust_tier: self-asserted-router
    opencode_provider_id: zai
    opencode_model_ref: zai/glm-5.2
    opencode_base_url_env: OPENCODE_BASE_URL
    opencode_api_key_env: OPENCODE_API_KEY
    endpoint_origin_label: zai
    route_resolution_sha256: "$VALID_A"
    status: pending
YAML
cat > "$T/bin/opencode" <<'SH'
#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "opencode 1.18.3"; exit 0 ;;
esac
sleep 60
SH
chmod +x "$T/bin/opencode"
( cd "$T" && OPENCODE_BASE_URL="https://example.invalid" OPENCODE_API_KEY="dummy" \
  bash "$DISPATCH" \
    --family glm --lens peer --phase B.1 --round 1 \
    --prompt-file "$T/review-board/.prompts/p.md" --model glm-5.2 \
    --dispatch-id i94route-glm-peer --artifact-path review-board/i94route-glm-peer.md \
    --intent-file "$T/review-board/i94route-dispatch-intent.yaml" \
    --result-file "$T/review-board/i94route-dispatch-result.yaml" \
    --artifact-root review-board --adopter-root "$T" \
    --circuit-breaker-manifest "$CBGATE" \
    --expected-cli opencode --cli-binary "$T/bin/opencode" --test-mode \
    --timeout 1s ) > "$T/out" 2>&1 || true
trf="$(result_field "$T/review-board/i94route-dispatch-result.yaml" i94route-glm-peer)"
tto="$(python3 -c 'import sys,yaml,os;rows=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[]) if os.path.exists(sys.argv[1]) else [];print(next((str(r.get("timed_out")) for r in rows if r.get("dispatch_id")==sys.argv[2]),"<none>"))' "$T/review-board/i94route-dispatch-result.yaml" i94route-glm-peer)"
if [[ "$trf" == "$VALID_A" && "$tto" == "True" ]]; then
  pass "[P14] timeout/failure writer carries the field verbatim on a timed_out result"
else
  fail "[P14] timeout result field=$trf timed_out=$tto"; tail -4 "$T/out"
fi

# ===========================================================================
# [P15] mutation test: removing propagation from the production result writer is
# caught (non-vacuous). A pristine copy MUST still propagate; the mutant MUST NOT.
# ===========================================================================
python3 - "$DISPATCH" "$MUT" <<'PY'
import sys
src = open(sys.argv[1]).read()
needle = '    entry["route_resolution_sha256"] = route_resolution_sha256_arg\n'
# remove ONLY the first (main result-writer) occurrence.
i = src.index(needle)
mut = src[:i] + '    pass  # MUTATION: propagation removed\n' + src[i+len(needle):]
assert mut != src, "mutation needle not found"
open(sys.argv[2], "w").write(mut)
PY
MG="$tmp/mut_good"
make_repo "$MG" "route_resolution_sha256: \"$VALID_A\""
( cd "$MG" && FIXTURE_ARTIFACT_ABS="$MG/review-board/i94route-B.1-peer.md" \
  bash "$MUT" \
    --family claude --lens peer --phase B.1 --round 1 \
    --template-id 04-review-lens --template-version 1.0.0 \
    --prompt-file "$MG/review-board/.prompts/p.md" --model auto \
    --dispatch-id i94route-B.1-peer \
    --artifact-path review-board/i94route-B.1-peer.md \
    --intent-file "$MG/review-board/i94route-dispatch-intent.yaml" \
    --result-file "$MG/review-board/i94route-dispatch-result.yaml" \
    --artifact-root review-board --adopter-root "$MG" \
    --circuit-breaker-manifest "$CBGATE" \
    --cli-binary "$MG/bin/claude" --test-mode ) > "$MG/out" 2>&1 || true
mrf="$(result_field "$MG/review-board/i94route-dispatch-result.yaml" i94route-B.1-peer)"
if [[ "$mrf" == "<ABSENT>" ]]; then
  pass "[P15a] mutant production writer drops the field (mutation is active)"
else
  fail "[P15a] mutant still propagated ($mrf) — mutation not active"
fi
# Strengthened: the VERIFIER (not mere output observation) must CATCH the broken
# propagation — the mutant intent declares VALID_A but its result omits the hash.
if run_verify_core "$MG" > "$MG/verify.out" 2>&1; then
  fail "[P15b] verifier did NOT catch removed production propagation (VACUOUS)"
else
  grep -q "result OMITS it" "$MG/verify.out" \
    && pass "[P15b] verifier CATCHES removed production propagation (non-vacuous mutation)" \
    || { fail "[P15b] verifier failed for the wrong reason"; tail -4 "$MG/verify.out"; }
fi

# ===========================================================================
# [P16] the store-resolution path is genuinely READ-ONLY. Verifying against a
# --run-state-store must NOT restore a removed trigger, must leave the DB
# byte-identical, must not change the trigger count, and must create no new
# database/sidecar file.
# ===========================================================================
SDIR="$tmp/store-ro"; mkdir -p "$SDIR"
SCOPY="$SDIR/run-state.sqlite"
cp "$STORE" "$SCOPY"
# TEST SETUP (a writable connection — NOT the verifier): drop one trigger and
# report the resulting trigger count.
trig_before="$(python3 - "$SCOPY" <<'PY'
import sqlite3, sys
con = sqlite3.connect(sys.argv[1])
trigs = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall()]
if trigs:
    con.execute('DROP TRIGGER "%s"' % trigs[0])
    con.commit()
print(con.execute("SELECT count(*) FROM sqlite_master WHERE type='trigger'").fetchone()[0])
con.close()
PY
)"
hash_before="$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$SCOPY")"
files_before="$(ls -1 "$SDIR" | sort | tr '\n' ',')"
# Exercise the read-only resolution path (golden receipt resolves RESOLVED_HASH,
# which is present in the copy) against the trigger-mutated store copy.
# NB: capture verifier output OUTSIDE $SDIR so the listing detects only files the
# verifier itself might create under the store dir (sidecars), not our redirect.
run_verify "$G" --run-state-store "$SCOPY" > "$tmp/p16-verify.out" 2>&1; vrc=$?
trig_after="$(python3 -c 'import sqlite3,sys;con=sqlite3.connect("file:%s?mode=ro"%sys.argv[1],uri=True);print(con.execute("SELECT count(*) FROM sqlite_master WHERE type=\"trigger\"").fetchone()[0]);con.close()' "$SCOPY")"
hash_after="$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$SCOPY")"
files_after="$(ls -1 "$SDIR" | sort | tr '\n' ',')"
if [[ "$vrc" -eq 0 && "$hash_before" == "$hash_after" && "$trig_before" == "$trig_after" && "$files_before" == "$files_after" ]]; then
  pass "[P16] store resolution is read-only (byte-identical; trigger count $trig_after unchanged & not restored; no new db/sidecar file)"
else
  fail "[P16] store mutated by verifier: vrc=$vrc hash($hash_before->$hash_after) trig($trig_before->$trig_after) files[$files_before]->[$files_after]"; tail -4 "$tmp/p16-verify.out"
fi

# ===========================================================================
# [P17] read-only store must create NO sidecar even for a WAL-JOURNAL store — a
# plain `mode=ro` open of a WAL database creates -shm/-wal; `immutable=1` must
# not. [P16] only exercised the default DELETE journal mode and missed this.
# ===========================================================================
WDIR="$tmp/store-wal"; mkdir -p "$WDIR"
WSTORE="$WDIR/run-state.sqlite"
cp "$STORE" "$WSTORE"
# TEST SETUP (writable, NOT the verifier): convert the copy to WAL journal mode
# and checkpoint all data into the main file, then remove the transient sidecars
# so at rest only the .sqlite exists (header still WAL — exactly the store whose
# mode=ro open would recreate -shm/-wal).
jm="$(python3 - "$WSTORE" <<'PY'
import sqlite3, sys
con = sqlite3.connect(sys.argv[1])
con.execute("PRAGMA journal_mode=WAL")
con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
con.commit()
mode = con.execute("PRAGMA journal_mode").fetchone()[0]
con.close()
print(mode)
PY
)"
rm -f "$WSTORE-wal" "$WSTORE-shm"
files_wal_before="$(ls -1 "$WDIR" | sort | tr '\n' ',')"
run_verify "$G" --run-state-store "$WSTORE" > "$tmp/p17a-verify.out" 2>&1; wrc=$?
files_wal_after="$(ls -1 "$WDIR" | sort | tr '\n' ',')"
no_sidecar=yes
{ [[ -f "$WSTORE-wal" ]] || [[ -f "$WSTORE-shm" ]] || [[ -f "$WSTORE-journal" ]]; } && no_sidecar=no
if [[ "$jm" == "wal" && "$wrc" -eq 0 && "$no_sidecar" == yes && "$files_wal_before" == "$files_wal_after" ]] \
   && ! grep -q "route-resolution-binding" "$tmp/p17a-verify.out"; then
  pass "[P17] WAL-journal store: immutable read resolves silently and creates NO -wal/-shm/-journal sidecar (exit 0)"
else
  fail "[P17] WAL sidecar leak: jm=$jm wrc=$wrc no_sidecar=$no_sidecar files[$files_wal_before]->[$files_wal_after]"; tail -4 "$tmp/p17a-verify.out"; ls -la "$WDIR"
fi

# [P17b] a store with a PRE-EXISTING -wal sidecar (possible un-checkpointed
# frames) is treated as unavailable/unchecked (NON-GATING) — never read, and the
# sidecar/store is left untouched (no read, restore, removal, or new file).
WDIR2="$tmp/store-wal-live"; mkdir -p "$WDIR2"
WSTORE2="$WDIR2/run-state.sqlite"
cp "$STORE" "$WSTORE2"
: > "$WSTORE2-wal"
wal_hash_before="$(python3 -c 'import hashlib,sys,os;p=sys.argv[1];print(hashlib.sha256(open(p,"rb").read()).hexdigest() if os.path.exists(p) else "MISSING")' "$WSTORE2-wal")"
files2_before="$(ls -1 "$WDIR2" | sort | tr '\n' ',')"
run_verify "$G" --run-state-store "$WSTORE2" > "$tmp/p17b-verify.out" 2>&1; w2rc=$?
files2_after="$(ls -1 "$WDIR2" | sort | tr '\n' ',')"
wal_hash_after="$(python3 -c 'import hashlib,sys,os;p=sys.argv[1];print(hashlib.sha256(open(p,"rb").read()).hexdigest() if os.path.exists(p) else "MISSING")' "$WSTORE2-wal")"
if [[ "$w2rc" -eq 0 ]] && grep -q "route-resolution-binding-unchecked" "$tmp/p17b-verify.out" \
   && [[ "$files2_before" == "$files2_after" && "$wal_hash_before" == "$wal_hash_after" ]]; then
  pass "[P17b] pre-existing WAL sidecar -> unavailable/unchecked (non-gating); store + sidecar untouched, no new file"
else
  fail "[P17b] pre-existing WAL handling: w2rc=$w2rc files[$files2_before]->[$files2_after] wal($wal_hash_before->$wal_hash_after)"; tail -4 "$tmp/p17b-verify.out"
fi

# ===========================================================================
# [P18] a pre-existing rollback `-journal` beside the store is treated as
# unavailable/unchecked (a hot journal an immutable read would ignore -> stale).
# ===========================================================================
JDIR="$tmp/store-journal"; mkdir -p "$JDIR"
JSTORE="$JDIR/run-state.sqlite"
cp "$STORE" "$JSTORE"
: > "$JSTORE-journal"
jfiles_before="$(ls -1A "$JDIR" | sort | tr '\n' ',')"
jhash_before="$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$JSTORE-journal")"
run_verify "$G" --run-state-store "$JSTORE" > "$tmp/p18-verify.out" 2>&1; jrc=$?
jfiles_after="$(ls -1A "$JDIR" | sort | tr '\n' ',')"
jhash_after="$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$JSTORE-journal")"
if [[ "$jrc" -eq 0 ]] && grep -q "route-resolution-binding-unchecked" "$tmp/p18-verify.out" \
   && [[ "$jfiles_before" == "$jfiles_after" && "$jhash_before" == "$jhash_after" ]]; then
  pass "[P18] pre-existing -journal -> unavailable/unchecked (non-gating); store + journal untouched, no new file"
else
  fail "[P18] hot-journal handling: jrc=$jrc files[$jfiles_before]->[$jfiles_after] journal($jhash_before->$jhash_after)"; tail -4 "$tmp/p18-verify.out"
fi

# ===========================================================================
# [P19] a SYMLINK store path must not hide sidecars beside the real target: the
# guard resolves the link and finds target's -wal -> unavailable/unchecked.
# ===========================================================================
LDIR="$tmp/store-symlink"; mkdir -p "$LDIR"
cp "$STORE" "$LDIR/target.sqlite"
: > "$LDIR/target.sqlite-wal"
( cd "$LDIR" && ln -s target.sqlite link.sqlite )
lfiles_before="$(ls -1A "$LDIR" | sort | tr '\n' ',')"
run_verify "$G" --run-state-store "$LDIR/link.sqlite" > "$tmp/p19-verify.out" 2>&1; lrc=$?
lfiles_after="$(ls -1A "$LDIR" | sort | tr '\n' ',')"
if [[ "$lrc" -eq 0 ]] && grep -q "route-resolution-binding-unchecked" "$tmp/p19-verify.out" \
   && [[ "$lfiles_before" == "$lfiles_after" ]]; then
  pass "[P19] symlinked store resolves target sidecars -> unavailable/unchecked; nothing created/touched"
else
  fail "[P19] symlink sidecar handling: lrc=$lrc files[$lfiles_before]->[$lfiles_after]"; tail -4 "$tmp/p19-verify.out"
fi

# ---------------------------------------------------------------------------
if [[ "$failures" -ne 0 ]]; then
  echo "i94-route-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "i94-route-fixture: PASS"
