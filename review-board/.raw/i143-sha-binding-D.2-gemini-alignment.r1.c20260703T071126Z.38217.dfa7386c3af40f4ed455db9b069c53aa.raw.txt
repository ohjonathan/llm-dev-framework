---
phase: D.2
role: alignment
family: gemini
deliverable_id: i143-sha-binding
status: completed
evidence_mode: static-inspection
---

# i143 Alignment Review - D.2 Code

## Findings

1. **Strictness-Tightening-Only Design**:
   - The changes are strictly additive, tightening validation by verifying that raw hash values match `SHA_RE` (via the newly introduced type-strict `_sha_shaped` helper).
   - Pre-existing checks are not weakened or removed.

2. **Distinct, Fail-Closed Problem Strings**:
   - The validation loop in [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py#L302-L318) enforces `_sha_shaped` constraints at three distinct locations for both `prompt_sha256` and `artifact_sha256`.
   - Each location registers a distinct, descriptive, and fail-closed error message:
     - **Record-side (Expected)**: `route-attestation: {key} must be sha256:<64-hex>`
     - **Live Probe (Actual)**: `route-attestation: live_probe.{key} must be sha256:<64-hex>`
     - **Sidecar (Actual)**: `route-attestation: live_probe sidecar {key} must be sha256:<64-hex>`

3. **Prefix-Stripped Comparison Retention**:
   - The pre-existing hash comparison logic `_same_hash` remains unchanged and is invoked as expected to resolve bare vs. `sha256:`-prefixed equivalence.

4. **Fixture Path Coverage**:
   - The test script [route-attestation-profile-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/examples/route-attestation-profile-fixture.py#L422-L518) exercises the primary module's code path via `validate_attestation_record`.
   - Test cases correctly pin malformed-but-consistent bindings, prefix vs. bare equivalence, type-coerced YAML integer inputs, and sidecar content forgery with a self-consistent file hash.

5. **Confined Changes**:
   - Modifications are isolated to the binding validation loop inside `route_attestation.py` and the tests in `route-attestation-profile-fixture.py`. No schema, route trust, or contract modifications are implied.

## Verdict

Approve
