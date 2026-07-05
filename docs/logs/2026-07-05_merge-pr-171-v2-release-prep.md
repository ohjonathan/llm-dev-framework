---
id: log_20260705_merge-pr-171-v2-release-prep
type: log
status: active
event_type: release
source: codex
branch: codex/v2-release-prep
created: 2026-07-05
---

# merge PR 171 v2 release prep

## Goal

Archive maintainer approval to merge PR #171, then merge the v2.0.0
release-prep PR and clean up the release-prep branch/worktree.

## Key Decisions

- Treated the maintainer approval as authorization to merge PR #171, not
  authorization to create the `v2.0.0` tag or GitHub release.
- Kept the release-prep PR coherent: the final archive entry is part of
  PR #171 before merge.
- Preserved the verifier contract: default `verify-version-bump.sh` still
  requires the post-merge `v2.0.0` tag, while the PR-window
  `--allow-untagged-newest` form was the merge-readiness check.

## Changes Made

- Archived the merge approval and merge-readiness state in this Ontos log.
- PR #171 already contained the approved v2 spine retrospective,
  CHANGELOG/ROADMAP restamp, additive `manifest_version: "2.0.0"` widen,
  README live-doc sync, and prior schema-widen session log.

## Alternatives Considered

- Creating the `v2.0.0` tag before merge was rejected because tag/release
  publication remains maintainer-only and follows the merge commit.
- Merging without an Ontos archive was rejected because `AGENTS.md` asks
  for session archival.
- Squash merge was avoided to preserve the release-prep commit history and
  the repository's recent merge-commit convention.

## Impacts

- Main receives the v2.0.0 release-prep documentation and additive schema
  widen.
- Maintainer still needs to create the `v2.0.0` tag/GitHub release after
  merge.
- No frozen lifecycle receipt bindings are changed.

## Testing

- PR #171 `mergeStateStatus` was `CLEAN` before merge.
- `bash scripts/verify-version-bump.sh --allow-untagged-newest` passed in
  the release-prep worktree.
- `env -u NEURALWATT_BASE_URL -u NEURALWATT_API_KEY bash scripts/verify-all.sh`
  passed before merge; environment-dependent Neuralwatt/OpenCode and Claude
  Code Router live probes skipped honestly.
- `bash scripts/verify-schema.sh`, `bash scripts/verify-frontmatter.sh`,
  `bash scripts/verify-portability.sh`, `git diff --check`, and the V2-I90
  retro shape check passed before merge.
