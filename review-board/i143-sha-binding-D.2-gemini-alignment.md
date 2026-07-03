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
- **Strictness-Tightening-Only Design**: The check `_sha_shaped` enforces strict regex compliance on the `prompt_sha256` and `artifact_sha256` hash bindings. This logic is strictly additive; no pre-existing checks are weakened or bypassed.
- **Distinct Problem Strings**: Enforced validation features three unique fail-closed diagnostic paths depending on the verification source:
  1. Record-side (expected): `"route-attestation: {key} must be sha256:<64-hex>"`
  2. Live probe (actual): `"route-attestation: live_probe.{key} must be sha256:<64-hex>"`
  3. Sidecar (actual): `"route-attestation: live_probe sidecar {key} must be sha256:<64-hex>"`
- **Prefix-Stripped Comparison**: Pre-existing hash equality comparison via `_same_hash` remains unchanged, preserving equivalence between `sha256:`-prefixed and bare 64-hex values.
- **Real Code Path Coverage**: The fixture pins in [route-attestation-profile-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/examples/route-attestation-profile-fixture.py) exercise the validation logic using the real module paths, correctly rejecting malformed bindings, numeric coercions, trailing newlines, and sidecar forgery with self-consistent hashes.
- **Local Isolation**: The changes are strictly confined to the validator's binding loop in [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py) and the unit fixture; other systems, schemas, and contracts remain unaffected.

## Verdict
Approve
