# S4 GLM Neuralwatt OpenCode Advisory Dogfood Review Brief

## Scope

Review the S4 GLM + Neuralwatt + OpenCode advisory dogfood route on branch
`codex/glm-neuralwatt-opencode-dogfood`.

This slice reuses the S4a Neuralwatt/OpenCode route machinery and adds the
concrete GLM route through Neuralwatt as `serving_provider` metadata and
OpenCode as `execution_cli` tooling. It is recommendation-only,
self-asserted-router evidence and does not certify strict-P3 evidence.

## Files To Inspect

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `examples/model-routing-opencode-fixtures/S4-glm-neuralwatt-opencode-advisory-route.yaml`
- `scripts/_lib/route_redaction.py`
- `manifest/deliverable-manifest.schema.yaml`
- `scripts/cli-probe.sh`
- `scripts/verify-all.sh`
- `docs/model-routing-and-tooling-abstraction-proposal.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`
- `templates/02-phase-dispatch-handoff.md`

## Implementation Contract

The dispatcher must allow `--family glm` with OpenCode when the intent declares
`expected_provider: glm`, `expected_cli: opencode`, `expected_model: glm-5.2`,
`advisory_only: true`, `advisory_mode: route`, `serving_provider:
neuralwatt`, `wire_protocol: openai-compatible`, `evidence_trust_tier:
self-asserted-router`, and Neuralwatt OpenCode metadata:

```yaml
opencode_provider_id: neuralwatt
opencode_model_ref: neuralwatt/glm-5.2
opencode_base_url_env: NEURALWATT_BASE_URL
opencode_api_key_env: NEURALWATT_API_KEY
endpoint_origin_label: neuralwatt
```

The route must reject `family: opencode` and `family: neuralwatt`. Neuralwatt
is only the serving provider and OpenCode provider id; neither token may become
a strict-P3 family or provider-cardinality source.

GLM lineage must be enforced across intent, result, fallback, provenance, and
OpenCode model-reference fields. The logical model id is `glm-5.2`; the routed
OpenCode model ref is `neuralwatt/glm-5.2`. `neuralwatt/glm-5.2` is valid only
as the provider/model wrapper. The model segment must stay a clean GLM id and
must reject slash laundering such as `neuralwatt/glm-5.2/qwen3` or inverse
slash laundering such as `neuralwatt/qwen3/glm-5.2`.

Receipts may record only redacted Neuralwatt env/config metadata, including
`NEURALWATT_BASE_URL`, `NEURALWATT_API_KEY`, endpoint hash, and
`endpoint_origin_label: neuralwatt`. Raw API keys, bearer tokens, endpoint URLs,
stderr leaks, raw-output leaks, prompt leaks, config leaks, or artifact leaks
must fail closed.

The live probe defaults to GLM model `glm-5.2`, skips cleanly when required
Neuralwatt env is missing, and may be switched to Qwen only by explicit
operator env. When configured, it may dispatch a tiny OpenCode prompt and
verify completed/failed receipt shape only; it must not claim strict-P3
evidence or promote the route above `self-asserted-router`.

## Required Challenges

Reviewers should actively challenge:

- Forged `family: opencode`, `family: neuralwatt`, or
  `expected_provider: neuralwatt` dispatches.
- GLM/Neuralwatt route tuples missing serving-provider, provider-id, endpoint,
  or env metadata.
- Provider/cardinality drift from `serving_provider`, `opencode_provider_id`,
  `execution_cli`, or `execution_provider: neuralwatt`.
- Non-GLM model leakage in intent/result/fallback/provenance fields.
- Slash laundering and inverse slash laundering in `opencode_model_ref`.
- Provider-prefix mismatch between `opencode_provider_id` and
  `opencode_model_ref`.
- Trust-tier forgery, especially `first-party-native` or missing
  `self-asserted-router`.
- Endpoint, secret, stderr, raw transcript, prompt, config, or artifact leaks.
- OpenCode failure rows with missing, invalid, or terminal-state-inconsistent
  failure classes.
- Live probe behavior that fails hard on missing env instead of reporting
  skipped, prints secrets, or accepts malformed failed/completed receipts.
- Schema drift that treats OpenCode, Neuralwatt, or serving-provider metadata
  as model family evidence.
- Accidental strict-P3 promotion or `strict_p3_certified: true`.

## Validation Expected Before Board Dispatch

Implementation should run:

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

Reviewers may use static inspection only. Do not treat this list as direct-run
reviewer evidence unless you rerun commands yourself.
