---
id: v2-wave0-l1-run-state-contract-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - manifest/run-state.schema.yaml
  - manifest/run-state.ddl.sql
  - manifest/route-profile.schema.yaml
---

# v2 Wave 0 — L1 run-state contract (W0-L1)

This is the **L1 durable-state contract** for v2: the body of the
`run-state-v1` schema home (`manifest/run-state.schema.yaml`) and its
declarative SQLite DDL contract (`manifest/run-state.ddl.sql`). It is
authored against — and does NOT change — the frozen W0-T0 homes / FK / wall
decisions in
`docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md` (the
"FK spec" below). Where the two disagree, the FK spec wins and this doc is
wrong.

This contract authors schema bodies and a **declarative** DDL only. The
run-state engine / store behavior — live compare-and-swap, immutability and
append-only triggers, transaction isolation, the live sequence allocator — is
**Wave 1**, explicitly NOT authored here.

## 1. The run-state object model

A `run-state-v1` instance is the per-run durable record of one v2 lifecycle
run. Top-level shape:

| Field | Kind | Meaning |
|---|---|---|
| `schema_version` | required, `const 1` | Frozen home version. |
| `run_id` | required, `token` | Top of the FK spine (this run). |
| `run_event_log` | required, array | Append-only operational ledger (§3). |
| `route_resolutions` | required, array | Immutable content-addressed resolutions (§4). |
| `setup_state` | optional, object | Thin per-run setup-state record. |
| `dispatches` | optional, array | Logical dispatch intents. |
| `attempts` | optional, array | Terminal submission records. |
| `sequence_allocator` | optional, object | Per-run monotonic `sequence` allocator CONTRACT. |

`additionalProperties: false` holds at **every** object level, so no
`evidence_trust_tier` (or any other) key can validate anywhere in the tree.
The `required`, `$id: run-state-v1`, FK spine, ledger separation, and
write-once `route_resolution` required-field set are the **frozen** home parts
and are byte-stable from W0-T0.

The thin `setup_state` record captures the immutable inputs a run was
initialized with (the `route_profile_id`, `plan_digest`, `policy_digest`,
`catalog_snapshot_hash` it was pinned to) — one per run.

## 2. The FK spine (id ownership)

The hierarchy is `run_id` ⊃ `dispatch_id` ⊃ `attempt_id` ⊃
`route_resolution_id`, and **all four ids are owned by L1** (FK spec §2). A
retry / fallback / operator override mints a NEW `attempt_id` with a NEW
immutable `route_resolution_id` — it never mutates a prior selection (every
attempt is terminal; no `retrying` state; no attempt reuse).

| Id | FK parent | Format | Table |
|---|---|---|---|
| `run_id` | (top) | `token` | `runs` |
| `dispatch_id` | `run_id` | `token` | `dispatches` |
| `attempt_id` | `dispatch_id` | `token` | `attempts` |
| `route_resolution_id` | `attempt_id` | `token` | `route_resolutions` |
| `route_resolution_sha256` | content hash | `sha256:` | `route_resolutions` (PK) |

The v2 `run_id` is token-shaped because it is a NEW id. It is **distinct from**
(and not string-equal to) the legacy freeform receipt-inventory `run_id` (FK
spec §7.1; see also the L4 contract spec). Consumers MUST NOT assume the two
`run_id`s are equal by string.

No-orphan-FK (FK spec §8): every FK field here targets a home defined in the
FK spec. No FK targets an undefined home.

## 3. The two-ledger no-cross-write wall

There are two ledgers and a **structural** wall between them (FK spec §3):

1. **`run_event_log`** (here) — an append-only ledger of EVERY operational
   transition (`run_created`, `dispatch_created`, `attempt_started`,
   `route_resolved`, `attempt_submitted`, `attempt_succeeded`/`_failed`,
   `retry_scheduled`, `fallback_selected`, `paused`, `resumed`, `cancelled`,
   `operator_decision`, `run_completed`, `run_aborted`). Ordered by a per-run
   monotonic `sequence`.
2. **`evidence_receipts`** — the SEPARATE hash-bound receipt inventory at
   `manifest/lifecycle-receipt-inventory.schema.yaml`.

The wall, restated as this contract enforces it:

- **`run-state-v1` has NO `evidence_receipts` table and NO receipt writer.**
  It references receipt evidence ONLY by shared ids.
- **NEITHER ledger carries an `evidence_trust_tier` field.** The
  `event_type` enum is operational-only and contains NO evidence-tier or
  certification value — an operational event is never strict-P3 evidence.
  Trust stays verifier-derived in `scripts/_lib/route_trust.py`.
- The two ledgers link **ONLY via shared ids**; neither writes into the other.

## 4. Immutable content-addressed `route_resolution` + CAS + ordering

A `route_resolution` is a **write-once** record of the single route selected
for one attempt. Required fields (frozen by FK spec §4):
`route_resolution_id`, `attempt_id` (FK), `route_resolution_sha256`,
`plan_digest`, `policy_digest`, `catalog_snapshot_hash`, `resolver_version`,
`requested_model_id`, `selected_catalog_model_id`,
`provider_returned_model_id`, `execution_policy`.

- **Content-addressed.** `route_resolution_sha256` (`^sha256:[0-9a-f]{64}$`)
  is the content hash of the resolution's bytes. In the DDL it is the TABLE
  **PRIMARY KEY**, so identical content has exactly one row.
- **Write-once.** An update to an existing `route_resolution_id` is FORBIDDEN.
  The DDL encodes this with `UNIQUE(route_resolution_id)` and
  `UNIQUE(attempt_id)` (one resolution per attempt); the live UPDATE/DELETE
  immutability triggers are Wave 1.
- **`execution_policy` is a DISTINCT axis from evidence trust.** It is the
  execution-risk / sandbox / network clamp applied to the dispatch
  (`workspace_access`, `network_access`, `shell_permissions`,
  `secret_path_access`, `sandbox_policy`, house-styled on
  route-profile's `execution_risk`). It governs what the execution may DO, not
  how trustworthy its output is. It carries NO tier.
- **`capability_record_ref` is advisory L1 → L3 only.** A resolution MAY point
  at an L3 `capability-record-v1` snapshot (route tuple + `captured_at`) as
  advisory input config. The capability score NEVER flows into a trust tier;
  there is no L3 → L1 evidence edge. Identity is looked-up-from-the-registry,
  never parsed from a catalog model id string.

**CAS predicate (CONTRACT only).** Writes of an `attempt` and its
`route_resolution` are guarded by a compare-and-swap predicate
(`cas_predicate`): apply `new_state` to `target` ONLY IF its current state
equals `expected_prior`. A create-once write asserts `expected_prior=absent`;
a `run_event_log` append asserts `expected_prior=at_sequence <last>` and claims
`new_sequence = last + 1`. This is a contract shape; the live SQLite CAS /
isolation is Wave 1.

**Append-only ordering.** The `run_event_log` is ordered by a per-run
monotonic `sequence` (the `sequence_allocator` contract: each run owns one
strictly-increasing, gap-free counter). The DDL encodes this with
`PRIMARY KEY (run_id, sequence)` + `UNIQUE(run_id, sequence)` and
`CHECK(sequence >= 0)`.

## 5. The read-only shadow-emitter INTERFACE

`shadow_emitter_event` is an **INTERFACE contract** — the field shape a
read-only shadow emitter emits when it OBSERVES run-state transitions for
downstream observability. It is explicitly **NOT** an implementation and
**NOT** a writer: it has no write path into `run_event_log`,
`route_resolutions`, or the receipt inventory, and it carries no
`evidence_trust_tier`. The emitted projection mirrors the source
`run_event` (`run_id`, FK ids, `sequence`, `event_type`, `emitted_at`).

## 6. Declarative DDL contract

`manifest/run-state.ddl.sql` is a **declarative schema artifact**, not engine
code: `CREATE TABLE` for `runs`, `dispatches`, `attempts`,
`route_resolutions`, and `run_event_log`, with PK / FK / UNIQUE / CHECK
constraints that encode the contract above. It contains NO DML
(INSERT/SELECT/UPDATE/DELETE), NO views, and NO application logic. The header
notes that trigger / engine enforcement (live CAS, immutability, append-only
triggers, isolation) is Wave 1.

## 7. What this contract does NOT do

- It does NOT author the run-state engine / store, triggers, or isolation
  (Wave 1).
- It does NOT add an `evidence_receipts` table or any receipt writer
  (two-ledger wall).
- It introduces NO `evidence_trust_tier` field anywhere and changes NO
  `scripts/_lib/route_trust.py` / `strict_p3_core` behavior.
- It does NOT change the frozen W0-T0 home parts (`$id`, `required`, FK spine,
  walls, write-once `route_resolution` required fields).
- It does NOT edit `coverage-manifest.schema.yaml` or
  `capability-record.schema.yaml` (other worktrees own those bodies).
