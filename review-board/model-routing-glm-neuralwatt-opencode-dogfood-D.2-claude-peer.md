---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-glm-neuralwatt-opencode-dogfood
evidence_cap: static-inspection
evidence_labels_used:
  - static-inspection
status: completed
---

# S4 GLM + Neuralwatt + OpenCode Advisory Dogfood — Claude Peer Review (D.2)

## Verdict

Approve

Recommendation-only, with one LOW-severity hardening note. No blocking findings.
Evidence cap honored: static inspection only (no CLI dispatched; no
`*-dispatch-result.yaml` was executed or re-run by this reviewer).

## Scope and method

Static inspection of branch `codex/glm-neuralwatt-opencode-dogfood` against the
review brief and dispatch intent. I read the dispatcher
(`scripts/dispatch-family-review.sh`), the verifier
(`scripts/verify-family-dispatch.sh`), the redaction library
(`scripts/_lib/route_redaction.py`), the executable fixture
(`examples/model-routing-opencode-fixture.py`), the live probe
(`examples/model-routing-neuralwatt-opencode-live-probe.py`), the route
descriptor
(`examples/model-routing-opencode-fixtures/S4-glm-neuralwatt-opencode-advisory-route.yaml`),
the manifest schema, and the proposal/tracker docs. I ran no LLM dispatch; I did
run non-mutating static checks (`bash -n`, `git diff --check`) to confirm the
attestations in the brief's validation list are reproducible (all clean).

## Focus-area findings

### 1. GLM lineage enforcement — PASS
GLM lineage is enforced symmetrically on both the intent side (dispatcher) and
the result side (verifier), and across every model-bearing field. The logical id
`glm-5.2` is required to be a clean GLM token: `same_family_model("glm", m)`
returns true only when `"/" not in m and (m == "glm" or m.startswith("glm-"))`
(dispatcher `scripts/dispatch-family-review.sh:823-824`; verifier
`scripts/verify-family-dispatch.sh:696-697`). The verifier re-checks
`expected_model`, `model_id`, `resolved_model`, `model_used`,
`primary_model_requested`, every `model_candidate_list[]` entry, the
`opencode_model_ref` model segment, and `provider_config_redacted.model_ref`
against GLM lineage (`verify-family-dispatch.sh:2886-2997`). The fixture exercises
non-GLM leakage in expected-model, result model fields, and model-ref
(`non-glm-expected-model`, `non-glm-result-model-fields`,
`non-glm-model-ref-result`), each asserting a FAIL with a lineage diagnostic.

### 2. Slash-laundering and inverse slash-laundering rejection — PASS
The routed ref `neuralwatt/glm-5.2` is accepted only as the
`provider/model` wrapper; the model **segment** must remain a slash-free GLM id.
Because `same_family_model("glm", ...)` rejects any value containing `/`, both
`neuralwatt/glm-5.2/qwen3` (segment `glm-5.2/qwen3`) and the inverse
`neuralwatt/qwen3/glm-5.2` (segment `qwen3/glm-5.2`) fail lineage even though
each sub-token is individually character-valid (dispatcher
`:874-883`; verifier `:2894-2904`). The fixture pins both vectors at the
verifier (`glm-neuralwatt-slash-launder-rejected`,
`glm-neuralwatt-inverse-slash-launder-rejected`) **and** at the wrapper
(`wrapper-glm-neuralwatt-slash-launder`,
`wrapper-glm-neuralwatt-inverse-slash-launder`). The GLM-vs-Qwen asymmetry is
deliberate and correct: Qwen's legitimate HF-style id legitimately contains a
slash, so its check validates every segment against a `^qwen...` pattern, which
is what lets Qwen slash-laundering (`neuralwatt/qwen/glm-4.6`) still be caught
while GLM categorically forbids internal slashes.

### 3. Neuralwatt as serving-provider metadata, not a family/provider — PASS
`family: neuralwatt` is rejected at the dispatcher allowlist
(`:482-485`) and again on both `intent.family` and `result.family` at the
verifier (`:2691-2695`). Neuralwatt is admitted only as `serving_provider`,
`opencode_provider_id`, `endpoint_origin_label`, and the
`NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY` env handles. The GLM-Neuralwatt route
is locked as an all-or-nothing tuple: the `glm_neuralwatt_route` predicate fires
when **either** `serving_provider == neuralwatt` **or** `provider_id ==
neuralwatt`, and then requires **both** to be `neuralwatt` plus
`opencode_base_url_env=NEURALWATT_BASE_URL`,
`opencode_api_key_env=NEURALWATT_API_KEY`, and
`endpoint_origin_label=neuralwatt` (dispatcher `:849-869`; verifier
`:2951-2972`). A mixed claim (e.g. `serving_provider=zai` +
`provider_id=neuralwatt`) is therefore rejected — there is no half-Neuralwatt
state. This correctly preserves the S3 GLM-through-`zai` route as a separate,
still-valid path that does not trip the Neuralwatt requirements.

### 4. Provider/cardinality drift — PASS
`execution_provider` must equal the model family (`exp_provider == glm`), checked
at `verify-family-dispatch.sh:2713-2714`; any `execution_provider: neuralwatt`
(or `zai`) is rejected. This is the load-bearing guard that prevents the serving
provider or OpenCode tooling from ever being counted as a review provider. The
fixture pins it for GLM-Neuralwatt, Qwen, and the base case
(`glm-neuralwatt-serving-provider-cardinality`,
`qwen-serving-provider-cardinality`, `serving-provider-cardinality`), each
asserting a FAIL containing `execution_provider`.

### 5. OpenCode as execution tooling — PASS
`family: opencode` is rejected at the dispatcher (`:478-481`) and verifier
(`:2685-2690`). OpenCode is admitted only as `execution_cli: opencode` under a
real family, gated behind the `glm:opencode` / `qwen:opencode` substrate
allowlist (`:739`, `:773-787`). The schema blocks `cli_capability_matrix.opencode`
as a top-level family branch via `propertyNames.not.enum: ["agy","opencode"]`
while permitting `cli_capability_matrix.glm.execution_clis.opencode`
(`manifest/deliverable-manifest.schema.yaml:783-785, 892-911`); the fixture's
schema cases (`cli-capability-glm-opencode-accepted`,
`cli-capability-top-level-opencode-rejected`) confirm both directions.

### 6. Redaction / fail-closed — PASS
`NEURALWATT_API_KEY` and `NEURALWATT_BASE_URL` are in `SECRET_NAME_EXACT`
(`route_redaction.py:42-43`), so raw values in `command_env_redacted` /
`provider_config_redacted` fail closed. Endpoint origins must be hashed +
coarse-labelled (no raw URL, no internal/private host, no userinfo, no secret
query params). All four off-record file surfaces — artifact, prompt, raw_output,
stderr — are independently read and scanned with `scan_text_for_secrets`
(`verify-family-dispatch.sh:3485-3486, 3837-3838`). The fixture covers raw API
keys (incl. the Neuralwatt-named key), bearer tokens, secret-bearing URLs, raw
endpoint leak, and the four-surface file leak, each asserting FAIL. Endpoint
audit metadata is mandatory for the route (`missing-endpoint-audit` → FAIL).

### 7. Failure classes — PASS
`opencode_dispatch_failure_class` is a closed enum
(`missing-auth, auth-401-403, not-found-404, rate-limit-429, server-5xx,
timeout, malformed-output`) and is **state-bound**: required and in-enum on
`status: failed`, and forbidden on `completed` or any non-terminal status
(`verify-family-dispatch.sh:2522-2526, 2998-3006`). The fixture pins
`completed-with-failure-class`, `non-terminal-with-failure-class`,
`failed-without-class`, `failed-out-of-enum`, and the failed-artifact-hash
shape, plus end-to-end wrapper runs through the stub for all seven classes
across GLM-Neuralwatt and Qwen.

### 8. Live-probe skip behavior — PASS
The probe returns `0` with a `SKIP` message when `NEURALWATT_BASE_URL` /
`NEURALWATT_API_KEY` are absent (`live-probe:75-87`) — it does not fail hard, so
`verify-all` stays green for adopters without Neuralwatt env. It defaults to GLM
`glm-5.2`, switches to Qwen only via explicit `NEURALWATT_PROBE_FAMILY=qwen`,
records no secrets, and verifies only `completed`/`failed` receipt **shape**
(rejecting a completed row carrying a failure class, and a failed row with an
out-of-enum class). It never asserts strict-P3 or promotes the route above
`self-asserted-router`. Reasonable design choice: a *classified* live failure
returns rc=1 (surfacing a genuinely broken configured route) while still
producing a shape-valid receipt — this is a probe-health signal, not a trust
claim.

### 9. Recommendation-only governance boundary — PASS
The dispatch intent declares `strict_p3_claim: false`,
`strict_p3_capable_evidence: false`, `strict_p3_certified: false`,
`merge_authority: recommendation_only`. The route's `self-asserted-router` tier
is not in `STRICT_P3_ELIGIBLE_TRUST_TIERS`, and the non-eligible-tier check only
escalates to FAIL when `not advisory_only` (`verify-family-dispatch.sh:2825-2833`)
— advisory routes legitimately stay non-gating. `first-party-native` forgery is
rejected (`:2864-2865`; fixture `forged-first-party`). The board itself is a
claude+gemini (2-family, provider-limited) panel reviewing the implementation;
its dispatch-result will correctly certify `strict_p3_certified: false`. The
proposal and tracker (`docs/...proposal.md`, `docs/trackers/...`) are updated and
consistent with the implemented behavior.

## Observation (LOW — non-blocking, hardening only)

The schema's `cli_capability_matrix.propertyNames.not.enum` blocks `agy` and
`opencode` as top-level capability-family keys but does **not** include
`neuralwatt` (`manifest/deliverable-manifest.schema.yaml:783-785`; `neuralwatt`
appears nowhere in the schema). A manifest could therefore declare
`cli_capability_matrix.neuralwatt` without a schema-level rejection, even though
the adjacent comment asserts Neuralwatt "is recorded as serving_provider
metadata under a real model family" and the brief states the token "may [not]
become a strict-P3 family or provider-cardinality source."

This is **not exploitable**: cardinality is sourced from dispatch
`family`/`execution_provider`, both of which hard-reject `neuralwatt` at the
dispatcher and verifier, so any such capability entry is inert dead config and
cannot promote cardinality. I flag it only as defense-in-depth completeness —
the schema explicitly fences `opencode` (also "tooling, not a family") but leaves
`neuralwatt` (the serving-provider analogue) unfenced, an asymmetry a future
slice may wish to close by extending the `propertyNames` enum to
`["agy", "opencode", "neuralwatt"]`. No action required for this slice.

## Challenge results (brief §Required Challenges)

| Challenge | Result |
|---|---|
| Forged `family: opencode` / `family: neuralwatt` / `expected_provider: neuralwatt` | Rejected (dispatcher + verifier; fixture-pinned) |
| Route tuples missing serving-provider/provider-id/endpoint/env metadata | Rejected (`glm-neuralwatt-missing-env-metadata`, `missing-endpoint-audit`) |
| Provider/cardinality drift from serving_provider/provider_id/execution_provider | Rejected (`execution_provider` guard) |
| Non-GLM model leakage in intent/result/fallback/provenance | Rejected across all model fields |
| Slash + inverse slash laundering in `opencode_model_ref` | Rejected (intent + result + wrapper) |
| Provider-prefix mismatch (`opencode_provider_id` vs `opencode_model_ref`) | Rejected (`glm-neuralwatt-provider-prefix-mismatch`) |
| Trust-tier forgery (`first-party-native` / missing `self-asserted-router`) | Rejected (`forged-first-party`, `missing-trust-tier`) |
| Endpoint/secret/stderr/raw/prompt/config/artifact leaks | Rejected (lib + four-surface scan; fixture-pinned) |
| OpenCode failure rows with missing/invalid/state-inconsistent classes | Rejected (state-bound closed enum) |
| Live probe failing hard / printing secrets / accepting malformed receipts | Skips cleanly; no secrets; shape-validated |
| Schema drift treating OpenCode/Neuralwatt/serving-provider as family evidence | OpenCode fenced in schema; Neuralwatt fenced at runtime (see LOW note) |
| Accidental strict-P3 promotion / `strict_p3_certified: true` | Not present; advisory boundary holds |

## Recommendation

Approve for the recommendation-only board package. The slice faithfully reuses
the S4a machinery, the GLM-Neuralwatt tuple is locked all-or-nothing, lineage and
slash-laundering defenses are enforced on both intent and result sides, redaction
fails closed (including the Neuralwatt-named secrets and all four file surfaces),
failure classes are state-bound, the live probe skips cleanly, and the
self-asserted-router / `strict_p3_certified: false` boundary is intact. The single
LOW observation (schema `propertyNames` does not fence `neuralwatt`) is
non-exploitable and may be deferred to a later hardening slice.
