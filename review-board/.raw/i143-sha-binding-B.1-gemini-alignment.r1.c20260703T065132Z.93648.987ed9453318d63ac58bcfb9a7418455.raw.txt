---
phase: B.1
role: alignment
family: gemini
deliverable_id: i143-sha-binding
status: completed
evidence_mode: static-inspection
---

# i143 Alignment Review - B.1 Design

## Findings
- **Strictness-Tightening & Rejections**: The implementation in [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py) tightens validation by enforcing the `SHA_RE` format (`^(sha256:)?[0-9a-f]{64}$`) on the record-side expected values, the `live_probe` actuals, and the sidecar actuals. This design is strictly additive: it only introduces new rejections for malformed non-SHA bindings and does not relax any existing acceptance criteria.
- **Contract & SC-2 Invariant Preservation**: The `evidence_trust_tier: attested-third-party` module contract defined in the docstring of [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py) is fully preserved. No capability metadata or stored metadata path is granted promotion power, maintaining full alignment with the SC-2 invariant.
- **Auditable Fail-Closed Diagnostics**: The implementation registers distinct, auditable diagnostic error strings for each point of failure in the binding verification pipeline:
  1. Record expected: `"route-attestation: {key} must be sha256:<64-hex>"`
  2. Live probe actual: `"route-attestation: live_probe.{key} must be sha256:<64-hex>"`
  3. Sidecar actual: `"route-attestation: live_probe sidecar {key} must be sha256:<64-hex>"`
- **Fixture Verification**: The test suite in [route-attestation-profile-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/examples/route-attestation-profile-fixture.py) has been updated with pins covering:
  1. Malformed-but-consistent bindings (replicated non-SHA strings across all tiers fail closed).
  2. Sidecar content forgery (`eh2-b1-001`), verifying that even if the sidecar file hash matches (`evidence_artifact_sha256`), discrepancies in internal values like `prompt_sha256` cause validation to fail closed.
- **No Scope Creep**: The changes are strictly localized to the same-capture binding loop and the corresponding test fixture pins.

## Verdict
Approve
