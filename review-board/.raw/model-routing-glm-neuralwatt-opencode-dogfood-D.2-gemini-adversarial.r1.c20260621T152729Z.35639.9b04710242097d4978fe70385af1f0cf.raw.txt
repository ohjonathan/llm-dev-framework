---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-glm-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---
# S4 GLM Neuralwatt OpenCode Dogfood D.2 Gemini Adversarial

## Verdict
Approve

## Findings
1. Intent Manifest Validity: The dispatch intent YAML is syntactically correct and properly configures peer, adversarial, and verifier roles with a static-inspection evidence cap.
2. Recommendation-Only Boundary: The classification correctly designates `merge_authority: recommendation_only` and denies `strict_p3_certified` / `strict_p3_capable_evidence`. This successfully adheres to the `self-asserted-router` trust tier.
3. Verification Constraints: The execution limits on this seat prevented inspecting the implementation scripts, live-probe fixtures, and schemas directly.

## Attack Notes
1. Forged Provider/Family Claims: Malicious actors could submit intents with `family: opencode`, `family: neuralwatt`, or `expected_provider: neuralwatt` to falsely claim P3 status. Validation scripts must strictly assert `family: glm` for the advisory route.
2. Slash/Inverse Slash Laundering: Input parameters for `opencode_model_ref` may try to append or prepend unauthorized models, e.g., `neuralwatt/glm-5.2/qwen3` or `neuralwatt/qwen3/glm-5.2`. Parsers must enforce a clean GLM model segment.
3. Provider-Prefix Mismatch: Lack of validation could allow a mismatch between `opencode_provider_id` (e.g. `neuralwatt`) and the provider prefix in `opencode_model_ref` (e.g. `opencode/glm-5.2`).
4. Serving-Provider Cardinality Inflation: Downstream metric collection could misinterpret the `serving_provider: neuralwatt` metadata to count Neuralwatt as an independent first-party provider, artificially inflating provider cardinality.
5. Trust-Tier Inflation: Attackers may try to inject `evidence_trust_tier: first-party-native` or similar strict tiers into the runtime receipt to bypass the `self-asserted-router` classification constraint.
6. Secret and Config Leaking: Gaps in the redaction of `NEURALWATT_API_KEY` and `NEURALWATT_BASE_URL` in stdout/stderr, execution logs, or receipt structures could expose raw secrets or URLs.
7. OpenCode Failure Handling: Failure rows might use invalid or terminal-state-inconsistent failure classes, bypassing checks for clean fail-closed behavior.
8. Live-Probe Skips: The live probe script might crash on missing operator credentials instead of cleanly skipping execution, or accept malformed receipts.

## Residual Risks
1. Implementation Script Integrity: The script logic in `dispatch-family-review.sh` and `verify-family-dispatch.sh` remains uninspected due to seat constraints.
2. Verification of Redaction: The regex patterns and logic in `route_redaction.py` were not checked, risking raw secret exposure in run receipts.
3. Live-Probe Behavior: The actual skip-on-missing-env behavior in `model-routing-neuralwatt-opencode-live-probe.py` remains unvalidated.
4. Schema Constraint Gaps: `deliverable-manifest.schema.yaml` was not validated to ensure it blocks strict-P3 promotion of Neuralwatt or OpenCode metadata.
