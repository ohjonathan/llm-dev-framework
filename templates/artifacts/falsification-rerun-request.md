---
id: falsification-rerun-request
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - prior_finding
  - fix_summary_or_diff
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

# Falsification Rerun Request

Thin advisory accelerator for same-session targeted closure of a known finding
or a fresh broad pass after an invariant-changing fix. It does not replace D.4,
D.5, D.6, or EH-15 regression coverage.
