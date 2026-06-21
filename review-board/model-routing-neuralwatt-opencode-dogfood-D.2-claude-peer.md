---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing Neuralwatt + OpenCode Dogfood — D.2 Claude Peer

## Verdict

Approve

S4a extends the named OpenCode advisory predicate from `glm` to the closed
`{glm, qwen}` set, threads Qwen-through-Neuralwatt as `serving_provider`
metadata, and keeps OpenCode as `execution_cli` tooling. The dispatcher and
verifier enforce the implementation contract symmetrically, the route fails
closed on every forgery class named in the brief, and the slice stays
recommendation-only (`strict_p3_certified: false`, `merge_authority:
recommendation_only`). No blocking findings.

## Evidence

Static inspection of the named files, plus I reran the validation suite myself
(the brief permits this; results below are reviewer-run, not author-attested):

- `git diff --check` → clean.
- `bash -n` on `dispatch-family-review.sh`, `verify-family-dispatch.sh`,
  `cli-probe.sh` → syntax OK.
- `python3 examples/model-routing-opencode-fixture.py` → `PASS` (full case
  matrix incl. qwen happy route, family/provider forgeries, slash-launder both
  directions, failure-class terminal-state, Neuralwatt env leak).
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py` → `SKIP`
  (no `NEURALWATT_*` env) — clean skip, exit 0.
- `python3 examples/model-routing-redaction-fixture.py` → `OK`.
- `python3 examples/model-routing-contract-gates-fixture.py` → `PASS`.
- `bash scripts/verify-family-dispatch.sh --allow-pending` → `OK` (no
  regression on existing boards).
- `verify-frontmatter.sh`, `verify-portability.sh` → `OK`.

## Findings against the required challenges

- **Forged `family: opencode` / `family: neuralwatt` — closed.** Rejected at
  the dispatcher arg-allowlist (`dispatch-family-review.sh:476-490`) and again
  in the verifier on both intent (`verify-family-dispatch.sh:1527-1539`) and
  result rows (`:2665-2675`). `family: opencode` and `family: neuralwatt` can
  never be a review family; fixtures `family-opencode-rejected` /
  `family-neuralwatt-rejected` exercise both with matching diagnostics.

- **Qwen tuples missing Neuralwatt serving-provider / provider-id / env —
  closed.** The dispatcher's `opencode_route_problem` block requires
  `serving_provider=neuralwatt`, `opencode_provider_id=neuralwatt`,
  `opencode_base_url_env=NEURALWATT_BASE_URL`,
  `opencode_api_key_env=NEURALWATT_API_KEY` for `family=qwen`
  (`:849-856`). The verifier mirrors this on the intent (`:2067-2075`) and the
  result row (`:2926-2930`), and additionally requires
  `serving_provider == opencode_provider_id` (`:2860-2865`). Covered by
  `qwen-nonneuralwatt-provider-rejected`.

- **Provider / cardinality drift — closed.** `serving_provider`,
  `opencode_provider_id`, and `execution_cli` are derived metadata only.
  Effective trust is recomputed in `route_trust.py:derive_route_trust_tier`:
  for `family=qwen` the equivalence class is not anthropic/google/openai, so
  `serving != provider_class` and `wire="openai-compatible"` is not a native
  wire → the row pins to `self-asserted-router` regardless of stored value.
  `qwen-serving-provider-cardinality` confirms an `execution_provider:
  neuralwatt` row is rejected.

- **Non-Qwen model leakage in intent/result/fallback/provenance — closed.**
  `same_family_model` (dispatcher `:818-831`, verifier `:698-704`) is
  byte-identical: a Qwen id must have every `/`-split segment match
  `^qwen(?:[0-9]+)?(?:[-_.:]|$)`. The verifier applies it to
  `expected_model`, `model_id`, `resolved_model`, `model_used`,
  `primary_model_requested`, `model_candidate_list`, fallback chain entries,
  and `provider_config_redacted.model_ref` (`:2880-2955`, `:3115-3121`).
  `non-qwen-expected` and `non-glm-result-models` cover the leakage paths.

- **Unsafe `opencode_model_ref` / provider-prefix mismatch — closed.** The ref
  must be `provider/model`, the prefix must equal `opencode_provider_id`, each
  post-prefix segment must match `^[A-Za-z0-9][A-Za-z0-9._:-]*$` (blocks `..`
  traversal and exotic chars), and the model body must stay in lineage
  (`:2866-2884`). The default `Qwen/Qwen3-Coder-480B-A35B-Instruct` and routed
  `neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct` pass (safe slash-separated
  segments); `qwen-slash-launder-rejected` and `qwen-inverse-slash-launder-
  rejected` confirm non-Qwen segments fail closed.

- **Trust-tier forgery (`first-party-native`, missing
  `self-asserted-router`) — closed.** `STRICT_P3_ELIGIBLE_TRUST_TIERS =
  {first-party-native}` only; a stored `first-party-native` that overstates the
  derived tier is flagged (`route_trust.py:142-146`), and the OpenCode branch
  hard-rejects `first-party-native` (`verify-family-dispatch.sh:2844-2845`).
  Missing/blank `evidence_trust_tier` with route metadata present is an error
  (`route_trust.py:122-126`). Fixtures `forged-first-party` and
  `missing-trust-tier` cover both.

- **Endpoint / secret / stderr / transcript / prompt / config / artifact
  leaks — closed.** `NEURALWATT_API_KEY` and `NEURALWATT_BASE_URL` are in
  `SECRET_NAME_EXACT` (`route_redaction.py:34-35`); the route requires
  `endpoint_origin_redacted|public` + `endpoint_origin_hash` (sha256) +
  coarse `endpoint_origin_label` (`verify-family-dispatch.sh:2829-2834`).
  Bearer tokens, `sk-`/JWT/cloud keys, secret-bearing URLs, raw private/internal
  endpoints, and high-entropy tokens are caught by the redaction walker.
  Fixtures `neuralwatt-api-key-leak`, `raw-api-key-leak`, `bearer-token-leak`,
  `secret-url-leak`, `raw-endpoint-leak`, `file-surface-leak` all fail closed.

- **OpenCode failure-class integrity / terminal-state consistency — closed.**
  Closed enum `{missing-auth, auth-401-403, not-found-404, rate-limit-429,
  server-5xx, timeout, malformed-output}` is identical between verifier
  (`:328-336`), live probe (`:27-35`), and fixture wrapper cases. A `failed`
  row requires a valid class; `completed` and non-terminal rows must not carry
  one (`:2497-2510`, `:2956-2964`). Fixtures cover all four state/class
  combinations.

- **Live-probe skip behavior — correct.** Missing `NEURALWATT_BASE_URL` /
  `NEURALWATT_API_KEY` yields a clean `SKIP` and exit 0
  (`live-probe.py:52-64`); confirmed by direct run. When configured it dispatches
  a tiny prompt and verifies response/receipt shape only — it never promotes the
  trust tier (intent pins `self-asserted-router`) and never claims strict-P3.

- **Schema drift treating OpenCode/Neuralwatt as family evidence — closed.**
  The schema documents `opencode` strictly as an `execution_clis.<cli>` key
  under a real family (`glm`/`qwen`) and continues to reject a top-level
  `cli_capability_matrix.opencode` (fixture `cli-capability-top-level-opencode-
  rejected`). `cli-probe.sh` now resolves `opencode` to both `{glm, qwen}`
  capability roots without inventing a family.

## Governance boundary

The dispatch intent and `deliverable-manifest` keep
`strict_p3_claim: false`, `strict_p3_capable_evidence: false`,
`strict_p3_certified: false`, `merge_authority: recommendation_only`. The
route is `advisory_only: true` / `advisory_mode: route`, so the strict-P3
eligibility gate (`verify-family-dispatch.sh:2805-2813`) is intentionally not
asserted, and the trust derivation independently prevents any promotion above
`self-asserted-router`. The recommendation-only boundary holds.

## Non-blocking observations

- **Live probe is hard-fail on `opencode` missing once env is set.** If an
  adopter exports `NEURALWATT_*` globally, a `verify-all` run on a host without
  the `opencode` binary fails the probe (`live-probe.py:66-68`) rather than
  skipping. This is defensible (env presence signals intent to probe), but worth
  a one-line note in the tracker so adopters aren't surprised. No change
  required for this slice.

- **Defense-in-depth on the P14 advisory literal-model bypass is sound.** The
  `p14_opencode_advisory_literal` path (`dispatch-family-review.sh:433-458`)
  only waives the `--orchestrator-family` requirement and still requires the
  intent itself to declare `advisory_mode: route` + `advisory_only: true`; the
  literal `--model` remains lineage-constrained by `opencode_route_problem`. A
  CLI-only forgery cannot pin a non-Qwen model. Noted as a strength, not a gap.

## Recommendation

Approve for board consolidation as recommendation-only evidence. The Qwen
lineage, Neuralwatt serving-provider boundary, OpenCode-as-tooling framing,
redaction, failure-class handling, and live-probe skip all match the contract,
and the slice correctly declines strict-P3 promotion.
