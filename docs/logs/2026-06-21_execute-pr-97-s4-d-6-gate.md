---
id: log_20260621_execute-pr-97-s4-d-6-gate
type: log
status: active
event_type: chore
source: codex
branch: codex/glm-neuralwatt-opencode-dogfood
created: 2026-06-21
---

# Execute PR 97 S4 D.6 gate

## Summary

Executed the D.6 recommendation-only gate for PR #97 S4 GLM Neuralwatt
OpenCode dogfood after the PR review hardening commit.

## Goal

Record final approval-gate evidence for the S4 GLM Neuralwatt OpenCode
advisory route without promoting the route to strict-P3 or changing merge
authority beyond recommendation-only.

## Changes Made

- Re-ran the D.6 gate evidence commands for the reviewed commit
  `9b221e37be9c374c282119a694b010a87e15b5c2`.
- Restamped
  `review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.6-orchestrator-gate.md`
  from a pre-PR working-tree marker to the reviewed commit.
- Added explicit D.6 notes for the two residual boundaries:
  trigger/body strictness asymmetry fails closed, and runtime env-value endpoint
  binding remains outside static redacted verification.
- Updated the D.6 blocker/gate language to include env-handle laundering
  rejection and receipt self-description.

## Key Decisions

- Kept `strict_p3_certified: false` and
  `merge_authority_mode: recommendation_only`.
- Treated the live Neuralwatt probe skip as a valid static-gate result because
  `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY` were not exported on this
  host.
- Did not resolve or reply to GitHub review threads during code execution.

## Alternatives Considered

- Normalizing the Neuralwatt contract requirement body was left out of this
  D.6-only change because the current implementation already fails closed and
  upstream token/env validation blocks legitimate false-reject cases.
- Binding static verification to runtime env values was left out because it
  would violate the redacted self-asserted-router trust boundary.

## Impacts

- D.6 now points at the hardened reviewed commit instead of an informal
  pre-PR working tree.
- The review-board package explicitly documents why the remaining residuals are
  not strict-P3 risks.

## Testing

- `bash scripts/verify-d6-gate.sh review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.6-orchestrator-gate.md`
- `bash scripts/verify-all.sh`
- `git diff --check && bash -n scripts/dispatch-family-review.sh && bash -n scripts/verify-family-dispatch.sh && bash -n scripts/cli-probe.sh && bash -n scripts/verify-all.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py && python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
- `bash scripts/verify-frontmatter.sh && bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml --result review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-result.yaml`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-claude-peer.md && bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md && bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.5-claude-verifier.md`
- `python3 -c 'import yaml; d=yaml.safe_load(open("review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml")); c=d["review_board_classification"]; assert d["strict_p3_claim"] is False and c["strict_p3_certified"] is False and c["merge_authority"] == "recommendation_only"'`
