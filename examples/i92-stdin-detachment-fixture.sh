#!/usr/bin/env bash
# Regression coverage for #92 — "Dispatch wrapper hangs when an
# external-CLI exec path inherits the runner's stdin".
#
# Root cause (verbatim from #92): stdin redirection was per-branch.
# Branches that pass the prompt on stdin via `<"$canonical_prompt_abs"`
# (codex `exec`, AGY) see EOF and exit. Branches that pass the prompt as
# a positional arg or `-p` flag left stdin un-redirected, so the child
# inherited the runner's stdin and HUNG FOREVER under a backgrounded/CI
# runner (no TTY, stdin never reaches EOF), recorded as exit 143.
#
# The fix applies one invariant uniformly: every external-CLI invocation
# must run with stdin detached (`</dev/null`) UNLESS the prompt is
# delivered on stdin via the prompt-file redirect.
#
# This fixture proves the invariant two ways and FAILS CLOSED:
#
#   PART A (live behavior, acceptance criterion #3): stub a fake CLI that
#   reads stdin to EOF then echoes a verdict, then run the exact two
#   invocation forms — the OLD (no `</dev/null`) and the NEW (`</dev/null`)
#   — with stdin connected to a pipe that NEVER closes (simulating a
#   backgrounded runner). Assert the OLD form hangs (times out) and the
#   NEW form completes. This demonstrates the defect and the fix without
#   any real model call or a full wrapper run.
#
#   PART B (static guard, fail-closed for future branches): grep the
#   wrapper and assert EVERY external-CLI exec/probe line either contains
#   a prompt-file stdin redirect (`<"$canonical_prompt_abs"` /
#   `<"$prompt_file"`) OR `</dev/null`. If a future branch forgets the
#   redirect, this guard fails — it does not silently pass.
#
# Exits non-zero on any failure; exit 2 = SKIP (missing prereqs).

set -uo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
wrapper="$bundle/scripts/dispatch-family-review.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

failures=0

if [[ ! -f "$wrapper" ]]; then
  echo "i92-stdin-detachment-fixture: SKIP (wrapper not found: $wrapper)"
  exit 2
fi

# ---------------------------------------------------------------------
# PART A — live behavior: hang vs. completion under a never-closing stdin
# ---------------------------------------------------------------------
# A fake external CLI that mimics the real failure mode: it BLOCKS until
# it sees EOF on stdin, then echoes a verdict. If stdin is the runner's
# inherited (never-closing) stdin, this hangs; if stdin is `</dev/null`,
# it sees EOF immediately and completes.
fake_cli="$tmp/fake-cli"
cat >"$fake_cli" <<'SH'
#!/usr/bin/env bash
# Drain stdin to EOF (this is where a real CLI awaiting interactive input
# would block when stdin never closes), then emit a verdict.
cat >/dev/null
echo "VERDICT: ok"
SH
chmod +x "$fake_cli"

# A FIFO whose write end we hold open for the lifetime of the test, so a
# reader blocked on it never sees EOF — exactly the backgrounded-runner
# condition from #92 (inherited stdin that never reaches EOF).
fifo="$tmp/never-eof.fifo"
mkfifo "$fifo"
# Hold the write end open (sleep keeps the fd alive) without ever writing.
sleep 600 >"$fifo" &
holder_pid=$!
# Open a read fd (3) onto the FIFO; supplying fd 3 as a command's stdin
# reproduces "inherited stdin that never closes".
exec 3<"$fifo"

run_with_timeout() {
  # $1 = seconds, rest = command. Returns 124 on timeout (like coreutils
  # `timeout`), else the command's own exit code. Portable: no GNU dep.
  local secs="$1"; shift
  "$@" &
  local cmd_pid=$!
  (
    sleep "$secs"
    kill -TERM "$cmd_pid" 2>/dev/null
  ) &
  local killer_pid=$!
  local rc=0
  wait "$cmd_pid" 2>/dev/null || rc=$?
  kill -TERM "$killer_pid" 2>/dev/null
  wait "$killer_pid" 2>/dev/null || true
  # 143 = 128 + SIGTERM(15): the killer fired => timed out (the same exit
  # 143 #92 recorded for the hang). Normalize to 124 for clarity.
  if [[ $rc -eq 143 ]]; then return 124; fi
  return $rc
}

# OLD form (the defect): prompt as positional arg, stdin INHERITED (fd 3,
# never-EOF). Expect a hang => timeout.
old_form() { "$fake_cli" "prompt-body-as-arg" >/dev/null 2>&1 <&3; }
# NEW form (the fix): identical, but stdin detached with `</dev/null`.
new_form() { "$fake_cli" "prompt-body-as-arg" >/dev/null 2>&1 </dev/null <&3 </dev/null; }
# NOTE: the trailing `</dev/null` wins (last redirect applies), modeling
# the wrapper appending `</dev/null` after `>out 2>err`. We deliberately
# place an inherited `<&3` first to prove `</dev/null` overrides it.

# Demonstrate the DEFECT: old form must hang (time out) on never-EOF stdin.
run_with_timeout 3 old_form
if [[ $? -eq 124 ]]; then
  echo "  PASS PART A.1 old form (no </dev/null) HANGS on inherited never-EOF stdin (reproduces #92)"
else
  echo "  FAIL PART A.1 old form did NOT hang — fixture cannot demonstrate the defect"
  failures=$((failures + 1))
fi

# Demonstrate the FIX: new form completes promptly (stdin detached).
run_with_timeout 3 new_form
rc_new=$?
if [[ $rc_new -eq 0 ]]; then
  echo "  PASS PART A.2 new form (</dev/null) COMPLETES under the same condition (#92 fixed)"
else
  echo "  FAIL PART A.2 new form did not complete cleanly (rc=$rc_new)"
  failures=$((failures + 1))
fi

# Release the never-EOF holder.
exec 3<&-
kill -TERM "$holder_pid" 2>/dev/null || true
wait "$holder_pid" 2>/dev/null || true

# ---------------------------------------------------------------------
# PART B — static guard: every external-CLI exec/probe line is detached
# ---------------------------------------------------------------------
# Lines in the wrapper that invoke the resolved external CLI. We classify
# each by how it sources stdin and assert each is SAFE: it either delivers
# the prompt on stdin via the prompt-file redirect, detaches with
# `</dev/null`, or is routed through the `run_dispatch_command` wrapper
# (Issue #122), which always supplies the child stdin itself. Anything else
# is a HANG RISK and fails the guard.
#
# We scan two CLASSES of live external-CLI invocation:
#
#   (1) RESOLVED-PATH execs/probes: `"$resolved_realpath" <verb> ...`
#       (dispatch exec branches, AGY --help/auth probes, --version probe).
#
#   (2) BARE-NAME model-resolution / candidate probes: a bare CLI name
#       (`claude`, `codex`, `gemini`, `agy`, `gpt`, `opencode`) immediately
#       followed by a probe verb/flag (`--help`, `--version`, `auth`,
#       `models`, `list`, ...), typically INSIDE a `$( ... )` command
#       substitution in the `--model auto` resolution block (e.g.
#       `candidates="$(claude --help ... )"`). The original guard only
#       covered class (1); the codex Board-C blocker was exactly a class
#       (2) probe (`claude --help`, no `</dev/null`) that slipped through.
#
# The `python3 ... "$resolved_realpath" ...` line passes the path as a
# STRING ARG (not an exec) and is excluded. `command -v <cli>` and
# `command -v` lookups do NOT spawn the CLI (PATH lookup only) and are
# excluded. Comment lines (`#`) and usage/help heredoc text are excluded.
#
# Invocations may span multiple physical lines via backslash
# continuation (codex/gpt `exec`, opencode `run`), so the stdin redirect
# can live on a LATER line than the CLI token. We therefore assemble each
# invocation's full LOGICAL line (the start line plus all `\`-continued
# lines) before checking for a redirect.
guard_failures=0
total_guarded=0

# Read the whole wrapper, joining backslash-continued lines into one
# logical line, preserving the original start line number for reporting.
guard_report="$(awk '
  {
    raw = $0
    if (cont) {
      logical = logical " " raw
    } else {
      logical = raw
      startln = NR
    }
    if (raw ~ /\\[[:space:]]*$/) { cont = 1; next }
    cont = 0

    # Drop pure comment lines (leading-# logical lines): usage docs and the
    # recorded model_probe_command STRING are descriptive, not live execs.
    stripped = logical
    sub(/^[[:space:]]*/, "", stripped)
    if (stripped ~ /^#/) { logical=""; next }

    # python3 lines pass any CLI token as a string ARG, not an exec.
    if (logical ~ /python3/) { logical=""; next }

    is_invocation = 0

    # CLASS 1 — resolved-path exec/probe in command position.
    if (logical ~ /"\$resolved_realpath" (exec|run|auth|--help|--version|--sandbox|--permission-mode|-p)([[:space:]]|$)/) {
      is_invocation = 1
    }

    # CLASS 2 — bare-name model-resolution / candidate probe. A bare CLI
    # name directly followed by a probe verb/flag. `command -v <cli>` and
    # the recorded model_probe_command="..." STRING assignment are NOT live
    # execs and are excluded. We look for the CLI token in command position
    # (start of line or just after `$(` / `(` / `|` / `&&` / `||` / `;`).
    if (logical ~ /(^|[(|;&[:space:]]|\$\()(claude|codex|gemini|agy|gpt|opencode)[[:space:]]+(--help|--version|--list|list|models|model|auth|-h|-v)([[:space:]]|$)/) {
      # Exclude `command -v <cli>` (PATH lookup, does not spawn the CLI).
      if (logical !~ /command -v[[:space:]]+(claude|codex|gemini|agy|gpt|opencode)/) {
        # Exclude the recorded descriptive string assignment, which uses an
        # `=` immediately before the quoted probe string and never runs it.
        if (logical !~ /model_probe_command="(claude|codex|gemini|agy|gpt|opencode)/) {
          is_invocation = 1
        }
      }
    }

    if (!is_invocation) { logical=""; next }

    # SAFE if the logical command delivers the prompt on stdin (prompt-file
    # redirect) or detaches stdin (</dev/null). Otherwise it is a hang risk.
    # Issue #122: an invocation routed through the `run_dispatch_command`
    # wrapper is stdin-safe BY CONSTRUCTION — the wrapper always supplies the
    # child stdin from its 2nd positional arg (a prompt file, or /dev/null when
    # empty), so the child never inherits the never-EOF stdin of a
    # backgrounded runner.
    safe = (logical ~ /<"\$canonical_prompt_abs"/ || logical ~ /<"\$prompt_file"/ || logical ~ /<\/dev\/null/ || logical ~ /(^|[[:space:]])run_dispatch_command[[:space:]]/)
    printf "%s\t%d\t%s\n", (safe ? "SAFE" : "UNGUARDED"), startln, logical
    logical=""
  }
' "$wrapper")"

while IFS=$'\t' read -r verdict startln logical; do
  [[ -z "$verdict" ]] && continue
  total_guarded=$((total_guarded + 1))
  if [[ "$verdict" != "SAFE" ]]; then
    echo "  FAIL PART B unguarded external-CLI invocation (no prompt-stdin redirect, no </dev/null) at line $startln:"
    # Trim leading whitespace without an external process (SC2001-clean).
    trimmed="${logical#"${logical%%[![:space:]]*}"}"
    printf '    %s\n' "$trimmed"
    guard_failures=$((guard_failures + 1))
  fi
done <<<"$guard_report"

if [[ $total_guarded -eq 0 ]]; then
  echo "  FAIL PART B static guard matched ZERO external-CLI invocations — pattern drift, guard is not actually checking anything"
  guard_failures=$((guard_failures + 1))
fi

if [[ $guard_failures -eq 0 ]]; then
  echo "  PASS PART B all $total_guarded external-CLI exec/probe invocations detach stdin or deliver prompt on stdin"
else
  failures=$((failures + guard_failures))
fi

# ---------------------------------------------------------------------
if [[ $failures -gt 0 ]]; then
  echo "i92-stdin-detachment-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "i92-stdin-detachment-fixture: PASS"
