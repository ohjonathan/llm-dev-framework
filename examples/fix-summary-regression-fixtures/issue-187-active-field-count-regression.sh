#!/usr/bin/env bash
set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$bundle"

nine="9"
pattern="${nine}-field|${nine} fields|all ${nine} fields|${nine}/${nine} fields|${nine} required fields|same ${nine}-field"
set +e
rg -n "$pattern" manifest docs/specs scripts examples framework.md playbook.md templates
status=$?
set -e

if [[ "$status" -eq 0 ]]; then
  echo "issue-187-active-field-count-regression: stale field-count reference found" >&2
  exit 1
fi

if [[ "$status" -eq 1 ]]; then
  exit 0
fi

echo "issue-187-active-field-count-regression: rg failed with status $status" >&2
exit "$status"
