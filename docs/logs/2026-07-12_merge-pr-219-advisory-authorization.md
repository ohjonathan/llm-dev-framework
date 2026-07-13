---
id: log_20260712_merge-pr-219-advisory-authorization
type: log
status: complete
event_type: decision
source: codex
branch: codex/issue-205-opencode-sandbox-fs
created: 2026-07-12
---

# merge-pr-219-advisory-authorization

## Context

PR #219 publishes the `i205-sboxfs` implementation and its complete historical
lifecycle evidence. The product checks are green, but the strict lifecycle did
not complete: D.2 Round 7 ended with zero of three countable seats, and D.3,
D.5, post-board falsification, D.6, and Phase E certification remain withheld.
The PR therefore follows the exceptional advisory-merge precedent and must not
be described as strict-P3 or provider-limited completion.

## Goal

Record the maintainer's exact PR-specific action grant before marking PR #219
ready and merging it with a merge commit.

## Decision

The maintainer supplied the exact authorized action on 2026-07-13:

`yes, mark PR #219 ready and merge via merge commit`

This authorizes only the ready transition and merge-commit merge of PR #219.
It does not authorize issue #205 closure, a tag, a release, or any strict-P3 or
fallback certification claim.

## Rationale

Seven D.2 attempts did not produce a countable strict board, while focused and
full mechanical verification plus two independent PR falsification reviews did
not reproduce a product blocker. The maintainer chose to merge the product as
an explicitly disclosed advisory exception and defer the strict-board debt.

## Key Decisions

- Record `merge_authority.mode: explicit_action_grant` for PR #219 only.
- Preserve D.6 as withheld and preserve every failed or superseded evidence
  artifact byte-for-byte.
- Keep issue #205 open; issue closure remains a separate maintainer action.
- Do not create a tag or GitHub release.

## Alternatives Considered

- Run an eighth D.2 round: rejected for this cycle after seven non-certifying
  rounds and the maintainer's advisory-merge ruling.
- Claim provider-limited or operator-judged completion: rejected because neither
  lifecycle was executed or satisfied.
- Rewrite the historical Round-1 `Signature:` artifact: rejected because its
  artifact, raw capture, result, receipt, and attestation hashes are immutable.

## Impacts

- PR #219 may be marked ready and merged only by merge commit.
- Strict-P3 remains not certified; the deferred board debt remains visible.
- Move 2 may begin after the merge is verified on `main`.
- Issue #205 remains open after the PR merge.

## Testing

- `python3 examples/model-routing-opencode-fixture.py`: passed.
- Normative B.1 Round-8 `verify-family-dispatch --require-complete`: passed,
  three of three.
- Final pre-authorization `bash scripts/verify-all.sh`: passed; the opt-in live
  NeuralWatt probe was skipped in that final run, with its earlier attested GLM
  execution recorded separately.
- PR falsification comments: two approvals; the only minor historical-evidence
  note was reproduced, already superseded/annotated, and intentionally not
  mutated.
