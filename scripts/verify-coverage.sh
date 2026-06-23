#!/usr/bin/env bash
# verify-coverage.sh — v2 Wave 0 Board B coverage schema/fixture verifier.
#
# Freezes the SC-3 coverage SCHEMA + fixture SHAPE for the #86 review-
# coverage state (`coverage_complete`). Wave 0 does NOT wire the D.6 gate;
# this verifier asserts shape/behavior against the UNCHANGED engine plus
# the new coverage schema. The D.6 gate WIRING that computes/enforces
# `coverage_complete` is Wave 1.
#
# Checks:
#   1. manifest/coverage-manifest.schema.yaml parses as a valid draft-07
#      schema (check-jsonschema --check-metaschema).
#   2. The coverage-drift companion manifest validates against that schema.
#   3. examples/v2-wave0-falsifier-b-coverage-fixture.py passes (SC-3b:
#      adding the coverage binding does NOT change the strict_p3_core
#      verdict SET — fail-closed if it ever does).
#   4. examples/d6-strict-fixture-coverage-drift.md is well-formed and its
#      EXPECTED Wave-1 strict-P3 exit (nonzero) is recorded for the gate:
#      plain mode currently exits 0; strict-P3 currently exits nonzero
#      (manifest-required hard-fail today; Wave 1 replaces the reason with
#      the coverage-face reason — the expected exit is stable across the
#      wave boundary).
#
# Dependency: `check-jsonschema` (https://check-jsonschema.readthedocs.io/).
# Install:    pip install check-jsonschema   (or: pipx install check-jsonschema)
#
# Exit convention (matches verify-all.sh):
#   0 — all checks passed
#   2 — a required dependency is missing (treated as SKIP by verify-all)
#   1 — a check failed

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

schema="$bundle/manifest/coverage-manifest.schema.yaml"
drift_manifest="$bundle/examples/coverage-drift-manifest.yaml"
falsifier="$bundle/examples/v2-wave0-falsifier-b-coverage-fixture.py"
injectivity="$bundle/examples/v2-wave0-l2-digest-injectivity-fixture.py"
drift_fixture="$bundle/examples/d6-strict-fixture-coverage-drift.md"

fail=0

require_file() {
  if [[ ! -r "$1" ]]; then
    echo "verify-coverage: FAILED — required file missing: $1" >&2
    fail=1
    return 1
  fi
  return 0
}

require_file "$schema" || true
require_file "$drift_manifest" || true
require_file "$falsifier" || true
require_file "$injectivity" || true
require_file "$drift_fixture" || true
if [[ "$fail" -ne 0 ]]; then
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-coverage: SKIP — python3 is required" >&2
  exit 2
fi
if ! command -v check-jsonschema >/dev/null 2>&1; then
  echo "verify-coverage: SKIP — check-jsonschema is not installed" >&2
  echo "install:  pip install check-jsonschema   (or pipx install check-jsonschema)" >&2
  exit 2
fi

# 1. The coverage schema parses as a valid draft-07 schema.
echo "verify-coverage: validating $schema as draft-07 (--check-metaschema)"
if check-jsonschema --check-metaschema "$schema"; then
  echo "verify-coverage: OK (coverage schema is valid draft-07)"
else
  echo "verify-coverage: FAILED — coverage schema is not a valid draft-07 schema" >&2
  fail=1
fi

# 2. The coverage-drift companion manifest validates against the schema.
echo "verify-coverage: validating $drift_manifest against $schema"
if check-jsonschema --schemafile "$schema" "$drift_manifest"; then
  echo "verify-coverage: OK (coverage-drift manifest validates)"
else
  echo "verify-coverage: FAILED — coverage-drift manifest does not validate against schema" >&2
  fail=1
fi

# 3. SC-3b Falsifier-B: coverage binding does NOT change strict_p3_core.
echo "verify-coverage: running Falsifier-B fixture (strict_p3_core verdict identity)"
if python3 "$falsifier"; then
  echo "verify-coverage: OK (Falsifier-B passed; strict_p3_core verdict set unchanged)"
else
  echo "verify-coverage: FAILED — Falsifier-B fired or errored" >&2
  fail=1
fi

# 3b. Digest-preimage injectivity (ChatGPT PR#106 P1): the canonical
# review_scope_digest / tree-digest preimages must be INJECTIVE — distinct
# inputs must never alias the same digest (length-prefixed scope, NUL-delimited
# tree). Fail-closed if any crafted-collision pair aliases.
echo "verify-coverage: running L2 digest-injectivity fixture"
if python3 "$injectivity"; then
  echo "verify-coverage: OK (digest preimages injective; no collision)"
else
  echo "verify-coverage: FAILED — digest preimage collision (non-injective)" >&2
  fail=1
fi

# 4. SC-3a coverage-drift fixture: well-formed + record EXPECTED Wave-1 exit.
# Plain mode MUST pass (table well-formed, all-PASSED). Strict-P3 MUST exit
# nonzero (the EXPECTED Wave-1 coverage-drift exit, frozen here for the
# d6_strict_fixtures loop entry the orchestrator hand-merges into
# verify-all.sh). Wave 0 does NOT wire the gate; today the nonzero comes
# from the manifest-required hard-fail, and Wave 1 substitutes the
# coverage-face reason at the SAME expected exit code.
echo "verify-coverage: checking coverage-drift fixture shape + expected exits"
plain_got=0
bash "$here/verify-d6-gate.sh" "$drift_fixture" >/dev/null 2>&1 || plain_got=$?
if [[ "$plain_got" -eq 0 ]]; then
  echo "verify-coverage: OK (coverage-drift fixture passes plain mode, exit 0)"
else
  echo "verify-coverage: FAILED — coverage-drift fixture should pass plain mode (got exit $plain_got)" >&2
  fail=1
fi

strict_got=0
LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-d6-gate.sh" --strict-p3 "$drift_fixture" >/dev/null 2>&1 || strict_got=$?
# EXPECTED Wave-1 exit recorded for the d6_strict_fixtures loop:
#   examples/d6-strict-fixture-coverage-drift.md|--strict-p3|1
expected_strict_exit=1
if [[ "$strict_got" -eq "$expected_strict_exit" ]]; then
  echo "verify-coverage: OK (coverage-drift fixture strict-P3 exit=$strict_got matches expected Wave-1 exit=$expected_strict_exit)"
else
  echo "verify-coverage: FAILED — coverage-drift fixture strict-P3 exit=$strict_got, expected $expected_strict_exit" >&2
  fail=1
fi

if [[ "$fail" -ne 0 ]]; then
  echo "verify-coverage: FAILED" >&2
  exit 1
fi
echo "verify-coverage: OK (coverage schema + SC-3 fixtures verified; gate wiring is Wave 1)"
exit 0
