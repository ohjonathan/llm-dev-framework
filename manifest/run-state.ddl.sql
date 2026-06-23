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

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------------
-- runs — top of the FK spine. One row per v2 lifecycle run.
-- run_id is token-shaped (CHECK mirrors the schema `token` pattern); it is the
-- NEW v2 run id, DISTINCT from the legacy freeform receipt run_id (FK spec §7.1).
-- The thin per-run setup-state lives inline on this row (one setup per run).
-- ---------------------------------------------------------------------------
CREATE TABLE runs (
  run_id                TEXT PRIMARY KEY
                          CHECK (run_id GLOB '[a-z]*'
                                 AND run_id NOT GLOB '*[^a-z0-9._-]*'),
  schema_version        INTEGER NOT NULL CHECK (schema_version = 1),
  initialized_at        TEXT NOT NULL,
  -- thin setup-state (immutable inputs the run was pinned to):
  route_profile_id      TEXT,
  plan_digest           TEXT CHECK (plan_digest IS NULL OR plan_digest GLOB 'sha256:*'),
  policy_digest         TEXT CHECK (policy_digest IS NULL OR policy_digest GLOB 'sha256:*'),
  catalog_snapshot_hash TEXT CHECK (catalog_snapshot_hash IS NULL OR catalog_snapshot_hash GLOB 'sha256:*'),
  -- per-run monotonic sequence allocator contract (the run_event_log claims
  -- next_sequence = next_sequence allocated here; gap-free, strictly increasing):
  next_sequence         INTEGER NOT NULL DEFAULT 0 CHECK (next_sequence >= 0)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
);

-- ---------------------------------------------------------------------------
-- dispatches — logical dispatch intent. FK parent: runs(run_id).
-- A dispatch may spawn multiple attempts.
-- ---------------------------------------------------------------------------
CREATE TABLE dispatches (
  dispatch_id  TEXT PRIMARY KEY
                 CHECK (dispatch_id GLOB '[a-z]*'
                        AND dispatch_id NOT GLOB '*[^a-z0-9._-]*'),
  run_id       TEXT NOT NULL,
  created_at   TEXT NOT NULL,
  intent       TEXT,
  FOREIGN KEY (run_id) REFERENCES runs(run_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
);

-- ---------------------------------------------------------------------------
-- attempts — one terminal submission. FK parent: dispatches(dispatch_id).
-- Create-once: every (re)submission mints a NEW attempt_id; no `retrying`
-- state, no attempt reuse. attempt_id PK + the absence of any UPDATE path
-- (Wave-1 triggers) encode write-once.
-- ---------------------------------------------------------------------------
CREATE TABLE attempts (
  attempt_id      TEXT PRIMARY KEY
                    CHECK (attempt_id GLOB '[a-z]*'
                           AND attempt_id NOT GLOB '*[^a-z0-9._-]*'),
  dispatch_id     TEXT NOT NULL,
  run_id          TEXT NOT NULL,
  created_at      TEXT NOT NULL,
  terminal_status TEXT CHECK (terminal_status IS NULL
                              OR terminal_status IN ('succeeded','failed','cancelled')),
  FOREIGN KEY (dispatch_id) REFERENCES dispatches(dispatch_id),
  FOREIGN KEY (run_id)      REFERENCES runs(run_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall).
);

-- ---------------------------------------------------------------------------
-- route_resolutions — immutable, content-addressed, write-once record of the
-- single route selected for one attempt. FK parent: attempts(attempt_id).
--   * Content-addressed: route_resolution_sha256 is the PRIMARY KEY (TEXT),
--     so a given resolution's bytes have exactly one row — re-inserting the
--     same content collides on the PK rather than mutating.
--   * Write-once per logical id: UNIQUE(route_resolution_id) forbids a second
--     row reusing an existing route_resolution_id (an update to an existing
--     route_resolution_id is FORBIDDEN; Wave-1 triggers block UPDATE/DELETE).
--   * One resolution per attempt: UNIQUE(attempt_id).
-- ---------------------------------------------------------------------------
CREATE TABLE route_resolutions (
  route_resolution_sha256    TEXT PRIMARY KEY
                               CHECK (route_resolution_sha256 GLOB 'sha256:*'),
  route_resolution_id        TEXT NOT NULL UNIQUE
                               CHECK (route_resolution_id GLOB '[a-z]*'
                                      AND route_resolution_id NOT GLOB '*[^a-z0-9._-]*'),
  attempt_id                 TEXT NOT NULL UNIQUE,
  plan_digest                TEXT NOT NULL CHECK (plan_digest GLOB 'sha256:*'),
  policy_digest              TEXT NOT NULL CHECK (policy_digest GLOB 'sha256:*'),
  catalog_snapshot_hash      TEXT NOT NULL CHECK (catalog_snapshot_hash GLOB 'sha256:*'),
  resolver_version           TEXT NOT NULL
                               CHECK (resolver_version GLOB '[a-z]*'
                                      AND resolver_version NOT GLOB '*[^a-z0-9._-]*'),
  requested_model_id         TEXT NOT NULL CHECK (length(requested_model_id) > 0),
  selected_catalog_model_id  TEXT NOT NULL CHECK (length(selected_catalog_model_id) > 0),
  provider_returned_model_id TEXT NOT NULL CHECK (length(provider_returned_model_id) > 0),
  -- execution_policy is the execution-risk/sandbox/network clamp (a DISTINCT
  -- axis from evidence trust); stored as a JSON-text blob in this declarative
  -- schema, structurally validated by run-state.schema.yaml at the YAML layer:
  execution_policy           TEXT NOT NULL CHECK (length(execution_policy) > 0),
  -- OPTIONAL advisory L1->L3 capability pointer (never a tier):
  capability_record_ref      TEXT,
  FOREIGN KEY (attempt_id) REFERENCES attempts(attempt_id)
  -- NOTE: deliberately NO evidence_trust_tier column. The capability score
  -- (advisory, L1->L3 only) NEVER becomes a trust tier here.
);

-- ---------------------------------------------------------------------------
-- run_event_log — the append-only OPERATIONAL ledger. One row per operational
-- transition (dispatch / retry / pause / cancel / operator-decision / ...).
--   * Append-only monotonic ordering: UNIQUE(run_id, sequence) makes each
--     run's sequence strictly unique and gap-checkable; CHECK(sequence >= 0).
--   * event_type CHECK is the operational-only enum — it deliberately contains
--     NO evidence-tier / certification value (operational events are never
--     strict-P3 evidence).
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
  -- stored as JSON-text in this declarative schema:
  operator_decision   TEXT,
  PRIMARY KEY (run_id, sequence),
  UNIQUE (run_id, sequence),
  FOREIGN KEY (run_id)              REFERENCES runs(run_id),
  FOREIGN KEY (dispatch_id)         REFERENCES dispatches(dispatch_id),
  FOREIGN KEY (attempt_id)          REFERENCES attempts(attempt_id),
  FOREIGN KEY (route_resolution_id) REFERENCES route_resolutions(route_resolution_id)
  -- NOTE: deliberately NO evidence_trust_tier column (two-ledger wall): an
  -- operational event is never strict-P3 evidence. There is NO evidence_receipts
  -- table in this store; evidence is the SEPARATE receipt inventory, linked only
  -- by shared ids.
);
