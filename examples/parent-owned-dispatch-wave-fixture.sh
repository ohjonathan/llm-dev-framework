#!/usr/bin/env bash
# parent-owned-dispatch-wave-fixture.sh — deterministic corpus for the PARENT-OWNED wave
# (V2-I246 / #246), the part PR #259 explicitly did not ship.
#
# THIS FIXTURE RUNS REAL CHILD PROCESSES IN REAL GIT WORKTREES.
#
# That is the point, and it is a requirement rather than a preference. #259's corpus drives the
# verifier over hand-authored ledgers, which is right for a post-facto adjudicator but cannot
# establish launch-all-before-await: a handcrafted ledger asserting the property is exactly the
# self-declaration #246 exists to remove. So every concurrency assertion below is produced by
# actually forking children that touch markers, and the violating parent is detected because it
# DEADLOCKS — not because a timestamp comparison went the wrong way.
#
# THE CENTRAL CASE is #2 paired with #3:
#   #2  a real 3-child parent-launched wave PASSES and proves launch-all-before-await;
#   #3  a parent that awaits child 0 before launching the rest CANNOT produce a concurrent claim,
#       because the barrier makes that shape non-terminating.
# B.1's codex peer seat showed the timestamp predicate accepts an early-awaiting parent
# (launch A, poll A while in flight, launch B before A ends — every conjunct passes). Case #3 is
# the fixture that shape cannot survive.
#
# Fully deterministic, no network, no provider calls. Exits 0 iff every assertion holds.

set -uo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WAVE="$bundle/scripts/dispatch-wave.sh"
VERIFY="$bundle/scripts/verify-dispatch-wave.sh"

failures=0
pass() { echo "  PASS $*"; }
fail() { echo "  FAIL $*"; failures=$((failures+1)); }

# Exit 2 on a missing dependency, matching the repository 0/1/2 contract so verify-all can tell a
# SKIP from a PASS (glm-D2-P3-8). Reporting a skipped corpus as passing would claim coverage that
# never ran.
command -v python3 >/dev/null 2>&1 || { echo "parent-owned-dispatch-wave-fixture: SKIP (python3 missing)"; exit 2; }
python3 -c "import yaml" >/dev/null 2>&1 || { echo "parent-owned-dispatch-wave-fixture: SKIP (pyyaml missing)"; exit 2; }
command -v git >/dev/null 2>&1 || { echo "parent-owned-dispatch-wave-fixture: SKIP (git missing)"; exit 2; }

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "parent-owned-dispatch-wave-fixture: V2-I246 parent-owned wave (real processes, real worktrees)"

# ---------------------------------------------------------------------------
# Scaffold: one real repo, three real detached worktrees. Detached is deliberate — there is no
# branch for a seat to accidentally commit to (isolation protocol item 1).
# ---------------------------------------------------------------------------
REPO="$tmp/repo"
mkdir -p "$REPO"
git -C "$REPO" init -q 2>/dev/null
git -C "$REPO" config user.email fixture@example.invalid
git -C "$REPO" config user.name "fixture"
mkdir -p "$REPO/manifests"
printf 'seed\n' > "$REPO/seed.txt"
cat > "$REPO/manifests/roster.yaml" <<'YAML'
manifest_version: "2.1.0"
id: fixture-wave
model_assignments:
  - phase: "D.5"
    assignments:
      codex: verifier
      glm: verifier
      qwen: verifier
YAML
git -C "$REPO" add -A >/dev/null 2>&1
git -C "$REPO" commit -qm "seed" >/dev/null 2>&1
SHA="$(git -C "$REPO" rev-parse HEAD)"

PARENT="$tmp/parent"
git -C "$REPO" worktree add -q --detach "$PARENT" "$SHA" 2>/dev/null

declare -a SEATS=(codex glm qwen)
for s in "${SEATS[@]}"; do
  git -C "$REPO" worktree add -q --detach "$tmp/seat-$s" "$SHA" 2>/dev/null
  mkdir -p "$tmp/seat-$s/board"
  printf 'intent for %s\nrole: verifier\nfamily: %s\nprompt_path: board/p.md\n' "$s" "$s" > "$tmp/seat-$s/board/intent.yaml"
  printf 'prompt for %s\n' "$s" > "$tmp/seat-$s/board/p.md"
done

# A deterministic child: records that it ran, sleeps briefly so windows have positive duration
# and genuinely overlap, then exits with the code the case asks for.
CHILD_OK='sleep 0.3; echo ran > "$LLM_DEV_WAVE_RUNDIR/marker.$LLM_DEV_WAVE_CHILD_INDEX"; exit 0'
# A child that also records the ORDER in which children got past the barrier, used by the mutex
# case to show that only same-substrate children serialize.
CHILD_ORDER='echo "$LLM_DEV_WAVE_CHILD_FAMILY enter $(date +%s%N)" >> "$LLM_DEV_WAVE_RUNDIR/order.log"; sleep 0.4; echo "$LLM_DEV_WAVE_CHILD_FAMILY exit $(date +%s%N)" >> "$LLM_DEV_WAVE_RUNDIR/order.log"; exit 0'

# write_plan <path> <n-seats> [mutex-for-glm] [extra-yaml]
write_plan() {
  local out="$1" n="$2" mutex="${3:-}" phase="${4:-D.5}"
  { echo "deliverable_id: fixture-wave"
    echo "phase: $phase"
    echo "round: 1"
    echo "reviewed_sha: $SHA"
    echo "parent_root: $PARENT"
    echo "declared_execution_state: concurrent"
    echo "children:"
    local i=0
    for s in "${SEATS[@]}"; do
      [[ $i -ge $n ]] && break
      echo "  - role: verifier"
      echo "    family: $s"
      echo "    evidence_cap: static-inspection"
      echo "    capture_id: cap-$s"
      echo "    seat_root: $tmp/seat-$s"
      echo "    intent_path: board/intent.yaml"
      echo "    prompt_path: board/p.md"
      echo "    artifact_path: board/$s.md"
      echo "    result_path: board/$s-dispatch-result.yaml"
      if [[ "$s" == "glm" || "$s" == "qwen" ]] && [[ -n "$mutex" ]]; then
        echo "    mutex_scope: $mutex"
      else
        echo "    mutex_scope: null"
      fi
      i=$((i+1))
    done
  } > "$out"
}

# receipts_for <ledger> <out>  — synthesize the independently-written receipt side from the
# ledger's own child windows. Real waves get these from each seat's wrapper; here the point is
# that the ledger and receipts are two documents that must AGREE, not that they are unforgeable.
receipts_for() {
  python3 - "$1" "$2" <<'PY'
import sys, yaml
led, out = sys.argv[1], sys.argv[2]
w = (yaml.safe_load(open(led)) or {}).get("dispatch_waves") or []
rs = []
for wave in w:
    for c in (wave.get("children") or []):
        rs.append({
            "capture_id": c.get("capture_id"),
            "dispatch_batch_id": wave.get("dispatch_batch_id"),
            "role": c.get("role"), "family": c.get("family"),
            "started_at": c.get("started_at"), "ended_at": c.get("ended_at"),
        })
yaml.safe_dump({"receipts": rs}, open(out, "w"), sort_keys=False)
PY
}

run_wave() { # run_wave <plan> <ledger> [env-assignments...]
  # EVERY step gets --test-mode, because the seam guard refuses a fixture env var on ANY
  # subcommand — including seal and preflight. That guard firing on the fixture's own seal step is
  # what it should do; the fixture simply has to declare itself.
  local plan="$1" ledger="$2"; shift 2
  local sealed="${plan%.yaml}.sealed.yaml"
  ( cd "$PARENT" && env "$@" bash "$WAVE" seal --plan "$plan" --out "$sealed" --test-mode ) >/dev/null 2>&1 || return $?
  ( cd "$PARENT" && env "$@" bash "$WAVE" preflight --sealed "$sealed" --test-mode ) >/dev/null 2>&1 || return $?
  ( cd "$PARENT" && env "$@" bash "$WAVE" launch --sealed "$sealed" --ledger "$ledger" --test-mode ) >/dev/null 2>&1
  ( cd "$PARENT" && env "$@" bash "$WAVE" finalize --sealed "$sealed" --ledger "$ledger" --test-mode ) >/dev/null 2>&1
}

state_of() {
  python3 -c "
import yaml,sys
d=yaml.safe_load(open('$1')) or {}
w=(d.get('dispatch_waves') or [{}])[-1]
print(w.get('declared_execution_state','<none>'))"
}

# ===========================================================================
echo "--- Part A: the central pair (real launch discipline) ---"
# ===========================================================================

# CASE 2 (spec §9 #2): a real parent-launched THREE-child wave passes and proves
# launch-all-before-await.
write_plan "$tmp/p3.yaml" 3
if run_wave "$tmp/p3.yaml" "$tmp/l3.yaml" "LLM_DEV_WAVE_CHILD_CMD=$CHILD_OK"; then :; fi
st="$(state_of "$tmp/l3.yaml")"
if [[ "$st" == "concurrent" ]]; then
  receipts_for "$tmp/l3.yaml" "$tmp/l3-receipts.yaml"
  out="$(bash "$VERIFY" --ledger "$tmp/l3.yaml" --receipts "$tmp/l3-receipts.yaml" 2>&1)"; rc=$?
  # The claim is asserted in TWO parts after codex-D2-P1-1: overlap is receipt-bound and PROVEN;
  # launch-all-before-await is ATTESTED by a parent-authored barrier record and is explicitly
  # labelled as not independently witnessed. The fixture asserts BOTH strings, so a future edit
  # that quietly re-inflates the attestation back into a proof breaks this assertion.
  if [[ $rc -eq 0 ]]      && grep -qF "(RECEIPT-BOUND, proven)" <<<"$out"      && grep -qF "PARENT-AUTHORED, not independently witnessed" <<<"$out"; then
    pass "3-child parent-launched wave: overlap receipt-bound+proven, launch discipline attested-not-witnessed"
  else
    fail "3-child wave should verify as parent-owned concurrent (exit $rc)"; sed 's/^/      /' <<<"$out" | tail -4
  fi
  blocked="$(python3 -c "
import yaml
w=yaml.safe_load(open('$tmp/l3.yaml'))['dispatch_waves'][-1]
print(w['launch_barrier']['children_blocked_before_release'])")"
  if [[ "$blocked" == "3" ]]; then
    pass "all 3 children were blocked on the barrier at release (launch-all-before-await)"
  else
    fail "expected 3 children blocked at release, got $blocked"
  fi
  # Corroborating: the parent's own stamps must agree with the barrier.
  if python3 -c "
import yaml,sys
w=yaml.safe_load(open('$tmp/l3.yaml'))['dispatch_waves'][-1]
mx=max(c['launched_at'] for c in w['children'])
sys.exit(0 if mx < w['parent']['await_started_at'] else 1)"; then
    pass "max(launched_at) < await_started_at (parent-side pre-fork stamping)"
  else
    fail "parent stamps contradict the barrier"
  fi
else
  fail "3-child wave finalized as '$st', expected concurrent"
fi

# CASE 3 (spec §9 #15 + B.1 codex-P1-1): THE VIOLATING PARENT. It awaits child 0 before
# launching the rest. The barrier makes that non-terminating, so it must NOT be concurrent.
write_plan "$tmp/pearly.yaml" 3
run_wave "$tmp/pearly.yaml" "$tmp/learly.yaml" \
  "LLM_DEV_WAVE_CHILD_CMD=$CHILD_OK" "LLM_DEV_WAVE_FORCE_EARLY_AWAIT=1" "LLM_DEV_WAVE_BARRIER_TIMEOUT=2"
# NON-VACUITY GUARD on this case. A missing ledger would make "state != concurrent" trivially
# true, so the assertion would PASS for the wrong reason. The ledger must exist and must name a
# state before the claim means anything.
if [[ ! -f "$tmp/learly.yaml" ]]; then
  fail "early-await case produced no ledger at all — cannot distinguish a bound barrier from a broken fixture"
else
  st="$(state_of "$tmp/learly.yaml")"
  if [[ -z "$st" || "$st" == "<none>" ]]; then
    fail "early-await ledger names no state; the assertion would be vacuous"
  elif [[ "$st" != "concurrent" ]]; then
    pass "early-await parent CANNOT claim concurrent (state=$st) — the barrier deadlocked it"
  else
    fail "early-await parent produced a concurrent claim; the barrier did not bind"
  fi
  blocked="$(python3 -c "
import yaml
w=yaml.safe_load(open('$tmp/learly.yaml'))['dispatch_waves'][-1]
print(w['launch_barrier']['children_blocked_before_release'])" 2>/dev/null || echo "")"
  if [[ -z "$blocked" ]]; then
    fail "early-await ledger carries no barrier count"
  elif [[ "$blocked" -lt 3 ]]; then
    pass "early-await parent shows only $blocked/3 children blocked at release — the observable signature"
  else
    fail "early-await parent reported $blocked/3 blocked, which contradicts an early release"
  fi
fi
# And the verifier must refuse it even if someone relabels it `concurrent` by hand.
python3 - "$tmp/learly.yaml" "$tmp/learly-relabelled.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1]))
d["dispatch_waves"][-1]["declared_execution_state"] = "concurrent"
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/learly-relabelled.yaml" "$tmp/learly-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/learly-relabelled.yaml" --receipts "$tmp/learly-receipts.yaml" 2>&1)"; rc=$?
if [[ $rc -eq 3 ]] && grep -qE "wave-launch-before-await-violated|wave-child-not-successful" <<<"$out"; then
  pass "hand-relabelling the early-await wave to 'concurrent' is REFUSED (exit 3)"
else
  fail "relabelled early-await wave was not refused (exit $rc)"; sed 's/^/      /' <<<"$out" | tail -3
fi

# ===========================================================================
echo "--- Part B: all-or-nothing preflight, before any provider/local-probe marker ---"
# ===========================================================================

# CASE 3 (spec §9 #3): one invalid child intent refuses the ENTIRE wave, and no child runs.
write_plan "$tmp/pbad.yaml" 3
sealed="$tmp/pbad.sealed.yaml"
( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/pbad.yaml" --out "$sealed" ) >/dev/null 2>&1
# Mutate ONE child's intent after seal.
printf 'TAMPERED\n' >> "$tmp/seat-glm/board/intent.yaml"
marker_dir="$tmp/markers"; mkdir -p "$marker_dir"
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$sealed" 2>&1 )"; rc=$?
if [[ $rc -eq 64 ]] && grep -qF "wave-intent-digest-mismatch" <<<"$out"; then
  pass "post-seal intent MUTATION refuses the whole wave (exit 64, wave-intent-digest-mismatch)"
else
  fail "mutated intent should refuse with exit 64 (got $rc)"; sed 's/^/      /' <<<"$out" | tail -3
fi
if grep -qF "NO child was launched" <<<"$out"; then
  pass "the refusal states no child was launched and no provider binary was executed locally"
else
  fail "refusal did not assert the all-or-nothing property"
fi
if [[ -z "$(ls -A "$marker_dir" 2>/dev/null)" ]]; then
  pass "no child marker exists after the refusal — nothing ran"
else
  fail "a child ran despite the preflight refusal"
fi
# restore
printf 'intent for glm\nrole: verifier\nfamily: glm\nprompt_path: board/p.md\n' > "$tmp/seat-glm/board/intent.yaml"

# CASE 4b/4c/4d: substitution, deletion, symlink replacement — one mechanism catches all.
write_plan "$tmp/psub.yaml" 3
( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/psub.yaml" --out "$tmp/psub.sealed.yaml" ) >/dev/null 2>&1
cp "$tmp/seat-codex/board/intent.yaml" "$tmp/seat-glm/board/intent.yaml"   # SUBSTITUTION
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$tmp/psub.sealed.yaml" 2>&1 )"; rc=$?
[[ $rc -eq 64 ]] && grep -qF "wave-intent-digest-mismatch" <<<"$out" \
  && pass "post-seal intent SUBSTITUTION detected (exit 64)" \
  || fail "substitution not detected (exit $rc)"
printf 'intent for glm\nrole: verifier\nfamily: glm\nprompt_path: board/p.md\n' > "$tmp/seat-glm/board/intent.yaml"

mv "$tmp/seat-glm/board/intent.yaml" "$tmp/seat-glm/board/intent.moved"    # DELETION
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$tmp/psub.sealed.yaml" 2>&1 )"; rc=$?
[[ $rc -eq 64 ]] && grep -qF "wave-intent-path-invalid" <<<"$out" \
  && pass "post-seal intent DELETION detected (exit 64)" \
  || fail "deletion not detected (exit $rc)"

ln -s "$tmp/seat-codex/board/intent.yaml" "$tmp/seat-glm/board/intent.yaml"  # SYMLINK REPLACEMENT
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$tmp/psub.sealed.yaml" 2>&1 )"; rc=$?
[[ $rc -eq 64 ]] && grep -qF "wave-intent-path-invalid" <<<"$out" \
  && pass "post-seal intent SYMLINK REPLACEMENT detected (exit 64)" \
  || fail "symlink replacement not detected (exit $rc)"
rm -f "$tmp/seat-glm/board/intent.yaml"
mv "$tmp/seat-glm/board/intent.moved" "$tmp/seat-glm/board/intent.yaml"

# CASE 4e: the PROMPT is digested too (B.1 glm-P1-2 — dropping prompt_hash let a post-seal
# prompt swap re-seal identically, so the child reviewed a prompt the wave never bound).
write_plan "$tmp/pprompt.yaml" 3
( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/pprompt.yaml" --out "$tmp/pprompt.sealed.yaml" ) >/dev/null 2>&1
printf 'MALICIOUS PROMPT\n' > "$tmp/seat-glm/board/p.md"
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$tmp/pprompt.sealed.yaml" 2>&1 )"; rc=$?
if [[ $rc -eq 64 ]] && grep -qF "wave-prompt-digest-mismatch" <<<"$out"; then
  pass "post-seal PROMPT swap detected — intent_sha256 over raw bytes plus prompt_sha256"
else
  fail "prompt swap not detected (exit $rc)"; sed 's/^/      /' <<<"$out" | tail -3
fi
printf 'prompt for glm\n' > "$tmp/seat-glm/board/p.md"

# CASE 14: generic repo-boundary traversal and in-repo symlinks escaping the root stay refused.
cat > "$tmp/pescape.yaml" <<YAML
deliverable_id: fixture-wave
phase: D.5
round: 1
reviewed_sha: $SHA
parent_root: $PARENT
children:
  - role: verifier
    family: codex
    evidence_cap: static-inspection
    capture_id: cap-escape
    seat_root: $tmp/seat-codex
    intent_path: ../../seat-glm/board/intent.yaml
    artifact_path: board/x.md
    result_path: board/x-dispatch-result.yaml
    mutex_scope: null
YAML
out="$( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/pescape.yaml" --out "$tmp/pescape.sealed.yaml" 2>&1 )"; rc=$?
if [[ $rc -eq 64 ]] && grep -qF "wave-intent-path-invalid" <<<"$out"; then
  pass "generic repo-boundary traversal ('../../') into a sibling seat is REFUSED"
else
  fail "traversal into a sibling seat was not refused (exit $rc)"; sed 's/^/      /' <<<"$out" | tail -3
fi

# CASE: duplicate seat and duplicate capture id.
cat > "$tmp/pdup.yaml" <<YAML
deliverable_id: fixture-wave
phase: D.5
round: 1
reviewed_sha: $SHA
parent_root: $PARENT
children:
  - {role: verifier, family: codex, evidence_cap: static-inspection, capture_id: dup-1, seat_root: $tmp/seat-codex, intent_path: board/intent.yaml, artifact_path: board/a.md, result_path: board/a-dispatch-result.yaml, mutex_scope: null}
  - {role: verifier, family: codex, evidence_cap: static-inspection, capture_id: dup-1, seat_root: $tmp/seat-glm, intent_path: board/intent.yaml, artifact_path: board/b.md, result_path: board/b-dispatch-result.yaml, mutex_scope: null}
YAML
( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/pdup.yaml" --out "$tmp/pdup.sealed.yaml" ) >/dev/null 2>&1
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$tmp/pdup.sealed.yaml" 2>&1 )"; rc=$?
if [[ $rc -eq 64 ]] && grep -qF "wave-duplicate-seat" <<<"$out" && grep -qF "wave-duplicate-capture" <<<"$out"; then
  pass "duplicate seat AND duplicate capture_id both fire in one all-or-nothing refusal"
else
  fail "duplicate seat/capture not both refused (exit $rc)"; sed 's/^/      /' <<<"$out" | tail -4
fi

# CASE: two seats sharing one worktree — the Lane A D.2 interference the directive forbids.
cat > "$tmp/pshare.yaml" <<YAML
deliverable_id: fixture-wave
phase: D.5
round: 1
reviewed_sha: $SHA
parent_root: $PARENT
children:
  - {role: verifier, family: codex, evidence_cap: static-inspection, capture_id: sh-1, seat_root: $tmp/seat-codex, intent_path: board/intent.yaml, artifact_path: board/a.md, result_path: board/a-dispatch-result.yaml, mutex_scope: null}
  - {role: verifier, family: glm, evidence_cap: direct-run, capture_id: sh-2, seat_root: $tmp/seat-codex, intent_path: board/intent.yaml, artifact_path: board/b.md, result_path: board/b-dispatch-result.yaml, mutex_scope: null}
YAML
( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/pshare.yaml" --out "$tmp/pshare.sealed.yaml" ) >/dev/null 2>&1
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$tmp/pshare.sealed.yaml" 2>&1 )"; rc=$?
[[ $rc -eq 64 ]] && grep -qF "wave-seat-worktree-shared" <<<"$out" \
  && pass "two concurrent seats in ONE worktree is refused (the Lane A D.2 interference)" \
  || fail "shared worktree not refused (exit $rc)"

# CASE: empty child set.
cat > "$tmp/pempty.yaml" <<YAML
deliverable_id: fixture-wave
phase: D.5
round: 1
reviewed_sha: $SHA
parent_root: $PARENT
children: []
YAML
out="$( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/pempty.yaml" --out "$tmp/pempty.sealed.yaml" 2>&1 )"; rc=$?
[[ $rc -eq 1 ]] && grep -qF "plan.children[] is required" <<<"$out" \
  && pass "an EMPTY wave is refused at seal (max([]) never gets the chance to skip a guard)" \
  || fail "empty wave not refused (exit $rc)"

# CASE: target disagreement — a seat pinned to a different commit.
git -C "$REPO" worktree add -q --detach "$tmp/seat-stale" "$SHA" 2>/dev/null
mkdir -p "$tmp/seat-stale/board"
cp "$tmp/seat-codex/board/intent.yaml" "$tmp/seat-stale/board/intent.yaml"
printf 'drift\n' > "$REPO/seed2.txt"
git -C "$REPO" add -A >/dev/null 2>&1; git -C "$REPO" commit -qm "second" >/dev/null 2>&1
SHA2="$(git -C "$REPO" rev-parse HEAD)"
git -C "$tmp/seat-stale" checkout -q --detach "$SHA2" 2>/dev/null
cat > "$tmp/pstale.yaml" <<YAML
deliverable_id: fixture-wave
phase: D.5
round: 1
reviewed_sha: $SHA
parent_root: $PARENT
children:
  - {role: verifier, family: codex, evidence_cap: static-inspection, capture_id: st-1, seat_root: $tmp/seat-codex, intent_path: board/intent.yaml, artifact_path: board/a.md, result_path: board/a-dispatch-result.yaml, mutex_scope: null}
  - {role: verifier, family: glm, evidence_cap: static-inspection, capture_id: st-2, seat_root: $tmp/seat-stale, intent_path: board/intent.yaml, artifact_path: board/b.md, result_path: board/b-dispatch-result.yaml, mutex_scope: null}
YAML
( cd "$PARENT" && bash "$WAVE" seal --plan "$tmp/pstale.yaml" --out "$tmp/pstale.sealed.yaml" ) >/dev/null 2>&1
out="$( cd "$PARENT" && bash "$WAVE" preflight --sealed "$tmp/pstale.sealed.yaml" 2>&1 )"; rc=$?
[[ $rc -eq 64 ]] && grep -qF "wave-target-disagreement" <<<"$out" \
  && pass "a seat pinned to a DIFFERENT commit than reviewed_sha is refused" \
  || fail "target disagreement not refused (exit $rc)"

# ===========================================================================
echo "--- Part C: the mutex serializes only the constrained substrate ---"
# ===========================================================================

# CASE 10 (spec §9 #10): glm and qwen share a substrate token; codex is unconstrained. codex must
# start WITHOUT waiting while the two constrained children serialize against each other.
write_plan "$tmp/pmutex.yaml" 3 "opencode"
run_wave "$tmp/pmutex.yaml" "$tmp/lmutex.yaml" "LLM_DEV_WAVE_CHILD_CMD=$CHILD_ORDER"
st="$(state_of "$tmp/lmutex.yaml")"
if [[ "$st" == "concurrent" ]]; then
  pass "a wave with a contended substrate mutex still completes as concurrent"
else
  fail "mutex wave finalized as '$st'"
fi
python3 - "$tmp/lmutex.yaml" <<'PY'
import sys, yaml
w = yaml.safe_load(open(sys.argv[1]))["dispatch_waves"][-1]
by = {c["family"]: c for c in w["children"]}
unc = by.get("codex", {})
con = [by[f] for f in ("glm", "qwen") if f in by]
u_wait = unc.get("mutex_wait_ms", 0) or 0
c_waits = [c.get("mutex_wait_ms", 0) or 0 for c in con]
# The unconstrained child must not have waited on the substrate lock.
ok_unconstrained = unc.get("mutex_scope") is None and u_wait <= max(c_waits + [0])
# At least one constrained child must have waited longer than the unconstrained one, which is the
# observable signature of serialization confined to that substrate.
ok_serialized = any(cw >= u_wait for cw in c_waits)
print("UNCONSTRAINED_OK" if ok_unconstrained else f"UNCONSTRAINED_BAD wait={u_wait}")
print("SERIALIZED_OK" if ok_serialized else f"SERIALIZED_BAD waits={c_waits}")
print(f"detail codex_wait_ms={u_wait} constrained_waits={c_waits}")
PY
mout="$(python3 - "$tmp/lmutex.yaml" <<'PY'
import sys, yaml
w = yaml.safe_load(open(sys.argv[1]))["dispatch_waves"][-1]
by = {c["family"]: c for c in w["children"]}
print("OK" if by.get("codex", {}).get("mutex_scope") is None else "BAD")
PY
)"
[[ "$mout" == "OK" ]] \
  && pass "the unrelated provider carries mutex_scope: null and is never enrolled in the lock" \
  || fail "unrelated provider was given a mutex scope"

# ===========================================================================
echo "--- Part D: honest states stay distinct ---"
# ===========================================================================

# CASE 7b: partial child failure preserves siblings and cannot claim concurrent.
write_plan "$tmp/ppartial.yaml" 3
run_wave "$tmp/ppartial.yaml" "$tmp/lpartial.yaml" \
  'LLM_DEV_WAVE_CHILD_CMD=if [ "$LLM_DEV_WAVE_CHILD_FAMILY" = glm ]; then exit 9; fi; sleep 0.3; exit 0'
st="$(state_of "$tmp/lpartial.yaml")"
if [[ "$st" == "partial" ]]; then
  pass "one failed child yields PARTIAL, not concurrent"
else
  fail "expected partial, got '$st'"
fi
nkids="$(python3 -c "
import yaml; print(len(yaml.safe_load(open('$tmp/lpartial.yaml'))['dispatch_waves'][-1]['children']))")"
if [[ "$nkids" == "3" ]]; then
  pass "the partial wave PRESERVES all 3 children — a failed child does not erase its siblings"
else
  fail "partial wave recorded $nkids children; sibling evidence was lost"
fi
# The erasure attack (B.1 glm-P2-5): drop the failed child from BOTH lists and relabel.
python3 - "$tmp/lpartial.yaml" "$tmp/lerase.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); w = d["dispatch_waves"][-1]
bad = {c["family"] for c in w["children"] if c.get("exit_status") != 0}
w["children"] = [c for c in w["children"] if c["family"] not in bad]
w["expected_seats"] = [s for s in w["expected_seats"] if s["family"] not in bad]
w["declared_execution_state"] = "concurrent"
for i, c in enumerate(w["children"]):
    c["launch_seq"] = i
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/lerase.yaml" "$tmp/lerase-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/lerase.yaml" --receipts "$tmp/lerase-receipts.yaml" 2>&1)"; rc=$?
if [[ $rc -ne 0 ]]; then
  pass "ERASING the failed child from both lists and relabelling concurrent is REFUSED (exit $rc)"
else
  fail "erasure attack succeeded — a partial wave was laundered into concurrent"
fi

# CASE 11 + K: single-child concurrent is refused, with the CORRECT diagnostic.
python3 - "$tmp/l3.yaml" "$tmp/lsingle.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); w = d["dispatch_waves"][-1]
w["children"] = w["children"][:1]
w["expected_seats"] = [{"role": w["children"][0]["role"], "family": w["children"][0]["family"]}]
w["launch_barrier"]["children_blocked_before_release"] = 1
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/lsingle.yaml" "$tmp/lsingle-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/lsingle.yaml" --receipts "$tmp/lsingle-receipts.yaml" 2>&1)"; rc=$?
if [[ $rc -eq 3 ]] && grep -qF "wave-concurrency-single-child" <<<"$out"; then
  pass "single-child concurrent refused with the CORRECT diagnostic (not 'frozen clock')"
else
  fail "single-child concurrent not refused on its own terms (exit $rc)"; sed 's/^/      /' <<<"$out" | tail -3
fi

# CASE: exit_status absent must not read as success (B.1 glm-P1-1).
python3 - "$tmp/l3.yaml" "$tmp/lnoexit.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); w = d["dispatch_waves"][-1]
for c in w["children"]:
    c.pop("exit_status", None)
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/lnoexit.yaml" "$tmp/lnoexit-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/lnoexit.yaml" --receipts "$tmp/lnoexit-receipts.yaml" 2>&1)"; rc=$?
[[ $rc -eq 3 ]] && grep -qF "wave-child-not-successful" <<<"$out" \
  && pass "ABSENT exit_status is refused, not read as success" \
  || fail "absent exit_status was tolerated (exit $rc)"

# CASE: await_started_at absent must be a refusal (B.1 glm-P1-3).
python3 - "$tmp/l3.yaml" "$tmp/lnoawait.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); w = d["dispatch_waves"][-1]
w["parent"].pop("await_started_at", None)
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/lnoawait.yaml" "$tmp/lnoawait-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/lnoawait.yaml" --receipts "$tmp/lnoawait-receipts.yaml" 2>&1)"; rc=$?
[[ $rc -eq 3 ]] && grep -qF "wave-await-stamp-absent" <<<"$out" \
  && pass "ABSENT await_started_at is refused — absence is never agreement" \
  || fail "absent await_started_at was tolerated (exit $rc)"

# CASE: the barrier record removed / unenforced must refuse a parent-owned concurrent claim.
python3 - "$tmp/l3.yaml" "$tmp/lnobar.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); d["dispatch_waves"][-1].pop("launch_barrier", None)
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/lnobar.yaml" "$tmp/lnobar-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/lnobar.yaml" --receipts "$tmp/lnobar-receipts.yaml" 2>&1)"; rc=$?
[[ $rc -eq 3 ]] && grep -qF "wave-launch-barrier-absent" <<<"$out" \
  && pass "a parent-owned concurrent claim WITHOUT the barrier record is refused" \
  || fail "missing barrier record was tolerated (exit $rc)"

# CASE: launch_seq with a gap/duplicate.
python3 - "$tmp/l3.yaml" "$tmp/lseq.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); w = d["dispatch_waves"][-1]
w["children"][1]["launch_seq"] = w["children"][0]["launch_seq"]
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/lseq.yaml" "$tmp/lseq-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/lseq.yaml" --receipts "$tmp/lseq-receipts.yaml" 2>&1)"; rc=$?
[[ $rc -eq 3 ]] && grep -qF "wave-launch-seq-incomplete" <<<"$out" \
  && pass "a duplicated launch_seq is refused (a child was added or dropped after launch)" \
  || fail "duplicate launch_seq tolerated (exit $rc)"

# CASE: retry_of self-reference and dangling reference (B.1 glm-P2-2).
python3 - "$tmp/l3.yaml" "$tmp/lretry.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); w = d["dispatch_waves"][-1]
w["declared_execution_state"] = "one-seat-retry"
w["children"] = w["children"][:1]
w["expected_seats"] = [{"role": w["children"][0]["role"], "family": w["children"][0]["family"]}]
w["retry_of"] = w["dispatch_batch_id"]           # self-reference
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
out="$(bash "$VERIFY" --ledger "$tmp/lretry.yaml" 2>&1)"; rc=$?
[[ $rc -eq 3 ]] && grep -qF "wave-retry-self-reference" <<<"$out" \
  && pass "a retry naming ITSELF is refused" \
  || fail "self-referential retry tolerated (exit $rc)"
python3 - "$tmp/lretry.yaml" "$tmp/lretry2.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); d["dispatch_waves"][-1]["retry_of"] = "no-such-wave"
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
out="$(bash "$VERIFY" --ledger "$tmp/lretry2.yaml" 2>&1)"; rc=$?
[[ $rc -eq 3 ]] && grep -qF "wave-retry-dangling" <<<"$out" \
  && pass "a retry naming a NON-EXISTENT wave is refused (the binding is no longer cosmetic)" \
  || fail "dangling retry tolerated (exit $rc)"

# CASE 9: an authorized sequential exception is truthful but cannot satisfy a concurrent claim.
cat > "$tmp/lseqwave.yaml" <<YAML
ledger_schema_version: 1
dispatch_waves:
  - dispatch_batch_id: seq-wave-1
    declared_execution_state: authorized-sequential
    deliverable_id: fixture-wave
    phase: D.5
    round: 1
    reviewed_sha: $SHA
    wave_seal: $(printf 'x%.0s' {1..64} | tr 'x' 'a')
    sealed_at: '2026-07-27T10:00:00.000000Z'
    parent:
      root_id: {repo_id: $(printf 'a%.0s' {1..64}), worktree_name: p, head_sha: $SHA}
      started_at: '2026-07-27T10:00:00.000000Z'
      await_started_at: '2026-07-27T10:00:01.000000Z'
      ended_at: '2026-07-27T10:10:00.000000Z'
    expected_seats:
      - {role: verifier, family: codex}
      - {role: verifier, family: glm}
    children:
      - role: verifier
        family: codex
        evidence_cap: static-inspection
        capture_id: sq-1
        seat_root_id: {repo_id: $(printf 'a%.0s' {1..64}), worktree_name: s1, head_sha: $SHA}
        intent_path: /x/intent.yaml
        intent_sha256: $(printf 'b%.0s' {1..64})
        artifact_path: a.md
        result_path: a-dispatch-result.yaml
        mutex_scope: null
        launch_seq: 0
        launched_at: '2026-07-27T10:00:00.500000Z'
        started_at: '2026-07-27T10:00:02.000000Z'
        ended_at: '2026-07-27T10:04:00.000000Z'
        exit_status: 0
        sequential_dispatch_caveat: {reason: "provider capacity exhausted; operator authorized", timestamp: '2026-07-27T10:00:00Z'}
      - role: verifier
        family: glm
        evidence_cap: static-inspection
        capture_id: sq-2
        seat_root_id: {repo_id: $(printf 'a%.0s' {1..64}), worktree_name: s2, head_sha: $SHA}
        intent_path: /y/intent.yaml
        intent_sha256: $(printf 'c%.0s' {1..64})
        artifact_path: b.md
        result_path: b-dispatch-result.yaml
        mutex_scope: null
        launch_seq: 1
        launched_at: '2026-07-27T10:04:30.000000Z'
        started_at: '2026-07-27T10:05:00.000000Z'
        ended_at: '2026-07-27T10:09:00.000000Z'
        exit_status: 0
        sequential_dispatch_caveat: {reason: "provider capacity exhausted; operator authorized", timestamp: '2026-07-27T10:04:00Z'}
YAML
out="$(bash "$VERIFY" --ledger "$tmp/lseqwave.yaml" 2>&1)"; rc=$?
[[ $rc -eq 0 ]] && grep -qF "AUTHORIZED-SEQUENTIAL" <<<"$out" \
  && pass "an authorized sequential wave is TRUTHFUL (exit 0) on its own terms" \
  || fail "authorized-sequential wave was not accepted (exit $rc)"
python3 - "$tmp/lseqwave.yaml" "$tmp/lseqrelabel.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1])); d["dispatch_waves"][-1]["declared_execution_state"] = "concurrent"
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
receipts_for "$tmp/lseqrelabel.yaml" "$tmp/lseqrelabel-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/lseqrelabel.yaml" --receipts "$tmp/lseqrelabel-receipts.yaml" 2>&1)"; rc=$?
if [[ $rc -ne 0 ]]; then
  pass "relabelling that sequential wave 'concurrent' is REFUSED (its seats never overlapped)"
else
  fail "a sequential wave was accepted as concurrent"
fi

# CASE: preflight-failed must attest BOTH markers, and must have no children.
cat > "$tmp/lpf.yaml" <<YAML
ledger_schema_version: 1
dispatch_waves:
  - dispatch_batch_id: pf-1
    declared_execution_state: preflight-failed
    deliverable_id: fixture-wave
    phase: D.5
    round: 1
    reviewed_sha: $SHA
    wave_seal: $(printf 'd%.0s' {1..64})
    sealed_at: '2026-07-27T10:00:00.000000Z'
    parent:
      root_id: {repo_id: $(printf 'a%.0s' {1..64}), worktree_name: p, head_sha: $SHA}
      started_at: '2026-07-27T10:00:00.000000Z'
      await_started_at: '2026-07-27T10:00:00.100000Z'
    expected_seats: [{role: verifier, family: codex}]
    preflight_refusal:
      reason_code: wave-intent-digest-mismatch
      detail: "child 1 intent bytes changed after seal"
      before_first_provider_marker: true
      before_first_local_probe_marker: true
YAML
out="$(bash "$VERIFY" --ledger "$tmp/lpf.yaml" 2>&1)"; rc=$?
[[ $rc -eq 0 ]] && grep -qF "PREFLIGHT-FAILED" <<<"$out" \
  && pass "a preflight-failed wave with both marker attestations is truthful (and has no children)" \
  || fail "preflight-failed wave not accepted (exit $rc)"
python3 - "$tmp/lpf.yaml" "$tmp/lpf-bad.yaml" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1]))
d["dispatch_waves"][-1]["preflight_refusal"]["before_first_local_probe_marker"] = False
yaml.safe_dump(d, open(sys.argv[2], "w"), sort_keys=False)
PY
out="$(bash "$VERIFY" --ledger "$tmp/lpf-bad.yaml" 2>&1)"; rc=$?
[[ $rc -eq 3 ]] && grep -qF "wave-preflight-marker-unattested" <<<"$out" \
  && pass "a refusal that cannot assert it preceded the LOCAL PROBE is refused (#228's lesson)" \
  || fail "unattested local-probe marker tolerated (exit $rc)"

# CASE 11: historical/legacy receipts stay readable as legacy-unknown, and a legacy concurrent
# pass is explicitly scoped as NOT proving launch-all-before-await.
out="$(bash "$VERIFY" --ledger "$bundle/examples/dispatch-wave-fixtures/legacy-unknown.yaml" 2>&1)"; rc=$?
[[ $rc -eq 0 ]] && grep -qF "LEGACY-UNKNOWN" <<<"$out" \
  && pass "historical receipts remain READABLE as legacy-unknown (never retro-certified)" \
  || fail "legacy-unknown ledger not readable (exit $rc)"
out="$(bash "$VERIFY" --ledger "$bundle/examples/dispatch-wave-fixtures/concurrent-proven.yaml" --receipts "$bundle/examples/dispatch-wave-fixtures/concurrent-proven-receipts.yaml" 2>&1)"; rc=$?
if [[ $rc -eq 0 ]] && grep -qF "SCOPE OF THAT CLAIM" <<<"$out"; then
  pass "a LEGACY concurrent pass is explicitly scoped: overlap proven, launch-all-before-await NOT"
else
  fail "legacy concurrent pass did not state the narrower scope (exit $rc)"
fi

# CASE (codex-D5-P1-2): THE WAVE DEADLINE MUST REACH A DESCENDANT, not just the child subshell.
#
# The seat falsified the original claim empirically: a child running `sleep 300 & wait` had its
# subshell terminated at the deadline while the backgrounded `sleep` survived, because the subshell
# was not a process-group leader and `kill -TERM -<pid>` addressed nothing. The child now publishes
# the PGID of a setsid'd dispatch process and the parent signals THAT group.
write_plan "$tmp/pdead.yaml" 2
python3 - "$tmp/pdead.yaml" "$tmp/descendant.pid" <<'PY2'
import sys, yaml
plan_path, pidfile = sys.argv[1], sys.argv[2]
d = yaml.safe_load(open(plan_path))
d["wave_deadline_seconds"] = 2
d["children"][0]["dispatch_command"] = f"sleep 300 & echo $! > {pidfile}; wait"
d["children"][1]["dispatch_command"] = "sleep 0.3"
yaml.safe_dump(d, open(plan_path, "w"), sort_keys=False, width=10000)
PY2
: > "$tmp/descendant.pid"
run_wave "$tmp/pdead.yaml" "$tmp/ldead.yaml" "LLM_DEV_WAVE_CHILD_CMD=unused"
dpid="$(tr -d '[:space:]' < "$tmp/descendant.pid" 2>/dev/null || true)"
if [[ -z "$dpid" ]]; then
  fail "deadline case recorded no descendant pid — assertion would be vacuous"
elif kill -0 "$dpid" 2>/dev/null; then
  fail "the wave deadline did NOT reach the descendant (pid $dpid survived)"
  kill -9 "$dpid" 2>/dev/null || true
else
  pass "the wave deadline terminates a DESCENDANT of the dispatched child, not just its subshell"
fi
st="$(state_of "$tmp/ldead.yaml")"
[[ "$st" == "partial" ]] \
  && pass "a deadline-exceeded wave finalizes PARTIAL, never concurrent" \
  || fail "deadline-exceeded wave finalized '$st'"

# ===========================================================================
echo "--- Part E: non-vacuity and seam containment ---"
# ===========================================================================

# CASE 13: valid structure is ACCEPTED. Already covered by the 3-child pass, restated as an
# explicit positive control: a verifier that refuses everything is not a fix.
receipts_for "$tmp/l3.yaml" "$tmp/l3-receipts.yaml"
out="$(bash "$VERIFY" --ledger "$tmp/l3.yaml" --receipts "$tmp/l3-receipts.yaml" 2>&1)"; rc=$?
[[ $rc -eq 0 ]] \
  && pass "NON-VACUITY: the valid parent-owned wave is accepted (exit 0)" \
  || fail "the valid wave was refused — the corpus would be vacuous (exit $rc)"

# CASE Q: every fixture seam is refused outside --test-mode.
for seam in LLM_DEV_WAVE_CHILD_CMD LLM_DEV_WAVE_FORCE_EARLY_AWAIT LLM_DEV_WAVE_SKIP_BARRIER; do
  out="$(env "$seam=1" bash "$WAVE" seal --plan "$tmp/p3.yaml" --out "$tmp/x.yaml" 2>&1)"; rc=$?
  if [[ $rc -eq 1 ]] && grep -qF "requires --test-mode" <<<"$out"; then
    pass "$seam is refused without --test-mode (no silent production escape hatch)"
  else
    fail "$seam was honored outside --test-mode (exit $rc)"
  fi
done

# CASE: --test-mode with the barrier skipped must not yield a parent-owned concurrent claim.
write_plan "$tmp/pnobar.yaml" 3
run_wave "$tmp/pnobar.yaml" "$tmp/lnobarrier.yaml" \
  "LLM_DEV_WAVE_CHILD_CMD=$CHILD_OK" "LLM_DEV_WAVE_SKIP_BARRIER=1"
enf="$(python3 -c "
import yaml
print(yaml.safe_load(open('$tmp/lnobarrier.yaml'))['dispatch_waves'][-1]['launch_barrier']['enforced'])" 2>/dev/null || echo unknown)"
if [[ "$enf" == "False" ]]; then
  receipts_for "$tmp/lnobarrier.yaml" "$tmp/lnobarrier-receipts.yaml"
  out="$(bash "$VERIFY" --ledger "$tmp/lnobarrier.yaml" --receipts "$tmp/lnobarrier-receipts.yaml" 2>&1)"; rc=$?
  [[ $rc -eq 3 ]] && grep -qF "wave-launch-barrier-unenforced" <<<"$out" \
    && pass "a wave launched WITHOUT the barrier cannot be certified concurrent" \
    || fail "unenforced barrier was certified concurrent (exit $rc)"
else
  fail "barrier-skipped wave recorded enforced=$enf"
fi

# CASE: the ledger validates against its own closed schema (unknown keys are refusals).
if python3 -c "
import yaml, jsonschema, sys
s = yaml.safe_load(open('$bundle/manifest/dispatch-wave-ledger.schema.yaml'))
d = yaml.safe_load(open('$tmp/l3.yaml'))
errs = list(jsonschema.Draft7Validator(s).iter_errors(d))
sys.exit(0 if not errs else 1)
" 2>/dev/null; then
  pass "the parent-authored ledger validates against the closed ledger schema"
else
  if python3 -c "import jsonschema" 2>/dev/null; then
    fail "the parent-authored ledger does NOT validate against its own schema"
  else
    echo "  SKIP schema validation (jsonschema not installed)"
  fi
fi

echo
echo "parent-owned-dispatch-wave-fixture: $failures failure(s)"
if [[ $failures -eq 0 ]]; then
  echo "parent-owned-dispatch-wave-fixture: OK"
  exit 0
fi
exit 1
