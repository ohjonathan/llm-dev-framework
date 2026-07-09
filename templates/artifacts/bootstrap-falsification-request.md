---
id: bootstrap-falsification-request
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - manifest
  - handoff_or_scope_artifact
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

# Bootstrap Falsification Request

Thin advisory accelerator for a human/operator request before implementation
starts. It preserves the falsification stance and asks the reviewer to attack
manifest, handoff, scope, and gate deadlocks. It is not a lifecycle artifact.
