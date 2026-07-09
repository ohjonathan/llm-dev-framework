---
id: post-board-falsification-request
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - manifest
  - reviewed_diff_or_pr
  - strict_p3_board_summary
may_reference:
  - docs/v2/falsification-review-charter.md
  - docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md
must_not_claim:
  - strict-P3 evidence
  - review certification
  - D.6 approval
  - merge readiness
  - release authority
---

# Post-Board Falsification Request

Thin advisory accelerator for the pass after strict-P3 concurrence and before
D.6. The request says to assume the board approved and still missed something.
It is not a board dispatch, receipt, verifier, or final-approval artifact.
