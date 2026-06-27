---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave0-l1-readj
status: completed
---

# Board A (W0-L1+L4) Peer Review — schema/DDL correctness

Audited the FROZEN trio byte-unchanged vs origin/main: `manifest/run-state.ddl.sql`,
`manifest/run-state.schema.yaml` (W0-L1), and `manifest/lifecycle-receipt-inventory.schema.yaml`
field `route_resolution_sha256` (W0-L4). Spec authority: L1 §3.1/§4.1/§6; L4 §1.1/§1.2/§3 (SC-7).
No edits proposed (frozen, strict-P3 re-adjudication for certification).

## Findings

| id | checklist | file:line | severity | authority | result |
|----|-----------|-----------|----------|-----------|--------|
| F1 | 1. STRICT typing on every table; `sequence INTEGER NOT NULL` + `CHECK(>= 0)` | run-state.ddl.sql:102,124,153,221,336 (STRICT on all 5 tables); :88 (`schema_version INTEGER NOT NULL CHECK =1`); :100 (`next_sequence INTEGER NOT NULL DEFAULT 0 CHECK >=0`); :253 (`sequence INTEGER NOT NULL CHECK (sequence >= 0)`) | info | L1 spec §6; DDL header :46-58 | PASS — every CREATE TABLE terminates `STRICT`; all integer columns are NOT NULL with CHECK >= 0 / =1. STRICT-clean (TEXT/INTEGER only). |
| F2 | 2. NOT NULL text PKs: run_id, dispatch_id, attempt_id, route_resolution_sha256 | run-state.ddl.sql:85 (`run_id TEXT PRIMARY KEY NOT NULL`), :115 (`dispatch_id TEXT PRIMARY KEY NOT NULL`), :142 (`attempt_id TEXT PRIMARY KEY NOT NULL`), :184 (`route_resolution_sha256 TEXT PRIMARY KEY NOT NULL`) | info | RESIDUAL-1 notes :81-84,113,140,179-183 | PASS — explicit NOT NULL on all four text PKs closes the rowid-NULL-accepts gap. |
| F3 | 3. Composite FK spine + NULL-skip CHECKs reject cross-run children at every level | run-state.ddl.sql:121 (UNIQUE run_id,dispatch_id), :122 (FK run_id→runs); :150 (UNIQUE run_id,dispatch_id,attempt_id), :151 (composite FK→dispatches); :210 (UNIQUE run_id,dispatch_id,attempt_id), :216 (UNIQUE full spine), :217-218 (composite FK→attempts); :321 (FK run_id,dispatch_id→dispatches), :322-323 (→attempts), :330-331 (→route_resolutions full spine); :296 (`attempt_id IS NULL OR dispatch_id IS NOT NULL`), :297-298 (`route_resolution_id IS NULL OR (dispatch_id AND attempt_id NOT NULL)`) | info | L1 spec §3.1; DDL header :60-68,283-298 | PASS — composite FKs at dispatch/attempt/resolution/event levels; NULL-skip CHECKs force spine columns co-present so SQLite cannot NULL-skip a composite FK. Each parent carries the UNIQUE target that the child composite FK references. |
| F4 | 4. Event-type→required-field CHECK matrix matches L1 spec §3.1 | run-state.ddl.sql:309-312 (`route_resolved` ⇒ dispatch_id+attempt_id+route_resolution_id), :313-315 (`attempt_started/submitted/succeeded/failed` ⇒ dispatch_id+attempt_id), :316 (`dispatch_created` ⇒ dispatch_id), :317 (`operator_decision` ⇒ operator_decision payload). Mirrors YAML allOf run-state.schema.yaml:187-235 | info | L1 spec §3.1; RESIDUAL-2 note :299-308 | PASS — DDL matrix exactly mirrors the YAML `run_event` allOf clauses and the `event_type` enum (:254-271). |
| F5 | 5. Hash pattern `^sha256:[0-9a-f]{64}$`; L4 route_resolution_sha256 dangling-hash accept-but-warn, never restamped (SC-7) | run-state.schema.yaml:47 (`sha256` pattern `^sha256:[0-9a-f]{64}$`); run-state.ddl.sql:93-97,185,192-194 (coarse GLOB backstop, 64 hex chars + `sha256:` prefix); lifecycle-receipt-inventory.schema.yaml:512 (`route_resolution_sha256` pattern `^sha256:[0-9a-f]{64}$`), :506-510 (dangling-hash accept-but-warn), :67/:500/:530 (never restamped, SC-7) | info | L1 §4.1; L4 §1.1/§1.2/§3 SC-7 | PASS — canonical hash shape owned by YAML `sha256` def; DDL GLOB is coarse-but-tightened backstop (documented :39-44). L4 field optional, dangling-hash accepted-but-warned, never restamped. |
| F6 | 6. No `evidence_trust_tier` key in run-state; `additionalProperties: false` on nested objects | run-state.schema.yaml:37 (top-level), :96 (run_event), :156 (operator_decision), :256 (route_resolution), :315 (execution_policy), :368 (capability_record_ref), :405 (dispatch), :434 (attempt), :466 (setup_state), :495 (sequence_allocator), :544 (cas_predicate), :564 (expected_prior), :687 (shadow_emitter_event). No `evidence_trust_tier` key in any run-state definition; DDL tables each carry explicit `-- NOTE: deliberately NO evidence_trust_tier column` (:101,:123,:152,:219,:332-335) | info | two-ledger wall; L1 schema header :15-18,:23-27 | PASS — every nested object is closed; the `evidence_trust_tier` key lives ONLY in the L4 receipt inventory (lifecycle-receipt-inventory.schema.yaml:364), never in run-state. JSON-text blob caveat (execution_policy, capability_record_ref, operator_decision) is acknowledged as a Wave-1 engine scan requirement (DDL header :27-37). |

## Notes / Residuals (pre-adjudicated, NOT new blockers)

- **JSON-text blob scan** (DDL :27-37): `execution_policy`, `capability_record_ref`, `operator_decision` are
  opaque TEXT at the SQL layer; structural backstop is the YAML `additionalProperties: false` layer today.
  Wave-1 engine MUST parse+scan (reject embedded `evidence_trust_tier`/strict-P3 keys + secret scan). Accepted.
- **Append-only / write-once enforcement** (DDL :10-16, :248-249): UNIQUE/PK/CHECK declare the invariants;
  live `BEFORE UPDATE/DELETE` triggers + transaction isolation + CAS sequence allocation are Wave-1 runtime
  machinery. Accepted by design.
- **Hash-shape coarse backstop** (DDL :39-44): GLOB patterns mirror but do not replace the YAML `sha256`
  pattern (canonical authority). Should-fix, not a blocker.
- **L4 dangling-hash + SC-7 grandfathering** (receipt-inventory :506-510, :67, :500, :530): legacy receipts
  carrying no `route_resolution_sha256` remain valid and are never restamped. Accepted.

## Verdict

Approve
