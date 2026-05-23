---
id: log_20260522_v1-9-2-model-family-restrictions
type: log
status: active
event_type: release
source: codex
branch: codex/general-model-family-restrictions
created: 2026-05-22
---

# v1.9.2 model-family restrictions

## Summary

Released the v1.9.2 model-family restriction slice on PR #29. The work
keeps automatic family fallback selection while adding a fail-closed
restriction mode for exact model ids such as `gemini-2.5-flash` and
Claude aliases such as `sonnet`.

## Changes Made

- Added `cli_capability_matrix.<family>.model_restrictions` and
  dispatch-intent `model_restrictions.<family>` policy with
  `denied_models[]` and `allowed_models[]`.
- Enforced model restrictions in `dispatch-family-review.sh` before
  provider invocation for primary models, fallback candidates, and
  opaque `--model auto` defaults.
- Re-checked committed model provenance in
  `verify-family-dispatch.sh`, including `cli-default-unknown`
  fail-closed behavior under active policy.
- Closed the round-2 X-2 case-folding gap by reading top-level policy
  through normalized family keys while preserving raw labels in
  diagnostics.
- Added `docs/specs/v1.9.2-model-family-restrictions-spec.md`,
  `CHANGELOG.md`, `ROADMAP.md`, schema enum/docs, Template 02 notes,
  and example manifest coverage for the v1.9.2 release slice.

## Testing

- `bash scripts/verify-all.sh`
- `git diff --check`
- `ontos map` regenerated the context map and reported only existing
  pre-PR document frontmatter/dependency diagnostics.

## Goal

Ship an explicit restriction mode so operators can keep Gemini fallback
automation enabled while forbidding concrete disallowed model ids.

## Key Decisions

- Moved the feature from the contested v1.9.1 surface to a dedicated
  v1.9.2 release slice because the work mutates the manifest schema and
  `verify-family-dispatch.sh`.
- Required concrete model provenance under active policy; delegated
  defaults are refused because the framework cannot prove which model a
  provider CLI will choose.
- Matched top-level restriction keys case-insensitively and failed
  closed on duplicate normalized keys.

## Alternatives Considered

- Leaving the feature stamped as v1.9.1 was rejected because the
  existing v1.9.1 scope did not own schema or verifier changes.
- Allowing `--model auto` under deny-list policy was rejected because it
  would preserve a path for a denied provider default to execute.
- Treating case variants as distinct policy keys was rejected because it
  makes `model_restrictions.Gemini` look valid while bypassing
  enforcement.

## Impacts

- New v1.9.2 manifests can declare exact model policies; older
  manifests remain valid and are not retroactively stamped.
- Dispatches with active restrictions now fail before provider
  invocation when the primary or fallback candidate is denied or not
  allowed, regardless of family.
- Verifier evidence now fails closed when committed model provenance is
  unknown or contradicts active policy.
