---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-strict-p3-attestation
status: completed
evidence_labels_used:
  - static-inspection
evidence_cap: static-inspection
---
# S6a Strict-P3 Route Attestation D.2 Gemini Adversarial
## Verdict
Approve
## Findings
- **Off-Tuple Promotion Blocked**: `route_attestation.py` validates all 10 bound fields (family, serving_provider, execution_cli, wire_protocol, etc.) against active profiles.
- **Inline Evidence Rejected**: Live evidence requires `evidence_artifact_path` pointing to a sidecar file. Inline-only objects fail traversal and existence checks.
- **Clamped Trust on Failure**: If attestation validation fails, effective trust tier is clamped to `self-asserted-router` to prevent trust inflation.
- **Strict Stderr Redaction**: `route_redaction.py` sanitizes stderr using entropy scanning and falls back to signals summary if high-entropy tokens persist.
- **Anti-Laundering & Drift**: Slashes are banned in `model_id`, preventing provider/model slash laundering. Families are constrained to prevent cardinality drift.
- **Result/Receipt Consistency**: `compare_s2_metadata` ensures S2 metadata fields match identically between receipts and results, preventing evasion.
## Attack Notes
- **Laundering Bypasses**: Banning slashes in `model_id` and asserting model segment equality with `opencode_model_ref` successfully prevents routing bypasses.
- **Hash/Path Manipulation**: Path jailing prevents directory traversal or symlink escapes during sidecar load. The SHA256 hash match is re-computed on-disk.
- **Stale Sidecars**: Re-binding constraints on `captured_at`, `prompt_sha256`, and `artifact_sha256` ensure stale sidecar reuse is impossible.
## Residual Risks
- **Self-Asserted Receipt Model**: Sidecar evidence remains consistency-bound by SHA256 hashes rather than cryptographic envelopes (e.g. HMAC or GitHub OIDC).
- **Sanitization Fallback**: Regex and entropy-based heuristics might miss edge-case secrets, but the fail-safe fallback to status-marker summary mitigates leakage.
