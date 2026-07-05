#!/usr/bin/env bash
# verify-c4-shadow-equivalence.sh — v2 Wave-4 C4 (SC-4) shadow-equivalence
# verifier (Board E input).
#
# Proves the SC-4 comparison harness (scripts/_lib/shadow_equivalence.py) is a
# FALSIFIABLE `shadow == reconstructed` gate under the FROZEN S5 protocol
# (docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md). It:
#
#   1. structurally sanity-checks the fixture corpus directory
#      (examples/v2-wave4-c4-shadow-equivalence-fixtures/) and the comparator
#      library;
#   2. RUNS the runnable test suite
#      (examples/v2-wave4-c4-shadow-equivalence-fixtures.py) and passes/fails on
#      its exit code.
#
# The suite asserts every S5 §6 check: all nine §4.2 corpus rows, all FOUR S1
# recovery-enum values, the unit comparator rules (JCS key-order pass; each
# selected field fails one-at-a-time; optional-present-one-side fails;
# non-selected diff => recorded-delta; unclassified => fail-closed), the
# LOAD-BEARING negative non-vacuity controls (known-divergent sequence /
# route_resolution_id block and NAME the field; same-source and before==after
# controls REJECTED as non-discharging), and the SC-2 report-wall content
# assertions (no receipt evidence / trust-tier / C5 approval; reconstruction
# named scheduling-authoritative until C4 pass + separate C5).
#
# FULLY LOCAL / CREDENTIAL-FREE: pure python over local fixtures. It never shells
# to a provider, so it belongs in the credential-free verify set. (The
# orchestrator owns registration in verify-all.sh; this script does NOT register
# itself.)
#
# Exit convention (matches verify-all.sh):
#   0 — all checks passed
#   2 — a required dependency is missing (treated as SKIP by verify-all)
#   1 — a check failed

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

lib="$bundle/scripts/_lib/shadow_equivalence.py"
corpus_dir="$bundle/examples/v2-wave4-c4-shadow-equivalence-fixtures"
corpus_py="$corpus_dir/corpus.py"
corpus_readme="$corpus_dir/README.md"
suite="$bundle/examples/v2-wave4-c4-shadow-equivalence-fixtures.py"

fail=0

require_file() {
  if [[ ! -r "$1" ]]; then
    echo "verify-c4-shadow-equivalence: FAILED — required file missing: $1" >&2
    fail=1
    return 1
  fi
  return 0
}

require_dir() {
  if [[ ! -d "$1" ]]; then
    echo "verify-c4-shadow-equivalence: FAILED — required dir missing: $1" >&2
    fail=1
    return 1
  fi
  return 0
}

# 1. Structural sanity of the comparator + corpus.
require_file "$lib" || true
require_dir "$corpus_dir" || true
require_file "$corpus_py" || true
require_file "$corpus_readme" || true
require_file "$suite" || true
if [[ "$fail" -ne 0 ]]; then
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-c4-shadow-equivalence: SKIP — python3 is required" >&2
  exit 2
fi

# 1b. The corpus module must declare exactly the nine S5 §4.2 fixture classes.
echo "verify-c4-shadow-equivalence: sanity-checking the fixture corpus"
corpus_ok=0
python3 - "$corpus_dir" <<'PY' || corpus_ok=$?
import sys
sys.path.insert(0, sys.argv[1])
import corpus
expected = {
    "clean-terminal", "recoverable-open", "recoverable-open-mid-cancel",
    "recoverable-interrupted-attempt", "terminal-unrecoverable",
    "retry-chain-spine", "fallback-chain-spine", "partial-store",
    "known-divergent-pair",
}
got = set(corpus.FIXTURE_CLASSES)
if got != expected:
    print(f"corpus classes {sorted(got)} != expected {sorted(expected)}",
          file=sys.stderr)
    sys.exit(1)
fixtures = corpus.all_fixtures()
if len(fixtures) != 9:
    print(f"corpus has {len(fixtures)} fixtures, expected 9", file=sys.stderr)
    sys.exit(1)
# every fixture is a {store-seed, reconstruction-input} pair.
for fx in fixtures:
    for key in ("store_seed", "reconstruction_input", "run_id", "class"):
        if key not in fx:
            print(f"fixture {fx.get('class')} missing {key!r}", file=sys.stderr)
            sys.exit(1)
print("corpus OK (nine S5 §4.2 rows, each a store-seed/reconstruction pair)")
PY
if [[ "$corpus_ok" -ne 0 ]]; then
  echo "verify-c4-shadow-equivalence: FAILED — corpus structural check failed" >&2
  exit 1
fi

# 2. Run the runnable test suite (asserts all S5 §6 checks; fail-closed).
echo "verify-c4-shadow-equivalence: running the SC-4 comparator test suite"
if python3 "$suite"; then
  echo "verify-c4-shadow-equivalence: OK (SC-4 comparator + corpus verified)"
else
  echo "verify-c4-shadow-equivalence: FAILED — SC-4 test suite reported a failure" >&2
  exit 1
fi

exit 0
