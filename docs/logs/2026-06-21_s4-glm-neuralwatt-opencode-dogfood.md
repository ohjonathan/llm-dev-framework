---
id: log_20260621_s4-glm-neuralwatt-opencode-dogfood
type: log
status: complete
event_type: s4-glm-neuralwatt-opencode-dogfood
source: cli
branch: codex/glm-neuralwatt-opencode-dogfood
created: 2026-06-21
---

# S4 GLM Neuralwatt OpenCode Dogfood

## Goal

Implement S4 from `main` commit `24fdcfd780ffc4aa2270fb730db0e5c4f2c89524` as
an advisory GLM route through Neuralwatt via OpenCode without promoting
Neuralwatt, OpenCode, or any generic OpenAI-compatible router path to strict-P3.

## Key Decisions

- Reused the S4a Neuralwatt/OpenCode route shape for GLM while keeping
  `family: glm` as the only lineage/cardinality identity.
- Required GLM Neuralwatt routes to declare `serving_provider: neuralwatt`,
  `opencode_provider_id: neuralwatt`, `NEURALWATT_BASE_URL`,
  `NEURALWATT_API_KEY`, `endpoint_origin_label: neuralwatt`, and matching
  `provider_config_redacted` metadata.
- Hardened GLM model checks so slash-separated laundering is rejected; the
  wrapper `neuralwatt/glm-5.2` is valid only as `opencode_model_ref`.
- Kept the live probe optional, env-gated, secret-free, and defaulted to
  `glm-5.2`, with Qwen still available by explicit operator env.
- Used a recommendation-only board with `strict_p3_certified: false` and
  `merge_authority: recommendation_only`.

## Alternatives Considered

- Generic OpenAI-compatible strict eligibility was left out of scope; S6 remains
  the only strict-P3 promotion path.
- Treating Neuralwatt as a review family or provider-cardinality source was
  rejected; it remains serving-provider metadata only.
- Route-profile consumption was deferred to the v2 route planner; S4 stays
  direct-to-dispatch-intent like S3/S4a.

## Impacts

- Adds a concrete advisory route for:

```yaml
family: glm
expected_provider: glm
expected_cli: opencode
expected_model: glm-5.2
serving_provider: neuralwatt
opencode_provider_id: neuralwatt
opencode_model_ref: neuralwatt/glm-5.2
wire_protocol: openai-compatible
evidence_trust_tier: self-asserted-router
advisory_only: true
advisory_mode: route
```

- Extends fixture coverage for GLM/Neuralwatt happy path, metadata gaps,
  non-GLM leakage, slash laundering, provider-prefix mismatch, trust forgery,
  secret/endpoint leakage, and OpenCode failure-class terminal-state rules.
- Updates proposal/tracker/operator docs and adds the S4 review-board package.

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
