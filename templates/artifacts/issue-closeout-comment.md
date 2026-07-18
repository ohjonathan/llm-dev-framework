---
id: issue-closeout-comment
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - landed_scope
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

# Issue Closeout Comment

Non-gating artifact accelerator (`lifecycle_effect: none`). It summarizes what
landed, its validation, caveats, and deferred release actions for a GitHub issue
thread. It reports existing outcomes; it does not create or upgrade evidence,
certify review, close the issue, or grant merge/release/tag authority. Closing the
issue and cutting any release remain separate maintainer actions. Describe
validation truthfully.

## What landed

_What actually merged or changed. Reference the PR/commit. Do not assert issue
closure — that is a separate maintainer action._

[summary + PR/commit refs]

## Validation

_The checks that ran and their real results. Mark held, incomplete, skipped, or
unavailable evidence explicitly._

- `[command]` → [result]

## Caveats

_Known limitations, follow-ups, or residual risk._

- [caveat]

## Deferred release actions

_Anything intentionally not done here (tag, release notes, downstream updates).
These are deferred — not authorized and not completed._

- [deferred action]
