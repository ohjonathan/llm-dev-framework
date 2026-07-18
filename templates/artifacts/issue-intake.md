---
id: issue-intake
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - issue_or_request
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

# Issue Intake

Non-gating artifact accelerator (`lifecycle_effect: none`). It converts a GitHub
issue or user request into framework-ready scope context. It reshapes an existing
request; it does not create evidence, confer scope authority, certify review, or
grant merge/release authority. Distinguish what is asked from what is proposed,
and mark unknowns rather than resolving them here.

## Problem

_The underlying problem or need, in the requester's terms._

[problem]

## Scope

- In scope: [what a change would address]
- Out of scope: [what it would not]
- Open questions: [unknowns to resolve before implementation]

## Acceptance

_Observable conditions that would satisfy the request. These are proposed
criteria, not a certification predicate and not an approval._

- [criterion]

## Context links

_Canonical references: related issues, specs, prior art. Link them; do not restate
them as new evidence._

- [links]
