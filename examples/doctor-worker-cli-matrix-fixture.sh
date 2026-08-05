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
  /^  # SOURCED FROM THE FRAMEWORK, NOT FROM `script_dir`\./ { capture = 1 }
  capture { print }
  /NOTE legacy CLI present: gemini/ { if (capture) { print "  fi"; exit } }
' "$wrapper")"

if ! printf '%s' "$block" | grep -q 'for cli in claude codex agy'; then
  echo "doctor-worker-cli-matrix-fixture: FAIL could not extract the worker-CLI loop from $wrapper"
  echo "  (the loop was renamed or the probe list changed — update this fixture deliberately)"
  exit 1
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
    printf '#!/usr/bin/env bash\nprintf "%%s\\n" "%s"\nexit 0\n' "$agy_version" > "$bindir/agy"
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
# 5. THE REVIEWER'S CASE — AGY installed but BELOW the --print @file floor.
#
# Presence is necessary and not sufficient. An executable agy that cannot satisfy the version
# contract is the same `agy-version-incompatible` class cli-probe.sh reports, and it must be
# reported DISTINCTLY from both a healthy route and an absent binary.
# ---------------------------------------------------------------------------------------------
out="$(run_case agy_too_old yes no 'agy 1.0.9')"
expect_line    "5 agy-version-incompatible" "$out" "WARN worker CLI present but route unusable: agy"
expect_line    "5 agy-version-incompatible" "$out" "agy-version-incompatible"
expect_no_line "5 agy-version-incompatible" "$out" "PASS worker CLI: agy"
expect_no_line "5 agy-version-incompatible" "$out" "WARN worker CLI not installed: agy"

# A prerelease is refused for the same reason: its argv behaviour is unattested.
out="$(run_case agy_prerelease yes no 'agy 1.2.0-beta.1')"
expect_line    "5b agy-prerelease" "$out" "WARN worker CLI present but route unusable: agy"
expect_no_line "5b agy-prerelease" "$out" "PASS worker CLI: agy"

# An unparseable version string must fail closed, not read as healthy.
out="$(run_case agy_garbage yes no 'not-a-version')"
expect_line    "5c agy-unparseable" "$out" "WARN worker CLI present but route unusable: agy"
expect_no_line "5c agy-unparseable" "$out" "PASS worker CLI: agy"

# ---------------------------------------------------------------------------------------------
# 6. EXIT POLICY. Every case above is advisory: the block must never abort or signal failure.
#    If this ever needs changing, it is a deliberate policy decision, not a side effect.
# ---------------------------------------------------------------------------------------------
for spec in "advisory_absent no no ''" "advisory_unhealthy yes no 'agy 1.0.9'"; do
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
echo "doctor-worker-cli-matrix-fixture: OK (6 cases, 5 CLI combinations + exit policy)"
