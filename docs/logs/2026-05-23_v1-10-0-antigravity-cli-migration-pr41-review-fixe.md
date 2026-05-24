---
id: log_20260523_v1-10-0-antigravity-cli-migration-pr41-review-fixe
type: log
status: active
event_type: chore
source: codex
branch: codex/v1-10-0-agy-implementation-plan
created: 2026-05-23
---

# v1-10-0-antigravity-cli-migration-pr41-review-fixes

## Summary

Addressed the PR #41 local review findings for the v1.10.0 AGY migration
planning program. The round-1 Claude review artifacts were treated as advisory
input and the blocker/convergent findings were encoded where they materially
tightened downstream implementation contracts.

## Goal

Close review-raised loopholes before implementation slices begin, without
turning stylistic review comments into unnecessary churn.

## Key Decisions

- Added bilateral Allowed/Forbidden path locks to all code-touching downstream
  handoffs.
- Carried PR #39 cap-amendment and restamping rules into architecture,
  specs, tracker, and handoffs.
- Split F8 into F8a schema ownership and F8b verifier ownership, then added F17
  for the expected-cli-unavailable dispatch mismatch.
- Made `credential_class: unknown` and `cli-default-unknown` fail closed under
  active model restrictions.
- Kept `tokens.md` net-new tokens and the AGY `verify-all.sh` fixture loop owned
  by the probe/schema slice.

## Alternatives Considered

- Leaving expected-cli mismatch under F4 was rejected because ordinary fallback
  and explicit `expected_cli: agy` failure are different behaviors.
- Treating the review as fully canonical was rejected; only findings that
  reduced implementation ambiguity or preserved prior PR #39 conditions were
  applied.

## Changes Made

- Updated AGY architecture and specs for cap-amendment reuse, restamping scope,
  timeout regex robustness, raw stdout hash caveat, credential/model gates,
  overlay trust-boundary cases, fixture provenance, and post-flip kill-switch
  re-execution.
- Updated tracker fixture ownership and shared-file ownership.
- Updated all downstream handoffs for strict-P3 gating, restamping scope, and
  slice-specific forbidden paths.

## Impacts

Implementation slices now have clearer ownership and failure predicates. The
default flip remains blocked until F1-F17, direct probes, fixture provenance,
and post-flip kill-switch evidence exist.

## Testing

- `bash scripts/check-meta-orchestrator-handoff.sh` passed for all six AGY
  migration handoffs.
- `bash scripts/verify-frontmatter.sh` passed.
- `bash scripts/verify-all.sh` passed.
- `git diff --check` passed.
- `ontos map --sync-agents` regenerated the map and synced AGENTS.md, but exited
  with the pre-existing Ontos warnings/errors.
