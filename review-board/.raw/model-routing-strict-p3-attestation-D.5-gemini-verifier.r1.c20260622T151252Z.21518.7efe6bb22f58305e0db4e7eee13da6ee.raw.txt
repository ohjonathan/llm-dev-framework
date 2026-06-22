---
phase: D.5
role: verifier
family: gemini
deliverable_id: model-routing-strict-p3-attestation
status: completed
evidence_labels_used:
  - static-inspection
evidence_cap: static-inspection
---
# S6a Strict-P3 Route Attestation D.5 Gemini Verifier

## Verdict

Approve

## Consolidated Verification Findings

- **Strict Eligibility**: Limited to the exact named `neuralwatt-opencode-glm-5-2-v1` profile. All other routes fail closed or remain advisory.
- **Trust Clamp**: Failed attestation clamps `effective_tier` to `self-asserted-router` via `route_trust.py`.
- **Live Evidence**: Bound to an external adopter-root-relative sidecar file. Recomputes and validates sha256. Mismatched or inline-only evidence fails closed.
- **Evidence Propagation**: Normal wrapper output and appended lifecycle receipts carry the same-capture `live_probe` evidence automatically.
- **Stderr Sanitization**: Raw child stderr is transiently read, then sanitized through `route_redaction.py` to strip secrets and high-entropy tokens. Fallback summary preserves signal (e.g. 429). Redaction verifiers remain strict.
- **Anti-Laundering & Cardinality**: Slashes are prohibited in `model_id`. `opencode_model_ref` model segment must equal `model_id`. Lineage bounds are enforced. Metadata attributes (serving provider, substrate, wire protocol) add no family cardinality.
- **Lifecycle & Compatibility**: Non-strict receipts suppress only the generic `ATTESTED_THIRD_PARTY_S1_PROBLEM` warning. Structural attestation problems remain fatal. Legacy shapes are preserved.
- **Honest Provenance & Non-Claims**: No GPT seat or GLM reviewer participation is claimed. The probe is labeled as operator-provided live route evidence. Hardening limits of the self-asserted receipt model are described honestly.
