---
id: log_20260521_v1-9-release-finalization
type: log
status: active
event_type: release
source: cli
branch: codex/v1.9-release-finalization
created: 2026-05-21
---

# v1.9 release finalization

## Summary

Finalized v1.9.0 release documentation after PR #23 merged. The slice
syncs local `main`, verifies the merged release, commits the D.2 /
D.2-r2 external review artifacts, opens the release-finalization PR,
and closes GitHub issues #10 and #11 as completed.

## Changes Made

- Fast-forwarded local `main` to PR #23 merge commit `ffd20dd`.
- Ran full verification on merged `main`.
- Created `codex/v1.9-release-finalization`.
- Marked v1.9.0 as released/complete across README, CHANGELOG,
  ROADMAP, framework doctrine, spec, tracker, manifest, and release
  log.
- Added `docs/retros/v1-9-adopter-retro-backlog-hardening-retro.md`.
- Committed D.2 and D.2-r2 external review-board artifacts from
  PR #23.
- Opened draft PR #24 for release finalization.
- Closed GitHub issues #10 and #11 with completion notes and explicit
  follow-up deferral language.

## Testing

- `bash scripts/verify-all.sh` on merged `main` -> PASS.
- `bash scripts/verify-schema.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml` -> PASS.
- `git diff --cached --check` -> PASS before finalization commit.
- `bash scripts/verify-all.sh` on `codex/v1.9-release-finalization`
  with committed review artifacts present -> PASS.

## Goal

Turn the merged v1.9 implementation into a clean release-finalization
state and close the original adopter-retro issues without losing the
external review provenance.

## Key Decisions

- Commit the D.2 / D.2-r2 review artifacts in the finalization PR
  rather than leaving them as local-only evidence.
- Keep automated review-family chain-depth reporting and live-doc
  stale-phrase sweeps as explicit future candidates, not v1.9.0
  blockers.
- Leave the release tag for after the finalization PR merges so any
  `v1.9.0` tag can point at the final release commit.

## Alternatives Considered

- Tagging immediately after PR #23 was rejected because release docs
  and provenance artifacts still needed to land.
- Committing review artifacts directly to `main` was avoided in favor
  of a normal draft PR.

## Impacts

v1.9.0 now has release-ready documentation and preserved review
evidence, while issues #10 and #11 are closed with a clear completion
trail. The only remaining release action is to review/merge PR #24 and
then tag the resulting `main` commit as `v1.9.0` if desired.
