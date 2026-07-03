---
phase: B.1
role: alignment
family: gemini
deliverable_id: eh-2-route-attestation-pins
status: completed
evidence_mode: static-inspection
---

# EH-2 Alignment Review - B.1 Design

## Findings

A static inspection of the merged engineering-health EH-2 fixture and the current `route_attestation.py` contract confirms complete design alignment:
- **Fail-closed parsing and unknown-profile behavior**: The fixture at `examples/route-attestation-profile-fixture.py` validates that non-dict structures, empty mappings, missing profile IDs, and unknown profile IDs are correctly rejected.
- **Positive GLM profile path**: The fixture constructs a fully valid record matching the `neuralwatt-opencode-glm-5-2-v1` profile (including creating a mock live-probe sidecar file), verifying that valid paths validate correctly.
- **Full-tuple strictness and slash laundering rejection**: The fixture tests that modifying any field in the tuple (e.g., mismatching `family`, disallowed `model_id`, excluded `router_substrate`, or unauthorized `artifact_source`) triggers validation errors. It explicitly ensures that a model ID containing `/` is rejected as slash laundering, and that `opencode_model_ref` has a valid `provider/model` shape.
- **Redaction and same-capture live evidence**: The fixture covers auditing of `endpoint_origin_redacted` markers, verifies that command-line environments are scrubbed with authorized redaction markers, and checks that `live_probe` fields (such as matching prompt/artifact hashes, matching timestamps, and matching sidecar contents) bind to the exact same capture. It also ensures path traversal safety checks are run for the sidecar path.
- **No behavior change to route_attestation.py**: The fixture strictly tests the existing contract in `scripts/_lib/route_attestation.py`, leaving the target file untouched.

## Verdict

Approve
