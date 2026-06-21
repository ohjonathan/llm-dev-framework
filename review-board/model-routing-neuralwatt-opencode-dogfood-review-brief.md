# S4a Neuralwatt OpenCode Advisory Dogfood Review Brief

## Scope

Review the S4a Neuralwatt + OpenCode advisory dogfood route on branch
`codex/neuralwatt-opencode-dogfood`.

This slice extends the named OpenCode advisory predicate from GLM-only to the
closed family set `glm|qwen`. It adds Qwen through Neuralwatt as
`serving_provider` metadata and OpenCode as `execution_cli` tooling. It is
recommendation-only, self-asserted-router evidence and does not certify
strict-P3 evidence.

## Files To Inspect

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/_lib/route_redaction.py`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `examples/model-routing-opencode-fixtures/S4a-neuralwatt-opencode-advisory-route.yaml`
- `manifest/deliverable-manifest.schema.yaml`
- `scripts/cli-probe.sh`
- `scripts/verify-all.sh`
- `docs/model-routing-and-tooling-abstraction-proposal.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`
- `templates/02-phase-dispatch-handoff.md`

## Implementation Contract

The dispatcher must allow `--family qwen` with OpenCode only when the intent
declares `expected_provider: qwen`, `expected_cli: opencode`, `advisory_only:
true`, `advisory_mode: route`, `serving_provider: neuralwatt`,
`wire_protocol: openai-compatible`, `evidence_trust_tier:
self-asserted-router`, and Neuralwatt OpenCode metadata.

The route must reject `family: opencode` and `family: neuralwatt`. Neuralwatt is
only the serving provider and OpenCode provider id; neither token may become a
strict-P3 family or provider-cardinality source.

Qwen lineage must be enforced across intent, result, fallback, provenance, and
OpenCode model-reference fields. The default model is
`Qwen/Qwen3-Coder-480B-A35B-Instruct`; the routed model ref is
`neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct`. Safe slash-separated model-id
segments after the provider prefix are allowed, but non-Qwen model ids must fail
closed.

Receipts may record only redacted Neuralwatt env/config metadata, including
`NEURALWATT_BASE_URL`, `NEURALWATT_API_KEY`, endpoint hash, and
`endpoint_origin_label: neuralwatt`. Raw API keys, bearer tokens, endpoint URLs,
stderr leaks, raw-output leaks, prompt leaks, config leaks, or artifact leaks
must fail closed.

The live probe must skip cleanly when required Neuralwatt env is missing. When
configured, it may dispatch a tiny OpenCode prompt and verify response shape
only; it must not claim strict-P3 evidence or promote the route above
`self-asserted-router`.

## Required Challenges

Reviewers should actively challenge:

- Forged `family: opencode` or `family: neuralwatt` dispatches.
- Qwen route tuples missing Neuralwatt serving-provider, provider-id, or env metadata.
- Provider/cardinality drift from `serving_provider`, `opencode_provider_id`, or `execution_cli`.
- Non-Qwen model leakage in intent/result/fallback/provenance fields.
- Unsafe `opencode_model_ref` segments or provider/model-id mismatches.
- Trust-tier forgery, especially `first-party-native` or missing `self-asserted-router`.
- Endpoint, secret, stderr, raw transcript, prompt, config, or artifact leaks.
- OpenCode failure rows with missing, invalid, or terminal-state-inconsistent failure classes.
- Live probe behavior that fails hard on missing env instead of reporting skipped.
- Schema drift that treats OpenCode, Neuralwatt, or serving provider metadata as model family evidence.

## Validation Expected Before Board Dispatch

Implementation should run:

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/cli-probe.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-all.sh`

Reviewers may use static inspection only. Do not treat this list as direct-run
reviewer evidence unless you rerun commands yourself.
