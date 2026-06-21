---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing OpenCode Advisory Substrate D.2 Gemini Adversarial

## Verdict
Approve

## Findings
- **GLM Lineage Preservation:** Lineage constraints are successfully enforced. All model-related fields (`expected_model`, `model_id`, `resolved_model`, `model_used`, `primary_model_requested`, `model_candidate_list`, and the model segment of `opencode_model_ref`) are checked for `glm` or `glm-*` lineage.
- **Tooling vs. Family Isolation:** Schema structures in `deliverable-manifest.schema.yaml` correctly block `opencode` from being registered as a top-level capability family, ensuring it remains nested as `cli_capability_matrix.glm.execution_clis.opencode`. OpenCode is treated purely as an execution CLI substrate, preserving strict-P3 cardinality.
- **State-Machine Soundness:** Dispatches carry valid state markers. Failed dispatches without verdict artifacts are forced to record `artifact_sha256: sha256:missing` and one of the closed-enum failure classes. Completed results are blocked from carrying any failure classes.

## Attack Notes
- **Argv & Inline JSON Injection:** The model segment of `opencode_model_ref` is regex-validated (`^[A-Za-z0-9][A-Za-z0-9._:-]*$`). Configuration templates escape the value via Python's `json.dumps()`, and dispatcher shell invocations safely quote variables, mitigating command injection attacks.
- **Route Tuple Forgery:** Verifiers enforce that both intent and result must match on the execution substrate. Route tuples where only the intent or only the result asserts `execution_cli: opencode` fail validation.
- **Trust Tier & Endpoint Safeguards:** OpenCode routes are restricted to `evidence_trust_tier: self-asserted-router` with mandatory endpoint origin hashing. Assertions of `first-party-native` trust are rejected. Endpoint URL hashing is bounded to `scheme://hostname[:port]` to prevent query-parameter or path leakage.
- **Secrets & High-Entropy Caveats:** The `route_redaction.py` script scans env/config snapshots and checks result files and artifacts for keys, bearer tokens, and high-entropy text.

## Residual Risks
- **External CLI Drift:** The wrapper and verifier rely on help page formatting and stderr grep patterns for health checks and failure classification. Structural variations in upstream OpenAI-compatible CLI updates present a minor drift risk.
- **Provider Assertion Integrity:** The verifier relies on self-reported metadata matching for `serving_provider` and `opencode_provider_id`. While the system enforces consistency across fields, it cannot physically audit that the downstream API corresponds to the claimed provider.
