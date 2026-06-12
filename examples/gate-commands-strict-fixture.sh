#!/usr/bin/env bash
# Regression coverage for the v1.11.1 verify-gate-commands.sh strict-mode
# migration (set -u → set -euo pipefail).
#
# Pre-v1.11.1, a failing python extraction (e.g. malformed manifest
# YAML) left an empty rows file and the script continued to a clean
# "OK (0 passed)" exit — a false pass. The strict migration must also
# NOT regress the intentional non-zero sites:
#   - gate commands EXPECTED to fail (expect: exit-nonzero) still pass;
#   - a really-failing exit-0 gate still produces exit 1, not a crash;
#   - regex/literal/numeric expectations on large (> pipe buffer)
#     command output do not flip to spurious SIGPIPE failures under
#     pipefail.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/verify-gate-commands.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  # exit 2 so the verify-all.sh ledger records a skip, not a pass
  # (D.2 review PEER-3).
  echo "gate-commands-strict-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi

failures=0

# Case 1: malformed YAML must exit 2 (pre-fix: false-pass exit 0).
printf 'manifest_version: "1.11.0"\nid: broken\ngate_prerequisites: [unclosed\n' >"$tmp/broken.yaml"
rc=0
out="$(bash "$script" --manifest "$tmp/broken.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 2 ]] && grep -q "could not extract gate rows" <<<"$out"; then
  echo "  PASS malformed manifest YAML exits 2 instead of false-passing"
else
  echo "  FAIL expected exit 2 + extraction diagnostic for malformed YAML, got exit $rc"
  failures=$((failures + 1))
fi

# Case 2: mixed gates — expected-fail passes, real failure fails the
# run, and a >64KB-output regex gate is not SIGPIPE-poisoned.
cat >"$tmp/gates.yaml" <<'YAML'
manifest_version: "1.11.0"
id: gate-commands-strict-fixture
scope:
  cardinality_assertions:
    - name: count-ok
      command: "echo 3"
      expect: "gte:2"
gate_prerequisites:
  - id: G-expected-fail
    category: test
    verification: { command: "false", expect: "exit-nonzero" }
  - id: G-real-fail
    category: test
    verification: { command: "false", expect: "exit-0" }
  - id: G-big-regex
    category: test
    verification: { command: "yes AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA | head -8000; echo NEEDLE-XYZ", expect: "regex:NEEDLE-XYZ" }
YAML
rc=0
out="$(bash "$script" --manifest "$tmp/gates.yaml" 2>&1)" || rc=$?
checks_ok=1
grep -q "PASS  gate/G-expected-fail" <<<"$out" || checks_ok=0
grep -q "FAIL  gate/G-real-fail" <<<"$out" || checks_ok=0
grep -q "PASS  gate/G-big-regex" <<<"$out" || checks_ok=0
grep -q "PASS  cardinality/count-ok" <<<"$out" || checks_ok=0
if [[ $rc -eq 1 && $checks_ok -eq 1 ]]; then
  echo "  PASS mixed gates: expected-fail tolerated, real failure fatal, big-output regex unaffected"
else
  echo "  FAIL mixed-gate run mismatch (exit $rc); output was:"
  printf '%s\n' "$out" | sed 's/^/    /'
  failures=$((failures + 1))
fi

# Case 3: all-green manifest still exits 0.
cat >"$tmp/green.yaml" <<'YAML'
manifest_version: "1.11.0"
id: gate-commands-strict-fixture-green
gate_prerequisites:
  - id: G-pass
    category: test
    verification: { command: "true", expect: "exit-0" }
YAML
rc=0
bash "$script" --manifest "$tmp/green.yaml" >/dev/null 2>&1 || rc=$?
if [[ $rc -eq 0 ]]; then
  echo "  PASS all-green manifest still exits 0"
else
  echo "  FAIL expected exit 0 for all-green manifest, got exit $rc"
  failures=$((failures + 1))
fi

# Case 4 (D.2 review ADV-3): a malformed numeric threshold ("gte:")
# must fail closed as malformed, not coerce to 0 and pass.
cat >"$tmp/malformed-expect.yaml" <<'YAML'
manifest_version: "1.11.0"
id: gate-commands-strict-fixture-malformed
scope:
  cardinality_assertions:
    - name: bad-empty-n
      command: "echo 5"
      expect: "gte:"
YAML
rc=0
out="$(bash "$script" --manifest "$tmp/malformed-expect.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "malformed numeric expectation" <<<"$out"; then
  echo "  PASS malformed threshold 'gte:' fails closed"
else
  echo "  FAIL expected exit 1 + malformed-expectation diagnostic, got exit $rc"
  failures=$((failures + 1))
fi

if [[ $failures -gt 0 ]]; then
  echo "gate-commands-strict-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "gate-commands-strict-fixture: PASS"
