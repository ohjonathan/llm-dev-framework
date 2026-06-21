---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing OpenCode Advisory Substrate D.2 Claude Peer

## Verdict

Approve

## Findings

Non-author cross-provider static review (Codex authored; Claude seat). Each
required challenge was exercised against the dispatcher, verifier, redaction
lib, schema, and fixture.

- **OpenCode is tooling, not a family/cardinality provider — PASS.**
  `--family opencode` is rejected at `dispatch-family-review.sh:478` and
  `verify-family-dispatch.sh:2601`. `--family glm` is accepted only on a
  declared advisory OpenCode route (`:772`). Routes must carry
  `advisory_only: true` + `advisory_mode: route`, so they are non-gating
  (`verify:3679-3682`) and cannot enter strict-P3 cardinality. Schema
  `propertyNames.not.enum: [agy, opencode]` rejects a top-level
  `cli_capability_matrix.opencode` while permitting
  `glm.execution_clis.opencode`.

- **GLM lineage on all model surfaces — PASS.** Dispatcher route validator
  (`:810-844`) and verifier (`:2805-2829`) both check `expected_model`,
  `model_id`, `resolved_model`, `model_used`, `primary_model_requested`,
  `model_candidate_list[]`, and the `opencode_model_ref` model segment.
  Intent `fallback_models[]` are independently lineage-gated
  (`verify:1583`). `auto`/empty logical model is refused (`:824`).

- **`opencode_model_ref` exactness — PASS (one caveat).** Exactly one `/`,
  provider prefix must equal `opencode_provider_id`, model segment matches
  `^[A-Za-z0-9][A-Za-z0-9._:-]*$` (no whitespace/shell metachars), GLM
  lineage enforced. Passed as a single quoted argv token (`:2947`) and
  `provider_id` is JSON-key encoded into config, so no argv/config drift.
  Caveat in Residual Risks re: provider-segment charset.

- **Endpoint hashing cannot leak — PASS.** Hash material is strictly
  `scheme://hostname[:port]` (`:2512-2515`); userinfo, path, query, and
  fragment are dropped by construction. Unset → `env:<ENV>:unset`;
  unparseable/invalid-port → `env:<ENV>:set-unparseable` (`:2510-2519`).
  Result records `endpoint_origin_redacted: true` + sha256 hash + coarse
  label; redaction lib re-validates hash shape and coarse label
  (`route_redaction.py:824-832`).

- **`recovery_caveat` no longer broadly suppressed — PASS.** The diff adds
  `recovery_caveat` to `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS` only; the
  targeted detectors (bearer/sk/JWT/GitHub/GitLab/Slack/Google-OAuth/AWS,
  secret-bearing URLs, `is_secret_key` assignments) still scan the field.
  Wrapper caveats use the stable placeholder `<expected-artifact>`
  (`:3237`), not absolute paths or scratch IDs. This is narrow (heuristic)
  suppression, not a blanket skip.

- **Failure class closed-enum + state-machine safe — PASS.** Dispatcher
  derives the class only when `status != completed` and clamps any unknown
  to `malformed-output` (`:3724-3759`). Verifier requires a member of the
  closed enum on `failed` and forbids the field on non-failed rows
  (`:2830-2838`). Failed rows without a verdict artifact must record
  `artifact_sha256: sha256:missing` (`verify:3285-3291`; emitted by
  `file_hash` at `:2636`).

- **Result-only / intent-only forgeries fail closed — PASS.**
  `result_is_opencode_advisory_route` (`verify:2752-2766`) requires the
  full intent+result tuple to agree (family=glm, provider=glm,
  cli=opencode, wire_protocol, trust tier, endpoint audit). The gate fires
  whenever *either* intent.expected_cli or result.execution_cli is
  `opencode` (`:2767`), so a result-only forgery (no advisory intent) and
  an intent-only forgery (result records a different CLI) both raise
  problems. `evidence_trust_tier: first-party-native` is explicitly
  rejected (`:2775`).

- **Fixtures cover findings without weakening S1/S2 — PASS.**
  `model-routing-opencode-fixture.py` exercises forged-first-party,
  non-GLM lineage across intent/result/model_ref, malformed model_ref,
  completed-row-with-failure-class (rejected), failed-without-failure-class,
  invalid failure class, failed-without-`sha256:missing`, result-only and
  intent-only forgeries, nested-vs-top-level schema keys, and
  secret/endpoint leak surfaces (env, bearer, secret URL, raw endpoint,
  artifact/prompt/raw/stderr). It also runs the real wrapper end-to-end for
  the happy path and all seven failure classes, then re-verifies. S2
  endpoint-origin logic is untouched; the redaction change is additive.

## Residual Risks

- **`opencode_model_ref` provider segment lacks its own charset regex.**
  Only the model segment is regex-constrained; the provider prefix is
  validated solely by equality with `opencode_provider_id` (which is only
  checked non-empty/≠`opencode`). An unusual provider token could pass.
  Severity low: the ref is a single quoted argv token and `provider_id` is
  JSON-key encoded, so no injection — at most cosmetic drift. Suggest
  applying `token_re`/segment regex to the provider prefix too.

- **High-entropy suppression on `recovery_caveat` is heuristic-wide.** A
  high-entropy secret that matches *no* targeted pattern would slip in that
  one field. Acceptable only because `recovery_caveat` is wrapper-templated
  and never interpolates env/secret values; a forged result is the only way
  to abuse it, and identity gates already constrain forged results.

- **Result-side fallback model surfaces are not re-lineage-checked.**
  `fallback_candidate_chain` / `fallback_attempts[].model_requested` are not
  independently GLM-checked on results; they derive from the intent's
  lineage-gated `fallback_models`, so exposure is minimal and advisory-only.

- Review was static-inspection only; I did not rerun the validation suite.
  No blocking issues found.
