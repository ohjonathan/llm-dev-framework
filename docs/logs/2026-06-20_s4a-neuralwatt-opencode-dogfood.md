---
id: log_20260620_s4a-neuralwatt-opencode-dogfood
type: log
status: active
event_type: feature
source: codex
branch: codex/neuralwatt-opencode-dogfood
created: 2026-06-20
---

# s4a-neuralwatt-opencode-dogfood

## Summary

Implemented S4a Neuralwatt + OpenCode advisory dogfood routing for
`family: qwen` on `codex/neuralwatt-opencode-dogfood`.

## Goal

Add a concrete, advisory OpenCode route for Qwen served by Neuralwatt without
promoting Neuralwatt, OpenCode, or OpenAI-compatible routing to strict-P3
evidence. Preserve S3 GLM/OpenCode behavior as regression coverage.

## Implementation

- Generalized the dispatcher and verifier OpenCode advisory predicate from
  GLM-only to the fail-closed family set `glm|qwen`.
- Added Qwen model-lineage checks, including safe slash-separated Neuralwatt
  model refs such as
  `neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct`.
- Required S4a route metadata:
  `serving_provider: neuralwatt`, `opencode_provider_id: neuralwatt`,
  `NEURALWATT_BASE_URL`, `NEURALWATT_API_KEY`, redacted endpoint hash/label
  metadata, and `evidence_trust_tier: self-asserted-router`.
- Added Neuralwatt env names to the redaction denylist while narrowing
  high-entropy suppression for model-id-shaped provenance fields.
- Extended OpenCode fixtures with Qwen/Neuralwatt happy path, forged family
  rejections, provider-cardinality checks, model-lineage failures, trust-tier
  forgery, endpoint/secret leaks, wrapper failure classes, and capability
  schema coverage.
- Added a skipped-unless-configured Neuralwatt live probe and wired it into
  `verify-all.sh`.
- Updated the proposal, tracker, schema comments, operator handoff, OpenCode
  fixture provenance, and recommendation-only review-board package.

## Key Decisions

- Treat `qwen` as the family and `neuralwatt` as serving-provider/config
  metadata only.
- Keep OpenCode as execution tooling only; `family: opencode` and
  `family: neuralwatt` fail closed.
- Keep the S4a route advisory with `strict_p3_certified: false` and
  `merge_authority: recommendation_only`.
- Keep route-profile consumption deferred; S4a remains direct dispatch-intent
  routing.

## Alternatives Considered

- Generic OpenAI-compatible routing was rejected for this slice in favor of a
  named, concrete Qwen/Neuralwatt tuple.
- Strict-P3 promotion was deferred to S6 because the S4a route remains
  `self-asserted-router` and lacks independent attestation.
- Reusing `family: glm` or introducing `family: neuralwatt` was rejected because
  family/cardinality must follow model lineage, not hosting provider.

## Impacts

- Operators can dogfood Neuralwatt's documented OpenCode shape for Qwen through
  framework receipts without leaking raw endpoint or secret material.
- Existing S3 GLM/Z.ai OpenCode behavior remains covered as regression
  fixtures.
- The review-board package is intentionally recommendation-only and does not
  alter strict-P3 provider cardinality.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/cli-probe.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  (skipped cleanly because `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY` were
  not set)
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-all.sh`

## Documentation

- Updated `docs/model-routing-and-tooling-abstraction-proposal.md`.
- Updated `docs/trackers/model-routing-and-tooling-abstraction.md`.
- Updated `templates/02-phase-dispatch-handoff.md`.
- Updated `manifest/deliverable-manifest.schema.yaml` comments for S4a/Qwen.
- Added `review-board/model-routing-neuralwatt-opencode-dogfood-*` review
  package artifacts.
