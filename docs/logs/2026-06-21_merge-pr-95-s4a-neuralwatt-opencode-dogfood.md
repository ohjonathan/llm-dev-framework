---
id: log_20260621_merge-pr-95-s4a-neuralwatt-opencode-dogfood
type: log
status: active
event_type: release
source: codex
branch: codex/neuralwatt-opencode-dogfood
created: 2026-06-21
---

# Merge PR 95 S4a Neuralwatt OpenCode dogfood

## Summary

Merged PR #95 after explicit user approval. The PR implements the S4a
Neuralwatt/OpenCode/Qwen advisory dogfood route and keeps it
recommendation-only: `strict_p3_certified: false`, `merge_authority:
recommendation_only`, `evidence_trust_tier: self-asserted-router`.

## Changes Made

- Marked draft PR #95 ready for merge.
- Merged the branch `codex/neuralwatt-opencode-dogfood` into `main` with a
  merge commit to preserve the multi-commit review-board and D.6 evidence
  trail.
- Planned cleanup of the temporary PR worktree and local/remote PR branches
  after the merge.

## Key Decisions

Preserved merge-commit history rather than squash-merging because the PR
contains implementation commits, re-review hardening, completed D.2/D.5 board
dispatch evidence, and a D.6 final-approval gate. The review evidence should
remain inspectable as authored.

## Alternatives Considered

Squash merge would have kept `main` compact but flattened the staged evidence
history. Leaving the PR branch/worktree in place would make future sessions
more confusing, so cleanup follows the merge.

## Impacts

`main` receives the advisory Neuralwatt/OpenCode route, fixture coverage,
recommendation-only review-board package, completed dispatch result, and D.6
gate. No strict-P3 certification is asserted.

## Testing

- `bash scripts/verify-d6-gate.sh review-board/model-routing-neuralwatt-opencode-dogfood-D.6-orchestrator-gate.md`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-intent.yaml --result review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-result.yaml --adopter-root "$PWD"`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py` (clean skip without `NEURALWATT_BASE_URL` / `NEURALWATT_API_KEY`)
- `git diff --check`
- `bash scripts/verify-all.sh`
