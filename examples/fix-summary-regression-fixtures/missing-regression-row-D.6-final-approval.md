---
id: eh15a-regression-missing-row-final-approval
deliverable_id: lifecycle-strict-happy-fixture
role: final-approval
status: passed
---

# Final-Approval Gate — EH-15-A Missing Regression Row Control

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Bundle conformance suite passes. | PASSED | test-pass | `bash scripts/verify-all.sh` |
| 2 | D.6 final-approval artifact exists. | PASSED | file-exists | `test -f examples/fix-summary-regression-fixtures/missing-regression-row-D.6-final-approval.md` |
| 3 | Strict-P3 lifecycle receipts verified — every required (phase, role, family) tuple in `model_assignments` has a hash-bound execution receipt and `verify-lifecycle.sh --mode strict-p3` exits 0 with status=`strict_p3_review_complete`. | PASSED | command-exit-0 | `bash scripts/llm-dev verify-lifecycle examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-pass.yaml` |

## Gate outcome

This artifact intentionally omits the required `D.4 regression coverage verified`
row. Plain table validation may pass, but `verify-d6-gate.sh --strict-p3` must
reject it for v2.0.0+ manifests with `artifacts.fix_summary`.
