---
id: log_20260622_merge-pr-103-v2-route-profile-contract
type: log
status: active
event_type: release
source: codex
branch: codex/v2-route-profile-contract
created: 2026-06-22
---

# Merge PR 103 v2 route profile contract

## Summary

Archived PR #103 closeout before merge. The PR implements RPUX-1a, the v2
route-profile contract for `.llm-dev/routes.yaml`, with schema validation,
semantic validation, deterministic fixtures, docs, and D.6 recommendation-only
approval.

## Changes Made

- PR: https://github.com/ohjonathan/llm-dev-framework/pull/103
- Head before archive commit: `4cf5bc9b` (`Add route profile D.6 gate`)
- D.6 result: `verify-d6-gate: OK (7 rows validated; all PASSED with allowed evidence class)`
- Evidence posture: recommendation-only framework slice; strict-P3 is not
  certified; no dispatcher, route-resolution, lifecycle receipt, provider
  cardinality, or strict-P3 behavior changed.
- Review-feedback closure: valid pinned Qwen model IDs, schema-derived family
  validation, semantic fixture coverage, operator slug entropy handling, and
  installed-adopter no-arg route-profile validation are all addressed.
- Cleanup boundary: preserve unrelated pre-existing untracked logs:
  `docs/logs/2026-06-19_review-pr-80.md` and
  `docs/logs/2026-06-20_merge-pull-request-82-from-ohjonathan-codex-model.md`.

## Key Decisions

- Preserve merge-commit history rather than squash-merging so the initial
  contract work, Claude review closure, slug/adopter follow-ups, and D.6 gate
  remain inspectable as separate commits.
- Mark the draft PR ready immediately before merge because the maintainer
  explicitly approved merging after D.6.
- Keep the merge non-promotional: RPUX-1a lands route-profile validation and
  documentation only; future RPUX items still own first-run UX, capability
  assessment, route-resolution FSM, and capability-cache hygiene.

## Alternatives Considered

- Strict-P3 merge certification was rejected because the route-profile contract
  slice does not include a lifecycle receipt inventory or strict-P3 board.
- Squash merge was rejected because it would flatten review-feedback and D.6
  evidence history.
- Leaving the PR branch around after merge was rejected as unnecessary branch
  noise once the merge is complete.

## Impacts

`main` will receive the RPUX-1a route-profile schema, validator wrapper,
semantic checker, positive/negative fixtures, route-profile harness wiring in
`verify-all`, v2 route-planner docs/tracker updates, review-feedback
hardening, and recommendation-only D.6 gate evidence.

## Testing

- `bash scripts/verify-d6-gate.sh review-board/v2-route-profile-contract-D.6-orchestrator-gate.md`
- `bash scripts/verify-route-profile.sh examples/route-profile-fixtures/valid-minimal-first-party-native.yaml`
- `python3 examples/route-profile-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash -n scripts/verify-route-profile.sh scripts/verify-all.sh`
- `python3 -m py_compile scripts/verify-route-profile.py examples/route-profile-fixture.py scripts/_lib/route_redaction.py`
- `bash scripts/verify-all.sh`
