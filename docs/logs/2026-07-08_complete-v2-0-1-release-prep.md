---
id: log_20260708_complete-v2-0-1-release-prep
type: log
status: active
event_type: release
source: codex
branch: codex/v2-0-1-release-prep
created: 2026-07-08
---

# Complete v2.0.1 release prep

## Goal

Complete the v2.0.1 release-prep PR after Issue #196 restored the default
release gate, then prepare the branch for merge, tag, and GitHub release
publication.

## Key Decisions

- Refreshed `codex/v2-0-1-release-prep` from `origin/main` after PR #197
  merged so the release branch includes the verified `verify-all.sh` fix.
- Kept v2.0.1 as a patch release: it widens `manifest_version` additively
  and ships bug fixes/tooling, but does not change strict-P3 cardinality,
  receipt evidence semantics, or the v2.0.0 durable-state spine.
- Updated the v2.0.1 release notes to include Issue #196 / PR #197 because
  the release-gate repair is part of the patch payload.
- Left tag and GitHub release publication until after the release-prep PR
  lands on `main`.

## Changes Made

- Promoted the v2.0.1 CHANGELOG entry as the current released entry, with
  PR #190, #191, #188, #187, #186, docs, schema, and #196 release-gate
  content summarized.
- Updated the README current-version banner and introductory v2.0.1 summary.
- Confirmed `manifest/deliverable-manifest.schema.yaml` accepts `"2.0.1"`.
- Preserved the tracked review-artifact whitespace cleanups already present
  on the release-prep branch.
- Replaced the stale PR caveat posture: full `verify-all.sh` is now expected
  to pass by default with only the live Neuralwatt/OpenCode probe skipped.

## Alternatives Considered

- Publishing without the #196 gate repair was rejected because v2.0.1 should
  not ship with a red default release gate.
- Omitting #196 from the release notes was rejected because the release gate
  repair materially changes release readiness for this patch.
- Cutting the tag from the PR branch was rejected because release tags should
  point at the final `main` merge commit.

## Impacts

- Adopters can stamp `manifest_version: "2.0.1"` while older v1.0.0-v2.0.0
  manifests remain valid unchanged.
- v2.0.1 documents the first patch payload on top of the v2.0.0 spine:
  fallback-receipt tooling, redaction false-positive fixes, lifecycle/worktree
  guidance, release-gate stability, and docs updates.
- The release-prep PR is ready for final gate verification and merge once the
  suite passes.

## Testing

- `git diff --check`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-version-bump.sh --allow-untagged-newest`
- `bash scripts/verify-version-bump.sh --remote --allow-untagged-newest`
- `scripts/llm-dev verify-live-docs`
- `python3 examples/model-routing-redaction-fixture.py`
- `scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml`
- `bash examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh`
