#!/usr/bin/env bash
# Fixture for dispatch-family-review.sh --timeout (Issue #122, tactical half).
#
# Proves the wrapper-owned watchdog end-to-end, deterministically and locally
# (no live model/provider call):
#   A. A wedged CLI with a SIGTERM-SENSITIVE descendant is process-group-killed;
#      the attempt records exit_code 124 + timed_out + dispatch_timeout_seconds,
#      the process-timeout diagnostic survives, no orphaned grandchild remains.
#   B. A wedged CLI with a SIGTERM-IGNORING descendant is STILL killed (the group
#      SIGKILL reaps it) and the diagnostic is NOT clobbered — the failure class
#      the earlier TERM-only fixture missed (B.1 finding B1).
#   C. A CLI that NATURALLY exits 124 (no wedge) is NOT falsely reported as timed
#      out — timed_out keys on the out-of-band watchdog marker, not exit code 124
#      (B.1 finding B2).
#   D. A supplied-but-empty --timeout (trailing flag) is rejected with exit 64
#      before any provider execution, never a silent unbounded run (B.1 finding B3).
#   E. Signalling the helper (process_timeout.py) itself with SIGTERM reaps its
#      isolated child group rather than orphaning it (B.1 finding P1a).
#   F. The OpenCode/glm capture supervisor honors the wrapper-owned --timeout
#      deadline (not its 3600s default) and records it (B.1 finding P1b).
#   G. A timed-out OpenCode/glm dispatch through the FULL wrapper persists a
#      truthful timed_out + exit-124 result row rather than failing closed with
#      no result file (B.1 R3 finding — the gap Case F alone missed).
#   H. An EPERM from os.killpg is HANDLED at BOTH kill sites rather than escaping
#      as an uncaught PermissionError traceback: the timeout path still returns
#      124, still writes the marker, still attempts the unconditional group
#      SIGKILL, and records a truthful diagnostic naming the failed signal.
#      `os.killpg` is monkeypatched, so the case is non-vacuous and deterministic
#      (the real defect was load-sensitive). Both classifications are pinned:
#      H1 EPERM on a group we own that is still ALIVE -> needs-an-operator note;
#      H2 EPERM on the final SIGKILL after our leader exited -> exhausted-group
#      note (macOS returns EPERM, not ESRCH, for a zombie-only group).
#   I. Positive control for the A/E survivor sentinel: a descendant that setsid()s
#      out of the process group genuinely outlives the group TERM+KILL and IS
#      still reported. Keeps A/E load-bearing rather than merely quiet — see the
#      survivor-probe block below for why the old sentinel produced false
#      `survivor=YES` reports under load.

set -uo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/dispatch-family-review.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
failures=0

if ! command -v python3 >/dev/null 2>&1; then
  echo "dispatch-timeout-fixture: SKIP (python3 missing)"
  exit 0
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "dispatch-timeout-fixture: SKIP (python3 pyyaml missing)"
  exit 0
fi

# ---- Provable survivor probe (cases A, E and the I positive control) ----
# Cases A/E assert that no descendant outlives the process-group kill. The old
# sentinel could not prove that, and reported survivors that did not exist: with
# `( sleep N; write sentinel ) &`, bash 3.2 has its foreground `sleep` killed by
# the group SIGTERM, treats the command as COMPLETED, and runs the NEXT command in
# the list — a builtin needing no fork — before honouring its own deferred
# terminating signal. Measured: the sentinel appeared +0.001s after the group
# SIGTERM (a real survivor of `sleep 4` needs +3.2s) while `ps` showed the group
# already reduced from 4 members to only the helper's own zombie leader. That is a
# false `survivor=YES`, and it is what made cases A and E flake under load.
#
# This probe closes it two independent ways:
#   1. It is a SINGLE exec'd python3 process, not a shell, so there is no "next
#      command" for a deferred signal to let slip through.
#   2. The write is gated on MONOTONIC elapsed time inside that process, so even a
#      short-circuited sleep cannot satisfy it.
# It stays load-BEARING: a descendant that really outlives the kill still writes.
# With LLM_DEV_FIXTURE_SURVIVOR_ESCAPE=1 the probe calls setsid() and leaves the
# process group, becoming a genuine survivor the group kill cannot reach — that is
# the positive control (case I) and the non-vacuity switch for cases A/E.
probe="$tmp/survivor-probe.py"
cat >"$probe" <<'PY'
import os
import sys
import time

if os.environ.get("LLM_DEV_FIXTURE_SURVIVOR_ESCAPE") == "1":
    os.setsid()  # leave the child's process group: a REAL survivor

seconds = float(sys.argv[1])
sentinel = sys.argv[2]
start = time.monotonic()
time.sleep(seconds)
elapsed = time.monotonic() - start
# Only a process that actually lived out its sleep may claim survival.
if elapsed >= seconds - 0.25:
    with open(sentinel, "a", encoding="utf-8") as fh:
        fh.write("survivor after %.3fs\n" % elapsed)
PY

# Build a throwaway adopter repo (intent + prompt + a fake `claude` whose real
# dispatch body is $1). The probe surfaces (--version/--help) always return fast
# so the wrapper resolves version + model normally.
make_repo() {
  local repo="$1" body="$2"
  mkdir -p "$repo/review-board/.prompts" "$repo/bin"
  printf 'Write a timeout fixture verdict.\n' > "$repo/review-board/.prompts/p.md"
  cat > "$repo/review-board/to-dispatch-intent.yaml" <<'YAML'
authoring_session_family: codex
artifact_root: review-board
dispatches:
  - dispatch_id: to-claude-peer
    family: claude
    role: peer
    review_mode: phase-b-spec-review
    expected_provider: claude
    expected_cli: claude
    expected_model: auto
    expected_artifact: review-board/to-claude-peer.md
    prompt_path: review-board/.prompts/p.md
    evidence_cap: static-inspection
    dispatch_method: external-cli
    scope: Timeout fixture.
    status: pending
YAML
  {
    printf '%s\n' '#!/usr/bin/env bash'
    printf '%s\n' 'case "${1:-}" in'
    printf '%s\n' '  --version) echo "claude fake 1.0"; exit 0 ;;'
    printf '%s\n' "  --help) echo \"'opus'\"; echo \"'sonnet'\"; exit 0 ;;"
    printf '%s\n' 'esac'
    printf '%s\n' "$body"
  } > "$repo/bin/claude"
  chmod +x "$repo/bin/claude"
}

# Run one dispatch against the fake CLI. Extra args (e.g. --timeout 1s) follow.
run_dispatch() {
  local repo="$1" marker="$2"; shift 2
  ( cd "$repo" && LLM_DEV_TIMEOUT_MARKER="$marker" bash "$script" \
      --family claude --lens peer --prompt-file "$repo/review-board/.prompts/p.md" \
      --model auto --dispatch-id to-claude-peer \
      --artifact-path review-board/to-claude-peer.md \
      --intent-file "$repo/review-board/to-dispatch-intent.yaml" \
      --result-file "$repo/review-board/to-dispatch-result.yaml" \
      --artifact-root review-board --adopter-root "$repo" \
      --cli-binary "$repo/bin/claude" --test-mode "$@" )
}

# ---- Case A: SIGTERM-sensitive descendant — killed; truthful timeout report ----
repoA="$tmp/A"
# Background SIMPLE command: bash fork+execs the probe directly, so the group
# contains no shell that could write the sentinel on a deferred signal.
make_repo "$repoA" "python3 '$probe' 3 \"\$LLM_DEV_TIMEOUT_MARKER\" &
sleep 30"
markerA="$tmp/A.marker"
set +e; run_dispatch "$repoA" "$markerA" --timeout 1s > "$tmp/A.out" 2>&1; rcA=$?; set -e
sleep 4
if [[ "$rcA" -eq 1 ]]; then echo "  PASS A wrapper rc=1 on timed-out failed dispatch"; else echo "  FAIL A wrapper rc=$rcA (want 1)"; cat "$tmp/A.out"; failures=$((failures+1)); fi
if [[ ! -e "$markerA" ]]; then echo "  PASS A no orphaned grandchild (process group killed)"; else echo "  FAIL A grandchild survived"; failures=$((failures+1)); fi
if python3 - "$repoA/review-board/to-dispatch-result.yaml" <<'PY'
import sys, yaml
r=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[{}])[0]
import pathlib
ok = r.get("exit_code")==124 and r.get("timed_out") is True and r.get("dispatch_timeout_seconds")==1.0
sp=r.get("stderr_path")
diag = sp and "process-timeout" in (pathlib.Path(sys.argv[1]).parent.parent/sp).read_text(errors="replace")
sys.exit(0 if (ok and diag) else 1)
PY
then echo "  PASS A exit_code 124 + timed_out + dispatch_timeout_seconds + surviving diagnostic"; else echo "  FAIL A result/diagnostic assertions"; failures=$((failures+1)); fi

# ---- Case B (B.1 finding B1): SIGTERM-IGNORING descendant — still SIGKILLed ----
repoB="$tmp/B"
make_repo "$repoB" '( trap "" TERM; sleep 6; printf "grandchild survived\n" >> "$LLM_DEV_TIMEOUT_MARKER"; printf "CLOBBER\n" >&2 ) &
sleep 30'
markerB="$tmp/B.marker"
set +e; run_dispatch "$repoB" "$markerB" --timeout 1s > "$tmp/B.out" 2>&1; rcB=$?; set -e
sleep 7
if [[ "$rcB" -eq 1 ]]; then echo "  PASS B wrapper rc=1 on timed-out failed dispatch"; else echo "  FAIL B wrapper rc=$rcB (want 1)"; cat "$tmp/B.out"; failures=$((failures+1)); fi
if [[ ! -e "$markerB" ]]; then echo "  PASS B SIGTERM-ignoring descendant was SIGKILLed (no survival)"; else echo "  FAIL B SIGTERM-ignoring descendant survived the group kill"; failures=$((failures+1)); fi
if python3 - "$repoB/review-board/to-dispatch-result.yaml" <<'PY'
import sys, yaml, pathlib
r=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[{}])[0]
sp=r.get("stderr_path")
txt=(pathlib.Path(sys.argv[1]).parent.parent/sp).read_text(errors="replace") if sp else ""
sys.exit(0 if (r.get("timed_out") is True and "process-timeout" in txt and "CLOBBER" not in txt) else 1)
PY
then echo "  PASS B timed_out true + diagnostic intact (not clobbered)"; else echo "  FAIL B timed_out/diagnostic-clobber assertions"; failures=$((failures+1)); fi

# ---- Case C (B.1 finding B2): natural exit 124 is NOT a timeout ----
repoC="$tmp/C"
make_repo "$repoC" 'exit 124'
markerC="$tmp/C.marker"
set +e; run_dispatch "$repoC" "$markerC" --timeout 30s > "$tmp/C.out" 2>&1; rcC=$?; set -e
if [[ "$rcC" -eq 1 ]]; then echo "  PASS C wrapper rc=1 on natural provider exit 124"; else echo "  FAIL C wrapper rc=$rcC (want 1)"; cat "$tmp/C.out"; failures=$((failures+1)); fi
if python3 - "$repoC/review-board/to-dispatch-result.yaml" <<'PY'
import sys, yaml, pathlib
r=(yaml.safe_load(open(sys.argv[1]))or{}).get("results",[{}])[0]
sp=r.get("stderr_path")
txt=(pathlib.Path(sys.argv[1]).parent.parent/sp).read_text(errors="replace") if sp and (pathlib.Path(sys.argv[1]).parent.parent/sp).exists() else ""
# exit_code is the provider's own 124; but this was NOT a watchdog timeout:
ok = r.get("exit_code")==124 and r.get("timed_out") is not True and "process-timeout" not in txt \
     and r.get("dispatch_timeout_seconds")==30.0
sys.exit(0 if ok else 1)
PY
then echo "  PASS C provider exit 124 recorded but NOT falsely marked timed_out"; else echo "  FAIL C natural exit 124 misreported as timeout"; failures=$((failures+1)); fi

# ---- Case D (B.1 finding B3): supplied-but-empty --timeout is exit 64 ----
repoD="$tmp/D"
make_repo "$repoD" 'exit 0'
markerD="$tmp/D.marker"
set +e; run_dispatch "$repoD" "$markerD" --timeout > "$tmp/D.out" 2>&1; rcD=$?; set -e
if [[ "$rcD" -eq 64 ]] && grep -q 'requires a duration' "$tmp/D.out"; then
  echo "  PASS D trailing --timeout without a value fails fast with exit 64"
else
  echo "  FAIL D trailing --timeout gave rc=$rcD (want 64) / missing diagnostic"; cat "$tmp/D.out"; failures=$((failures+1))
fi

# ---- Case E (B.1 finding P1a): signalling the helper reaps its child group ----
# Sending SIGTERM to process_timeout.py must not orphan the isolated child: the
# helper terminates + reaps the child's process group, then exits 128+SIGTERM.
pt="$bundle/scripts/_lib/process_timeout.py"
surv_e="$tmp/E.surv"
mk_e="$tmp/E.marker"
cat >"$tmp/E.child.sh" <<SH
#!/usr/bin/env bash
python3 '$probe' 6 '$surv_e' &
sleep 60
SH
chmod +x "$tmp/E.child.sh"
# Long deadline so the DEADLINE never fires — this exercises helper-signal reaping.
# `set +e`: the helper is killed by a signal, so `wait` returns 143 by design;
# under the errexit left on by the earlier cases that would abort the fixture.
set +e
python3 "$pt" --timeout-seconds 120 --stdout "$tmp/E.out" --stderr "$tmp/E.err" --marker "$mk_e" -- "$tmp/E.child.sh" &
pt_pid=$!
sleep 1
kill -TERM "$pt_pid" 2>/dev/null
wait "$pt_pid" 2>/dev/null; rcE=$?
set -e
sleep 7
if [[ "$rcE" -eq 143 && ! -e "$surv_e" && ! -e "$mk_e" ]]; then
  echo "  PASS E helper SIGTERM reaps the child group (no orphan; no false timeout marker)"
else
  echo "  FAIL E helper-signal: rc=$rcE (want 143) survivor=$([ -e "$surv_e" ] && echo YES || echo no) marker=$([ -e "$mk_e" ] && echo YES || echo no)"
  failures=$((failures+1))
fi

# ---- Case F (B.1 finding P1b): OpenCode capture supervisor honors --timeout ----
# The OpenCode/glm route bounds a wedged child via the capture supervisor's own
# deadline. Exercise it directly: a --timeout 2 run against a 30s wedge must end
# in ~grace, not 3600s, and record the deadline diagnostic the wrapper keys
# timed_out on.
cap="$bundle/scripts/_lib/opencode_capture.py"
cr="$(python3 "$cap" create-root 2>/dev/null)"
root_f="$(printf '%s' "$cr" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("root",""))' 2>/dev/null)"
sentinel_f="$(printf '%s' "$cr" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("sentinel",""))' 2>/dev/null)"
nonce_f="$(python3 -c 'import secrets; print(secrets.token_hex(16))')"
if [[ -n "$root_f" ]]; then
  # `set +e`: the wedged capture is killed at the deadline, so `run` exits
  # non-zero by design — do not let the earlier cases' errexit abort here.
  set +e
  python3 "$cap" run --root "$root_f" --sentinel "$sentinel_f" --nonce "$nonce_f" \
    --cwd "$tmp" --stdout-dest "$tmp/F.out" --stderr-dest "$tmp/F.err" \
    --timeout 2 -- /bin/sh -c 'sleep 30' > "$tmp/F.status" 2>/dev/null
  python3 "$cap" cleanup --root "$root_f" >/dev/null 2>&1
  set -e
  if python3 -c 'import json,sys; d=json.load(open(sys.argv[1])) or {}; sys.exit(0 if any("before the deadline" in str(x) for x in (d.get("diagnostics") or [])) else 1)' "$tmp/F.status" 2>/dev/null; then
    echo "  PASS F OpenCode capture supervisor enforces --timeout (deadline diagnostic recorded)"
  else
    echo "  FAIL F OpenCode capture supervisor did not record a --timeout deadline"; cat "$tmp/F.status" 2>/dev/null | head -3; failures=$((failures+1))
  fi
else
  echo "  SKIP F could not create an OpenCode runtime root"
fi

# ---- Case G (B.1 R3 finding): a timed-out OpenCode/glm dispatch persists a result ----
# Full-wrapper path (Case F tested the supervisor helper directly and missed
# this): a wedged advisory-glm/opencode dispatch under --timeout must WRITE a
# result row with timed_out: true + exit 124, not fail closed with no result.
repoG="$tmp/G"
mkdir -p "$repoG/review-board/.prompts" "$tmp/Gbin"
printf 'Review.\n' > "$repoG/review-board/.prompts/p.md"
cat > "$repoG/review-board/g-dispatch-intent.yaml" <<'YAML'
manifest_version: "1.13.0"
authoring_session_family: codex
meta_orchestrator_family: codex
deliverable_author_family: codex
artifact_root: review-board
# post-board P1-A: Case G is a REVIEW dispatch (it declares --phase), and the
# #228 gate now binds the governing manifest to the dispatched deliverable, so
# the intent must declare one. Matches examples/cb-gate-manifests/gtimeout.yaml.
deliverable_id: gtimeout
dispatches:
  - dispatch_id: g-glm-peer
    family: glm
    role: peer
    review_mode: focused-adversarial
    expected_provider: glm
    expected_cli: opencode
    expected_model: glm-5.2
    expected_artifact: review-board/g-glm-peer.md
    prompt_path: review-board/.prompts/p.md
    evidence_cap: static-inspection
    dispatch_method: external-cli
    advisory_only: true
    advisory_mode: route
    advisory_reason: fixture pins opencode timeout result persistence
    serving_provider: zai
    wire_protocol: openai-compatible
    evidence_trust_tier: self-asserted-router
    opencode_provider_id: zai
    opencode_model_ref: zai/glm-5.2
    opencode_base_url_env: OPENCODE_BASE_URL
    opencode_api_key_env: OPENCODE_API_KEY
    endpoint_origin_label: zai
    status: pending
YAML
cat > "$tmp/Gbin/opencode" <<'SH'
#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "opencode 1.18.3"; exit 0 ;;
esac
sleep 60
SH
chmod +x "$tmp/Gbin/opencode"
set +e
( cd "$repoG" && OPENCODE_BASE_URL="https://example.invalid" OPENCODE_API_KEY="dummy" \
  bash "$script" \
    --family glm --lens peer --phase B.1 --round 1 \
    --prompt-file "$repoG/review-board/.prompts/p.md" --model glm-5.2 \
    --dispatch-id g-glm-peer --artifact-path review-board/g-glm-peer.md \
    --intent-file "$repoG/review-board/g-dispatch-intent.yaml" \
    --result-file "$repoG/review-board/g-dispatch-result.yaml" \
    --artifact-root review-board --adopter-root "$repoG" \
    --circuit-breaker-manifest "$bundle/examples/cb-gate-manifests/gtimeout.yaml" \
    --expected-cli opencode --cli-binary "$tmp/Gbin/opencode" --test-mode \
    --timeout 1s ) > "$tmp/G.out" 2>&1
set -e
if [[ -f "$repoG/review-board/g-dispatch-result.yaml" ]] && python3 - "$repoG/review-board/g-dispatch-result.yaml" <<'PY'
import sys, yaml
rows = (yaml.safe_load(open(sys.argv[1], encoding="utf-8")) or {}).get("results", [])
r = next((x for x in rows if x.get("dispatch_id") == "g-glm-peer"), {})
sys.exit(0 if (r.get("timed_out") is True and r.get("exit_code") == 124
               and r.get("dispatch_timeout_seconds") == 1.0) else 1)
PY
then
  echo "  PASS G timed-out OpenCode/glm dispatch persists timed_out + exit 124 result"
else
  echo "  FAIL G opencode timeout did not persist a truthful timed_out result"; tail -4 "$tmp/G.out" 2>/dev/null; failures=$((failures+1))
fi

# ---- Case H: os.killpg EPERM is handled at BOTH kill sites ----
# The shipped watchdog caught only ProcessLookupError, so an EPERM from killpg
# escaped as an uncaught PermissionError: the SIGKILL never landed and the helper
# died with a traceback. macOS raises EPERM both for a process group with no
# signalable member left (a zombie-only group -- NOT ESRCH) and for a group id
# recycled by a foreign owner, which made the crash load-sensitive. Inject the
# errno directly so the regression is deterministic rather than load-dependent.
cat >"$tmp/H.inject.py" <<'PY'
"""Run process_timeout.main() with os.killpg forced to fail with EPERM.

argv: <mode: all|kill-only> <path to process_timeout.py> [helper args...]
  all       -> every killpg raises EPERM (the group is alive and ours, so the
               handler must classify it as needing an operator)
  kill-only -> the SIGTERM is real, only the final SIGKILL raises EPERM (our
               leader has exited by then: the exhausted-group classification)
Prints the signals the helper actually ATTEMPTED, so the case also proves the
unconditional group SIGKILL is still reached when the SIGTERM site saw EPERM.
"""
import importlib.util
import os
import signal
import sys

mode, pt_path, argv = sys.argv[1], sys.argv[2], sys.argv[3:]
spec = importlib.util.spec_from_file_location("pt_under_test", pt_path)
pt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pt)

real_killpg = os.killpg
attempted = []


def fake_killpg(pgid, sig):
    attempted.append("SIGKILL" if sig == signal.SIGKILL else "SIGTERM")
    if mode == "all" or sig == signal.SIGKILL:
        raise PermissionError(1, "Operation not permitted")
    return real_killpg(pgid, sig)


os.killpg = fake_killpg
try:
    rc = pt.main(argv)
finally:
    # Never leak the injected-EPERM child: the blocked kills mean it may still be
    # running, and a stray `sleep` would trip other suites' orphan detectors.
    os.killpg = real_killpg
    child = getattr(pt, "_child_proc", None)
    if child is not None:
        try:
            real_killpg(os.getpgid(child.pid), signal.SIGKILL)
        except OSError:
            pass
        try:
            child.wait(timeout=5)
        except Exception:
            pass
print("attempted=" + ",".join(attempted))
raise SystemExit(rc)
PY
# The child is `sleep` EXEC'd directly, with no wrapping shell: in H1 both kills
# are blocked, so the child necessarily outlives them holding the inherited
# stderr descriptor, and a shell would then clobber the diagnostic with its own
# "Killed: 9" job message from offset 0 (B.1 finding B1's clobber class, observed
# while building this case). A single-process group keeps H about EPERM alone.
# $1 label  $2 mode  $3 signal named in the expected note  $4 note substring
h_case() {
  local label="$1" mode="$2" signame="$3" want_note="$4"
  local err="$tmp/H$label.err" mk="$tmp/H$label.mk"
  local injout="$tmp/H$label.injout" injerr="$tmp/H$label.injerr"
  set +e
  python3 "$tmp/H.inject.py" "$mode" "$pt" \
    --timeout-seconds 1 --stdout "$tmp/H$label.out" --stderr "$err" --marker "$mk" \
    -- /bin/sleep 8 > "$injout" 2>"$injerr"
  local rc=$?
  set -e
  local ok=1 why=""
  [[ "$rc" -eq 124 ]] || { ok=0; why="$why rc=$rc(want 124)"; }
  [[ -e "$mk" ]] || { ok=0; why="$why no-timeout-marker"; }
  grep -q 'process-timeout: deadline exceeded' "$err" || { ok=0; why="$why no-base-diagnostic"; }
  grep -q "killpg($signame)" "$err" || { ok=0; why="$why no-EPERM-note-for-$signame"; }
  grep -q "$want_note" "$err" || { ok=0; why="$why wrong-EPERM-classification"; }
  grep -q 'attempted=SIGTERM,SIGKILL' "$injout" || {
    ok=0; why="$why attempted=$(sed -n 's/^attempted=//p' "$injout")(want SIGTERM,SIGKILL)"; }
  if grep -qE 'Traceback \(most recent call last\)|PermissionError' "$injerr"; then
    ok=0; why="$why uncaught-PermissionError-traceback"
  fi
  if [[ "$ok" -eq 1 ]]; then
    echo "  PASS H$label injected killpg EPERM ($signame) handled: exit 124 + marker + truthful diagnostic, no traceback"
  else
    echo "  FAIL H$label injected killpg EPERM ($signame):$why"
    head -5 "$injerr" 2>/dev/null
    failures=$((failures+1))
  fi
}

# H1: group alive and ours, every killpg EPERMs -> operator-visible note, and the
# unconditional SIGKILL is STILL attempted after the SIGTERM site saw EPERM (B1).
h_case 1 all SIGTERM 'genuine permission failure'
# H2: real SIGTERM, then EPERM on the final SIGKILL once our leader has exited
# -> the benign exhausted-group classification, still recorded (never swallowed).
h_case 2 kill-only SIGKILL 'no signalable member left'

# ---- Case I: positive control — the A/E survivor sentinel still FIRES ----
# Cases A and E assert "no descendant outlived the group kill". That assertion is
# only load-bearing if the sentinel can still be written when one genuinely does,
# so prove it with the very same probe: LLM_DEV_FIXTURE_SURVIVOR_ESCAPE=1 makes it
# setsid() out of the child's process group before sleeping, so neither the group
# SIGTERM nor the group SIGKILL can reach it. The sentinel MUST appear. If this
# case ever fails, the hardened sentinel has gone blind and A/E are vacuous.
surv_i="$tmp/I.surv"
cat >"$tmp/I.child.sh" <<SH
#!/usr/bin/env bash
python3 '$probe' 2 '$surv_i' &
sleep 30
SH
chmod +x "$tmp/I.child.sh"
set +e
LLM_DEV_FIXTURE_SURVIVOR_ESCAPE=1 python3 "$pt" --timeout-seconds 1 \
  --stdout "$tmp/I.out" --stderr "$tmp/I.err" --marker "$tmp/I.marker" \
  -- "$tmp/I.child.sh" >/dev/null 2>&1
rcI=$?
set -e
sleep 4   # the escaped probe writes at ~2s, then exits on its own (nothing leaks)
if [[ "$rcI" -eq 124 && -e "$surv_i" ]]; then
  echo "  PASS I positive control: setsid-escaped descendant IS still detected ($(tr -d '\n' < "$surv_i"))"
else
  echo "  FAIL I positive control: a real escaped survivor was NOT detected (rc=$rcI want 124, sentinel=$([ -e "$surv_i" ] && echo present || echo MISSING)); cases A/E are vacuous"
  failures=$((failures+1))
fi

if [[ "$failures" -ne 0 ]]; then
  echo "dispatch-timeout-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "dispatch-timeout-fixture: PASS"
