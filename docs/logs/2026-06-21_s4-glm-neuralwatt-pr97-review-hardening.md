---
id: log_20260621_s4-glm-neuralwatt-pr97-review-hardening
type: log
status: active
event_type: fix
source: codex
branch: codex/glm-neuralwatt-opencode-dogfood
created: 2026-06-21
---

# S4 GLM Neuralwatt PR97 review hardening

## Summary

Goal: close the PR #97 review gap where a GLM OpenCode route could use Neuralwatt
environment handles while naming a non-Neuralwatt serving provider.

## Root Cause

The GLM Neuralwatt coherence predicates only triggered on provider names
(`serving_provider` or `opencode_provider_id`). They did not treat
`NEURALWATT_BASE_URL`, `NEURALWATT_API_KEY`, or the Neuralwatt endpoint label as
Neuralwatt route markers, so env-handle laundering could avoid the stricter
Neuralwatt contract checks.

## Fix Applied

Key Decisions:

- Treat GLM OpenCode routes as Neuralwatt when any Neuralwatt provider marker,
  env handle, or endpoint label is present.
- Keep persisted provider metadata canonical and lowercase while making the
  provider-prefix parity comparison case-insensitive.
- Emit OpenCode advisory env-name metadata in result receipts so verifier
  result-side env checks bind to receipt fields instead of intent fallback only.
- Tighten GLM/QWEN slash-laundering fixtures so lineage failures assert the
  specific lineage diagnostic.

Alternatives Considered:

- Dropping result-side env fallbacks entirely was rejected in favor of additive,
  self-describing OpenCode advisory receipts.
- Leaving weak inverse-slash fixtures unchanged was rejected because they were
  not load-bearing against the slash guard.

Impacts:

- GLM routes that reference Neuralwatt env handles or endpoint label must now
  satisfy the full Neuralwatt/OpenCode contract.
- OpenCode advisory result entries gain `opencode_base_url_env` and
  `opencode_api_key_env`; no secret values are stored.
- No strict-P3 promotion, family/cardinality expansion, or capability-matrix
  schema changes were made.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/cli-probe.sh`
- `bash -n scripts/verify-all.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml --result review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-result.yaml`
- `bash scripts/verify-all.sh`

Live probe skipped cleanly because `NEURALWATT_BASE_URL` and
`NEURALWATT_API_KEY` were not set.
