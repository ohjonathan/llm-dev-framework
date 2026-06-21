---
id: log_20260621_merge-pr-97-s4-glm-neuralwatt-opencode-dogfood
type: log
status: active
event_type: release
source: codex
branch: codex/glm-neuralwatt-opencode-dogfood
created: 2026-06-21
---

# Merge PR 97 S4 GLM Neuralwatt OpenCode dogfood

## Summary

Merged PR #97 after explicit user approval. The PR implements the S4
GLM/Neuralwatt/OpenCode advisory dogfood route and keeps it
recommendation-only: `strict_p3_certified: false`, `merge_authority:
recommendation_only`, `evidence_trust_tier: self-asserted-router`.

## Changes Made

- Archived the PR #97 merge closeout in Ontos before merging.
- Marked draft PR #97 ready for merge.
- Merged the branch `codex/glm-neuralwatt-opencode-dogfood` into `main` with a
  merge commit to preserve the multi-commit implementation, review-hardening,
  residual-boundary, and D.6 evidence trail.
- Planned cleanup of the temporary PR worktree and local/remote PR branches
  after the merge.

## Key Decisions

Preserved merge-commit history rather than squash-merging because the PR
contains implementation commits, D.2/D.5 review-board evidence, PR review
hardening, residual-boundary documentation, and a D.6 final-approval gate. The
review evidence should remain inspectable as authored.

## Alternatives Considered

Squash merge would have kept `main` compact but flattened the staged evidence
history. Leaving the PR branch/worktree in place would make future sessions
more confusing, so cleanup follows the merge.

## Impacts

`main` receives the advisory GLM/Neuralwatt/OpenCode route, fixture coverage,
recommendation-only review-board package, completed dispatch result, D.6 gate,
and explicit residual-boundary notes. No strict-P3 certification is asserted.

## Testing

- `bash scripts/verify-d6-gate.sh review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.6-orchestrator-gate.md`
- `bash scripts/verify-all.sh`
- `git diff --check && bash -n scripts/dispatch-family-review.sh && bash -n scripts/verify-family-dispatch.sh && bash -n scripts/cli-probe.sh && bash -n scripts/verify-all.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py && python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py` (clean skip without `NEURALWATT_BASE_URL` / `NEURALWATT_API_KEY`)
- `bash scripts/verify-frontmatter.sh && bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml --result review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-result.yaml`
