---
id: log_20260709_implement-v2-i127-advisory-falsification-review-lo
type: log
status: active
event_type: feature
source: cli
branch: main
created: 2026-07-09
---

# Implement V2-I127 advisory falsification review loop

## Summary

Implemented V2-I127 as an advisory, non-evidence falsification review loop.
The slice adds bootstrap/post-board/rerun request surfaces, local
orchestrator adjudication, schema support for `advisory_falsification`,
and a strict D.6 verifier rule that blocks v2.1.0+ closure while a live
reproduced falsification blocker remains.

## Implementation

- Added the V2-I127 spec and slice manifest.
- Linked the existing falsification charter to the official loop boundary
  without expanding its stance block.
- Added `scripts/llm-dev falsification ...` emitters for request and
  adjudication artifacts.
- Added `scripts/verify-falsification-loop.sh` with advisory metadata,
  authority-claim, adjudication-disposition, and manifest-stage checks.
- Extended `verify-d6-gate.sh --strict-p3` to require the
  `Advisory falsification blockers resolved` row and to call the verifier
  directly for v2.1.0+ post-board closure.
- Registered fixtures in `verify-all.sh` and schema validation.

## Testing

- `bash scripts/verify-falsification-loop.sh`
- `bash scripts/verify-schema.sh --manifest examples/falsification-loop/pass/manifest-v210-clear.yaml`
- `bash scripts/verify-schema.sh --manifest manifest/v2-i127-advisory-falsification-review-loop.yaml`
- `scripts/llm-dev falsification request post-board ...`
- `scripts/llm-dev falsification request rerun ...`
- `scripts/llm-dev falsification adjudication ...`
- `bash scripts/verify-falsification-loop.sh --path /private/tmp/i127-post-board-request.md --path /private/tmp/i127-rerun-request.md --path /private/tmp/i127-adjudication.md`
- `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh --strict-p3 --skip-dispatch-verification --manifest examples/lifecycle-receipt-fixtures/manifest-v210-strict-happy-falsification.yaml examples/falsification-loop/d6/final-approval-v210-pass.md`
- Negative D.6 checks confirmed missing advisory row and live blocker both fail.
- Full `bash scripts/verify-all.sh` passed the new I127 sections but remains
  red due pre-existing/unrelated legacy Gemini/fallback fixture failures:
  `verify-family-dispatch.sh`, `redispatch-evidence-repair-fixture.py`,
  `gemini-wrapper-maintenance-fixture.py`, `fallback-enum-drift-fixture.py`,
  `f36-wrapper-integration-fixture.py`, and
  `v1_7_1-gemini-workspace-fixture.py`.

## Documentation

- `docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md`
- `docs/v2/falsification-review-charter.md`
- `docs/v2/trackers/implementation.md`
- `templates/07-final-approval-gate.md`
