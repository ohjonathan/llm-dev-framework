---
id: changelog-entry
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - approved_scope
  - validation_evidence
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

# Changelog Entry

Non-gating artifact accelerator (`lifecycle_effect: none`). It produces a
consistent changelog block from already-approved, landed scope and validation
evidence. It reshapes existing outcomes; it does not create or upgrade evidence,
certify review, or grant tag/release authority. A changelog entry documents
change; it does not cut a release. List only changes that actually landed, and
describe them truthfully.

## Added

- [new capability that landed]

## Changed

- [changed behavior that landed]

## Fixed

- [bug fix that landed]

_Populate only the sections that apply, from approved and landed scope; cite the
PR or commit for each line. Do not record a version tag or release date here —
tagging and release are separate maintainer actions outside the Artifact Library
boundary._
