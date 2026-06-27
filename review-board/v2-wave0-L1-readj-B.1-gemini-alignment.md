---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave0-l1-readj
status: completed
evidence_mode: static-inspection
---

# Board A (W0-L1+L4) Alignment Review — design-vs-frozen-contract

## Executive Summary

This alignment review re-adjudicates the frozen contracts for v2 Wave 0 **W0-L1 run-state** (`manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`) and **W0-L4 receipt binding** (`manifest/lifecycle-receipt-inventory.schema.yaml` field `route_resolution_sha256`). Inspection confirms byte-stability vs origin/main and verifies complete structural alignment between the frozen contract designs and the governing specification intent (`docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` and `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md`).

## Constraint-Verification Matrix

| Alignment Lens & Invariant | Contract Implementation / Design | Specification Authority | Evidence Label | Status |
|---|---|---|---|---|
| **1. Composite FK Spine & NULL-skip backstop** | Composite FKs `(run_id, dispatch_id)`, `(run_id, dispatch_id, attempt_id)`, and `(run_id, dispatch_id, attempt_id, route_resolution_id)` enforced in SQL. Table CHECK constraints on `run_event_log` require spine co-presence (`attempt_id` → `dispatch_id`; `route_resolution_id` → `dispatch_id` + `attempt_id`). | `v2-wave0-l1-run-state-contract-spec.md` §2, §6 | `static-inspection` | **Conformant** |
| **2. Event-type → required-field matrix** | Schema draft-07 `allOf` `if/then` rules mirrored 1:1 by DDL table CHECK constraints on `run_event_log` for `route_resolved`, attempt lifecycle events, `dispatch_created`, and `operator_decision`. | `v2-wave0-l1-run-state-contract-spec.md` §3.1, §6 | `static-inspection` | **Conformant** |
| **3. Two-ledger wall & strict-P3 boundary** | Zero `evidence_trust_tier` fields across YAML and DDL. `additionalProperties: false` set globally. Operational event types carry no certification value. No receipt table/writer in run-state. | `v2-wave0-l1-run-state-contract-spec.md` §3, §6 | `static-inspection` | **Conformant** |
| **4. Content-addressed binding & preimage** | `route_resolution_sha256` binds via RFC 8785 JCS canonical preimage (sorted keys, UTF-8, no whitespace/newline). Added as optional field to receipts under SC-7 grandfathering. Accept-but-warn dangling policy. Distinct token `run_id` vs legacy freeform `run_id`. | `v2-wave0-l1-run-state-contract-spec.md` §4.1; `v2-wave0-l4-receipt-resolution-binding-spec.md` §1.1, §1.2, §3, §4 | `static-inspection` | **Conformant** |
| **5. Contract vs spec deviations** | Zero structural deviations identified. All DDL STRICT integer typing, hash GLOB backstops, NOT NULL primary keys, and schema invariants align with spec text. | `v2-wave0-l1-run-state-contract-spec.md` §1–§6; `v2-wave0-l4-receipt-resolution-binding-spec.md` §1–§5 | `static-inspection` | **Conformant** |

## Detailed Analysis by Alignment Lens

### 1. Composite FK Spine & NULL-Skip Backstop (Spec §2, §6)
- **Design Evaluation (`static-inspection`):** The identifier hierarchy `run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id` is structurally owned by L1. In `manifest/run-state.ddl.sql`, cross-run spine break vulnerabilities are closed by composite foreign keys (`(run_id, dispatch_id) → dispatches(run_id, dispatch_id)`, `(run_id, dispatch_id, attempt_id) → attempts(run_id, dispatch_id, attempt_id)`, and `(run_id, dispatch_id, attempt_id, route_resolution_id) → route_resolutions(run_id, dispatch_id, attempt_id, route_resolution_id)`).
- **NULL-Skip Prevention:** SQLite skips composite FK validation if any referencing column is `NULL`. To prevent an event with a `NULL` `dispatch_id` from bypassing same-run validation, `manifest/run-state.ddl.sql` enforces table CHECK constraints requiring `dispatch_id IS NOT NULL` whenever `attempt_id` is present, and requiring both `dispatch_id` and `attempt_id` when `route_resolution_id` is present. `manifest/run-state.schema.yaml` mirrors this at the schema layer (`definitions/run_event/allOf`).

### 2. Event-Type → Required-Field Matrix (Spec §3.1, §6)
- **Design Evaluation (`static-inspection`):** Spec §3.1 establishes that specific operational event types require associated spine IDs or payload fields. `manifest/run-state.schema.yaml` enforces this via draft-07 `if/then` blocks in `definitions/run_event/allOf`.
- **SQL Mirroring:** `manifest/run-state.ddl.sql` implements table-level `CHECK` constraints on `run_event_log` matching the schema matrix exactly:
  - `route_resolved` forces non-NULL `dispatch_id`, `attempt_id`, and `route_resolution_id`.
  - `attempt_started`, `attempt_submitted`, `attempt_succeeded`, and `attempt_failed` force non-NULL `dispatch_id` and `attempt_id`.
  - `dispatch_created` forces non-NULL `dispatch_id`.
  - `operator_decision` forces non-NULL `operator_decision` text blob.

### 3. Two-Ledger Wall & Strict-P3 Boundary (Spec §3, §6)
- **Design Evaluation (`static-inspection`):** `run-state-v1` defines an operational ledger only and structurally excludes evidence receipts. `manifest/run-state.schema.yaml` and `manifest/run-state.ddl.sql` contain no `evidence_receipts` table and no receipt write path.
- **Trust-Tier Exclusion:** Neither `run_event_log` nor `route_resolution` carries an `evidence_trust_tier` field. Global `additionalProperties: false` guarantees no key smuggling at the schema level. Operational event types in the `event_type` enum are operational transitions only (`run_created`, `attempt_submitted`, etc.) with zero certification or evidence-tier semantics.
- **JSON Blob Caveat Acknowledgment:** Structured JSON-text blobs in DDL (`execution_policy`, `operator_decision`, `capability_record_ref`) rely on the schema layer (`additionalProperties: false`) as their structural backstop today, with Wave-1 runtime scanning requirements explicitly documented.

### 4. `route_resolution_sha256` Preimage, Dangling Policy & ID Independence (Spec L1 §4.1, L4 §1.1, §1.2, §3, §4)
- **Canonical Preimage (`static-inspection`):** `route_resolution_sha256` in both L1 and L4 specs is defined over the RFC 8785 JSON Canonicalization Scheme (JCS) serialization of the `route_resolution` object (excluding `route_resolution_sha256` itself). Properties are lexicographically sorted UTF-8 with no trailing newline or BOM.
- **Receipt Inventory Binding:** `manifest/lifecycle-receipt-inventory.schema.yaml` incorporates optional `route_resolution_sha256` (`^sha256:[0-9a-f]{64}$`) conforming to SC-7 grandfathering (no `schema_version` bump, no addition to `required`).
- **Dangling-Hash Policy:** Unresolvable hashes are accepted at the schema layer and designated for `accept-but-warn` at the Wave-1 verifier layer, maintaining tamper immutability without invalidating legacy or store-detached receipts.
- **Legacy `run_id` Independence:** The token-shaped v2 `run_id` (`^[a-z][a-z0-9._-]*$`) is decoupled from the grandfathered freeform receipt `run_id`. Receipt-to-run-state binding operates exclusively via `route_resolution_sha256` content address.

### 5. Wave-1 Adjudicated Residuals Acknowledgment
The following accepted limitations and deferred enforcement mechanisms are recognized as pre-adjudicated residuals by design and do not constitute contract blockers:
1. **Content ↔ Hash Binding:** Runtime verification that a `route_resolution` object hashes exactly to its `route_resolution_sha256` key is deferred to Wave-1 triggers/engine code.
2. **Immutability & Append-Only Triggers:** SQL `BEFORE UPDATE` and `BEFORE DELETE` triggers for `route_resolutions` and `run_event_log` are deferred to Wave-1 engine implementation. Declarative SQL constraints (`PRIMARY KEY`, `UNIQUE`, `STRICT`) establish the required structural foundation today.
3. **External-Connection Bypass:** Raw direct external database connection bypass of application triggers remains an accepted limitation of SQLite database file architectures.

## Verdict

Approve
