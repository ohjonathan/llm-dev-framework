---
id: falsification-adjudication
version: 1.0.0
category: maintainer-handoff
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - falsification_review
  - manifest
may_reference:
  - docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md
must_not_claim:
  - strict-P3 evidence
  - review certification
  - D.6 approval
  - merge readiness
  - release authority
---

# Falsification Adjudication

Thin advisory accelerator for the implementation orchestrator's dispositions:
accepted blocker, accepted nonblocking, rejected not reproducible, rejected
invalid invariant, out of scope, or needs more evidence. It records evidence and
follow-up decisions without granting certification authority.
