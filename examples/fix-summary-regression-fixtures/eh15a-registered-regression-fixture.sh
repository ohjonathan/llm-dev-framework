#!/usr/bin/env bash
# EH-15-A registered runnable fixture. Its path is intentionally cited from
# Template-14 Regression Coverage code rows and visibly exercised by
# verify-all.sh.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/../.." && pwd)"

expect_exit() {
  local want="$1"
  local label="$2"
  shift 2
  local got=0
  "$@" >/dev/null 2>&1 || got=$?
  if [[ "$got" -ne "$want" ]]; then
    echo "eh15a-registered-regression-fixture: FAIL $label expected=$want got=$got" >&2
    return 1
  fi
  echo "  PASS $label exit=$got"
}

expect_exit 0 "passing D.4 fixture" \
  bash "$bundle/scripts/verify-fix-summary-regressions.sh" \
  "$here/pass-D.4-fix-summary.md"
expect_exit 1 "absent/unrun D.4 fixture negative" \
  bash "$bundle/scripts/verify-fix-summary-regressions.sh" \
  "$here/absent-unrun-D.4-fix-summary.md"
expect_exit 1 "present-but-unregistered D.4 spoof negative" \
  bash "$bundle/scripts/verify-fix-summary-regressions.sh" \
  "$here/present-mentioned-spoof-D.4-fix-summary.md"
expect_exit 1 "registered-markdown D.4 spoof negative" \
  bash "$bundle/scripts/verify-fix-summary-regressions.sh" \
  "$here/registered-markdown-spoof-D.4-fix-summary.md"
expect_exit 1 "non-code contradiction D.4 negative" \
  bash "$bundle/scripts/verify-fix-summary-regressions.sh" \
  "$here/non-code-code-touch-D.4-fix-summary.md"

expect_exit 0 "D.6 positive fixture" \
  env LLM_DEV_TEST_FIXTURE=1 bash "$bundle/scripts/verify-d6-gate.sh" \
  --strict-p3 \
  --skip-dispatch-verification \
  --manifest "$bundle/examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-pass.yaml" \
  "$here/pass-D.6-final-approval.md"
expect_exit 1 "D.6 absent/unrun negative" \
  env LLM_DEV_TEST_FIXTURE=1 bash "$bundle/scripts/verify-d6-gate.sh" \
  --strict-p3 \
  --skip-dispatch-verification \
  --manifest "$bundle/examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-absent-unrun.yaml" \
  "$here/absent-unrun-D.6-final-approval.md"
expect_exit 1 "D.6 present-but-unregistered spoof negative" \
  env LLM_DEV_TEST_FIXTURE=1 bash "$bundle/scripts/verify-d6-gate.sh" \
  --strict-p3 \
  --skip-dispatch-verification \
  --manifest "$bundle/examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-present-spoof.yaml" \
  "$here/present-mentioned-spoof-D.6-final-approval.md"
expect_exit 1 "D.6 registered-markdown spoof negative" \
  env LLM_DEV_TEST_FIXTURE=1 bash "$bundle/scripts/verify-d6-gate.sh" \
  --strict-p3 \
  --skip-dispatch-verification \
  --manifest "$bundle/examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-registered-markdown.yaml" \
  "$here/registered-markdown-spoof-D.6-final-approval.md"
expect_exit 1 "D.6 missing-row negative" \
  env LLM_DEV_TEST_FIXTURE=1 bash "$bundle/scripts/verify-d6-gate.sh" \
  --strict-p3 \
  --skip-dispatch-verification \
  --manifest "$bundle/examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-pass.yaml" \
  "$here/missing-regression-row-D.6-final-approval.md"

echo "eh15a-registered-regression-fixture: PASS"
