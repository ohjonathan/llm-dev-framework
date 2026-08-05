#!/usr/bin/env bash
# Deterministic doctor worker-CLI matrix (PR #272 falsification review, Finding 2).
#
# WHY THIS EXISTS. The gemini seat routes through the AGY substrate, not the retired standalone
# `gemini` CLI, and doctor's worker-CLI loop used to probe `gemini`. Reverting that loop — or
# quietly dropping the AGY version check — left every existing fixture green, because
# post-cutoff-legacy-gemini-warning-fixture.py stubs both binaries and never asserts the
# worker-CLI lines. A behaviour with no assertion is a behaviour that can be undone silently.
#
# WHAT IS PINNED, and deliberately no more: the exact PASS / WARN / NOTE lines doctor emits for
# each combination of installed binaries, and the fact that NONE of them changes doctor's exit
# status. Doctor is an ADVISORY inventory; `cli-probe.sh` owns dispatch readiness with its own
# halt classes and exit codes. This fixture must never grow an assertion that implies otherwise.
#
# The loop is extracted from the real wrapper rather than reimplemented, so a change to
# scripts/llm-dev is what this test sees. Runs as a self-test under scripts/verify-all.sh.

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
wrapper="$bundle/scripts/llm-dev"
health_lib="$bundle/scripts/_lib/agy-health.sh"

failures=()
fail() { failures+=("$1"); }

[[ -r "$wrapper" ]]    || { echo "doctor-worker-cli-matrix-fixture: FAIL wrapper not readable"; exit 1; }
[[ -r "$health_lib" ]] || { echo "doctor-worker-cli-matrix-fixture: FAIL agy-health.sh not readable"; exit 1; }

# Extract the worker-CLI block from the wrapper: from the `for cli in` line through the legacy
# gemini NOTE. Anchored on real markers so a rename is a loud extraction failure, not a silent
# empty test.
block="$(awk '
  /^  # WHY THIS LIST IS NOT `claude codex gemini`\./ { capture = 1 }
  capture { print }
  /NOTE legacy CLI present: gemini/ { if (capture) { print "  fi"; exit } }
' "$wrapper")"

if ! printf '%s' "$block" | grep -q 'for cli in claude codex agy'; then
  echo "doctor-worker-cli-matrix-fixture: FAIL could not extract the worker-CLI loop from $wrapper"
  echo "  (the loop was renamed or the probe list changed — update this fixture deliberately)"
  exit 1
fi

# The extracted block must be SINGULAR. PR #272 shipped a revision where a superseded rationale
# survived above its replacement: one paragraph claimed doctor performed "ONE bounded check ...
# the AGY version contract" while the paragraph below it said "NO LIVE CLI IS INVOKED HERE". Both
# were in the same block, and every behavioural case still passed, because duplicated COMMENTS
# change no behaviour. A reader would have believed whichever half they reached first.
if [[ "$(grep -c 'WHY THIS LIST IS NOT' <<<"$block")" -ne 1 ]]; then
  fail "block: the rationale header appears more than once — a superseded block survived its replacement"
fi
if grep -q 'ONE bounded check' <<<"$block"; then
  fail "block: retains the retired 'ONE bounded check' rationale, which contradicts presence-only"
fi
if [[ "$(grep -c 'for cli in claude codex agy' <<<"$block")" -ne 1 ]]; then
  fail "block: the worker-CLI loop appears more than once"
fi

tmproot="$(mktemp -d)"
trap 'rm -rf "$tmproot"' EXIT

# `fw` is what the wrapper uses to locate the shared library; point it at the real bundle.
run_case() {
  local name="$1" want_agy="$2" want_gemini="$3" agy_version="$4"
  local bindir="$tmproot/$name"
  mkdir -p "$bindir"

  # claude and codex are always present so the case names describe only the axis under test.
  for c in claude codex; do
    printf '#!/usr/bin/env bash\nexit 0\n' > "$bindir/$c"; chmod +x "$bindir/$c"
  done
  if [[ "$want_agy" == "yes" ]]; then
    if [[ "$agy_version" == "HANG" ]]; then
      # A stub that never returns. If doctor ever invokes agy again without a bound, this case
      # hangs the fixture — which is the point.
      printf '#!/usr/bin/env bash\nsleep 600\n' > "$bindir/agy"
    else
      printf '#!/usr/bin/env bash\nprintf "%%s\\n" "%s"\nexit 0\n' "$agy_version" > "$bindir/agy"
    fi
    chmod +x "$bindir/agy"
  fi
  if [[ "$want_gemini" == "yes" ]]; then
    printf '#!/usr/bin/env bash\nexit 0\n' > "$bindir/gemini"; chmod +x "$bindir/gemini"
  fi

  # Run the extracted block with a stubbed PATH. `set -e` is deliberately NOT used: the point is
  # that the block never aborts, so a non-zero exit here is itself a finding.
  # The block uses `local`, so it must run INSIDE a function — running it at top level would
  # abort on `local: can only be used in a function` and every case would silently take the
  # degraded branch, which is exactly the false green this fixture exists to prevent.
  PATH="$bindir:/usr/bin:/bin" bash -c "
    fw='$bundle'
    _probe() {
$block
    }
    _probe
  " 2>&1
}

expect_line() {
  local case_name="$1" out="$2" pattern="$3"
  grep -Fq -- "$pattern" <<<"$out" || fail "$case_name: expected line missing -> $pattern"
}
expect_no_line() {
  local case_name="$1" out="$2" pattern="$3"
  grep -Fq -- "$pattern" <<<"$out" && fail "$case_name: line must NOT appear -> $pattern"
  return 0
}

# ---------------------------------------------------------------------------------------------
# 1. AGY present (healthy) / gemini absent — the intended host shape.
# ---------------------------------------------------------------------------------------------
out="$(run_case agy_only yes no 'agy 1.1.10')"
expect_line    "1 agy-present-gemini-absent" "$out" "PASS worker CLI: claude"
expect_line    "1 agy-present-gemini-absent" "$out" "PASS worker CLI: codex"
expect_line    "1 agy-present-gemini-absent" "$out" "PASS worker CLI: agy"
expect_no_line "1 agy-present-gemini-absent" "$out" "NOTE legacy CLI present: gemini"

# ---------------------------------------------------------------------------------------------
# 2. AGY absent / gemini present — THE ORIGINAL FALSE GREEN. A legacy binary must not stand in.
# ---------------------------------------------------------------------------------------------
out="$(run_case gemini_only no yes '')"
expect_line "2 agy-absent-gemini-present" "$out" "WARN worker CLI not installed: agy"
expect_line "2 agy-absent-gemini-present" "$out" "NOTE legacy CLI present: gemini"
expect_no_line "2 agy-absent-gemini-present" "$out" "PASS worker CLI: agy"
# The retired binary must never be probed as a seat in its own right.
expect_no_line "2 agy-absent-gemini-present" "$out" "PASS worker CLI: gemini"

# ---------------------------------------------------------------------------------------------
# 3. Both present — AGY satisfies the seat; gemini is legacy information only.
# ---------------------------------------------------------------------------------------------
out="$(run_case both yes yes 'agy 1.1.10')"
expect_line "3 both-present" "$out" "PASS worker CLI: agy"
expect_line "3 both-present" "$out" "NOTE legacy CLI present: gemini"
expect_no_line "3 both-present" "$out" "PASS worker CLI: gemini"

# ---------------------------------------------------------------------------------------------
# 4. Neither present.
# ---------------------------------------------------------------------------------------------
out="$(run_case neither no no '')"
expect_line "4 neither-present" "$out" "WARN worker CLI not installed: agy"
expect_no_line "4 neither-present" "$out" "NOTE legacy CLI present: gemini"
expect_no_line "4 neither-present" "$out" "PASS worker CLI: agy"

# ---------------------------------------------------------------------------------------------
# 5. THE MERGE-BLOCKER CASE — a HANGING `agy`. doctor must not invoke the binary at all.
#
# An earlier revision ran `agy --version` unbounded, and a sleeping stub hung doctor past an
# external two-second timeout. `command -v` never executes the binary, so the guarantee is
# structural: there is nothing to bound because nothing is run.
#
# This case is itself bounded externally. If doctor regains an unbounded live call, this does not
# hang the suite forever — it fails on the deadline and names the cause.
# ---------------------------------------------------------------------------------------------
# Build the hanging stub, then run the block under a hard external bound. The bound is perl-based
# because GNU `timeout` is absent on stock macOS and this fixture must be deterministic on both.
hangdir="$tmproot/agy_hang"
mkdir -p "$hangdir"
for c in claude codex; do printf '#!/usr/bin/env bash\nexit 0\n' > "$hangdir/$c"; chmod +x "$hangdir/$c"; done
printf '#!/usr/bin/env bash\nsleep 600\n' > "$hangdir/agy"; chmod +x "$hangdir/agy"

printf '%s\n' "$block" > "$tmproot/block.sh"
hang_out="$(PATH="$hangdir:/usr/bin:/bin" perl -e '
  my $pid = fork();
  if ($pid == 0) { setpgrp(0,0); exec(@ARGV) or exit 127; }
  local $SIG{ALRM} = sub { kill("KILL", -$pid); waitpid($pid, 0); exit 124 };
  alarm 5; waitpid($pid, 0); alarm 0; exit($? >> 8);
' bash -c "fw='$bundle'; . '$tmproot/block.sh'" 2>&1)"
hang_rc=$?

if [[ $hang_rc -eq 124 ]]; then
  fail "5 hanging-agy: the block did NOT return within 5s — it is invoking agy without a bound"
else
  expect_line    "5 hanging-agy" "$hang_out" "PASS worker CLI: agy"
  expect_no_line "5 hanging-agy" "$hang_out" "WARN worker CLI not installed: agy"
fi

# The structural guarantee, asserted on the SOURCE as well as the behaviour. Comment lines are
# stripped first: the block's rationale legitimately mentions `agy --version` while explaining why
# it is NOT called, and matching that text would be a false positive.
if printf '%s\n' "$block" | sed 's/#.*//' | grep -qE '"\$cli" *--version|agy *--version|--help'; then
  fail "5 hanging-agy: the worker-CLI block invokes a CLI directly; every live probe must be bounded (cli-probe.sh owns that)"
fi

# ---------------------------------------------------------------------------------------------
# 6. EXIT POLICY. Every case above is advisory: the block must never abort or signal failure.
#    If this ever needs changing, it is a deliberate policy decision, not a side effect.
# ---------------------------------------------------------------------------------------------
for spec in "advisory_absent no no x" "advisory_present yes no x"; do
  # shellcheck disable=SC2086
  set -- $spec
  name="$1"; a="$2"; g="$3"; v="${4:-}"
  PATH="$tmproot/x:/usr/bin:/bin" >/dev/null 2>&1 || true
  if ! run_case "$name" "$a" "$g" "$(printf '%s' "$v" | tr -d "'")" >/dev/null 2>&1; then
    fail "6 exit-policy: the worker-CLI block returned non-zero for $name; doctor's CLI lines are advisory"
  fi
done

if ((${#failures[@]})); then
  printf 'doctor-worker-cli-matrix-fixture: FAIL\n'
  printf '  - %s\n' "${failures[@]}"
  exit 1
fi
echo "doctor-worker-cli-matrix-fixture: OK (5 CLI combinations incl. hanging agy + exit policy)"
