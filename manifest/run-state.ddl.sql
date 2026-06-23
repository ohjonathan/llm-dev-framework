-- run-state.ddl.sql — v2 Wave 0 L1 run-state store DDL (W0-L1 contract artifact).
--
-- DECLARATIVE SCHEMA ONLY. This file is a CONTRACT artifact, not engine code.
-- It encodes the run-state store's structural invariants (FK spine, append-only
-- monotonic ordering, write-once content-addressed route_resolution, and the
-- two-ledger no-cross-write wall) as SQLite CREATE TABLE statements with
-- PRIMARY KEY / FOREIGN KEY / UNIQUE / CHECK constraints. It is the SQL mirror
-- of manifest/run-state.schema.yaml ($id: run-state-v1).
--
-- What is NOT here (deferred to Wave 1 engine code, NOT this contract):
--   * Live compare-and-swap enforcement and immutability TRIGGERS (write-once
--     route_resolution / append-only run_event_log are declared here via
--     UNIQUE/CHECK/PK constraints; the live BEFORE UPDATE/DELETE triggers and
--     transaction-isolation that make them tamper-evident at runtime are Wave 1).
--   * Any INSERT / SELECT / UPDATE / DELETE statements, views, or application
--     logic. There is NO DML here.
--   * Any evidence / trust-tier columns on ANY table (the two-ledger wall:
--     trust stays verifier-derived in scripts/_lib/route_trust.py).
--
-- THE TWO-LEDGER NO-CROSS-WRITE WALL (structural):
--   This store contains the run_event_log operational ledger ONLY. There is NO
--   evidence_receipts table here and NO evidence_trust_tier column on any table.
--   The hash-bound evidence ledger is a SEPARATE object
--   (manifest/lifecycle-receipt-inventory.schema.yaml). The two ledgers link
--   ONLY by shared ids; this store never writes into the receipt inventory.
--
--   JSON-TEXT BLOB CAVEAT (GLM finding): a few columns store structured payload
--   as JSON-text in this declarative schema (route_resolutions.execution_policy,
--   route_resolutions.capability_record_ref, run_event_log.operator_decision).
--   The SQL layer treats these as opaque TEXT, so a rogue key smuggled INSIDE a
--   JSON blob (e.g. an `evidence_trust_tier` embedded in the operator_decision
--   JSON) is NOT caught at the SQL layer. The STRUCTURAL backstop for those
--   blobs is the YAML schema layer (manifest/run-state.schema.yaml), where each
--   nested object is `additionalProperties: false` and carries no tier key.
--   WAVE-1 REQUIREMENT: the engine MUST parse and scan these JSON-text blobs
--   (reject any `evidence_trust_tier` / strict-P3 key, run the secret scanner)
--   before persisting, so the SQL and YAML layers agree at runtime.
--
-- HASH-SHAPE ENFORCEMENT (should-fix): the YAML schema's `sha256` pattern is the
--   canonical authority for hash shape (^sha256:[0-9a-f]{64}$). The CHECK
--   constraints below are a COARSE-but-tightened SQL backstop: each hash column
--   validates the `sha256:` prefix AND exactly 64 lowercase-hex characters via a
--   GLOB pattern (see sha256_glob comment) — they do NOT replace the YAML layer,
--   which remains the single source of truth for canonical hash shape.
--
-- STRICT INTEGER TYPING (codex round-3, MAJOR): every CREATE TABLE below is a
--   SQLite `STRICT` table. SQLite is dynamically typed by default, so a column
--   declared `INTEGER` still ACCEPTS a real/text value (e.g. `sequence = 0.5`
--   stored as typeof=real), which would violate the integer, gap-free ordering
--   surface the append-only / CAS contract relies on (`run_event_log.sequence`,
--   `runs.next_sequence`, and `schema_version`). Marking each table `STRICT`
--   makes SQLite ENFORCE the declared column type: an INTEGER column rejects a
--   non-integer value ("cannot store REAL value in INTEGER column"). STRICT
--   requires every column to use a STRICT-compatible type name
--   (INT/INTEGER/REAL/TEXT/BLOB/ANY); every column here is TEXT or INTEGER, so
--   the contract is STRICT-clean. MINIMUM SQLite VERSION: 3.37 (2021-11-27),
--   the release that introduced STRICT tables; older sqlite3 will reject this
--   DDL at load. (Mirrored in L1 spec §6.)
--
-- COMPOSITE FK SPINE (B2 fix): the identifier hierarchy
--   run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id
-- is enforced STRUCTURALLY by COMPOSITE keys/FKs, not independent single-column
-- FKs. Independent FKs let a child row mix run_id from one run with a
-- dispatch_id/attempt_id from another (a cross-run spine break). Composite FKs
-- make the parent (run_id, dispatch_id) / (run_id, dispatch_id, attempt_id)
-- tuple the FK target so a child can only reference a parent within the SAME
-- run. SQLite requires the referenced composite columns to carry a UNIQUE (or
-- PK) constraint; those are declared on each parent.

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------------
-- runs — top of the FK spine. One row per v2 lifecycle run.
-- run_id is token-shaped (CHECK mirrors the schema `token` pattern); it is the
-- NEW v2 run id, DISTINCT from the legacy freeform receipt run_id (FK spec §7.1).
-- The thin per-run setup-state lives inline on this row (one setup per run).
--   Hash CHECKs: '<sha256:>' prefix + 64 lowercase-hex (coarse SQL backstop;
--   the YAML `sha256` pattern owns canonical shape).
-- ---------------------------------------------------------------------------
CREATE TABLE runs (
  -- RESIDUAL-1 (codex re-review): explicit NOT NULL on the TEXT primary key.
  -- In a SQLite rowid table a non-INTEGER PRIMARY KEY still ACCEPTS NULL, and
  -- CHECK constraints pass on NULL, so `PRIMARY KEY` alone does NOT forbid a
  -- NULL run_id (reproduced live). The explicit NOT NULL closes that.
  run_id                TEXT PRIMARY KEY NOT NULL
                          CHECK (run_id GLOB '[a-z]*'
                                 AND run_id NOT GLOB '*[^a-z0-9._-]*'),
  schema_version        INTEGER NOT NULL CHECK (schema_version = 1),
  initialized_at        TEXT NOT NULL,
  -- thin setup-state (immutable inputs the run was pinned to):
  route_profile_id      TEXT,
  plan_digest           TEXT CHECK (plan_digest IS NULL
                            OR plan_digest GLOB 'sha256:[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'),
  policy_digest         TEXT CHECK (policy_digest IS NULL
                            OR policy_digest GLOB 'sha256:[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'),
  catalog_snapshot_hash TEXT CHECK (catalog_snapshot_hash IS NULL
                            OR catalog_snapshot_hash GLOB 'sha256:[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'),
  -- per-run monotonic sequence allocator contract (the run_event_log claims
  -- next_sequence = next_sequence allocated here; gap-free, strictly increasing):
  next_sequence         INTEGER NOT NULL DEFAULT 0 CHECK (next_sequence >= 0)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
) STRICT;  -- STRICT: enforces INTEGER typing on schema_version / next_sequence.

-- ---------------------------------------------------------------------------
-- dispatches — logical dispatch intent. FK parent: runs(run_id).
-- A dispatch may spawn multiple attempts.
--   * dispatch_id stays globally PK (token-unique across the store).
--   * UNIQUE(run_id, dispatch_id) makes the (run_id, dispatch_id) tuple a valid
--     COMPOSITE FK TARGET for attempts (B2 spine): an attempt can only attach to
--     a dispatch that lives in the SAME run.
-- ---------------------------------------------------------------------------
CREATE TABLE dispatches (
  -- RESIDUAL-1: explicit NOT NULL on the TEXT primary key (a non-INTEGER PK
  -- accepts NULL in a rowid table; see runs.run_id note).
  dispatch_id  TEXT PRIMARY KEY NOT NULL
                 CHECK (dispatch_id GLOB '[a-z]*'
                        AND dispatch_id NOT GLOB '*[^a-z0-9._-]*'),
  run_id       TEXT NOT NULL,
  created_at   TEXT NOT NULL,
  intent       TEXT,
  UNIQUE (run_id, dispatch_id),
  FOREIGN KEY (run_id) REFERENCES runs(run_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
) STRICT;  -- STRICT: enforces declared column types (no integer columns here).

-- ---------------------------------------------------------------------------
-- attempts — one terminal submission. FK parent: dispatches.
-- Create-once: every (re)submission mints a NEW attempt_id; no `retrying`
-- state, no attempt reuse. attempt_id PK + the absence of any UPDATE path
-- (Wave-1 triggers) encode write-once.
--   * attempt_id stays globally PK (token-unique across the store).
--   * COMPOSITE FK (run_id, dispatch_id) -> dispatches(run_id, dispatch_id)
--     enforces the spine: an attempt's (run_id, dispatch_id) must be a real
--     SAME-RUN dispatch — a cross-run mix (dispatch from run A, run_id of run B)
--     is now structurally REJECTED (B2 fix).
--   * UNIQUE(run_id, dispatch_id, attempt_id) is the COMPOSITE FK TARGET that
--     route_resolutions / run_event_log reference up the chain.
-- ---------------------------------------------------------------------------
CREATE TABLE attempts (
  -- RESIDUAL-1: explicit NOT NULL on the TEXT primary key (a non-INTEGER PK
  -- accepts NULL in a rowid table; see runs.run_id note).
  attempt_id      TEXT PRIMARY KEY NOT NULL
                    CHECK (attempt_id GLOB '[a-z]*'
                           AND attempt_id NOT GLOB '*[^a-z0-9._-]*'),
  dispatch_id     TEXT NOT NULL,
  run_id          TEXT NOT NULL,
  created_at      TEXT NOT NULL,
  terminal_status TEXT CHECK (terminal_status IS NULL
                              OR terminal_status IN ('succeeded','failed','cancelled')),
  UNIQUE (run_id, dispatch_id, attempt_id),
  FOREIGN KEY (run_id, dispatch_id) REFERENCES dispatches(run_id, dispatch_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
) STRICT;  -- STRICT: enforces declared column types (no integer columns here).

-- ---------------------------------------------------------------------------
-- route_resolutions — immutable, content-addressed, write-once record of the
-- single route selected for one attempt. FK parent: attempts (composite).
--   * Content-addressed: route_resolution_sha256 is the PRIMARY KEY (TEXT),
--     so a given resolution's bytes have exactly one row — re-inserting the
--     same content collides on the PK rather than mutating. The CANONICAL
--     PREIMAGE for this hash is normatively specified in L1 spec §4.1 (and
--     mirrored in L4 spec §1.1): canonical sorted-key UTF-8 JSON of the
--     resolution with route_resolution_sha256 itself excluded.
--   * Write-once per logical id: UNIQUE(route_resolution_id) forbids a second
--     row reusing an existing route_resolution_id (an update to an existing
--     route_resolution_id is FORBIDDEN; Wave-1 triggers block UPDATE/DELETE).
--   * One resolution per attempt: UNIQUE(attempt_id).
--   * RESIDUAL-1 full-spine target: UNIQUE(run_id, dispatch_id, attempt_id,
--     route_resolution_id) makes the complete spine tuple a valid composite FK
--     TARGET so run_event_log's route_resolved events bind the EXACT same-run
--     resolution tuple (not just the global route_resolution_id).
--   * COMPOSITE FK (run_id, dispatch_id, attempt_id) ->
--     attempts(run_id, dispatch_id, attempt_id) carries the full spine down to
--     the resolution: a resolution cannot reference an attempt from a different
--     run/dispatch (B2 fix). run_id / dispatch_id are denormalized here to
--     carry the composite spine; their values are pinned to the attempt row.
-- ---------------------------------------------------------------------------
CREATE TABLE route_resolutions (
  -- RESIDUAL-1 (codex re-review, BLOCKER): explicit NOT NULL on the
  -- content-addressed TEXT primary key. A non-INTEGER PRIMARY KEY accepts NULL
  -- in a SQLite rowid table and the GLOB CHECK passes on NULL, so without this
  -- a route_resolutions row with route_resolution_sha256 = NULL was ACCEPTED
  -- (reproduced live), breaking the content-addressed write-once invariant.
  route_resolution_sha256    TEXT PRIMARY KEY NOT NULL
                               CHECK (route_resolution_sha256 GLOB 'sha256:[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'),
  route_resolution_id        TEXT NOT NULL UNIQUE
                               CHECK (route_resolution_id GLOB '[a-z]*'
                                      AND route_resolution_id NOT GLOB '*[^a-z0-9._-]*'),
  run_id                     TEXT NOT NULL,
  dispatch_id                TEXT NOT NULL,
  attempt_id                 TEXT NOT NULL UNIQUE,
  plan_digest                TEXT NOT NULL CHECK (plan_digest GLOB 'sha256:[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'),
  policy_digest              TEXT NOT NULL CHECK (policy_digest GLOB 'sha256:[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'),
  catalog_snapshot_hash      TEXT NOT NULL CHECK (catalog_snapshot_hash GLOB 'sha256:[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'),
  resolver_version           TEXT NOT NULL
                               CHECK (resolver_version GLOB '[a-z]*'
                                      AND resolver_version NOT GLOB '*[^a-z0-9._-]*'),
  requested_model_id         TEXT NOT NULL CHECK (length(requested_model_id) > 0),
  selected_catalog_model_id  TEXT NOT NULL CHECK (length(selected_catalog_model_id) > 0),
  provider_returned_model_id TEXT NOT NULL CHECK (length(provider_returned_model_id) > 0),
  -- execution_policy is the execution-risk/sandbox/network clamp (a DISTINCT
  -- axis from evidence trust); stored as a JSON-text blob in this declarative
  -- schema, structurally validated by run-state.schema.yaml at the YAML layer.
  -- JSON-TEXT BLOB CAVEAT (see header): the SQL layer cannot see keys INSIDE
  -- this blob; Wave-1 engine must scan it (no embedded tier key):
  execution_policy           TEXT NOT NULL CHECK (length(execution_policy) > 0),
  -- OPTIONAL advisory L1->L3 capability pointer (never a tier); JSON-text blob,
  -- same Wave-1 scan requirement as execution_policy:
  capability_record_ref      TEXT,
  UNIQUE (run_id, dispatch_id, attempt_id),
  -- RESIDUAL-1 (codex re-review): this composite UNIQUE makes the FULL spine
  -- tuple (run_id, dispatch_id, attempt_id, route_resolution_id) a valid FK
  -- TARGET. run_event_log's `route_resolved` events reference it so a
  -- resolution event binds the EXACT same-run resolution tuple, not just the
  -- globally-unique route_resolution_id (which a cross-run event could borrow).
  UNIQUE (run_id, dispatch_id, attempt_id, route_resolution_id),
  FOREIGN KEY (run_id, dispatch_id, attempt_id)
    REFERENCES attempts(run_id, dispatch_id, attempt_id)
  -- NOTE: deliberately NO evidence_trust_tier column. The capability score
  -- (advisory, L1->L3 only) NEVER becomes a trust tier here.
) STRICT;  -- STRICT: enforces declared column types (no integer columns here).

-- ---------------------------------------------------------------------------
-- run_event_log — the append-only OPERATIONAL ledger. One row per operational
-- transition (dispatch / retry / pause / cancel / operator-decision / ...).
--   * Append-only monotonic ordering: PK(run_id, sequence) makes each run's
--     sequence strictly unique and gap-checkable; CHECK(sequence >= 0).
--   * event_type CHECK is the operational-only enum — it deliberately contains
--     NO evidence-tier / certification value (operational events are never
--     strict-P3 evidence).
--   * FK SPINE (B2 + RESIDUAL-1): event rows reference up the chain by
--     COMPOSITE FK so a logged dispatch/attempt/resolution id cannot belong to
--     a different run:
--       - (run_id, dispatch_id)                                  -> dispatches
--       - (run_id, dispatch_id, attempt_id)                      -> attempts
--       - (run_id, dispatch_id, attempt_id, route_resolution_id) -> route_resolutions
--     SQLite skips a composite FK when ANY component is NULL, so the partial
--     NULL-skip (dispatch_id=NULL letting run B claim run A's attempt /
--     resolution) is closed by CHECK constraints on the table: attempt_id
--     present REQUIRES dispatch_id; route_resolution_id present REQUIRES both
--     dispatch_id and attempt_id. An event may still name only the ids relevant
--     to its type (e.g. run_created carries none), but once attempt_id /
--     route_resolution_id is present the full same-run spine is forced present
--     and the composite FK is ALWAYS active. The schema-layer event-type
--     required-field rules (L1 spec §3.1) pin the same per-event_type fields.
--     route_resolved binds the EXACT same-run resolution TUPLE, not just the
--     globally-unique route_resolution_id a cross-run event could borrow.
--   * Wave-1 triggers enforce append-only (block UPDATE/DELETE) and the live
--     CAS sequence allocation (sequence = runs.next_sequence at insert time).
-- ---------------------------------------------------------------------------
CREATE TABLE run_event_log (
  run_id              TEXT NOT NULL,
  sequence            INTEGER NOT NULL CHECK (sequence >= 0),
  event_type          TEXT NOT NULL CHECK (event_type IN (
                          'run_created',
                          'run_setup_recorded',
                          'dispatch_created',
                          'attempt_started',
                          'route_resolved',
                          'attempt_submitted',
                          'attempt_succeeded',
                          'attempt_failed',
                          'retry_scheduled',
                          'fallback_selected',
                          'paused',
                          'resumed',
                          'cancelled',
                          'operator_decision',
                          'run_completed',
                          'run_aborted'
                        )),
  occurred_at         TEXT NOT NULL,
  dispatch_id         TEXT,
  attempt_id          TEXT,
  route_resolution_id TEXT,
  reason              TEXT,
  -- operator-decision payload (structured) for event_type='operator_decision';
  -- stored as JSON-text in this declarative schema. JSON-TEXT BLOB CAVEAT
  -- (see header): the SQL layer cannot inspect keys inside this blob; the
  -- Wave-1 engine must scan it and reject any embedded evidence_trust_tier /
  -- strict-P3 key (the YAML schema layer is the structural backstop today):
  operator_decision   TEXT,
  -- RESIDUAL-1 (codex re-review): NULL-skip backstop for the composite FK
  -- spine. SQLite skips a composite FK when ANY component column is NULL, so a
  -- route/attempt event with dispatch_id=NULL would bypass the same-run check
  -- and could claim another run's attempt_id / route_resolution_id (reproduced
  -- live). These CHECKs force the spine columns to be present together so the
  -- composite FKs below can never be NULL-skipped:
  --   * attempt_id present  => dispatch_id present (activates the
  --     (run_id, dispatch_id, attempt_id) -> attempts FK).
  --   * route_resolution_id present => dispatch_id AND attempt_id present
  --     (activates the (run_id, dispatch_id, attempt_id, route_resolution_id)
  --     -> route_resolutions FK, binding the EXACT same-run resolution tuple).
  -- The schema-layer event-type matrix (L1 spec §3.1) requires these same
  -- fields per event_type; this CHECK is the SQL-layer structural mirror.
  CHECK (attempt_id IS NULL OR dispatch_id IS NOT NULL),
  CHECK (route_resolution_id IS NULL
         OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL)),
  -- RESIDUAL-2 (codex re-review, MAJOR): event-type required-field matrix.
  -- The co-presence CHECKs above only force the spine columns to appear
  -- TOGETHER; they do NOT require an event to carry the ids its type demands.
  -- Without the matrix below a `route_resolved` event with NO
  -- dispatch_id/attempt_id/route_resolution_id, and an `operator_decision`
  -- with NULL operator_decision, were DDL-accepted (the YAML schema's
  -- event-type allOf enforced them, the DDL did not). These table CHECKs are
  -- the SQL-layer mirror of the run-state.schema.yaml `run_event` allOf
  -- (L1 spec §3.1 event-type matrix); event_type names match the enum above
  -- and the schema's `event_type` enum exactly.
  CHECK (event_type != 'route_resolved'
         OR (dispatch_id IS NOT NULL
             AND attempt_id IS NOT NULL
             AND route_resolution_id IS NOT NULL)),
  CHECK (event_type NOT IN ('attempt_started','attempt_submitted',
                            'attempt_succeeded','attempt_failed')
         OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL)),
  CHECK (event_type != 'dispatch_created' OR dispatch_id IS NOT NULL),
  CHECK (event_type != 'operator_decision' OR operator_decision IS NOT NULL),
  PRIMARY KEY (run_id, sequence),
  FOREIGN KEY (run_id) REFERENCES runs(run_id),
  -- COMPOSITE FK spine (B2): same-run dispatch / attempt only.
  FOREIGN KEY (run_id, dispatch_id) REFERENCES dispatches(run_id, dispatch_id),
  FOREIGN KEY (run_id, dispatch_id, attempt_id)
    REFERENCES attempts(run_id, dispatch_id, attempt_id),
  -- RESIDUAL-1: a route_resolved event binds the EXACT same-run resolution
  -- tuple via the FULL composite spine (run_id, dispatch_id, attempt_id,
  -- route_resolution_id), NOT just the globally-unique route_resolution_id.
  -- Combined with the CHECKs above (which force dispatch_id + attempt_id to be
  -- present whenever route_resolution_id is), this FK can never be NULL-skipped,
  -- so run B can no longer claim run A's resolution.
  FOREIGN KEY (run_id, dispatch_id, attempt_id, route_resolution_id)
    REFERENCES route_resolutions(run_id, dispatch_id, attempt_id, route_resolution_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall): an
  -- operational event is never strict-P3 evidence. There is NO evidence_receipts
  -- table in this store; evidence is the SEPARATE receipt inventory, linked only
  -- by shared ids.
) STRICT;  -- STRICT: enforces INTEGER typing on the ordering column `sequence`
           -- (rejects sequence=0.5 etc.), the append-only / CAS ordering surface.
