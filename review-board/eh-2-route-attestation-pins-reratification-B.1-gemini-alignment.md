---
phase: B.1
role: alignment
family: gemini
deliverable_id: eh-2-route-attestation-pins-reratification
status: completed
evidence_mode: static-inspection
---

# EH-2 Re-ratification Alignment Review - B.1 Design

## Findings

- **Prior Halt Findings Resolved**:
  - The halt condition `EH2-B1-STOP-001` (same-capture hash bindings bypass without SHA shape checking) has been resolved by verifying all hash bindings using the `_sha_shaped` helper in [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh2-reratification/scripts/_lib/route_attestation.py#L101-L111).
  - The high-severity finding `EH2-B1-001` (sidecar content mismatch under a self-consistent file hash) is addressed by confirming that sidecar keys are bound to record values key-by-key, rather than only verifying the sidecar file hash.
- **Fixture Design and Pin Coverage**:
  - The unit fixture at [route-attestation-profile-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh2-reratification/examples/route-attestation-profile-fixture.py) has been updated with pins for:
    - Malformed-but-consistent hash bindings (fails closed).
    - YAML numeric coercion of unquoted integer-like hash values (fails closed via strict string-type verification).
    - Trailing-newline hash escapes (fails closed via strict `re.fullmatch` usage).
    - Sidecar content forgery under a valid hash (fails closed).
    - `sha256:`-prefixed vs bare same-hash equivalence (passes/validates).
- **Core Attestation Contract**:
  - The fixture successfully checks the full profile tuple matches (family, provider, CLI, wire protocol, tier, redaction markers), allowed model restrictions, model slash laundering checks, and path traversal safety.
  - The positive case validates successfully against the actual `neuralwatt-opencode-glm-5-2-v1` profile, proving that the checks are not vacuous.
  - The fixed module remains strictness-tightening, with no path for stored metadata or sidecars to buy unverified promotion. No new trust-predicate defects were found.

## Verdict

Approve
