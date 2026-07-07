---
id: log_20260706_r3-release-prep-restamp
type: log
status: active
event_type: release
source: codex
branch: codex/r3-release-prep-20260707
created: 2026-07-06
---

# r3-release-prep-restamp

## Summary

Restamped the v2.0.0 release docs from the earlier spine-only framing to the
actual pre-tag scope: durable-state spine plus the folded R3 release batch
(EH-14, EH-15-A, EH-15-B, and V2-I96). Added a codex-authored batch
retrospective under the V2-I90 retro shape.

## Goal

Execute `docs/v2/handoffs/2026-07-06_r3-release-prep-kickoff.md` without
cutting the tag, merging, editing code/templates/verifiers/schemas, or
restamping historical receipts.

## Changes Made

- Updated `CHANGELOG.md`, `README.md`, and `ROADMAP.md` so v2.0.0 is described
  as the durable-state spine plus the review-harness hardening batch and the
  V2-I96 goal-card adapter.
- Enumerated the folded batch PRs: V2-I96 #177, EH-15-A #179, EH-14 #180, and
  EH-15-B #182.
- Added `docs/v2/retros/v2-review-harness-hardening-retrospective.md` with
  `retro_shaped: true`, codex/openai authorship, and explicit carry-forward
  walls.
- Preserved the honesty walls: EH-15-C remains unbuilt, Move 6 remains open,
  V2-I95 remains unmerged on `wip/preserve-v2i95-v2i125-move6`, and C5/tag
  publication remain maintainer-only.

## Key Decisions

- Added a separate batch retro instead of extending the Claude-authored spine
  retro, so authorship and scope stay clear.
- Kept the release date/tag-publication mechanics as-is; the newest release is
  still intentionally untagged until the maintainer cuts `v2.0.0`.
- Kept all changes docs/retro-only.

## Alternatives Considered

- Extending `docs/v2/retros/v2-spine-retrospective.md`; rejected because the
  new retro has different authorship and records the post-spine release batch.
- Touching manifest schema or verifier surfaces; rejected because v2.0.0 was
  already enumerated and the kickoff forbids code/schema/verifier changes.

## Impacts

- Release-facing docs now match the merged state on `main` before tag.
- The release record now includes the review-harness hardening batch without
  claiming EH-15-C, Move 6, V2-I95, or C5 are complete.
- No public API, CLI behavior, schema, template, verifier, receipt, or tag
  changed.

## Testing

- `bash scripts/verify-version-bump.sh` returned the expected pre-tag failure
  only: `v2.0.0` is the newest released entry and remains untagged.
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh`
