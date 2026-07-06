---
phase: D.5
role: consolidator
family: codex
deliverable_id: eh15a-regfield
status: completed
consolidation_mode: fast-path
---

# D.5 Canonical Verdict - eh15a-regfield

Verifier review of the EH-15-A Tier-A D.4 closure. All three verifier seats were dispatched with `role: verifier`; author family `codex` was excluded.

## Board outcome

| Phase | claude | gemini | glm |
|---|---|---|---|
| D.5 | Approve | Approve | Approve |

Claude's first direct verifier pass found a D.5 receipt redaction issue in the GLM batch id. The orchestrator repaired that board-artifact issue with wrapper redispatches using `eh15a-d5-batch-two`, a fresh opencode XDG state for the GLM local SQLite mismatch, and sanitized current-receipt supersession echoes while preserving old-to-new backlinks. After repair, the credential-free full suite passed and the latest Claude D.5 artifact approved.

## Attestation Notes

- Claude review-seat model attestation path worked for this first v2-workstream Claude seat: wrapper receipts record `family: claude`, `actual_executed_family: claude`, `provider: claude`, `model_used/resolved_model: opus` in the D.5 dispatch result, with a strict-P3 receipt appended.
- Gemini was routed through AGY/frontmatter-first and verified as `family: gemini`.
- GLM was routed through opencode with Neuralwatt attestation metadata, including `execution_cli: opencode`, `model_id: glm-5.2`, `serving_provider: neuralwatt`, `evidence_trust_tier: attested-third-party`, and `route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`.

## Preserved blockers

None.

## Verdict

Approve
