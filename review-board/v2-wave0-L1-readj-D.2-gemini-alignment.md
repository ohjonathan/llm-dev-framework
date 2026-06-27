---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave0-l1-readj
status: completed
evidence_mode: static-inspection
---

# Board A (W0-L1+L4) Alignment Review — schema/DDL correctness vs spec

This alignment review evaluates the frozen contracts `manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`, and the `route_resolution_sha256` binding field in `manifest/lifecycle-receipt-inventory.schema.yaml` for strict-P3 re-adjudication certification under the D.2 correctness lens. Verification was conducted via static inspection of the frozen schema artifacts and the authoritative specification documents (`docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` and `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md`), combined with the orchestrator-verified fact of contract byte-stability vs origin/main.

## Constraint-Verification Matrix

| Axis / Lens | Spec Authority | Schema / DDL Implementation Authority | Status / Findings |
|---|---|---|---|
| 1. STRICT typing & NOT NULL text PKs | `v2-wave0-l1-run-state-contract-spec.md` §6 | `manifest/run-state.ddl.sql` lines 85, 102, 115, 124, 142, 153, 184, 221, 336 | **Conforms.** All text primary keys (`runs.run_id`, `dispatches.dispatch_id`, `attempts.attempt_id`, `route_resolutions.route_resolution_sha256`) explicitly declare `NOT NULL`. All tables are declared SQLite `STRICT` tables (minimum SQLite 3.37), ensuring strict integer type enforcement on sequence columns (`sequence`, `next_sequence`, `schema_version`). |
| 2. Event-type → required-field CHECK matrix | `v2-wave0-l1-run-state-contract-spec.md` §3.1, §6 | `manifest/run-state.schema.yaml` lines 178–236; `manifest/run-state.ddl.sql` lines 309–317 | **Conforms.** Draft-07 `allOf` conditionals in schema and table `CHECK` constraints in DDL mirror the matrix exactly: `route_resolved` requires `(dispatch_id, attempt_id, route_resolution_id)`; attempt lifecycle events require `(dispatch_id, attempt_id)`; `dispatch_created` requires `dispatch_id`; `operator_decision` requires `operator_decision` payload. No event type is under-specified. |
| 3. Composite FK spine & NULL-skip CHECKs | `v2-wave0-l1-run-state-contract-spec.md` §2, §3.1, §6 | `manifest/run-state.ddl.sql` lines 121–122, 149–150, 210–218, 296–298, 319–331 | **Conforms.** Composite UNIQUE targets and composite FKs structurally enforce same-run hierarchy (`run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id`). DDL table CHECKs force co-presence of spine columns (`attempt_id` => `dispatch_id`; `route_resolution_id` => `dispatch_id AND attempt_id`), preventing SQLite composite FK NULL-skip bypasses. |
| 4. Content-addressed `route_resolution_sha256` binding & legacy isolation | `v2-wave0-l1-run-state-contract-spec.md` §4, §4.1; `v2-wave0-l4-receipt-resolution-binding-spec.md` §1, §1.2, §4 | `manifest/run-state.schema.yaml` line 47; `manifest/lifecycle-receipt-inventory.schema.yaml` line 512; `manifest/run-state.ddl.sql` line 185 | **Conforms.** Hash pattern `^sha256:[0-9a-f]{64}$` is enforced in YAML and backstopped by GLOB in DDL. `route_resolution_sha256` on receipt inventory is optional and content-addressed with accept-but-warn dangling hash policy (L4 §1.2). Legacy freeform `run_id` is retained unchanged without re-keying (L4 §4). |
| 5. Two-ledger wall & strict property bounds | `v2-wave0-l1-run-state-contract-spec.md` §1, §3 | `manifest/run-state.schema.yaml` line 37 et seq.; `manifest/run-state.ddl.sql` (entire file) | **Conforms.** `additionalProperties: false` is declared at every object level in `run-state-v1`. Zero `evidence_trust_tier` or receipt storage columns exist in run-state schema or DDL. Ledger separation is complete and structurally sealed. |

## Detailed Technical Analysis

### 1. STRICT Typing and Primary Key Nullability (§6)
In SQLite default storage engines, non-INTEGER primary keys accept `NULL` values, and standard table declarations perform soft type coercion. The frozen `manifest/run-state.ddl.sql` addresses these edge cases directly:
- Every standalone text primary key (`runs.run_id`, `dispatches.dispatch_id`, `attempts.attempt_id`, `route_resolutions.route_resolution_sha256`) specifies an explicit `NOT NULL` modifier alongside `PRIMARY KEY`.
- Every table (`runs`, `dispatches`, `attempts`, `route_resolutions`, `run_event_log`) is appended with the `STRICT` keyword. This forces SQLite to validate column data types at insertion time, guaranteeing that sequence allocators and ordering keys (`sequence`, `next_sequence`) maintain pure integer values without real/float coercion (`sequence = 0.5` is strictly rejected).

### 2. Event-Type to Required-Field Matrix (§3.1, §6)
The spec defines specific structural presence rules depending on `event_type`. Static inspection confirms 100% parity across layers:
- **YAML Schema Layer (`run-state.schema.yaml`):** The `run_event` definition utilizes draft-07 `allOf` clauses with `if/then` branches to mandate required keys based on `event_type` (`route_resolved` -> `dispatch_id`, `attempt_id`, `route_resolution_id`; attempt transitions -> `dispatch_id`, `attempt_id`; `dispatch_created` -> `dispatch_id`; `operator_decision` -> `operator_decision`).
- **DDL Layer (`run-state.ddl.sql`):** Table-level `CHECK` constraints mirror these exact constraints in SQL syntax (`CHECK (event_type != 'route_resolved' OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL AND route_resolution_id IS NOT NULL))`, etc.), ensuring DDL-level validation matches JSON schema validation.

### 3. Composite Foreign Key Spine and NULL-Skip Protection (§2, §3.1, §6)
To prevent cross-run entity linkage (where an entity in run B references a parent in run A), the FK spine uses composite keys linking `(run_id, dispatch_id)`, `(run_id, dispatch_id, attempt_id)`, and `(run_id, dispatch_id, attempt_id, route_resolution_id)`.
- SQL composite foreign keys can be bypassed if any component column is `NULL`. To eliminate this vulnerability, `run_event_log` implements table `CHECK` constraints: `CHECK (attempt_id IS NULL OR dispatch_id IS NOT NULL)` and `CHECK (route_resolution_id IS NULL OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL))`. This forces spine columns to be populated co-dependently, guaranteeing that composite FK evaluation is always active.

### 4. `route_resolution_sha256` Binding and Legacy Naming Collision (§4, L4 §1.2, §4)
- **Content Addressing:** The canonical hash pattern `^sha256:[0-9a-f]{64}$` is defined in `run-state.schema.yaml` and `lifecycle-receipt-inventory.schema.yaml`, and matched in DDL by explicit 64-character hex GLOB checks.
- **L4 Receipt Binding:** `route_resolution_sha256` is integrated as an optional property on receipt inventory items. Under L4 §1.2, dangling hashes (resolutions not currently present in the L1 store) are accepted at schema validation and treated as warnings at verification time, preserving offline/decoupled validation.
- **Legacy `run_id` Collision Isolation:** As mandated by L4 §4, legacy freeform `run_id` strings on receipts remain un-rekeyed and un-restamped. The binding between receipts and run-state relies strictly on `route_resolution_sha256` content hashes.

### 5. Two-Ledger Structural Wall (§1, §3)
- Operational run-state and strict-P3 evidence receipts are separated by a strict architectural wall. `run-state.schema.yaml` and `run-state.ddl.sql` contain zero references to `evidence_trust_tier` or receipt storage tables.
- All object definitions in `run-state.schema.yaml` enforce `additionalProperties: false`, structurally preventing out-of-spec metadata or trust-tier fields from being injected into run-state objects.

## Deviations

Zero deviations identified. The frozen schema and DDL artifacts strictly conform to all normative specifications in `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` and `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md`.

## Verdict

Approve

---
*Evidence Note: Verified via static-inspection file reads and orchestrator byte-stability confirmation against origin/main.*
