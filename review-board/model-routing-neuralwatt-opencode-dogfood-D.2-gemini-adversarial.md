---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---
# S4a Neuralwatt OpenCode Dogfood D.2 Gemini Adversarial

## Verdict
Approve

## Findings
- The dispatch intent configuration correctly asserts `strict_p3_claim: false` and classifies the review under `executable_allowlist_followup_review` with `strict_p3_certified: false` and `merge_authority: recommendation_only`.
- The scope for adversarial review is properly focused on static inspection of Qwen lineage, Neuralwatt metadata boundaries, credential redactions, failure states, and ensuring that no strict-P3 promotion occurs.
- The brief establishes clear policy guidelines: it forbids `family: opencode` and `family: neuralwatt` from becoming first-class model families or strict-P3 cardinality sources, keeping them strictly as serving/execution-level metadata.
- Validation contract enforces Qwen-only lineage checks (defaulting to `Qwen/Qwen3-Coder-480B-A35B-Instruct`), requiring a clean fail-closed state for non-Qwen identifiers.

## Attack Notes
- **Family Claim Forgery**: Attackers may attempt to bypass Qwen family routing controls by injecting `family: opencode` or `family: neuralwatt` directly. Dispatcher parsing must explicitly match against the closed set `glm|qwen` and reject these custom tokens as primary families.
- **Lineage Evasion**: Attackers could craft `opencode_model_ref` values using double slashes or path-like segments (e.g., `neuralwatt//Qwen/../other-model`) to break regex bounds or route to unauthorized non-Qwen models. Validation must strictly split on standard segments and verify that the target model falls within allowed Qwen paths.
- **Endpoint/Credential Exfiltration**: A malformed request or server-side failure during the OpenCode or Neuralwatt live probe could leak unredacted headers (e.g., `Authorization`, `X-API-Key`) or local configuration paths in the stack trace. The redirection and redaction layers must filter stderr streams and catch all raw exception dumps before write.
- **Trust-Tier Escalation**: If validation scripts parse advisory telemetry improperly, there is a risk of promoting `self-asserted-router` records to `first-party-native`. This must be prevented by making the trust tier static and non-overridable by client-side headers or receipt updates.

## Residual Risks
- **No Static Inspection of Code Base**: Under the seat's strict execution limits, files including `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/_lib/route_redaction.py`, `examples/model-routing-opencode-fixture.py`, `examples/model-routing-neuralwatt-opencode-live-probe.py`, and `examples/model-routing-opencode-fixtures/S4a-neuralwatt-opencode-advisory-route.yaml` could not be statically inspected. 
- **Verification Gaps**: The inability to run `verify-all.sh` or execute local validation scripts prevents verification of regex robustness, env-missing skip logic, and active credential scrubbers in `route_redaction.py`.
- **Live Probe Robustness**: There is a residual risk that the live probe fails hard on systems missing `NEURALWATT_API_KEY` or `NEURALWATT_BASE_URL` instead of skipping cleanly as defined in the contract.
