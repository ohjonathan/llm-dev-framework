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
- **Strictness-Tightening Guard**: The validation logic in [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py) now validates same-capture hash bindings using the `SHA_RE` regular expression pattern. This modification restricts valid inputs without weakening or removing any pre-existing security controls.
- **Fail-Closed Verification & Unique Diagnostics**: The checks are enforced at three distinct locations inside the binding loop of `validate_attestation_record`, each yielding a distinct diagnostic message to aid troubleshooting:
  1. Record expected: `route-attestation: {key} must be sha256:<64-hex>`
  2. Live probe actual: `route-attestation: live_probe.{key} must be sha256:<64-hex>`
  3. Sidecar actual: `route-attestation: live_probe sidecar {key} must be sha256:<64-hex>`
  Each validation failure appends to `problems`, successfully blocking the promotion of the attestation record.
- **Prefix-Stripped Equality Retained**: Prefix-stripped hash comparison using `_same_hash` remains intact and unchanged, maintaining support for both bare and prefix-style hashes.
- **Robust Fixture Coverage**: The additive pins in [route-attestation-profile-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/examples/route-attestation-profile-fixture.py) verify that:
  - Malformed-but-consistent bindings are correctly rejected.
  - Prefix vs. bare hash formats are still correctly recognized as equivalent.
  - Sidecar forgery attempts utilizing self-consistent hashes are properly mitigated.
  These unit tests exercise the actual production code path within the module instead of mock routines.

## Verdict

Approve
