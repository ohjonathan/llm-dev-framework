---
id: log_20260716_publish-guided-workflow-facade-proposal-pr
type: log
status: active
event_type: chore
source: cli
branch: codex/guided-workflow-facade-proposal
created: '2026-07-16'
depends_on:
  - guided-workflow-facade-and-adapter-proposal
---

# publish-guided-workflow-facade-proposal-pr

## Summary

Published the guided workflow facade and provider-neutral adapter proposal as
draft pull request #227 from an isolated branch based on `origin/main`.

## Goal

Create a narrowly scoped draft PR containing only the proposal and its Ontos
provenance while preserving unrelated local changes and unpublished `main`
history.

## Changes Made

- Created clean worktree
  `/Users/jonathanoh/Developer/workspaces/wt-guided-workflow-proposal` from
  exact `origin/main@5bdace4d`.
- Created branch `codex/guided-workflow-facade-proposal`.
- Added the proposal and proposal-authoring session log byte-for-byte from the
  reviewed source worktree.
- Committed `b83609b9` (`docs: propose guided workflow facade`).
- Pushed the branch and opened draft PR #227 targeting `main`.

## Key Decisions

- Did not branch from local `main`, which was 19 commits ahead of
  `origin/main` and had unrelated modified/untracked files.
- Staged only the proposal and its session log; did not use `git add -A`.
- Opened the PR as draft because the proposal still requests maintainer
  decisions about slice ownership and sequencing.

## Alternatives Considered

- Publishing directly from the original worktree was rejected because it
  would have included unrelated history or required disturbing user-owned
  changes.
- A ready-for-review PR was rejected because the user did not explicitly
  request ready status and the publish workflow defaults to draft.

## Impacts

- Draft PR #227 contains documentation only and targets `main` from an
  isolated, single-purpose branch.
- The original dirty worktree and its 19 unpublished commits remain untouched.
- No runtime, schema, verifier, CLI, lifecycle, or release behavior changed.

## Testing

- `gh auth status` — authenticated as `ohjonathan`.
- Proposal dependency files were confirmed present on `origin/main`.
- Source and isolated-worktree SHA-256 hashes matched for both copied files.
- `git diff --cached --check` and `git diff --check origin/main...HEAD` — pass.
- Before this publication log, the branch contained exactly one commit and two
  files over `origin/main`; the worktree was clean after push.
- `ontos activate` loaded the proposal as `spec/proposed`; its nonzero status
  remains caused by pre-existing repository frontmatter/duplicate-ID debt.
- `ontos map --sync-agents` was attempted after logging but could not complete
  because of the same pre-existing malformed YAML, duplicate ID, and enum
  diagnostics; unrelated files were left untouched.
