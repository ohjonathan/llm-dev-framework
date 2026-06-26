-- run-state.triggers.sql — v2 Wave 1 (C1) runtime enforcement triggers.
--
-- WAVE-1 ENGINE LAYER (NOT a W0-L1 contract artifact). The frozen declarative
-- contract `manifest/run-state.ddl.sql` deliberately ships the structural
-- invariants (FK spine, STRICT typing, write-once/append-only declared via
-- PK/UNIQUE/CHECK) but explicitly DEFERS the live BEFORE UPDATE/DELETE
-- immutability triggers and the CAS sequence allocation to Wave 1 (DDL header
-- lines 10-14; L1 spec §4, §6). This file supplies exactly those triggers.
--
-- It is applied by `scripts/_lib/run_state_store.py` AFTER the frozen DDL has
-- created the tables. It adds NO table, alters NO existing CREATE TABLE column
-- definition, and adds NO column. It only installs TRIGGERS — the runtime
-- backstop that turns the declared write-once / append-only invariants into
-- live, tamper-evident RAISE(ABORT) on any mutation.
--
-- The CAS monotonic-sequence allocation (sequence == runs.next_sequence at
-- insert; gap-free) and the JSON-text-blob scan (Gate 3) are enforced in the
-- engine (run_state_store.py) where the canonical preimage / secret scanner
-- live; the triggers here are the immutability half of Gates 1 and 2.

-- ---------------------------------------------------------------------------
-- GATE 1 — route_resolutions immutability (write-once, content-addressed).
-- A route_resolution is the immutable, content-addressed record of the single
-- route selected for one attempt. Once written its bytes are pinned by the
-- PRIMARY KEY (route_resolution_sha256); a live UPDATE or DELETE must be
-- blocked so the content address can never drift from the stored row.
-- ---------------------------------------------------------------------------
CREATE TRIGGER IF NOT EXISTS route_resolutions_no_update
BEFORE UPDATE ON route_resolutions
BEGIN
  SELECT RAISE(ABORT,
    'route_resolutions is write-once: UPDATE forbidden (immutable content-addressed record)');
END;

CREATE TRIGGER IF NOT EXISTS route_resolutions_no_delete
BEFORE DELETE ON route_resolutions
BEGIN
  SELECT RAISE(ABORT,
    'route_resolutions is write-once: DELETE forbidden (immutable content-addressed record)');
END;

-- ---------------------------------------------------------------------------
-- GATE 2 — run_event_log append-only (immutable recorded events).
-- The operational ledger is append-only: a recorded event is permanent. Any
-- UPDATE or DELETE of an already-recorded row is blocked so the ordered ledger
-- cannot be rewritten or truncated after the fact. (The CAS monotonic
-- sequence allocation on INSERT is enforced engine-side; see run_state_store.)
-- ---------------------------------------------------------------------------
CREATE TRIGGER IF NOT EXISTS run_event_log_no_update
BEFORE UPDATE ON run_event_log
BEGIN
  SELECT RAISE(ABORT,
    'run_event_log is append-only: UPDATE forbidden (recorded events are immutable)');
END;

CREATE TRIGGER IF NOT EXISTS run_event_log_no_delete
BEFORE DELETE ON run_event_log
BEGIN
  SELECT RAISE(ABORT,
    'run_event_log is append-only: DELETE forbidden (recorded events are immutable)');
END;

-- ---------------------------------------------------------------------------
-- Spine immutability backstop — attempts are create-once and terminal; the
-- run-level setup-state row (runs) is pinned once initialized. These mirror the
-- write-once intent of the DDL (no `retrying` state, no attempt reuse). The
-- monotonic next_sequence column on `runs` is the ONE field the engine must
-- advance per append, so `runs` permits UPDATE; attempts/dispatches do not.
-- ---------------------------------------------------------------------------
CREATE TRIGGER IF NOT EXISTS attempts_no_delete
BEFORE DELETE ON attempts
BEGIN
  SELECT RAISE(ABORT,
    'attempts is create-once: DELETE forbidden (every submission is a terminal attempt)');
END;
