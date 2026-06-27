---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave0-l1-readj
status: completed
---

# v2-wave0-l1-readj B.1 Design Review

Loaded: `[v2-wave0-schema-homes-and-fk-reconciliation-spec, v2-wave0-l1-run-state-contract-spec, v2-wave0-l4-receipt-resolution-binding-spec]`

| Area | Finding | Evidence |
|---|---|---|
| Composite FK spine | Sound. Same-run containment is structural, including the SQLite NULL-skip path. | L1 requires full `route_resolved` spine and explains the NULL-skip closure; DDL has co-presence checks plus full composite FK. SQLite probes rejected cross-run/null-spine inserts. |
| Two-ledger wall | Sound. Run-state has no receipt table/writer and no `evidence_trust_tier` column. | DDL table introspection showed only `runs`, `dispatches`, `attempts`, `route_resolutions`, `run_event_log`; no receipt table or trust-tier column. |
| Write-once/content-address | Sound at Wave-0 contract boundary. Hash is PK; logical ids/attempts are unique; UPDATE/DELETE triggers remain known Wave-1 enforcement. | Duplicate hash and duplicate `route_resolution_id` probes were rejected. |
| L4 receipt binding | Sound. Binding is optional, content-addressed over L1 §4.1 JCS preimage, not legacy `run_id`. Dangling hashes are accepted-but-warned and never trusted for strict-P3. | L4 spec §1.1/§1.2 and §4 align with FK spec §7/§7.1. |
| Deferred enforcement scope | Sound. Runtime-only items are explicitly labeled, not silently assumed by frozen DDL. | L1/DDL call out CAS arithmetic, immutability triggers, append-only triggers, isolation, and JSON-text scans as Wave-1/runtime responsibilities. |

## Verdict

Approve

The frozen W0-L1 run-state contract plus additive W0-L4 receipt binding soundly realize the stated design intent. I found no new design-level soundness hole requiring contract re-open. Known residuals remain exactly the already-adjudicated Wave-1/runtime boundaries. Session log written at [2026-06-27_v2-wave0-l1-readj-b1-codex-adversarial.md](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/docs/logs/2026-06-27_v2-wave0-l1-readj-b1-codex-adversarial.md).
