---
id: log_20260525_issue-61-redispatch-evidence-repair-merged
type: log
status: active
event_type: release
source: codex
branch: main
created: 2026-05-25
---

# issue-61-redispatch-evidence-repair-merged

## Summary

Merged PR #62, the Issue #61 redispatch evidence repair framework fix,
after the follow-up review found all high-severity and blocking findings
resolved.

## Goal

Land the redispatch evidence repair safely, clean up the PR branch, and
archive the final Ontos session state on `main`.

## Key Decisions

- Marked draft PR #62 ready and merged it with a squash commit to keep
  `main` compact.
- Preserved the final polish from the last review by increasing wrapper
  capture nonce entropy to `secrets.token_hex(16)` before merge.
- Kept residual low-risk polish items as follow-up material rather than
  blocking the approved merge.

## Changes Made

- PR #62 merged to `main` as `d3fb723` (`Fix redispatch evidence repair
  (#62)`), closing Issue #61.
- Remote feature branch `codex/issue-61-redispatch-evidence-repair` was
  deleted by the merge and local remote-tracking refs were pruned.
- Local checkout is on `main` at `origin/main`.
- Final Ontos release/archive log recorded for the merge session.

## Alternatives Considered

- Leaving the PR as separate commits was rejected in favor of a squash
  merge because the branch included implementation plus review-follow-up
  commits for one cohesive fix.
- Deferring the nonce bump was acceptable, but it was cheap and removed
  the last explicit review question before merge.

## Impacts

`main` now contains the complete redispatch evidence repair: immutable
capture paths, capture/receipt supersession integrity, repair tooling
with audit metadata and locking, stderr hash validation, and docs/schema/
fixture coverage for adopter recovery.

## Testing

- `python3 examples/redispatch-evidence-repair-fixture.py`
- `python3 examples/v1_10_0-agy-substrate-fixture.py`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/verify-schema.sh`
- `scripts/llm-dev verify-live-docs`
- `git diff --check`
- `bash scripts/verify-all.sh`
- `ontos activate`
