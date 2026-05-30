---
id: log_20260530_repo-cleanup-hygiene
type: log
status: active
event_type: chore
source: codex
branch: main
created: 2026-05-30
---

# Repo cleanup hygiene

## Summary

Cleaned up repository hygiene issues found during a repo-health pass without
removing historical provenance artifacts. The work focused on Ontos metadata,
generated-file ignores, token verifier noise, and making retained artifact
directories self-documenting.

## Goal

Close the actionable cleanup items from the repo audit and leave the cleanup
ready to commit and push.

## Key Decisions

- Normalized invalid Ontos frontmatter `status` values to accepted enum values
  while preserving the prior lifecycle wording in `original_status`.
- Kept `.scratch-v1-9-5/` and `review-board/_invalidated/` because existing
  review-board records and fixtures reference them as provenance/audit
  artifacts.
- Fixed `verify-tokens.sh` to recognize optional orchestrator-only tokens such
  as `<CLI_AGY?>` instead of deleting a valid token.

## Changes Made

- Added generated-file ignores for Python cache files and local backup files.
- Added README files documenting why the tracked scratch and invalidated
  artifact directories are retained.
- Ran Ontos agent regeneration; `AGENTS.md` was content-current and now passes
  the staleness check.
- Cleared local generated clutter from the working tree.

## Alternatives Considered

- Deleting `.scratch-v1-9-5/` and `review-board/_invalidated/` was rejected
  because those paths are cited by historical review artifacts and verification
  fixtures.
- Removing `<CLI_AGY?>` from `tokens.md` was rejected because it is an
  intentional orchestrator-only token for the v1.10.0 AGY dispatch contract.

## Impacts

- Ontos frontmatter enum diagnostics are clean.
- `verify-tokens.sh` no longer emits a false unused-token warning for optional
  orchestrator-only tokens.
- Future local test runs should not leave Python cache files as visible
  worktree clutter.

## Testing

- `ontos doctor --frontmatter`
- `scripts/llm-dev verify-live-docs`
- `bash scripts/verify-tokens.sh`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/verify-all.sh`
- `git diff --check`
