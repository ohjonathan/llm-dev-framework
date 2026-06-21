---
id: log_20260621_execute-pr-95-s4a-d6-gate
type: log
status: active
event_type: fix
source: codex
branch: codex/neuralwatt-opencode-dogfood
created: 2026-06-21
---

# Execute PR 95 S4a D6 gate

## Summary

Executed the D.6 final-approval gate for PR #95's S4a
Neuralwatt/OpenCode/Qwen advisory dogfood route. Added
`review-board/model-routing-neuralwatt-opencode-dogfood-D.6-orchestrator-gate.md`
with a recommendation-only certification statement:
`framework_slice_complete; strict P3 not certified; merge_authority:
recommendation_only`.

## Root Cause

The S4a board package had been completed and verified, but the final D.6 gate
artifact had not yet been authored. Without D.6, the PR had review evidence but
no final gate record tying the evidence, blocker closure, governance posture,
and validation commands together.

## Fix Applied

Created a D.6 gate modeled on the S3 OpenCode advisory substrate precedent.
The gate records the completed D.2/D.5 board evidence, closes the earlier
pending-dispatch finding, and explicitly preserves the advisory governance
boundary: Neuralwatt and OpenCode are not review families, do not contribute
provider cardinality, and do not certify strict-P3 evidence.

## Key Decisions

Kept the final status recommendation-only. The route supports Qwen through
Neuralwatt via OpenCode, but the live Neuralwatt probe skipped because
`NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY` are not exported on this host.

## Alternatives Considered

Deferring D.6 until live Neuralwatt credentials were available would have
confused advisory board completeness with live-provider evidence. The final
gate instead records the honest state: the static/recommendation-only board is
complete, while live Neuralwatt runtime evidence remains pending.

## Impacts

PR #95 now has a D.6 final-approval artifact that validates with
`verify-d6-gate.sh` and matches the board's `strict_p3_certified: false` /
`merge_authority: recommendation_only` posture.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh scripts/cli-probe.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
- `python3 examples/model-routing-contract-gates-fixture.py && python3 examples/model-routing-redaction-fixture.py`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-intent.yaml --result review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-result.yaml --adopter-root "$PWD"`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-neuralwatt-opencode-dogfood-D.2-claude-peer.md`
- `bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-neuralwatt-opencode-dogfood-D.5-claude-verifier.md`
- `bash scripts/verify-d6-gate.sh review-board/model-routing-neuralwatt-opencode-dogfood-D.6-orchestrator-gate.md`
- `bash scripts/verify-all.sh`
