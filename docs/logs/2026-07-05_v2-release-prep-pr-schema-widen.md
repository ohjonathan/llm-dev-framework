---
id: log_20260705_v2-release-prep-pr-schema-widen
type: log
status: active
event_type: release
source: codex
branch: codex/v2-release-prep
created: 2026-07-05
---

# v2 release prep PR schema widen

## Goal

Fold the maintainer-authorized v2.0.0 `manifest_version` enum widening
into PR #171 while keeping the v2 release-prep PR docs-only, untagged, and
ready for maintainer audit.

## Key Decisions

- Widened only the additive `manifest_version` enum in
  `manifest/deliverable-manifest.schema.yaml`; no frozen lifecycle receipt
  bindings were changed.
- Synchronized the stale human-readable accepted-version comment through
  `1.14.0` and `2.0.0`.
- Added a v2.0.0 CHANGELOG schema/docs line mirroring prior additive
  version-widen entries.
- Updated the README release banner and adjacent current-release prose
  because `verify-live-docs` derives the current version from the top
  released CHANGELOG entry.
- Kept the default tag-parity verifier intact: the PR-window verifier uses
  `--allow-untagged-newest`; the maintainer still owns the post-merge tag.

## Changes Made

- `CHANGELOG.md`: records the additive `manifest_version: "2.0.0"` widen.
- `README.md`: updates the live-doc banner and intro to v2.0.0 spine
  complete, and updates the schema table row through v2.0.0.
- `manifest/deliverable-manifest.schema.yaml`: appends `"2.0.0"` to the
  enum and syncs explanatory prose.
- PR #171 body: replaced the old schema-blocker note with the current
  verifier status and environment-dependent skip notes.

## Alternatives Considered

- Tagging `v2.0.0` now was rejected because release tags are maintainer-only.
- Weakening `verify-version-bump.sh` or the tag-parity rule was rejected.
- Leaving the README banner stale was rejected because `verify-live-docs`
  correctly failed it against the v2.0.0 CHANGELOG heading.

## Impacts

- Adopters can stamp the v2 bundle with `manifest_version: "2.0.0"`.
- Existing `v1.0.0` through `v1.14.0` manifests remain valid unchanged.
- The release-prep PR remains untagged and awaits maintainer merge/tag
  authorization.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-schema.sh`
- V2-I90 retro shape via `validate_retro_shaped` and
  `classify_artifact_shape`
- `scripts/llm-dev verify-live-docs`
- `bash scripts/verify-version-bump.sh --allow-untagged-newest`
- `env -u NEURALWATT_BASE_URL -u NEURALWATT_API_KEY bash scripts/verify-all.sh`
  passed; Neuralwatt and Claude Code Router live probes skipped as
  environment-dependent legs.
- `bash scripts/verify-version-bump.sh` default mode passed schema parity and
  failed only on expected untagged-newest tag parity.
