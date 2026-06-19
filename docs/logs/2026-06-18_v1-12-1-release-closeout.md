---
id: log_20260618_v1-12-1-release-closeout
type: log
status: complete
event_type: release
source: codex
branch: codex/v1-12-1-release-closeout
created: 2026-06-18
---

# v1.12.1 release closeout

## Summary

Closed release bookkeeping for `v1.12.1` after PR #77 merged the Gemini CLI
cutoff advisory implementation into `main`.

## Goal

Publish the advisory work as the current framework bundle version without
changing dispatch behavior, introducing new schema fields, changing strict-P3
provider cardinality, or adding live auth/account probing.

## Key Decisions

- Promoted the `v1.12.1` changelog entry from pending to released using the
  approved release date, 2026-06-19.
- Updated README current-version prose so live docs derive `v1.12.1` as the
  visible bundle version.
- Widened the primary `manifest_version` enum to accept `"1.12.1"` so adopters
  can stamp the advisory bundle.
- Left the frozen pre-`1.11.1` schema `not.enum` lists unchanged so new bundle
  versions continue to inherit existing enforcement automatically.

## Changes Made

- `CHANGELOG.md` now marks `v1.12.1` as released and records that
  `manifest_version: "1.12.1"` adds no new fields, dispatch semantics, or
  provider-cardinality rules.
- `README.md` now presents `v1.12.1` as current and describes the Gemini CLI
  cutoff advisory as the current release.
- `manifest/deliverable-manifest.schema.yaml` now accepts `"1.12.1"` in the
  top-level manifest version comment and primary enum.

## Alternatives Considered

- Leaving the changelog entry pending was rejected because PR #77 is merged and
  adopters pinned to release tags need an installable bundle version.
- Tagging PR #77's merge commit directly was rejected because the release note
  and manifest-version enum had not yet been closed on `main`.
- Adding new schema fields or dispatch behavior was rejected because the
  release is advisory-only and should not widen runtime semantics.

## Impacts

- Adopters can pin or stamp `v1.12.1` to receive the Gemini CLI cutoff advisory
  docs and diagnostics.
- Existing `v1.0.0` through `v1.12.0` manifests remain valid unchanged.
- Strict-P3 provider cardinality and Gemini/AGY dispatch compatibility remain
  unchanged.

## Testing

- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-schema.sh`
- `bash scripts/llm-dev verify-live-docs`
- `bash scripts/verify-version-bump.sh --allow-untagged-newest`
- `bash scripts/verify-all.sh`
- `git diff --check`
