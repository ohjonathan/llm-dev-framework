#!/usr/bin/env bash
set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

python3 "$bundle/examples/v1_10_3-pr160-hardening-fixture.py"
