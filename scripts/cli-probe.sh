#!/usr/bin/env bash
# cli-probe.sh — v1.10.0
#
# Probe the worker-CLI binaries (claude, codex, agy) at 0-setup and
# emit a verified Category-4 stanza suitable for `tokens.local.md`.
# This replaces the pattern of inlining stale flag text into handoffs
# (D3 FL#2, D4 FL#1, D5+D6 FL-CLI, D7 FL-CLI-1/-2/-opus-4-7/-claude-flags —
# 4 drift events across 3 consecutive deliverables).
#
# v1.10.0 additions (Slice 1 of v1-10-0-antigravity-cli-migration):
#   - Probe the `agy` (Antigravity) execution-CLI substrate for
#     Gemini-family work. AGY is NOT a new review family — it is
#     recorded as `family: gemini`, `execution_cli: agy`. The probe
#     emits a row inside the family table and an additional AGY
#     health-detail block reporting binary presence, `--print` /
#     `--print-timeout` flag support, observable auth state, and the
#     kill-switch token name. AGY is the supported Google-family
#     execution CLI; direct Gemini CLI dispatch is retired.
#
# Issue #198 status: AGY health distinguishes flag drift, true auth
# failure, unobservable auth status, sandbox filesystem denial, and
# local listener denial. The retired Gemini CLI fallback path remains
# closed; `execution_cli_fallback.allowed=true` is not accepted.
#
# Usage:
#   bash scripts/cli-probe.sh                 # write stanza to stdout
#   bash scripts/cli-probe.sh --output FILE   # append stanza to FILE
#   bash scripts/cli-probe.sh --manifest FILE # enforce R-27 version signatures
#   bash scripts/cli-probe.sh --intent FILE   # warn on post-cutoff legacy Gemini paths
#
# Exit codes:
#   0 — all probed families produced a row with canonical flags
#       confirmed. AGY auth that is merely unobservable because no stable
#       status command is advertised remains non-fatal.
#   1 — at least one family's binary missing; report still emitted
#       with notes.
#   2 — at least one canonical flag absent in the installed CLI's
#       --help (invocation likely drifted upstream; adopter must
#       re-derive).
#
# The script is deliberately adopter-friendly: missing binaries do not hard
# fail (exit 1, not 2) so adopters with only a subset of families still get
# a usable stanza. Canonical-flag drift fails louder (exit 2) because that
# is the failure mode that silently breaks dispatch.

set -u

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/_lib/agy-health.sh
source "$script_dir/_lib/agy-health.sh"

output=""
manifest_file=""
intent_file=""
effective_date=""
exit_code=0

# Per-family health state, tracked across the family loop so the
# combined Google-family resolution check after the probes can
# distinguish AGY health-class halts from ordinary partial / drift
# outcomes.
agy_status="unknown"
agy_print_file_reference_status="UNKNOWN"
gemini_status="unknown"
opencode_status="unknown"

# ---------------------------------------------------------------------
# Portable hard timeout for live CLI probes (#109)
#
# Every live probe in this script shells out to an external agent CLI
# (`claude`/`codex` `--version`/`--help`, `agy --help`, optional
# advertised `agy auth status`, `opencode run --help`). When an agent's auth is
# broken/unobservable or the binary wedges, those calls can hang
# *forever* — #109 observed 8-hour-stuck verify-all.sh runs because
# `agy auth status` (formerly unbounded, ~L557) never returned.
#
# A liveness probe must be bounded. `run_with_timeout <secs> <cmd...>`
# enforces a hard wall-clock limit and exits non-zero (124, GNU-timeout
# convention) when the limit is hit. A timed-out probe therefore lands
# on the same non-zero / failure branch the code already uses for a
# classifiable probe. A missing `--help` flag stays MISSING/UNKNOWN;
# a startup denial is classified from captured streams rather than
# being relabeled as auth.
#
# Timeout source order (PRIMARY hardened path first):
#   1. `perl` process-group SUPERVISOR (the PRIMARY hardened path). It is
#      the only source that does a hard non-catchable KILL on the deadline
#      AND reaps the whole process group, so a TERM-ignoring child or an
#      orphan descendant holding the captured `$(...)` pipe cannot outlive
#      the timeout (the #109 / 4th-reviewer hang classes). `perl` ships on
#      every macOS and essentially every Linux dev host, so this is what
#      runs almost everywhere.
#   2. GNU `timeout` / `gtimeout` — FALLBACK only when `perl` is absent.
#      Invoked with `-k <grace> -s TERM` so a TERM-ignoring direct child is
#      still hard-killed. Residual (documented at the call site): GNU
#      `timeout` signals only its DIRECT child, not the process group, so an
#      orphan descendant that inherited the capture pipe can still survive.
#      This branch is therefore STRICTLY INFERIOR to the perl supervisor and
#      is taken only on the rare perl-absent host.
#   3. If even `perl` AND GNU `timeout`/`gtimeout` are absent, degrade to
#      running the command unbounded rather than failing the probe —
#      the pre-#109 behavior — but warn once on stderr.
#
# The earlier ordering preferred GNU `timeout`/`gtimeout` over `perl`. A
# 4th reviewer (reproduced in Debian/coreutils Docker) showed that put the
# UNHARDENED GNU branch in front on every host that ships GNU `timeout`
# (Debian/Docker, macOS + coreutils): `timeout` without `-k` does NOT
# hard-kill a child that ignores TERM and does not clean up orphan
# descendants, so the hardened perl supervisor was bypassed exactly where
# it was needed. The order is now perl-first.
#
# Probe timeout default is short (a *liveness* check, not a dispatch).
# Overridable via LLM_DEV_PROBE_TIMEOUT (seconds). This is distinct
# from LLM_DEV_AGY_TIMEOUT, which is the 10m *dispatch* timeout.
# ---------------------------------------------------------------------
PROBE_TIMEOUT_SECS="${LLM_DEV_PROBE_TIMEOUT:-10}"
if ! [[ "$PROBE_TIMEOUT_SECS" =~ ^[0-9]+$ ]] || [[ "$PROBE_TIMEOUT_SECS" -le 0 ]]; then
  echo "cli-probe: invalid LLM_DEV_PROBE_TIMEOUT '$PROBE_TIMEOUT_SECS' (expected positive integer seconds); using 10" >&2
  PROBE_TIMEOUT_SECS=10
fi

# Selection: perl supervisor FIRST (the primary HARDENED path — hard KILL on
# the deadline + whole-process-group reap), then GNU `timeout`/`gtimeout`
# as a perl-absent fallback (hardened with `-k`, and additionally wrapped in a
# `setsid` process-group supervisor when `setsid` is present — see below — so
# the fallback also reaps the whole group; only when BOTH perl and setsid are
# absent does it degrade to group-blind direct-child mode), then unbounded as a
# last resort. See the order rationale above.
_PROBE_TIMEOUT_KIND=""
if command -v perl >/dev/null 2>&1; then
  _PROBE_TIMEOUT_KIND="perl"
elif command -v timeout >/dev/null 2>&1; then
  _PROBE_TIMEOUT_KIND="timeout"
elif command -v gtimeout >/dev/null 2>&1; then
  _PROBE_TIMEOUT_KIND="gtimeout"
else
  _PROBE_TIMEOUT_KIND="none"
  echo "cli-probe: WARN: no 'perl'/'timeout'/'gtimeout' available — live CLI probes run UNBOUNDED (a wedged agent CLI can hang this probe; install perl or GNU coreutils)" >&2
fi
# Perl is the recommended prerequisite: it is the only fully-hardened timeout
# path (hard KILL on the deadline + whole-process-group reap). If we fell back
# to GNU timeout (perl absent), make the residual VISIBLE at runtime: GNU
# timeout is hardened with `-k` for a hard kill of a TERM-ignoring DIRECT child,
# but it signals only that child, not its process group, so an orphan descendant
# holding a captured `$(...)` pipe could still survive (the #109 defect class).
# RP-4 (Wave 2) scope-add — process-GROUP kill for the GNU-timeout fallback.
# `setsid`, when present, lets the fallback run the child as a new
# process-group LEADER (pgid == the leader's pid) so we can signal the WHOLE
# group — TERM -> grace -> non-catchable KILL — and reap an orphan descendant
# that inherited the captured `$(...)` pipe (the #109 D2-CODEX-U3-1 orphan-pipe
# class → 8h hangs). This closes the group-blind residual on perl-absent hosts
# that ALSO have `setsid` (Linux/coreutils, util-linux; modern macOS ships it).
# Only when BOTH perl AND setsid are absent do we degrade to the group-blind
# `-k` direct-child behavior, and we say so at runtime.
_PROBE_HAS_SETSID=""
if command -v setsid >/dev/null 2>&1; then
  _PROBE_HAS_SETSID="1"
fi
if [[ "$_PROBE_TIMEOUT_KIND" == "timeout" || "$_PROBE_TIMEOUT_KIND" == "gtimeout" ]]; then
  if [[ -n "$_PROBE_HAS_SETSID" ]]; then
    echo "cli-probe: NOTE: 'perl' not found — using the GNU '$_PROBE_TIMEOUT_KIND' fallback with a 'setsid' process-group supervisor (TERM -> grace -> KILL of the whole group), so an orphan descendant holding a captured pipe is reaped. Install perl for the primary supervisor." >&2
  else
    echo "cli-probe: NOTE: 'perl' not found AND 'setsid' not found — using the GNU '$_PROBE_TIMEOUT_KIND' fallback in DIRECT-CHILD mode. It hard-kills a TERM-ignoring direct child (via -k) but is process-group-BLIND, so an orphan descendant could survive. Install perl or setsid for a fully-hardened supervisor (#109 should-fix for perl-absent hosts)." >&2
  fi
fi

# run_with_timeout <seconds> <cmd> [args...]
# Returns the command's exit status, or 124 if the hard timeout fired.
run_with_timeout() {
  local _secs="$1"; shift
  case "$_PROBE_TIMEOUT_KIND" in
    perl)
      # PRIMARY hardened path: a hard-timeout *supervisor* via perl. perl
      # ships on every macOS and essentially every Linux dev host, and it
      # is the ONLY source here that does a non-catchable KILL on the
      # deadline AND reaps the whole process group — so it is preferred
      # over GNU `timeout`/`gtimeout` (which is group-blind; see below).
      #
      # Design (why a supervisor, not `alarm; exec`):
      #   We fork a child into ITS OWN process group (setpgrp(0,0), so the
      #   child's pgid == the child's pid) and exec the real command there.
      #   The perl PARENT never exec's — it stays alive as the supervisor,
      #   owning the timer and the process group. Crucially the parent
      #   reaps the WHOLE GROUP, not just the immediate child.
      #
      # The #109 D2-CODEX-U3-1 blocker this fixes:
      #   The prior helper waitpid()'d the immediate child and, on its
      #   normal exit, cancelled the alarm and exited. But a CLI's
      #   `--help`/`--version` can fork an orphan descendant (e.g. a
      #   backgrounded helper) that INHERITS the caller's `$(...)` capture
      #   pipe (fds 1/2). The immediate child exiting does NOT close that
      #   pipe — the orphan keeps the write end open, so the caller's
      #   command substitution never sees EOF and HANGS, even though the
      #   probe's immediate child returned. Bounding only the immediate
      #   child is therefore not enough.
      #
      # The fix — the supervisor kills the ENTIRE process group on BOTH
      # paths so no descendant can outlive the timeout holding the pipe:
      #   * Timeout path: SIGALRM fires in the parent (handler survives
      #     because the parent never exec'd). The handler only SETS a flag;
      #     the parent waits on the immediate child with a NON-BLOCKING
      #     poll loop (waitpid WNOHANG + a short sleep) bounded by that
      #     flag. This is load-bearing and the fix for the 4th-reviewer P1:
      #     a BLOCKING `waitpid($pid, 0)` is NOT a hard timeout — if the
      #     immediate child catches/ignores TERM (`trap "" TERM`), TERMing
      #     the group never makes it exit, so a blocking wait never returns
      #     and the KILL escalation is never reached → indefinite hang (the
      #     exact #109 class). The poll loop instead ALWAYS observes the
      #     deadline and falls through to `$reap_group`, which escalates
      #     TERM -> ~2s grace -> non-catchable KILL -> reap, then we exit
      #     124 (GNU `timeout` convention). The KILL therefore fires on the
      #     wall-clock deadline regardless of how the child handles TERM.
      #   * Normal-exit path: after the immediate child is reaped we STILL
      #     TERM+KILL the group to sweep any orphan descendant that
      #     inherited the capture pipe, then propagate the child's real
      #     exit status (or 128+signal). The immediate child is already
      #     dead, so this only reaps stragglers — fast/normal probes with
      #     no orphan see an empty group and return their true exit code
      #     and output unchanged.
      #
      # The child inherits fds 0/1/2, so the command's stdout/stderr flow
      # straight to the caller's `$(...)` capture — the supervisor never
      # buffers or rewrites output.
      perl -e '
        use POSIX ":sys_wait_h";
        my $s = shift @ARGV;
        my $pid = fork();
        die "fork failed: $!" unless defined $pid;
        if ($pid == 0) {
          # New process group; pgid == our pid. Child + every descendant
          # it spawns share this group unless they deliberately leave it.
          setpgrp(0, 0);
          exec @ARGV or do { exit 127; };
        }
        my $pgid = $pid;  # setpgrp(0,0) above makes the group id == child pid

        # Reap the whole group, TERM then KILL after a short grace, so an
        # orphan descendant holding the captured pipe cannot survive.
        my $reap_group = sub {
          # Polite first.
          kill("TERM", -$pgid);
          # Grace window: give the group up to ~2s to die on TERM,
          # polling so we exit promptly once it is gone.
          for (1 .. 20) {
            select(undef, undef, undef, 0.1);
            # kill 0 to a pgid returns true while ANY member survives.
            last unless kill(0, -$pgid);
          }
          # Anything still alive gets the non-catchable signal.
          kill("KILL", -$pgid) if kill(0, -$pgid);
          # Reap every group member we can so none linger as zombies.
          1 while waitpid(-$pgid, WNOHANG) > 0;
        };

        my $timed_out = 0;
        # The handler ONLY records that the wall-clock deadline passed.
        # It deliberately does NOT rely on TERM making the child exit:
        # a TERM-ignoring immediate child (`trap "" TERM`) would never
        # die, so a blocking wait that depended on TERM would hang. The
        # poll loop below instead checks this flag every 50ms and bails
        # out on the deadline no matter what the child does with signals.
        $SIG{ALRM} = sub { $timed_out = 1; };
        alarm $s;
        # NON-BLOCKING poll for the IMMEDIATE child, bounded by the
        # deadline flag. This is the hard-timeout guarantee: a blocking
        # `waitpid($pid, 0)` is NOT a hard timeout because if the child
        # catches/ignores TERM the wait never returns and the KILL
        # escalation in $reap_group is never reached (#109 hang class,
        # confirmed by the 4th reviewer). With WNOHANG we always observe
        # $timed_out and fall through to $reap_group on the deadline.
        my $status = -1;
        while (1) {
          my $r = waitpid($pid, WNOHANG);
          if ($r == $pid) { $status = $?; last; }  # immediate child exited
          last if $timed_out;                       # wall-clock deadline hit
          select(undef, undef, undef, 0.05);        # 50ms poll
        }
        alarm 0;

        if ($timed_out) {
          # Deadline reached. $reap_group escalates TERM -> ~2s grace ->
          # non-catchable KILL -> reap, so the hard KILL fires regardless
          # of whether the child trapped/ignored TERM.
          $reap_group->();
          exit 124;
        }

        # Normal immediate-child exit: still sweep the group for orphans
        # that inherited the capture pipe (the D2-CODEX-U3-1 case), then
        # propagate the real exit status.
        $reap_group->();
        exit($status & 127 ? 128 + ($status & 127) : ($status >> 8));
      ' "$_secs" "$@"
      ;;
    timeout|gtimeout)
      # FALLBACK only when perl is absent (rare). Hardened with `-k`: send
      # TERM at the deadline, then a non-catchable KILL after a short grace
      # so a child that ignores/catches TERM (`trap "" TERM`) is still
      # hard-killed instead of hanging the probe (the GNU equivalent of the
      # perl supervisor's TERM -> grace -> KILL escalation). Without `-k`,
      # GNU `timeout` only TERMs and a TERM-ignoring child survives — the
      # exact 4th-reviewer P1 this fix closes.
      local _grace=2
      if [[ -n "$_PROBE_HAS_SETSID" ]]; then
        # RP-4 (Wave 2) PROCESS-GROUP fallback (closes the #109 orphan-pipe
        # residual on perl-absent hosts that have `setsid`):
        #
        # GNU `timeout` signals only its DIRECT child, not the child's process
        # group, so an orphan descendant that inherited the captured `$(...)`
        # pipe (the #109 D2-CODEX-U3-1 orphan-pipe case) could survive holding
        # the pipe open → the caller's command substitution never sees EOF and
        # HANGS (up to the 8h class). We fix that WITHOUT perl by running the
        # bounded command as a new process-group LEADER via `setsid` and then
        # signalling the WHOLE group — TERM, a short grace, then a non-catchable
        # KILL — so no descendant can outlive the probe holding the pipe.
        #
        # Mechanics: `setsid` makes the launched process a session/group leader
        # whose pgid EQUALS its pid. We background it so we learn that pid, then
        # `wait` for its true exit status (timeout's own 124-on-deadline /
        # 128+signal conventions propagate unchanged), and finally TERM->KILL the
        # process group `-pgid` to sweep any straggler. Backgrounding does not
        # buffer output: the group inherits fds 0/1/2, so stdout/stderr still
        # flow straight to the caller's `$(...)` capture. A fast, orphan-free
        # probe sees an already-empty group, so the sweep is a cheap no-op and
        # its true exit status/output are returned unchanged.
        # D2-CODEX-004 FIX: make the PROBED COMMAND ITSELF the new process-group
        # leader (`setsid "$@"`), NOT `timeout`. Some `timeout` implementations
        # place the monitored command in a SEPARATE process group, so a group
        # sweep of `timeout`'s pgid would miss the command's orphans. With the
        # command as the leader, EVERY descendant shares `-$_leader`, and a shell
        # watchdog enforces the deadline (TERM -> grace -> KILL of the whole
        # group) with NO dependency on any `timeout` binary's child-grouping.
        # (Script context has job control OFF, so the backgrounded `setsid` execs
        # and `$!` IS the new session leader whose pgid == its pid.)
        local _tmo_marker
        _tmo_marker="$(mktemp 2>/dev/null || echo "/tmp/cliprobe-tmo-$$")"
        rm -f "$_tmo_marker" 2>/dev/null || true
        setsid "$@" &
        local _leader=$!
        (
          sleep "$_secs"
          : > "$_tmo_marker" 2>/dev/null || true       # mark: deadline reached
          kill -TERM -- "-${_leader}" 2>/dev/null || true
          sleep "${_grace}"
          kill -KILL -- "-${_leader}" 2>/dev/null || true
        ) &
        local _watchdog=$!
        local _status=0
        wait "$_leader" || _status=$?
        # Command settled: stop the watchdog if it is still counting down.
        kill "$_watchdog" 2>/dev/null || true
        wait "$_watchdog" 2>/dev/null || true
        # If the deadline fired, report the `timeout`-compatible 124 convention.
        if [[ -f "$_tmo_marker" ]]; then _status=124; fi
        rm -f "$_tmo_marker" 2>/dev/null || true
        # Final sweep: no orphan in the leader's group may outlive the probe
        # holding the captured pipe. `kill -0 -pgid` is true while ANY member is
        # alive; escalate TERM -> bounded grace -> KILL. Redirect errors: an
        # already-empty group is the fast-path and must not print noise.
        if kill -0 -- "-${_leader}" 2>/dev/null; then
          kill -TERM -- "-${_leader}" 2>/dev/null || true
          local _i
          for _i in $(seq 1 20); do
            kill -0 -- "-${_leader}" 2>/dev/null || break
            sleep 0.1
          done
          kill -KILL -- "-${_leader}" 2>/dev/null || true
        fi
        return "$_status"
      fi
      # DIRECT-CHILD residual (only when BOTH perl AND setsid are absent):
      # `-k` still hard-kills a TERM-ignoring direct child, but signals only
      # that child, not its group, so an orphan descendant holding the captured
      # pipe could survive. This path is strictly inferior to the perl and
      # setsid supervisors and is announced at runtime; install perl or setsid.
      "$_PROBE_TIMEOUT_KIND" -k "${_grace}" -s TERM "$_secs" "$@"
      ;;
    *)
      # No portable timeout available — run unbounded (pre-#109 behavior).
      "$@"
      ;;
  esac
}

# RP-4 (Wave 2) BOUNDED-COMPLETION self-test seam. When
# LLM_DEV_PROBE_SELFTEST_TIMEOUT is set, run EXACTLY ONE supervised command from
# the remaining args through the real `run_with_timeout` helper (the same
# selected/hardened path production uses), print its exit status, and exit —
# BEFORE any probe/argument parsing. This lets the RP-4 bounded-completion
# fixture prove cli-probe terminates even when the underlying CLI forks an orphan
# that holds the captured `$(...)` pipe, exercising the actual supervisor
# (perl primary, or the setsid process-group fallback under a shimmed PATH)
# without a heavyweight full probe. It NEVER runs on the normal probe path (the
# env var is unset) so it cannot alter production behavior.
if [[ -n "${LLM_DEV_PROBE_SELFTEST_TIMEOUT:-}" ]]; then
  _selftest_secs="${1:-5}"; shift || true
  _selftest_rc=0
  run_with_timeout "$_selftest_secs" "$@" || _selftest_rc=$?
  echo "cli-probe-selftest: rc=${_selftest_rc} kind=${_PROBE_TIMEOUT_KIND} setsid=${_PROBE_HAS_SETSID:-0}" >&2
  exit "$_selftest_rc"
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --output)
      shift
      output="${1:-}"
      ;;
    --manifest)
      shift
      manifest_file="${1:-}"
      ;;
    --intent)
      shift
      intent_file="${1:-}"
      ;;
    -h|--help)
      sed -n '2,30p' "$0"
      exit 0
      ;;
    *)
      echo "cli-probe: unknown argument: $1" >&2
      echo "usage: bash scripts/cli-probe.sh [--output FILE] [--manifest FILE] [--intent FILE]" >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ -n "$manifest_file" && ! -f "$manifest_file" ]]; then
  echo "cli-probe: --manifest path does not exist: $manifest_file" >&2
  exit 64
fi

if [[ -n "$intent_file" && ! -f "$intent_file" ]]; then
  echo "cli-probe: --intent path does not exist: $intent_file" >&2
  exit 64
fi

effective_date="${LLM_DEV_PROBE_DATE:-$(date -u +%Y-%m-%d)}"
if [[ -n "${LLM_DEV_PROBE_DATE:-}" ]]; then
  if ! [[ "$LLM_DEV_PROBE_DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
    echo "cli-probe: invalid LLM_DEV_PROBE_DATE '$LLM_DEV_PROBE_DATE' (expected strict YYYY-MM-DD)" >&2
    exit 64
  fi
  if ! python3 - "$LLM_DEV_PROBE_DATE" <<'PY' >/dev/null 2>&1
import sys
from datetime import date

try:
    parsed = date.fromisoformat(sys.argv[1])
except ValueError:
    sys.exit(1)
if parsed.isoformat() != sys.argv[1]:
    sys.exit(1)
PY
  then
    echo "cli-probe: invalid LLM_DEV_PROBE_DATE '$LLM_DEV_PROBE_DATE' (expected strict YYYY-MM-DD)" >&2
    exit 64
  fi
fi

emit() {
  if [[ -n "$output" ]]; then
    printf "%s\n" "$*" >> "$output"
  else
    printf "%s\n" "$*"
  fi
}

intent_legacy_gemini_triggers() {
  [[ -n "$intent_file" ]] || return 0
  python3 - "$intent_file" <<'PY'
import sys
from pathlib import Path

try:
    import yaml
except Exception as exc:
    print(f"cli-probe: intent-load-failed: PyYAML unavailable: {exc}", file=sys.stderr)
    sys.exit(64)

path = Path(sys.argv[1])
try:
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
except Exception as exc:
    print(f"cli-probe: intent-load-failed: {path}: {exc}", file=sys.stderr)
    sys.exit(64)

triggers = set()

# Phase A is intentionally conservative: this advisory scan walks the
# entire supplied intent document and warns on any static Gemini-direct
# or Gemini-fallback declaration, including advisory/superseded rows.
# If this ever becomes gating rather than advisory, narrow the walk to
# active dispatch rows first.
def scalar_is_gemini(value):
    return isinstance(value, str) and value.strip().lower() == "gemini"

def allowed_clis_contains_gemini(value):
    if isinstance(value, list):
        return any(scalar_is_gemini(item) for item in value)
    return scalar_is_gemini(value)

def walk(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "expected_cli" and scalar_is_gemini(value):
                triggers.add("intent-expected-cli-gemini")
            if key == "execution_cli_fallback" and isinstance(value, dict):
                if allowed_clis_contains_gemini(value.get("allowed_clis")):
                    triggers.add("intent-fallback-allows-gemini")
            walk(value)
    elif isinstance(node, list):
        for item in node:
            walk(item)

walk(doc)
for trigger in sorted(triggers):
    print(trigger)
PY
}

r27_lookup_regex() {
  local family="$1" execution_cli="$2"
  [[ -n "$manifest_file" ]] || { printf 'NO_MANIFEST'; return; }
  python3 - "$manifest_file" "$family" "$execution_cli" <<'PY'
import sys, yaml

manifest_path, family, execution_cli = sys.argv[1:4]
if family == "opencode":
    family_keys = ["glm", "qwen"]
else:
    canonical = "gemini" if family == "agy" else family
    family_keys = [canonical]
try:
    with open(manifest_path) as f:
        manifest = yaml.safe_load(f) or {}
except Exception as exc:
    print("ERR:manifest-load-failed:" + str(exc), end="")
    sys.exit(0)
capmat = manifest.get("cli_capability_matrix") or {}
if not isinstance(capmat, dict):
    print("ERR:cli_capability_matrix is not a mapping", end="")
    sys.exit(0)
keys = list(family_keys)
for canonical in family_keys:
    provider = canonical.split("-", 1)[0]
    if provider not in keys:
        keys.append(provider)
any_entry = False
for key in keys:
    entry = capmat.get(key)
    if entry is None:
        continue
    any_entry = True
    if not isinstance(entry, dict):
        print("ERR:cli_capability_matrix." + key + " is not a mapping", end="")
        sys.exit(0)
    execs = entry.get("execution_clis") or {}
    if isinstance(execs, dict) and execution_cli:
        exec_entry = execs.get(execution_cli)
        if isinstance(exec_entry, dict):
            regex = exec_entry.get("expected_version_regex")
            if isinstance(regex, str) and regex:
                print("REGEX")
                print(regex)
                print(key + ".execution_clis." + execution_cli, end="")
                sys.exit(0)
            if regex not in (None, ""):
                print("ERR:cli_capability_matrix." + key + ".execution_clis." + execution_cli + ".expected_version_regex must be a string", end="")
                sys.exit(0)
    regex = entry.get("expected_version_regex")
    if isinstance(regex, str) and regex:
        print("REGEX")
        print(regex)
        print(key, end="")
        sys.exit(0)
    if regex not in (None, ""):
        print("ERR:cli_capability_matrix." + key + ".expected_version_regex must be a string", end="")
        sys.exit(0)
variant_entries = []
variant_roots = []
for canonical in family_keys:
    if canonical not in variant_roots:
        variant_roots.append(canonical)
for key in sorted(str(k) for k in capmat.keys()):
    if not any(key.startswith(root + "-") for root in variant_roots):
        continue
    entry = capmat.get(key)
    if not isinstance(entry, dict):
        print("ERR:cli_capability_matrix." + key + " is not a mapping", end="")
        sys.exit(0)
    regex = entry.get("expected_version_regex")
    if isinstance(regex, str) and regex:
        variant_entries.append((key, regex))
    elif regex not in (None, ""):
        print("ERR:cli_capability_matrix." + key + ".expected_version_regex must be a string", end="")
        sys.exit(0)
if variant_entries:
    unique = sorted({regex for _, regex in variant_entries})
    if len(unique) > 1:
        print(
            "cli-probe: WARN: "
            + canonical
            + " variants disagree on expected_version_regex; using deterministic first key "
            + variant_entries[0][0],
            file=sys.stderr,
        )
    print("REGEX")
    print(variant_entries[0][1])
    print(variant_entries[0][0], end="")
    sys.exit(0)
print("DECLARED_NO_REGEX" if any_entry else "NO_ENTRY", end="")
PY
}

probe_family() {
  local family="$1"
  local binary="$2"
  local canonical_flags=("${@:3}")

  local bin_path version_out help_out missing_flag=""
  local r27_lookup r27_first_line expected_regex matched_key

  # v1.10.0+: AGY is a Gemini-family execution-CLI substrate, NOT a
  # separate review family. The combined Google-family resolution
  # check after all probes is the only place that turns AGY substrate
  # health into a probe halt.
  local is_substrate=0
  if [[ "$family" == "agy" || "$family" == "opencode" ]]; then
    is_substrate=1
  fi

  # ADR 0007 §4 + v1.6: the `gpt` family has no standalone CLI binary.
  # It dispatches via the `codex` CLI substrate (codex authenticates as
  # ChatGPT; v1.6's dispatch wrapper invokes `codex exec --model gpt-*`).
  # macOS's /usr/sbin/gpt is the GPT-partition tool, not a ChatGPT CLI;
  # we deliberately do NOT probe `command -v gpt` to avoid binding to it.
  if [[ "$family" == "gpt" ]]; then
    emit "| \`gpt\` | _(dispatched via codex substrate; ADR 0007 §4)_ | \`codex exec [--disable code_mode_host when advertised] --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check --output-last-message <artifact> --model <gpt-*> <prompt>\` | v1.6+ — no standalone gpt CLI; framework routes \`--family gpt\` through codex with a literal gpt-* model. When Codex advertises the asynchronous \`code_mode_host\` feature (0.143+), the wrapper disables it to keep final-message artifacts race-free; older supported CLIs predate that host and omit the flag. The route uses \`--output-last-message\` for the final-message artifact (distinguishable from codex-family's stdin \`-\` sentinel). codex+gpt share provider \`openai\` (PROVIDER_EQUIVALENCE) and cannot double-count as cross-provider adversarial diversity. |"
    return
  fi

  bin_path="$(command -v "$binary" 2>/dev/null || true)"
  if [[ -z "$bin_path" ]]; then
    emit "| \`$family\` | _(not installed)_ | — | \`command -v $binary\` returned empty; skip dispatch for this family or install the CLI. |"
    if [[ $is_substrate -eq 0 && "$exit_code" -eq 0 ]]; then
      exit_code=1
    fi
    if [[ "$family" == "agy" ]]; then
      agy_status="not_installed"
    elif [[ "$family" == "opencode" ]]; then
      opencode_status="not_installed"
    elif [[ "$family" == "gemini" ]]; then
      gemini_status="not_installed"
    fi
    return
  fi

  version_out="$(run_with_timeout "$PROBE_TIMEOUT_SECS" "$binary" --version 2>&1 | head -1 || true)"
  if [[ "$family" == "agy" ]]; then
    if agy_version_supports_print_file_reference "$version_out"; then
      agy_print_file_reference_status="OK"
    else
      agy_print_file_reference_status="INCOMPATIBLE"
      agy_status="version_incompatible"
      emit "| \`$family\` | \`$version_out\` | \`agy --sandbox --print-timeout <duration> --print @<canonical-prompt-file>\` | **agy-version-incompatible.** Receipt-bearing AGY dispatch requires stable AGY ${AGY_PRINT_FILE_REFERENCE_MIN_VERSION}+ for the \`--print @file\` contract; older or unparseable versions are refused. |"
      return
    fi
  fi
  local version_signature_note=""
  if [[ -n "$manifest_file" ]]; then
    local execution_cli="$family"
    [[ "$family" == "agy" ]] && execution_cli="agy"
    r27_lookup="$(r27_lookup_regex "$family" "$execution_cli")"
    r27_first_line="$(printf '%s\n' "$r27_lookup" | sed -n '1p')"
    case "$r27_first_line" in
      NO_MANIFEST|NO_ENTRY)
        :
        ;;
      DECLARED_NO_REGEX)
        version_signature_note=" R-27: manifest declares this family but no expected_version_regex; passive provenance only."
        ;;
      REGEX)
        expected_regex="$(printf '%s' "$r27_lookup" | sed -n '2p')"
        matched_key="$(printf '%s' "$r27_lookup" | sed -n '3p')"
        if printf '%s' "$version_out" | grep -qE "$expected_regex"; then
          version_signature_note=" R-27: expected_version_regex matched ($matched_key)."
        else
          emit "| \`$family\` | \`$version_out\` | \`$binary --version\` | **cli-version-signature-mismatch (R-27).** expected /\`$expected_regex\`/ from \`cli_capability_matrix.$matched_key\`; resolved \`$bin_path\`. |"
          exit_code=2
          return
        fi
        ;;
      ERR:*)
        emit "| \`$family\` | \`$version_out\` | \`$binary --version\` | **R-27 manifest error:** ${r27_first_line#ERR:}. |"
        exit_code=2
        return
        ;;
    esac
  fi

  # Use --help if the binary supports it; fall back to help subcommand for codex.
  # Both probes are timeout-bounded — a wedged CLI's --help must not hang the probe.
  if help_out="$(run_with_timeout "$PROBE_TIMEOUT_SECS" "$binary" --help 2>&1)"; then
    :
  elif help_out="$(run_with_timeout "$PROBE_TIMEOUT_SECS" "$binary" help 2>&1)"; then
    :
  else
    help_out=""
  fi

  for flag in "${canonical_flags[@]}"; do
    if [[ "$family" == "agy" ]]; then
      agy_help_has_flag "$help_out" "$flag" || missing_flag="$flag"
    elif ! printf "%s" "$help_out" | grep -qF -- "$flag"; then
      missing_flag="$flag"
    fi
    if [[ -n "$missing_flag" ]]; then
      if [[ $is_substrate -eq 0 ]]; then
        exit_code=2
      fi
      break
    fi
  done

  local invocation notes
  case "$family" in
    claude)
      invocation="claude --permission-mode bypassPermissions --add-dir ."
      notes="v2.1+ canonical. Do NOT use \`--dangerously-skip-permissions\` (stalls silently — D7 FL-claude-flags)."
      ;;
    codex)
      invocation="codex exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check"
      notes="v0.130+ canonical (v1.6+). Codex CLI 0.130.0 retired \`--full-auto\`; the modern non-interactive equivalent is \`--dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check\`. Pair with \`<CLI_CODEX_MODEL?>\` for per-model targeting; \`--no-interactive\` does not exist (D4 FL#1)."
      ;;
    gemini)
      invocation="retired"
      notes="Direct Gemini CLI dispatch is retired after the consumer cutoff. Google-family work uses the AGY substrate or halts with an AGY health class."
      ;;
    agy)
      invocation="agy --sandbox --print-timeout <duration> --print @<canonical-prompt-file>"
      notes="v1.10.0+ execution-CLI substrate for Gemini-family work. Stable AGY ${AGY_PRINT_FILE_REFERENCE_MIN_VERSION}+ is required for the \`--print @file\` contract. The wrapper records \`family: gemini\`, \`execution_cli: agy\`, \`provider_equivalence_class: google\` — NOT a separate strict-P3 family; it passes a canonical prompt-file reference, detaches stdin, and leaves AGY \`stdin_*\` provenance null. Wrapper-owned argv: \`--sandbox\`, \`--print\`, \`--print-timeout\`; operator-supplied flags rejected. See AGY health detail below."
      ;;
    opencode)
      invocation="opencode run --model <provider/model> --dir <repo> <prompt>"
      notes="S3/S4a advisory execution-CLI substrate for OpenAI-compatible routes under a real model family (for example \`family: glm\` or \`family: qwen\`, \`execution_cli: opencode\`). OpenCode is tooling, not a strict-P3 family; provider/cardinality remains family-derived. See OpenCode health detail below."
      ;;
    *)
      invocation="$binary"
      notes=""
      ;;
  esac

  if [[ -n "$missing_flag" ]]; then
    emit "| \`$family\` | \`$version_out\` | \`$invocation\` | **Canonical flag \`$missing_flag\` not found in --help.** CLI drift suspected; re-derive invocation from $bin_path --help. |"
    if [[ "$family" == "agy" ]]; then
      agy_status="flag_drift"
    elif [[ "$family" == "opencode" ]]; then
      opencode_status="flag_drift"
    elif [[ "$family" == "gemini" ]]; then
      gemini_status="flag_drift"
    fi
    return
  fi

  emit "| \`$family\` | \`$version_out\` | \`$invocation\` | $notes$version_signature_note |"
  if [[ "$family" == "agy" ]]; then
    agy_status="ok"
  elif [[ "$family" == "opencode" ]]; then
    opencode_status="ok"
  elif [[ "$family" == "gemini" ]]; then
    gemini_status="ok"
  fi
}

stanza_header() {
  local date_iso
  # The stanza provenance date must remain the live probe date. Test
  # overrides only drive advisory gating, never committed verification
  # provenance in generated token stanzas.
  date_iso="$(date -u +%Y-%m-%d)"
  emit ""
  emit "<!-- cli-probe.sh output — regenerate with \`bash scripts/cli-probe.sh\` -->"
  emit ""
  emit "## Category 4 — Tooling (verified by cli-probe.sh on $date_iso)"
  emit ""
  emit "| Family | Version | Canonical invocation | Notes |"
  emit "|--------|---------|----------------------|-------|"
}

stanza_footer() {
  emit ""
  emit "Re-run \`bash scripts/cli-probe.sh --output tokens.local.md\` after CLI upgrades."
  emit ""
}

stanza_header
probe_family claude claude --permission-mode --add-dir
# v1.6+: probe the modern Codex flags (CLI 0.130.0 retired --full-auto).
# `exec` confirms the non-interactive subcommand is present; `--sandbox`
# and `--dangerously-bypass-approvals-and-sandbox` are the canonical
# review-dispatch flags. `--skip-git-repo-check` is also canonical but
# is intentionally omitted from the probe set because it has been stable
# across 0.120-0.130 and adding it would only add a false-positive risk
# if a future CLI rename keeps the semantics but renames the flag.
probe_family codex  codex  exec --sandbox --dangerously-bypass-approvals-and-sandbox
emit "| \`gemini\` | _(retired)_ | \`retired\` | Direct Gemini CLI dispatch is retired after the consumer cutoff. Google-family work uses AGY health classes; no legacy fallback is attempted. |"
gemini_status="retired"
# v1.6: gpt-family is special-cased inside probe_family — no binary to
# probe; substrate is the codex CLI. The probe emits a fixed stanza
# documenting the same-provider semantics and the codex-routed invocation.
probe_family gpt    gpt
# v1.10.0+: AGY is an execution-CLI substrate for Gemini-family work,
# not a separate review family. The probe emits a row inside the
# family table so operators can see availability + drift, plus a
# dedicated AGY health-detail block below (broader than --help can
# express). Under the Slice 5 fallback contract, ordinary
# `--family gemini` dispatch prefers AGY on healthy hosts; the
# substrate row here is information only and remains advisory for
# AGY-aware tooling.
probe_family agy    agy    --sandbox --print
# S3: OpenCode is optional advisory tooling, not a review family. The
# row documents availability for route-aware tooling; missing OpenCode
# does not alter global probe exit unless a future S3-specific command
# opts into that requirement.
probe_family opencode opencode run
stanza_footer

# ---------------------------------------------------------------------
# AGY health detail (v1.10.0+, Slice 1)
#
# Probe health beyond `command -v`. The wrapper needs to know whether
# AGY can be dispatched in wrapper-controlled non-interactive print
# mode AND whether its credential class is observable. None of this
# changes Gemini-default dispatch in Slice 1 — the block reports
# state for operators and fixtures.
# ---------------------------------------------------------------------
agy_health_detail() {
  local agy_bin agy_help agy_print_ok agy_print_timeout_ok agy_log_file_ok
  local agy_auth_state agy_auth_detail agy_auth_class agy_auth_stdout agy_auth_stderr
  local agy_probe_log_path
  local kill_switch_value="${LLM_DEV_AGY_DISABLE:-}"

  agy_bin="$(command -v agy 2>/dev/null || true)"
  emit ""
  emit "<!-- AGY health detail — v1.10.0+ Slice 1 -->"
  emit ""
  emit "### AGY health detail (v1.10.0+)"
  emit ""
  emit "| Check | Status | Detail |"
  emit "|-------|--------|--------|"

  if [[ -z "$agy_bin" ]]; then
    emit "| binary presence | NOT_INSTALLED | \`command -v agy\` returned empty; AGY-routed dispatch is unavailable and no legacy fallback is attempted. |"
    emit "| \`--print @file\` contract | UNKNOWN | binary not installed; stable AGY ${AGY_PRINT_FILE_REFERENCE_MIN_VERSION}+ is required. |"
    emit "| \`--print\` support | UNKNOWN | binary not installed |"
    emit "| \`--print-timeout\` support | UNKNOWN | binary not installed |"
    emit "| \`--log-file\` support | UNKNOWN | binary not installed |"
    emit "| auth state | UNKNOWN | binary not installed |"
    emit "| timeout-shaped stdout | UNKNOWN | binary not installed |"
  else
    emit "| binary presence | INSTALLED | \`$agy_bin\` |"
    emit "| \`--print @file\` contract | $agy_print_file_reference_status | stable AGY ${AGY_PRINT_FILE_REFERENCE_MIN_VERSION}+ is required because --help alone cannot distinguish the required argument behavior. |"
    if [[ "$agy_print_file_reference_status" == "INCOMPATIBLE" ]]; then
      # The version gate already establishes that this binary cannot execute
      # receipt-bearing @file dispatch. Do not make a lower-value --help or
      # auth-status call against an unsupported binary; auth status may be
      # interactive, slow, or side-effectful even though the result cannot be
      # used for lifecycle evidence.
      emit "| \`--print\` support | NOT_RUN_VERSION_INCOMPATIBLE | stable AGY ${AGY_PRINT_FILE_REFERENCE_MIN_VERSION}+ is required before flag probing. |"
      emit "| \`--print-timeout\` support | NOT_RUN_VERSION_INCOMPATIBLE | stable AGY ${AGY_PRINT_FILE_REFERENCE_MIN_VERSION}+ is required before flag probing. |"
      emit "| \`--log-file\` support | NOT_RUN_VERSION_INCOMPATIBLE | optional probe skipped because the AGY version is incompatible. |"
      emit "| auth state | NOT_RUN_VERSION_INCOMPATIBLE | auth status is not invoked for an incompatible AGY version. |"
      emit "| timeout-shaped stdout | NOT_RUN_VERSION_INCOMPATIBLE | dispatch is unavailable before timeout behavior is relevant. |"
    else
    if agy_help="$(run_with_timeout "$PROBE_TIMEOUT_SECS" "$agy_bin" --help 2>&1)"; then
      if agy_help_has_flag "$agy_help" "--print"; then
        agy_print_ok="OK"
      else
        agy_print_ok="MISSING"
        # AGY is a substrate (v1.10.0+) — broken AGY flags drop AGY's
        # status to flag_drift but do NOT mutate the global exit code.
        # The combined Google-family check below decides whether the
        # probe halts.
        if [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]]; then
          agy_status="flag_drift"
        fi
      fi
      if agy_help_has_flag "$agy_help" "--print-timeout"; then
        agy_print_timeout_ok="OK"
      else
        agy_print_timeout_ok="MISSING"
        if [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]]; then
          agy_status="flag_drift"
        fi
      fi
      if agy_help_advertises_log_file "$agy_help"; then
        agy_log_file_ok="OK"
      else
        agy_log_file_ok="MISSING"
      fi
    else
      agy_print_ok="UNKNOWN"
      agy_print_timeout_ok="UNKNOWN"
      agy_log_file_ok="UNKNOWN"
      if [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]]; then
        agy_status="flag_drift"
      fi
    fi
    emit "| \`--print\` support | $agy_print_ok | wrapper-owned non-interactive flag (v1.10.0 dispatch contract) |"
    emit "| \`--print-timeout\` support | $agy_print_timeout_ok | wrapper-owned timeout flag (v1.10.0 dispatch contract; \`<CLI_AGY_TIMEOUT?>\`) |"
    emit "| \`--log-file\` support | $agy_log_file_ok | when advertised, probes and dispatches pass wrapper-owned logs under \`review-board/.raw/\`. |"
    agy_auth_state="UNOBSERVABLE_NO_STATUS_COMMAND"
    agy_auth_detail="AGY help does not advertise a stable \`auth status\` command; probe does not invoke it and does not classify auth as unavailable."
    if [[ -n "${agy_help:-}" ]] && agy_help_advertises_auth_status "$agy_help"; then
      mkdir -p review-board/.raw
      agy_auth_stdout="review-board/.raw/cli-probe-agy-auth-status-$$.stdout"
      agy_auth_stderr="review-board/.raw/cli-probe-agy-auth-status-$$.stderr"
      agy_probe_log_path=""
      if [[ "$agy_log_file_ok" == "OK" ]]; then
        agy_probe_log_path="review-board/.raw/cli-probe-agy-auth-status-$$.agy.log"
        if run_with_timeout "$PROBE_TIMEOUT_SECS" "$agy_bin" --log-file "$agy_probe_log_path" auth status >"$agy_auth_stdout" 2>"$agy_auth_stderr"; then
          agy_auth_state="OBSERVABLE"
        else
          agy_auth_state="UNOBSERVABLE_AUTH_STATUS_ERROR"
        fi
      else
        if run_with_timeout "$PROBE_TIMEOUT_SECS" "$agy_bin" auth status >"$agy_auth_stdout" 2>"$agy_auth_stderr"; then
          agy_auth_state="OBSERVABLE"
        else
          agy_auth_state="UNOBSERVABLE_AUTH_STATUS_ERROR"
        fi
      fi
      agy_auth_class="$(agy_classify_streams "$agy_auth_stdout" "$agy_auth_stderr" "$agy_probe_log_path" 2>/dev/null || true)"
      if [[ -n "$agy_auth_class" ]]; then
        case "$agy_auth_class" in
          local-listener-blocked)
            agy_auth_state="UNOBSERVABLE_LOCAL_LISTENER_BLOCKED"
            [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]] && agy_status="local_listener_blocked"
            agy_auth_detail="classified AGY startup failure as local-listener-blocked; do not run auth login for a listener bind denial."
            ;;
          sandbox-filesystem-denied)
            agy_auth_state="UNOBSERVABLE_SANDBOX_FILESYSTEM_DENIED"
            [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]] && agy_status="sandbox_filesystem_denied"
            agy_auth_detail="classified AGY startup failure as sandbox-filesystem-denied; wrapper-owned log path was $([[ "$agy_log_file_ok" == "OK" ]] && printf 'available' || printf 'not available')."
            ;;
          auth-unavailable)
            agy_auth_state="AUTH_UNAVAILABLE"
            [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]] && agy_status="auth_unavailable"
            agy_auth_detail="captured auth-shaped output; re-run \`agy auth login\` only for this class."
            ;;
        esac
      elif [[ "$agy_auth_state" == "OBSERVABLE" ]]; then
        agy_auth_detail="non-secret status probe completed; \`credential_class\` is still recorded at dispatch intent per docs/specs/v1.10.0-agy-cli-capability-schema-spec.md § 5."
      else
        [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]] && agy_status="auth_unobservable_status_error"
        agy_auth_detail="\`auth status\` was advertised but did not complete with classifiable output; no auth-login guidance emitted without auth-shaped text."
      fi
    elif [[ "$agy_status" == "ok" || "$agy_status" == "unknown" ]]; then
      agy_status="auth_unobservable_no_status_command"
    fi
    emit "| auth state | $agy_auth_state | $agy_auth_detail |"
    # Timeout-shaped stdout cannot be observed at probe time without
    # actually dispatching a slow request — Slice 1 records the
    # invariant, Slice 2 F5 dispatches the fixture-backed proof.
    emit "| timeout-shaped stdout | DEFERRED_TO_SLICE_2_F5 | wrapper hard-fails timeout text in stdout even when exit code is 0 (architecture § 6); proof lives in F5. |"
    fi
  fi

  emit ""
  emit "### Google-family resolution (v1.10.0+)"
  emit ""
  emit "\`\`\`text"
  emit "healthy AGY  ->  AGY health-class halt (no legacy Gemini fallback)"
  emit "\`\`\`"
  emit ""
  if [[ -n "$kill_switch_value" ]]; then
    emit "Kill switch (\`LLM_DEV_AGY_DISABLE\`) is **SET** in the current environment (\`LLM_DEV_AGY_DISABLE=$kill_switch_value\`); Google-family AGY dispatch is disabled and will halt \`expected-cli-unavailable\`."
  else
    emit "Kill switch (\`LLM_DEV_AGY_DISABLE\`) is **unset**; AGY is the Google-family dispatch substrate when healthy. Unhealthy AGY halts with the recorded health class; no legacy Gemini fallback is attempted."
  fi
  emit ""
}

agy_health_detail

# ---------------------------------------------------------------------
# OpenCode health detail (S3 advisory substrate)
# ---------------------------------------------------------------------
opencode_health_detail() {
  local opencode_bin run_help run_model_ok run_dir_ok

  opencode_bin="$(command -v opencode 2>/dev/null || true)"
  emit ""
  emit "<!-- OpenCode health detail — S3 advisory substrate -->"
  emit ""
  emit "### OpenCode health detail (S3 advisory)"
  emit ""
  emit "| Check | Status | Detail |"
  emit "|-------|--------|--------|"

  if [[ -z "$opencode_bin" ]]; then
    emit "| binary presence | NOT_INSTALLED | \`command -v opencode\` returned empty; OpenCode advisory routes are unavailable. |"
    emit "| \`run --model\` support | UNKNOWN | binary not installed |"
    emit "| \`run --dir\` support | UNKNOWN | binary not installed |"
    emit "| config isolation | DEFERRED_TO_DISPATCH | dispatcher injects \`OPENCODE_CONFIG_CONTENT\` and records only redacted env/config metadata. |"
    return
  fi

  emit "| binary presence | INSTALLED | \`$opencode_bin\` |"
  if run_help="$(run_with_timeout "$PROBE_TIMEOUT_SECS" "$opencode_bin" run --help 2>&1)"; then
    if printf "%s" "$run_help" | grep -qF -- "--model"; then
      run_model_ok="OK"
    else
      run_model_ok="MISSING"
      [[ "$opencode_status" == "ok" || "$opencode_status" == "unknown" ]] && opencode_status="flag_drift"
    fi
    if printf "%s" "$run_help" | grep -qF -- "--dir"; then
      run_dir_ok="OK"
    else
      run_dir_ok="MISSING"
      [[ "$opencode_status" == "ok" || "$opencode_status" == "unknown" ]] && opencode_status="flag_drift"
    fi
  else
    run_model_ok="UNKNOWN"
    run_dir_ok="UNKNOWN"
    [[ "$opencode_status" == "ok" || "$opencode_status" == "unknown" ]] && opencode_status="flag_drift"
  fi
  emit "| \`run --model\` support | $run_model_ok | wrapper invokes \`opencode run --model <provider/model>\`. |"
  emit "| \`run --dir\` support | $run_dir_ok | S3 wrapper pins execution directory with \`--dir <repo>\`. |"
  emit "| config isolation | WRAPPER_OWNED | S3 dispatch uses \`OPENCODE_CONFIG_CONTENT\`; receipts store redacted env/config metadata, endpoint hash, and endpoint label only. |"
}

opencode_health_detail

# ---------------------------------------------------------------------
# Combined Google-family resolution (issue #198)
#
# Direct Gemini CLI dispatch is retired. A blocked AGY substrate halts
# Google-family dispatch with the AGY health class. Auth that is
# unobservable only because AGY did not advertise a stable status command
# is explicitly non-fatal.
# ---------------------------------------------------------------------
google_family_agy_blocked=0
agy_broken=0
case "$agy_status" in
  not_installed|flag_drift|version_incompatible|local_listener_blocked|sandbox_filesystem_denied|auth_unavailable|auth_unobservable_status_error)
    agy_broken=1
    google_family_agy_blocked=1
    ;;
  *)
    agy_broken=0
    ;;
esac
if [[ "$google_family_agy_blocked" -eq 1 ]]; then
  emit "### Google-family combined health"
  emit ""
  emit "**halt: google-family-agy-unavailable** — AGY is unavailable or blocked (agy_status=\`$agy_status\`). Direct Gemini CLI fallback is retired."
  emit ""
  if [[ "$exit_code" -eq 0 ]]; then
    exit_code=1
  fi
fi

post_cutoff_legacy_gemini_warning() {
  local cutoff_date="2026-06-18"
  local trigger_lines trigger_rc
  local triggers=()

  [[ "$effective_date" < "$cutoff_date" ]] && return 0

  trigger_lines="$(intent_legacy_gemini_triggers)"
  trigger_rc=$?
  if [[ "$trigger_rc" -ne 0 ]]; then
    exit "$trigger_rc"
  fi
  if [[ -n "$trigger_lines" ]]; then
    while IFS= read -r trigger; do
      [[ -n "$trigger" ]] && triggers+=("$trigger")
    done <<< "$trigger_lines"
  fi

  if [[ -n "${LLM_DEV_AGY_DISABLE:-}" ]]; then
    triggers+=("agy-disable-env")
  fi
  if [[ "$agy_broken" -eq 1 ]]; then
    triggers+=("host-without-healthy-agy")
  fi

  [[ "${#triggers[@]}" -eq 0 ]] && return 0

  local IFS=,
  printf '%s\n' "WARN post-cutoff-legacy-gemini-warning: consumer/free Gemini CLI serving ended on 2026-06-18; Gemini CLI may require enterprise/paid/API-key entitlement; install/repair AGY for consumer/free Google-family work; triggers=${triggers[*]}" >&2
  printf '\n' >&2
}

post_cutoff_legacy_gemini_warning

if [[ "$exit_code" -eq 0 ]]; then
  echo "cli-probe: OK (5/5 families probed; canonical flags confirmed; AGY substrate reported; agy_status=$agy_status, gemini_status=$gemini_status)" >&2
elif [[ "$exit_code" -eq 1 ]]; then
  if [[ "${google_family_agy_blocked:-0}" -eq 1 ]]; then
    echo "cli-probe: HALT google-family-agy-unavailable (agy_status=$agy_status)" >&2
  else
    echo "cli-probe: PARTIAL (one or more essential families not installed; see stanza)" >&2
  fi
elif [[ "$exit_code" -eq 2 ]]; then
  echo "cli-probe: CLI DRIFT (canonical flag absent on an essential family; see stanza — re-derive invocation)" >&2
fi

exit "$exit_code"
