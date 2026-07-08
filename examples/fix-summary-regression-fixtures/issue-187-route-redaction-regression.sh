#!/usr/bin/env bash
set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

python3 "$bundle/examples/model-routing-redaction-fixture.py"
