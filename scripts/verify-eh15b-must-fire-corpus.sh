#!/usr/bin/env bash
# verify-eh15b-must-fire-corpus.sh -- EH-15-B shared negative-controls corpus.

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

corpus_dir="$bundle/examples/eh15b-must-fire-corpus"
corpus_py="$corpus_dir/corpus.py"
fixture_py="$corpus_dir/fixture.py"
readme="$corpus_dir/README.md"

fail=0

require_file() {
  if [[ ! -r "$1" ]]; then
    echo "verify-eh15b-must-fire-corpus: FAILED -- required file missing: $1" >&2
    fail=1
  fi
}

require_dir() {
  if [[ ! -d "$1" ]]; then
    echo "verify-eh15b-must-fire-corpus: FAILED -- required dir missing: $1" >&2
    fail=1
  fi
}

require_dir "$corpus_dir"
require_file "$corpus_py"
require_file "$fixture_py"
require_file "$readme"
require_file "$bundle/scripts/_lib/shadow_equivalence.py"
if [[ "$fail" -ne 0 ]]; then
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-eh15b-must-fire-corpus: SKIP -- python3 is required" >&2
  exit 2
fi

echo "verify-eh15b-must-fire-corpus: running corpus fixture"
if python3 "$fixture_py"; then
  echo "verify-eh15b-must-fire-corpus: OK"
else
  echo "verify-eh15b-must-fire-corpus: FAILED" >&2
  exit 1
fi
