---
id: pr-description
version: 1.0.0
category: github-adapter
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
required_inputs:
  - scope_or_issue
  - validation_evidence
  - changed_paths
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

# PR Description

Non-gating artifact accelerator (`lifecycle_effect: none`). It reshapes
already-known scope and validation context into a pull-request body. It does not
create or upgrade evidence, certify review, or grant merge/release authority —
certification still comes from lifecycle evidence and verifiers, not from this
prose. Cite canonical artifacts, tests, and commits rather than restating them as
new evidence, and describe evidence truthfully: mark anything held, incomplete,
skipped, or unavailable as such.

## Summary

_What this PR changes and why, in two or three sentences. Do not assert a review
outcome, certification, or merge readiness._

[summary]

## Scope and linked issue

- Linked issue: [#NNN or scope artifact]
- In scope: [what this PR does]
- Out of scope / deferred: [what it intentionally does not do]

## Validation

_List the checks you actually ran and their real outcomes. Mark held, incomplete,
skipped, or unavailable evidence explicitly. Do not write "all checks passed",
"certified", or "merge-ready" — state what the gates actually reported._

- `[command]` → [result: pass / fail / skipped — reason]

## Risk and rollback

- Risk: [what could regress, and blast radius]
- Rollback: [how to revert if needed]
