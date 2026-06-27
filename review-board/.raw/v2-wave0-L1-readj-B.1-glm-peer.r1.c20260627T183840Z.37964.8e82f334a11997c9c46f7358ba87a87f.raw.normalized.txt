---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave0-l1-readj
status: completed
author_family_excluded: anthropic
review_kind: design
frozen_contract:
  - manifest/run-state.schema.yaml
  - manifest/run-state.ddl.sql
  - manifest/lifecycle-receipt-inventory.schema.yaml
spec_authority:
  - docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md
  - docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md
---

# B.1 Design Review — v2-wave0-l1-readj (W0-L1 run-state contract + W0-L4 receipt↔resolution binding)

Frozen files reviewed byte-unchanged vs origin/main (PR #106) — no edits proposed (certification
read of the merged contract, not a re-write).

## Findings

| # | Lens criterion (peer) | Evidence | Assessment |
|---|---|---|---|
| 1 | Composite FK spine + NULL-skip backstop blocks cross-run contamination | `dispatches.UNIQUE(run_id, dispatch_id)` is the composite FK target; `attempts` FK `(run_id, dispatch_id)→dispatches` + `UNIQUE(run_id, dispatch_id, attempt_id)`; `route_resolutions` FK `(run_id, dispatch_id, attempt_id)→attempts` + full-spine `UNIQUE(run_id, dispatch_id, attempt_id, route_resolution_id)`; `run_event_log` carries composite FKs at all three parent levels incl. the full-spine `(run_id, dispatch_id, attempt_id, route_resolution_id)→route_resolutions`. NULL-skip closed two-layer: schema-layer `run_event` allOf requires `dispatch_id` on every attempt-scoped event (+ full spine on `route_resolved`); DDL `CHECK(attempt_id IS NULL OR dispatch_id IS NOT NULL)` + `CHECK(route_resolution_id IS NULL OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL))`; text PKs carry explicit `NOT NULL` (codex RESIDUAL-1). The cross-run `INSERT` and the `dispatch_id=NULL` `route_resolved` bypass are both structurally REJECTED. | Sound — design realizes §6 composite-spine intent |
| 2 | Two-ledger wall is structural (no tier in run-state; no evidence write path) | No `evidence_trust_tier` column on any DDL table; no `evidence_receipts` table in the run-state store; `event_type` enum is operational-only (16 lifecycle values, none a tier/certification/P3 value per spec §3); `additionalProperties: false` at every object level incl. nested `execution_policy`, `capability_record_ref`, `operator_decision`; `capability_record_ref` is L1→L3 advisory only (no L3→L1 evidence edge). JSON-text blob caveat (`execution_policy` / `capability_record_ref` / `operator_decision` stored as opaque TEXT) is the **only** place the SQL layer cannot see the wall — explicitly flagged in the DDL header + spec §6 and labeled a Wave-1 engine scan requirement (the accepted, already-adjudicated residual). | Sound — wall is structural at the declarative layer; JSON-blob bypass is honestly scoped, not silently assumed |
| 3 | `route_resolution` write-once / content-addressed; L4 binds over injective §4.1 JCS preimage; dangling-hash accept-but-warn | `route_resolution_sha256` is `TEXT PRIMARY KEY NOT NULL` (content address = row identity; identical bytes collide on PK). `UNIQUE(route_resolution_id)` (write-once per logical id) + `UNIQUE(attempt_id)` (one resolution per attempt); live UPDATE/DELETE blocking is the labeled Wave-1 runtime trigger. Preimage (spec §4.1 / L4 §1.1): RFC 8785 JCS, `route_resolution_sha256` excluded-from-preimage, nested objects (`execution_policy`, `capability_record_ref`) lexicographically key-sorted, no insignificant whitespace, no trailing newline, no BOM, absent OPTIONAL fields omitted (never `null`) — this recipe is injective for a given resolution content, so two compliant implementations MUST hash identically. L4 binds by `route_resolution_sha256` copied verbatim (receipt does NOT recompute) — **not** a legacy `run_id` re-key (spec §4 run_id naming-collision rule). Dangling-hash policy (L4 §1.2): schema accepts well-formed `^sha256:[0-9a-f]{64}$`; verifier WARNING not hard-fail (Wave-1, when L1 store present); strict-P3 verdict derives from route-trust/receipts axis, never run-state (tamper-invariant). SC-7 grandfathering: no `schema_version` bump, no new `required`, legacies validate unchanged, never restamped. | Sound — content-addressed, injective, accept-but-warn is correct for a content-addressed (not live-FK) binding |
| 4 | Event-type→required-field matrix complete and mirrored in DDL | Schema `run_event.allOf`: `route_resolved`→`{dispatch_id, attempt_id, route_resolution_id}`; four `attempt_*`→`{dispatch_id, attempt_id}`; `dispatch_created`→`{dispatch_id}`; `operator_decision`→`{operator_decision payload}`. Skeletal events (`run_created`, `run_setup_recorded`, `retry_scheduled`, `fallback_selected`, `paused`, `resumed`, `cancelled`, `run_completed`, `run_aborted`) intentionally excluded — spec §3.1 documents this as a deliberate contract decision. DDL `run_event_log` CHECKs mirror the allOf exactly: same event_type names, same required co-presence sets, identical enum values (16) across YAML and SQL. `(event_type, required-fields)` parity verified row-by-row. | Sound — matrix is closed for the frozen enum and SQL↔YAML parity is exact (matrix is a closed-enum property; a future enum extension would need a paired allOf+CHECK, but that is forward-looking, not a present hole) |
| 5 | Scope honest — Wave-1 runtime enforcement deferred + labeled | L1 §1 + §6 + §7 explicitly defer: live CAS (`cas_predicate` is "CONTRACT shape, NOT implementation"), live immutability/append-only triggers, transaction isolation, live sequence allocator, JSON-text blob scan (`evidence_trust_tier`/secret-P3-key rejection), dangling-hash verifier warning. `shadow_emitter_event` is labeled "INTERFACE contract only — NOT an implementation, NOT a writer". DDL header lists what is NOT present (DML, views, app logic, triggers). §6 distinguishes what the DDL "enforces today" (composite FK spine, NULL-skip CHECKs, event-type matrix, STRICT integer typing, NOT-NULL text PKs, hash-shape CHECKs) from what is Wave-1 (live CAS allocation arithmetic `new_sequence == sequence+1`, UPDATE/DELETE blocking, blob scan). Accept-but-warn dangling-hash policy + accepted raw external-connection bypass are the named accepted limitations, not silent assumptions. | Sound — Wave-1 deferrals are explicit and labeled; no Wave-1-only invariant is claimed as enforced at the declarative layer |

## Known residuals (already-adjudicated — NOT new blockers)

- JSON-text blob contents (`execution_policy`, `capability_record_ref`, `operator_decision`) cannot be structurally inspected at the SQL layer; Wave-1 engine MUST parse+scan+reject embedded `evidence_trust_tier`/strict-P3 keys before persisting. Statement of work, not a design hole.
- Live immutability (UPDATE/DELETE blocking) and CAS sequence arithmetic (`new_sequence == sequence+1`) are Wave-1 runtime triggers by design; the declarative UNIQUE/PK/CHECK surface encodes the structural invariants today.
- Raw external-connection bypass (an operator shelling out outside the engine) is an accepted environmental limitation, on the maintainer trust boundary, not a contract-level soundness concern.

## Verdict

Approve

The frozen W0-L1 run-state contract + the additive W0-L4 receipt↔resolution binding soundly
realize their spec intent across all five peer-lens criteria. The composite FK spine +
NULL-skip backstop structurally prevents cross-run contamination at every spine level (attempt /
resolution / event); the two-ledger no-cross-write wall is structural (no tier column, no
receipts table, operational-only `event_type` enum, `additionalProperties: false` everywhere);
`route_resolution` is content-addressed + write-once and L4 binds over an injective JCS preimage
that is normatively single-source-of-truth in L1 §4.1 (mirrored in L4 §1.1) with a correct
accept-but-warn dangling-hash policy under SC-7; the event-type→required-field matrix is complete
and exactly mirrored across the YAML `allOf` and the DDL `CHECK` constraints for the frozen enum;
and the Wave-1 runtime enforcement surface is honestly deferred and labeled rather than silently
assumed. No genuine new design-level soundness hole was found; certification of the merged
contract stands.
