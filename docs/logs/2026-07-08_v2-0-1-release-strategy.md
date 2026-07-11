---
id: log_20260708_v2-0-1-release-strategy
type: log
status: active
event_type: release
source: codex
branch: main
created: 2026-07-08
---

# v2.0.1 release strategy

## Summary

Reviewed the post-v2.0.0 repository state and GitHub metadata to plan a
v2.0.1 patch release. Current `main`/`origin/main` is
`62100d63` (PR #194). The latest published release is `v2.0.0`; no `v2.0.1`
tag or GitHub release exists yet. GitHub confirms issues #187, #188, #190,
and #191 are closed by PRs #189, #192, #193, and #194 respectively.

## Changes Made

- Loaded Ontos context and direct-read the v2 tracker/proposal/execution-plan
  sources needed for release planning.
- Inspected git history since `v2.0.0`, current tag state, GitHub releases,
  recently merged PRs, and recently closed issues.
- Identified release-prep requirements for `v2.0.1`: promote CHANGELOG
  `Unreleased` content, update README current-version text, widen
  `manifest_version` to `"2.0.1"`, and cut an annotated tag from the final
  release-prep SHA.
- Identified release blockers/caveats: dirty local checkout with many untracked
  Ontos/review artifacts, whitespace findings in committed review docs from
  `git diff --check v2.0.0..HEAD`, known historical `verify-family-dispatch`
  GLM stderr redaction failures, and an unstable/hanging
  `model-routing-neuralwatt-opencode-live-probe.py` live-provider check.
- Confirmed `verify-version-bump.sh --remote` passes with network permission
  for current `v2.0.0` state; the earlier sandboxed failure was a nested
  network false negative.

## Testing

- `ontos activate` → `usable_with_warnings`; loaded v2 tracker/proposal IDs.
- `git status --short --branch` → `main...origin/main`, with pre-existing
  untracked docs/review artifacts.
- `git log v2.0.0..HEAD` / GitHub PR list → six merged PRs after `v2.0.0`
  (#185, #186, #189, #192, #193, #194).
- `gh issue list --state closed` → issues #187, #188, #190, #191 recently
  closed.
- `bash scripts/verify-version-bump.sh --remote` with network permission → OK.
- `bash scripts/verify-all.sh` → failed on known historical
  `verify-family-dispatch.sh` GLM stderr redaction checks and
  `model-routing-neuralwatt-opencode-live-probe.py`; most deterministic
  fixtures, including the new fallback receipt generator and redaction
  fixtures, passed.
- `git diff --check v2.0.0..HEAD` → whitespace findings in committed
  review-doc additions.
