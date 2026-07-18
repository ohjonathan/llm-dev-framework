---
id: review-response-matrix
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - reviewer_findings
may_reference:
  - docs/v2/artifact-library.md
  - docs/v2/artifact-library-proposal.md
must_not_claim:
  - evidence creation
  - evidence upgrade
  - review certification
  - strict-P3 evidence
  - strict-P3 certification
  - D.6 approval
  - merge readiness
  - merge authority
  - issue closure authority
  - tag authority
  - release authority
---

# Review Response Matrix

Non-gating artifact accelerator (`lifecycle_effect: none`). It tracks each
reviewer finding through disposition, change, evidence, and residual risk so a
response set stays consistent. It organizes existing review outputs; it does not
create or upgrade evidence, certify review, resolve a board verdict, or grant
merge/release authority. Record dispositions and evidence truthfully, and keep
open or deferred findings visible.

| Finding | Disposition | Change | Evidence | Residual risk |
| --- | --- | --- | --- | --- |
| [reviewer finding] | [accepted / deferred / declined — reason] | [what changed, or none] | [`path:line`, test, or cited artifact] | [none / describe] |

_Disposition is your response to a finding, not a certification of it. "Accepted"
means a change was made; it does not assert that review is complete or that the
change is certified. Findings left open or deferred stay in the table._
