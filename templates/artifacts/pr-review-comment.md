---
id: pr-review-comment
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - finding
  - evidence
  - reproduction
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

# PR Review Comment

Non-gating artifact accelerator (`lifecycle_effect: none`). It shapes a single
piece of GitHub review feedback into finding, evidence, reproduction, and
suggested action. It records an advisory observation; it does not create or
upgrade evidence, certify review, set a verdict, or grant merge/release authority.
Cite the specific source of each claim and describe evidence truthfully.

## Finding

_One clear statement of the issue. Advisory unless a governed board says otherwise._

[finding]

## Evidence

_Point to the specific file/line, artifact, or test output. Do not fabricate
evidence or present an advisory observation as certified evidence._

[evidence — e.g. `path:line`, log excerpt, or a cited canonical artifact]

## Reproduction

_Exact steps or command to observe the issue, if applicable. Say so if it could
not be reproduced._

[steps or `command`]

## Suggested action

_What you propose. This is a suggestion, not an approval, certification, or merge
decision._

[suggested change]
