---
id: log_20260523_address-pr-39-round-2-feedback
type: log
status: active
event_type: fix
source: cli
branch: codex/agy-cli-migration-proposal
created: 2026-05-23
concepts:
  - antigravity-cli
  - gemini-cli
  - pr-39-review
  - release-planning
  - version-signature
---

# address-pr-39-round-2-feedback

## Summary

Revised the v1.10.0 Antigravity CLI migration proposal after the round-2 review
feedback. Kept the user-requested v1.10.0 target, made the ROADMAP cap amendment
explicit, and added the R-27 per-execution-CLI version-regex requirement.

## Root Cause

Round-2 review found two material gaps:

- The proposal targeted v1.10.0 while `ROADMAP.md` currently caps v1 at
  `v1.9.x`, so the release target needed to cite or amend the cap rather than
  ignore it.
- R-27 version-signature checks introduced `expected_version_regex`; AGY 1.0.1
  reports `1.0.1`, which does not match the Gemini CLI regex shape.

## Fix Applied

- Kept the proposal at v1.10.0 and added an explicit release-cap amendment
  section. Acceptance now means accepting a named exception/amendment to the
  ROADMAP's v1.9.x cap for this migration workstream.
- Updated `ROADMAP.md` with the matching cap-amendment-under-review language so
  the proposal does not merely cite the cap while leaving the conflict intact.
- Added a risk and recommendation note explaining why the round-2 v1.9.8
  retarget path is a valid alternative but intentionally not taken here.
- Required `cli_capability_matrix.gemini` to grow a per-execution-CLI capability
  shape, or equivalent, so `expected_version_regex` is selected by
  `execution_cli`.
- Added AGY-specific version-regex fixtures and acceptance criteria.
- Tightened secondary review points around `--print` canonicalization,
  orchestrator-only `<CLI_AGY?>`, `ALLOW_RE`, and opaque AGY model defaults.

## Testing

- Re-read round-2 peer, alignment, adversarial, and verdict summaries.
- Re-ran Ontos activation after context refresh; pre-existing unrelated enum and
  dependency warnings remain.
