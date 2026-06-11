#!/usr/bin/env bash
# Regression coverage for scripts/verify-gate-environment.sh (issue #64
# item 3; environment-setup failures must never be misread as
# product-behavior failures).
#
# Deliberately does NOT exercise verify-gate-commands.sh — the gate_env
# preflight inside that runner is covered by its own checks.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/verify-gate-environment.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "gate-env-fixture: SKIP (python3/pyyaml missing)"
  exit 0
fi

mf_required="$tmp/manifest-required.yaml"
cat >"$mf_required" <<'YAML'
manifest_version: "1.11.0"
id: gate-env-fixture
gate_env:
  - name: FIXTURE_GATE_PORT
    description: "Port the preview server binds for smoke checks."
    example: "FIXTURE_GATE_PORT=8131"
    required: true
    scope: smoke
  - name: FIXTURE_GATE_MODE
    description: "Render mode consumed by gate commands."
    required: true
    default: "fast"
  - name: FIXTURE_GATE_OPT
    description: "Optional verbosity toggle for gate output."
YAML

mf_default="$tmp/manifest-default.yaml"
cat >"$mf_default" <<'YAML'
manifest_version: "1.11.0"
id: gate-env-fixture-default
gate_env:
  - name: FIXTURE_GATE_MODE
    description: "Render mode consumed by gate commands."
    required: true
    default: "fast"
  - name: FIXTURE_GATE_OPT
    description: "Optional verbosity toggle for gate output."
YAML

mf_reserved="$tmp/manifest-reserved.yaml"
cat >"$mf_reserved" <<'YAML'
manifest_version: "1.11.0"
id: gate-env-fixture-reserved
gate_env:
  - name: PATH
    description: "Attempting to redeclare the shell search path."
    required: false
YAML

mf_none="$tmp/manifest-none.yaml"
cat >"$mf_none" <<'YAML'
manifest_version: "1.11.0"
id: gate-env-fixture-none
YAML

failures=0

# 1. required entry without default, unset in caller env -> exit 1 with
#    the environment-setup classification and the copy-pasteable example.
got=0
env -u FIXTURE_GATE_PORT bash "$script" --manifest "$mf_required" >"$tmp/unset.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]] && grep -qF "environment-setup" "$tmp/unset.out" \
  && grep -qF "FIXTURE_GATE_PORT=8131" "$tmp/unset.out" \
  && grep -qF "NOT a product-behavior failure" "$tmp/unset.out" \
  && grep -qF "UNSET — required" "$tmp/unset.out"; then
  echo "  PASS required-unset entry fails closed as environment-setup"
else
  echo "  FAIL required-unset expected exit=1 with environment-setup classification got=$got"
  cat "$tmp/unset.out"
  failures=$((failures + 1))
fi

# 2. required entry WITH default never blocks; STATE reports the default.
got=0
env -u FIXTURE_GATE_MODE bash "$script" --manifest "$mf_default" >"$tmp/default.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] && grep -qF 'unset (default "fast" available)' "$tmp/default.out" \
  && grep -qF "NAME / REQUIRED / SCOPE / STATE" "$tmp/default.out" \
  && grep -qF "verify-gate-environment: OK (2 gate_env entries checked)" "$tmp/default.out"; then
  echo "  PASS required-with-default passes and reports the default"
else
  echo "  FAIL default case expected exit=0 with default STATE got=$got"
  cat "$tmp/default.out"
  failures=$((failures + 1))
fi

# 3. reserved name PATH is rejected regardless of required/default.
got=0
bash "$script" --manifest "$mf_reserved" >"$tmp/reserved.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]] && grep -qF "gate-env-reserved-name" "$tmp/reserved.out" \
  && grep -qF "PATH may not be declared in gate_env" "$tmp/reserved.out"; then
  echo "  PASS reserved name PATH is rejected"
else
  echo "  FAIL reserved name expected exit=1 with gate-env-reserved-name got=$got"
  cat "$tmp/reserved.out"
  failures=$((failures + 1))
fi

# 4. with the required variable exported, the same manifest passes.
got=0
env FIXTURE_GATE_PORT=8131 bash "$script" --manifest "$mf_required" >"$tmp/set.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] && grep -qF "set (caller environment)" "$tmp/set.out" \
  && grep -qF "verify-gate-environment: OK (3 gate_env entries checked)" "$tmp/set.out"; then
  echo "  PASS exported required variable passes"
else
  echo "  FAIL exported case expected exit=0 got=$got"
  cat "$tmp/set.out"
  failures=$((failures + 1))
fi

# 5. no gate_env block at all -> OK, exit 0.
got=0
bash "$script" --manifest "$mf_none" >"$tmp/none.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] && grep -qF "verify-gate-environment: OK (no gate_env declared)" "$tmp/none.out"; then
  echo "  PASS manifest without gate_env passes"
else
  echo "  FAIL no-gate_env expected exit=0 got=$got"
  cat "$tmp/none.out"
  failures=$((failures + 1))
fi

# 6. --quiet suppresses the table on success only.
got=0
env FIXTURE_GATE_PORT=8131 bash "$script" --manifest "$mf_required" --quiet >"$tmp/quiet.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] && ! grep -qF "NAME / REQUIRED / SCOPE / STATE" "$tmp/quiet.out"; then
  echo "  PASS --quiet suppresses the table on success"
else
  echo "  FAIL --quiet success expected no table got=$got"
  cat "$tmp/quiet.out"
  failures=$((failures + 1))
fi
got=0
env -u FIXTURE_GATE_PORT bash "$script" --manifest "$mf_required" --quiet >"$tmp/quiet-fail.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]] && grep -qF "NAME / REQUIRED / SCOPE / STATE" "$tmp/quiet-fail.out"; then
  echo "  PASS --quiet still prints the table on failure"
else
  echo "  FAIL --quiet failure expected table got=$got"
  cat "$tmp/quiet-fail.out"
  failures=$((failures + 1))
fi

# --- --scope filter (issue #64 PR review): a required smoke-only
# variable must not block a gate-scoped preflight (this is what
# `llm-dev gate-preflight` runs), but still blocks the default
# full-environment check and the smoke-scoped check.
# mf_required's FIXTURE_GATE_PORT is required + scope: smoke.
got=0
env -u FIXTURE_GATE_PORT bash "$script" --manifest "$mf_required" --scope gate >"$tmp/scope-gate.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] && grep -qF "out of scope for --scope gate" "$tmp/scope-gate.out"; then
  echo "  PASS --scope gate ignores a required smoke-only variable (marked out of scope)"
else
  echo "  FAIL --scope gate expected exit=0 + out-of-scope state got=$got"
  cat "$tmp/scope-gate.out"
  failures=$((failures + 1))
fi
got=0
env -u FIXTURE_GATE_PORT bash "$script" --manifest "$mf_required" --scope smoke >"$tmp/scope-smoke.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]] && grep -qF "environment-setup" "$tmp/scope-smoke.out"; then
  echo "  PASS --scope smoke still blocks the required smoke variable"
else
  echo "  FAIL --scope smoke expected exit=1 got=$got"
  cat "$tmp/scope-smoke.out"
  failures=$((failures + 1))
fi
got=0
bash "$script" --manifest "$mf_required" --scope bogus >"$tmp/scope-bogus.out" 2>&1 || got=$?
if [[ "$got" -eq 2 ]]; then
  echo "  PASS invalid --scope value exits 2"
else
  echo "  FAIL invalid --scope expected exit=2 got=$got"
  failures=$((failures + 1))
fi

if [[ "$failures" -gt 0 ]]; then
  echo "gate-env-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "gate-env-fixture: PASS"
