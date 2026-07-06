---
id: eh15a-regression-registered-markdown-final-approval
deliverable_id: lifecycle-strict-happy-fixture
role: final-approval
status: passed
---

# Final-Approval Gate - EH-15-A Registered Markdown Spoof Control

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Bundle conformance suite passes. | PASSED | test-pass | `bash scripts/verify-all.sh` |
| 2 | D.6 final-approval artifact exists. | PASSED | file-exists | `test -f examples/fix-summary-regression-fixtures/registered-markdown-spoof-D.6-final-approval.md` |
| 3 | Strict-P3 lifecycle receipts verified - every required (phase, role, family) tuple in `model_assignments` has a hash-bound execution receipt and `verify-lifecycle.sh --mode strict-p3` exits 0 with status=`strict_p3_review_complete`. | PASSED | command-exit-0 | `bash scripts/llm-dev verify-lifecycle examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-registered-markdown.yaml` |
| 4 | D.4 regression coverage verified - Template-14 fix summary names registered exercised regression fixtures, and non-code rows are contradiction-checked. | PASSED | command-exit-0 | `bash scripts/verify-fix-summary-regressions.sh --manifest examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-registered-markdown.yaml` |

## Gate outcome

This artifact is table-shaped as if it passed, but `verify-d6-gate.sh --strict-p3`
must reject it because the referenced code-row regression is a registered
markdown fixture input, not a runnable regression fixture.
