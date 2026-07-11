#!/usr/bin/env bash
# Issue #201 D.4 regression wrapper: the capability harness and the shared
# #199 advisory-falsification corpus must both remain green together.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/../.." && pwd)"

python3 "$bundle/examples/model-capability-assess-fixture.py"
bash "$bundle/scripts/verify-falsification-loop.sh"
