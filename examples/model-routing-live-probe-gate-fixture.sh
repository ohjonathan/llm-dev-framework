#!/usr/bin/env bash
# Pin the release-gate/live-smoke split for the Neuralwatt/OpenCode probe.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
verify_all="$bundle/scripts/verify-all.sh"

echo "::: model-routing-live-probe-gate-fixture :::"

require() {
  local label="$1"
  local needle="$2"
  if grep -Fq "$needle" "$verify_all"; then
    echo "  PASS $label"
  else
    echo "  FAIL $label" >&2
    return 1
  fi
}

require "default gate is controlled by explicit live-probe env flag" "LLM_DEV_VERIFY_LIVE_PROBES"
require "default path records a skip, not a failure" 'skipped+=("model-routing-neuralwatt-opencode-live-probe.py")'
require "opt-in path still invokes the live probe" 'python3 "$bundle/examples/model-routing-neuralwatt-opencode-live-probe.py"'

echo "PASS model-routing-live-probe-gate-fixture"
