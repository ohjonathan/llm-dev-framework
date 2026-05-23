---
id: log_20260523_merge-pr-32-model-family-restrictions
type: log
status: active
event_type: release
source: codex
branch: main
created: 2026-05-23
---

# Merge PR 32 model-family restrictions

## Summary

Merged PR #32 into `main`, landing the follow-up that reframes v1.9.2
model restrictions as an all-family contract rather than a Gemini-only
feature. The PR was approved by alignment, peer, and adversarial review
agents before merge.

## Changes Made

- Marked PR #32 ready for review and merged it with a merge commit.
- Confirmed the remote feature branch was deleted after merge.
- Verified the isolated worktree is clean on updated `main`.
- Preserved the post-review clarification commit that documents
  `cli_capability_matrix.<family>.model_restrictions` as
  documentation-only until copied into dispatch intent policy.
- Preserved non-Gemini Claude fixture coverage proving model
  restrictions fail closed outside the Gemini family.

## Testing

- PR #32 review agents returned approve / approve-with-nits.
- Pre-merge validation on the PR branch included `verify-all`,
  `verify-schema`, both `check-handoff` runs, `verify-version-bump`,
  `verify-p3`, the model restriction fixture, and `git diff --check`.
- Post-merge cleanup confirmed `main` matches `origin/main` and the
  worktree has no generated cache artifacts.

## Goal

Archive the approved and merged model-family restriction follow-up so
the v1.9.2 release record reflects the all-family contract.

## Key Decisions

- Merged PR #32 as-is after applying the one actionable nit from review:
  a manifest comment clarifying that manifest-level model restrictions
  document policy, while runtime enforcement reads dispatch intents.
- Left local branches that are checked out in other worktrees untouched.
  Cleanup is limited to this merged worktree and stale remote refs.

## Alternatives Considered

- Renaming the large Gemini wrapper maintenance fixture was not part of
  this merge; the PR instead added non-Gemini cases inside the existing
  fixture to avoid disruptive file moves.
- No new schema version was created because the change clarifies the
  already-merged v1.9.2 contract rather than adding a new field.

## Impacts

- `main` now carries the generalized model-family restriction contract.
- Future reviewers can rely on both documentation and fixture evidence
  that restrictions apply beyond Gemini.
