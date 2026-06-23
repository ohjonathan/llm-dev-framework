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
- **The run-state operational ledger carries NO `evidence_trust_tier`.**
  Neither `run_event_log` nor `route_resolution` has a trust-tier field, and the
  `event_type` enum is operational-only — it contains NO evidence-tier or
  certification value, because an operational event is never strict-P3 evidence.
  Trust-tier metadata is **receipt-owned**: the receipt inventory keeps its
  existing optional `evidence_trust_tier` (verifier-derived / clamped in
  `scripts/_lib/route_trust.py`, never trusted for promotion), and run-state
  never writes it. The wall is "run-state writes no tier," not "no tier exists
  anywhere."
- The two ledgers link **ONLY via shared ids**; neither writes into the other.

### 3.1 Event-type → required-field matrix

A `run_event` always carries the base required set (`run_id`, `sequence`,
`event_type`, `occurred_at`). Beyond that, certain event types are
meaningless without their FK ids / payload, so the schema enforces them with
draft-07 `if/then` rules (in the `run_event` definition `allOf`):

| `event_type` | Additionally REQUIRES | Why |
|---|---|---|
| `route_resolved` | `dispatch_id`, `attempt_id`, `route_resolution_id` | binds the attempt to its resolution along the **full same-run spine** |
| `attempt_started` / `attempt_submitted` / `attempt_succeeded` / `attempt_failed` | `dispatch_id`, `attempt_id` | an attempt-lifecycle event must name its attempt **and that attempt's dispatch** |
| `dispatch_created` | `dispatch_id` | must name the dispatch created |
| `operator_decision` | `operator_decision` (structured payload) | the decision record is the point of the event |

**RESIDUAL-1 (codex re-review) — `dispatch_id` is required whenever `attempt_id`
is.** SQLite skips a composite FK when ANY component column is `NULL`, so a
`route_resolved` (or attempt-lifecycle) event with `dispatch_id` omitted would
NULL-skip the `(run_id, dispatch_id, attempt_id)` FK and let run B claim run A's
`attempt_id` / `route_resolution_id` (reproduced live). Requiring `dispatch_id`
on every attempt-scoped event activates that composite FK so the spine can never
be NULL-bypassed. For `route_resolved`, the schema requires the full
`dispatch_id` + `attempt_id` + `route_resolution_id` set so the DDL's composite
FK `(run_id, dispatch_id, attempt_id, route_resolution_id) → route_resolutions`
binds the **exact same-run resolution tuple**, not merely the globally-unique
`route_resolution_id` a cross-run event could borrow (DDL §6).

All other event types (`run_created`, `run_setup_recorded`, `retry_scheduled`,
`fallback_selected`, `paused`, `resumed`, `cancelled`, `run_completed`,
`run_aborted`) are **intentionally skeletal** — they carry only the base
required set. (`paused` / `cancelled` / `run_aborted` MAY carry a free-text
`reason`, but it is not required.) This is a deliberate contract decision, not
an omission: those transitions are fully described by the run-level
`(run_id, sequence, occurred_at)` triple.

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

**CAS predicate (CONTRACT only).** Writes of an `attempt`, a
`route_resolution`, and a `run_event_log` append are guarded by a
compare-and-swap predicate (`cas_predicate`): apply `new_state` to `target`
ONLY IF its current state equals `expected_prior`. This is a contract shape;
the live SQLite CAS / isolation is Wave 1.

The predicate is structurally enforced (not merely described) by draft-07
`if/then` conditionals in the `cas_predicate` definition — closing the gap
where an `at_sequence` predicate previously validated with no `sequence`, and
where a `run_event_log` append validated with no `new_sequence`.

**CAS predicate matrix.** The valid `(target, expected_prior.kind)`
combinations and their required fields:

| `target` | `expected_prior.kind` | Required | Meaning |
|---|---|---|---|
| `attempt` | `absent` | — (no `new_sequence`) | create-once: no prior row may exist |
| `route_resolution` | `absent` | — (no `new_sequence`) | create-once: no prior row may exist |
| `run_event_log` | `absent` | `new_sequence` **`const 0`** | **first append / empty-log case** — the first event has no prior sequence to extend, so it is the create path at sequence 0 (the `== 0` is now schema-enforced, not just prose) |
| `run_event_log` | `at_sequence` | `expected_prior.sequence`, `new_sequence` (== `sequence` + 1) | append extends exactly this last sequence |

Schema-enforced rules:

- **(a)** `expected_prior.kind == at_sequence` → `expected_prior.sequence` is
  REQUIRED.
- **(b)** `target == run_event_log` → `new_sequence` is REQUIRED.
- **(c)** `target ∈ {attempt, route_resolution}` → `expected_prior.kind` MUST
  be `absent` and `new_sequence` MUST be absent (create-once carries no
  sequence-append).
- **(d)** *(RESIDUAL-2, codex re-review)* `target == run_event_log` AND
  `expected_prior.kind == absent` → `new_sequence` MUST be `const 0`. The first
  append cannot start the log at a gap (a previously-valid
  `{run_event_log, absent, new_sequence: 5}` is now REJECTED). draft-07 cannot
  express the *relative* arithmetic `new_sequence == sequence + 1` (that stays a
  Wave-1 engine assertion), but it CAN pin the *absolute* const-0 of the
  first-append case, so it is enforced structurally here.
- An `absent` predicate MUST NOT carry a `sequence` (no prior to extend).

The **first-append / empty-log case** is the explicit create path: the very
first `run_event_log` write for a run is `target=run_event_log`,
`expected_prior.kind=absent`, `new_sequence=0` — there is no prior sequence,
so it is a create, not an extend. Subsequent appends use
`expected_prior.kind=at_sequence` with `new_sequence == sequence + 1`.

The relative arithmetic (`new_sequence == sequence + 1` for `at_sequence`,
`new_sequence == 0` for the first append) is a CONTRACT assertion the Wave-1
live allocator/trigger enforces: draft-07 cannot compare two sibling integers,
so the schema enforces the field PRESENCE matrix above and the engine enforces
the arithmetic. The append-only gap-free monotonicity is also backed by
`UNIQUE(run_id, sequence)` in the DDL.

### 4.1 `route_resolution_sha256` canonical preimage

**B3 — the content-hash preimage is normatively specified here** so two
independent implementations compute the same hash. `route_resolution_sha256`
is the content address of a `route_resolution` record and is also the receipt
inventory's binding into run-state (L4 spec §1.1 mirrors this section).

The preimage is the **canonical serialization** of the `route_resolution`
object, computed as follows:

1. **Included fields.** Every `route_resolution` property EXCEPT
   `route_resolution_sha256` itself (a hash cannot include itself):
   `route_resolution_id`, `attempt_id`, `plan_digest`, `policy_digest`,
   `catalog_snapshot_hash`, `resolver_version`, `requested_model_id`,
   `selected_catalog_model_id`, `provider_returned_model_id`,
   `execution_policy`, and — when present — `capability_record_ref`. An
   absent OPTIONAL field (`capability_record_ref`,
   `capability_record_ref.capability_record_sha256`) is OMITTED from the
   preimage (its key does not appear), never serialized as `null`.
2. **Serialization.** RFC 8785 JSON Canonicalization Scheme (JCS):
   UTF-8, object keys sorted lexicographically by Unicode code point at
   EVERY level (including the nested `execution_policy` and
   `capability_record_ref` objects), no insignificant whitespace (no spaces
   after `:` or `,`), and JCS number/string canonicalization. All
   `route_resolution` scalar values are strings or fixed enum strings, so
   number canonicalization is not exercised, but JCS is the governing rule.
3. **Nested `execution_policy`.** Canonicalized as a normal nested JSON object
   under the same JCS rules (its five required keys sorted lexicographically:
   `network_access`, `sandbox_policy`, `secret_path_access`,
   `shell_permissions`, `workspace_access`).
4. **Encoding / newline.** The preimage is the exact UTF-8 bytes of the JCS
   output with **NO trailing newline** and no BOM.
5. **Hash + prefix.** `route_resolution_sha256 = "sha256:" + lowercasehex(
   SHA-256(preimage_bytes))` — lowercase hex, 64 chars, matching the schema
   pattern `^sha256:[0-9a-f]{64}$`.

This is the same byte recipe run-state uses for its own content address; a
receipt binds to it by content (L4), never by recomputation.

**Append-only ordering.** The `run_event_log` is ordered by a per-run
monotonic `sequence` (the `sequence_allocator` contract: each run owns one
strictly-increasing, gap-free counter). The DDL encodes this with
`PRIMARY KEY (run_id, sequence)` + `UNIQUE(run_id, sequence)` and
`CHECK(sequence >= 0)`, and — because the table is declared `STRICT` — the
`INTEGER` typing of `sequence` is enforced too (a non-integer such as
`sequence = 0.5` is rejected, not silently stored as a real). See §6 STRICT
integer typing.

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

**Composite FK spine (B2 — structural same-run enforcement).** The FK spine
hierarchy `run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id` is
enforced by **COMPOSITE** foreign keys, not independent single-column FKs.
Independent FKs allowed a cross-run spine break — a child row could carry
`run_id` from run B while its `dispatch_id` / `attempt_id` referenced run A
(reproduced live: a cross-run `INSERT` was accepted). The composite FKs make
the parent tuple the FK target, so a child can only attach within the SAME
run:

- `dispatches` declares `UNIQUE(run_id, dispatch_id)`.
- `attempts` has a composite FK `(run_id, dispatch_id) → dispatches(run_id,
  dispatch_id)` and `UNIQUE(run_id, dispatch_id, attempt_id)`.
- `route_resolutions` denormalizes `run_id` / `dispatch_id`, has a composite FK
  `(run_id, dispatch_id, attempt_id) → attempts(run_id, dispatch_id,
  attempt_id)`, and declares `UNIQUE(run_id, dispatch_id, attempt_id,
  route_resolution_id)` so the full spine tuple is a valid composite FK target.
- `run_event_log` carries composite FKs `(run_id, dispatch_id) → dispatches`,
  `(run_id, dispatch_id, attempt_id) → attempts`, and `(run_id, dispatch_id,
  attempt_id, route_resolution_id) → route_resolutions`.

**RESIDUAL-1 (codex re-review) — the NULL-skip bypass is closed.** SQLite skips
a composite FK when ANY component column is `NULL`. The round-1 spine was
NULL-tolerant on `dispatch_id`, so a `route_resolved` event could omit
`dispatch_id`, claim `run_id` from run B, and point at an `attempt_id` /
`route_resolution_id` from run A (reproduced live: the cross-run event was
ACCEPTED). Two layers close it:

1. **Schema layer (§3.1):** every attempt-scoped event_type
   (`route_resolved`, `attempt_*`) now REQUIRES `dispatch_id`; `route_resolved`
   additionally requires `route_resolution_id`, so the full spine is present.
2. **DDL layer:** CHECK constraints on `run_event_log` force the spine columns
   to appear together — `attempt_id` present ⇒ `dispatch_id` present;
   `route_resolution_id` present ⇒ `dispatch_id` AND `attempt_id` present — so
   the composite FKs are ALWAYS active (never NULL-skipped). The new full-spine
   FK `(run_id, dispatch_id, attempt_id, route_resolution_id) →
   route_resolutions` makes a `route_resolved` event bind the EXACT same-run
   resolution tuple, not just the globally-unique `route_resolution_id` a
   cross-run event could borrow.

With these, the previously-accepted cross-run `INSERT` is now REJECTED with
`FOREIGN KEY constraint failed` (or, when `dispatch_id` is NULL, `CHECK
constraint failed`) at every spine level (attempt / resolution / event),
INCLUDING the `dispatch_id`-NULL route_resolved bypass. The live UPDATE/DELETE
immutability and CAS allocation triggers remain Wave 1.

**NOT-NULL text primary keys (codex re-review, RESIDUAL-1 blocker).** In a
SQLite rowid table a non-INTEGER `PRIMARY KEY` still ACCEPTS `NULL`, and a
`CHECK` constraint passes on `NULL` — so `PRIMARY KEY` alone did not forbid a
NULL id. Codex reproduced inserting a `route_resolutions` row with
`route_resolution_sha256 = NULL` (breaking the content-addressed write-once
invariant), plus NULL `runs.run_id` / `dispatches.dispatch_id` /
`attempts.attempt_id`. Every text primary key now carries an explicit
`NOT NULL` (`runs.run_id`, `dispatches.dispatch_id`, `attempts.attempt_id`,
`route_resolutions.route_resolution_sha256`; `run_event_log`'s composite
`PRIMARY KEY (run_id, sequence)` already declared both columns `NOT NULL`), so
those inserts are now REJECTED with `NOT NULL constraint failed`.

**Event-type required-field matrix in the DDL (codex re-review, RESIDUAL-2
major).** The §3.1 matrix was previously enforced ONLY at the YAML schema
layer; the DDL had just the spine co-presence CHECKs (which force the spine
columns to appear *together* but do not require an event to carry the ids its
*type* demands). So a `route_resolved` event with no
`dispatch_id`/`attempt_id`/`route_resolution_id`, and an `operator_decision`
with a NULL `operator_decision` payload, were DDL-accepted. `run_event_log` now
carries event-type-specific table CHECK constraints that mirror the
`run-state.schema.yaml` `run_event` `allOf` exactly: `route_resolved` requires
the full `dispatch_id` + `attempt_id` + `route_resolution_id` spine; the
attempt-lifecycle events (`attempt_started` / `attempt_submitted` /
`attempt_succeeded` / `attempt_failed`) require `dispatch_id` + `attempt_id`;
`dispatch_created` requires `dispatch_id`; `operator_decision` requires the
`operator_decision` payload. These structural presence checks are therefore NO
LONGER a Wave-1-only write-path requirement — the DDL enforces them today. (The
JSON-text blob *contents* of `operator_decision` remain a Wave-1 scan
requirement; see the JSON-text blob caveat below.)

**STRICT integer typing (codex round-3, major).** SQLite is dynamically typed
by default: an `INTEGER`-declared column still ACCEPTS a real/text value, so a
plain `CHECK(sequence >= 0)` did NOT stop `sequence = 0.5` (stored as
typeof=real) — breaking the integer, gap-free ordering surface the append-only /
CAS contract depends on (`run_event_log.sequence`, `runs.next_sequence`, and
`schema_version`). Every `CREATE TABLE` in the DDL is now a SQLite **`STRICT`**
table, so SQLite ENFORCES the declared column type and an `INTEGER` column
rejects a non-integer value (`cannot store REAL value in INTEGER column`);
`sequence = 0.5` and `next_sequence = 0.5` are now REJECTED at insert, while
valid integers (`0`, `1`, …) still insert. STRICT requires every column to use
a STRICT-compatible type name (`INT`/`INTEGER`/`REAL`/`TEXT`/`BLOB`/`ANY`);
every column in this contract is `TEXT` or `INTEGER`, so the DDL is STRICT-clean.
**Minimum SQLite version: 3.37** (2021-11-27), the release that introduced
STRICT tables; older `sqlite3` will reject this DDL at load. This typing
guarantee is therefore NO LONGER a Wave-1-only write-path requirement — the DDL
enforces it today.

**Hash-shape CHECK backstop (should-fix consistency).** The DDL hash columns
previously CHECKed only the `sha256:` prefix (`GLOB 'sha256:*'`), looser than
the YAML `^sha256:[0-9a-f]{64}$` pattern. The CHECKs are now tightened to a
GLOB matching `sha256:` + exactly 64 lowercase-hex characters, so the SQL and
YAML layers agree on hash shape. The YAML schema's `sha256` pattern remains
the single canonical authority; the DDL CHECK is a coarse-but-aligned backstop.

**JSON-text blob caveat (two-ledger wall, GLM finding).** A few columns store
structured payload as opaque JSON-text in this declarative schema
(`route_resolutions.execution_policy`, `route_resolutions.capability_record_ref`,
`run_event_log.operator_decision`). The SQL layer cannot inspect keys INSIDE a
JSON blob, so a rogue `evidence_trust_tier` (or other strict-P3 key) smuggled
into a TEXT blob would bypass the SQL-layer two-ledger wall. The STRUCTURAL
backstop today is the **YAML schema layer** (`run-state.schema.yaml`), where
each nested object is `additionalProperties: false` and carries no tier key.
**Wave-1 requirement:** the engine MUST parse and scan those JSON-text blobs
before persisting — rejecting any embedded `evidence_trust_tier` / strict-P3
key and running the secret scanner — so the SQL and YAML layers agree at
runtime.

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
