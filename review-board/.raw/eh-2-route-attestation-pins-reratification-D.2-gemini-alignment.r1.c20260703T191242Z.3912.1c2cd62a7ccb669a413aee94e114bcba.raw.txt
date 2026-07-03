---
phase: D.2
role: alignment
family: gemini
deliverable_id: eh-2-route-attestation-pins-reratification
status: completed
evidence_mode: static-inspection
---

# EH-2 Re-ratification Alignment Review - D.2 Code

## Findings

- **Fixture Non-Vacuosity**: The unit fixture [route-attestation-profile-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh2-reratification/examples/route-attestation-profile-fixture.py) builds and validates a fully valid positive record against the real GLM profile `neuralwatt-opencode-glm-5-2-v1` in a temporary adopter root, confirming that the verification contract is not vacuous.
- **Coverage of Trust Gate Boundaries**:
  - **Exact Tuple Mismatch**: Verified for `family`, `serving_provider`, `execution_cli`, `wire_protocol`, `evidence_trust_tier`, `endpoint_origin_label`, `opencode_provider_id`, `opencode_model_ref`, `opencode_base_url_env`, and `opencode_api_key_env`.
  - **Parser Fail-Closed Cases**: Confirmed for non-dictionary records, missing or unknown profiles, malformed manifests (non-list, non-mapping entries, missing profile ID), missing provider options, and missing adopter roots.
  - **Redaction Equality**: Confirmed that command-env and provider-config keys verify both the presence and the exact value match of redaction markers (e.g. `<redacted:env>`), failing closed on actual secrets.
  - **Sidecar Safety & Bindings**: Confirmed path traversal prevention, absolute path rejection, sidecar SHA256 mismatches, and sidecar content forgery validation under a self-consistent file hash.
  - **Same-Capture Discipline**: Confirmed that `captured_at` and `ended_at` bind the same capture, and `model_id` in the record matches the live-probe evidence.
  - **Issue-143 Negatives**: Verified that the shape gate successfully fails closed on malformed-but-consistent digests, numeric coercion of unquoted integer-like values, and trailing-newline escapes using a type-strict `_sha_shaped` check based on `re.fullmatch`. It also confirms that bare vs `sha256:`-prefixed hash equivalence validates successfully.
- **B.1 Evidence Alignment**: All peer and adversarial design review artifacts (`-codex-adversarial.md`, `-gemini-alignment.md`, `-glm-peer.md`) indicate a completed status with `Approve` verdicts. Prior halt/STOP conditions (such as same-capture bypass) have been resolved.
- **Trust-Predicate Defect Inspection**: Static analysis of [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh2-reratification/scripts/_lib/route_attestation.py) confirms that all fixes have been properly merged, with no new module-level trust-predicate defects found.

## Verdict

Approve
