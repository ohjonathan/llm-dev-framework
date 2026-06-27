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
--
-- GLM-004 — the header above claims "attempts/dispatches do not [permit
-- UPDATE]," but round-1 shipped ONLY attempts_no_delete, so a direct SQL
-- `UPDATE attempts SET terminal_status='succeeded' WHERE ...` mutated a
-- terminal attempt after the fact (the runtime did not match the claim). The
-- matching BEFORE UPDATE triggers on attempts AND the BEFORE UPDATE/DELETE
-- triggers on dispatches are added below so the runtime now enforces exactly
-- what the header promises: attempts and dispatches are create-once and
-- immutable; only `runs.next_sequence` is mutable (no trigger blocks it).
-- ---------------------------------------------------------------------------
CREATE TRIGGER IF NOT EXISTS attempts_no_delete
BEFORE DELETE ON attempts
BEGIN
  SELECT RAISE(ABORT,
    'attempts is create-once: DELETE forbidden (every submission is a terminal attempt)');
END;

CREATE TRIGGER IF NOT EXISTS attempts_no_update
BEFORE UPDATE ON attempts
BEGIN
  SELECT RAISE(ABORT,
    'attempts is create-once: UPDATE forbidden (a terminal attempt is immutable; a retry mints a NEW attempt_id)');
END;

CREATE TRIGGER IF NOT EXISTS dispatches_no_update
BEFORE UPDATE ON dispatches
BEGIN
  SELECT RAISE(ABORT,
    'dispatches is create-once: UPDATE forbidden (a logged dispatch intent is immutable)');
END;

CREATE TRIGGER IF NOT EXISTS dispatches_no_delete
BEFORE DELETE ON dispatches
BEGIN
  SELECT RAISE(ABORT,
    'dispatches is create-once: DELETE forbidden (a logged dispatch intent is permanent)');
END;

-- ---------------------------------------------------------------------------
-- codex#4 + codex round-3 (defense-in-depth) — JSON-text-blob tier-key backstop
-- at the SQL layer, now NESTED-KEY aware. The primary Gate-3 scan (embedded
-- evidence_trust_tier / strict-P3 / trust_tier key at ANY depth, obfuscation-
-- normalized + secret scan) runs in the engine, where the canonical normalizer
-- and the secret scanner live; the engine's connection is now held in a CLOSURE
-- (genuinely UNREACHABLE — no store._conn), so the engine layer is the sole
-- write path. These BEFORE INSERT triggers are the DB-LAYER backstop.
--
-- Round-1/2 used json_extract($.evidence_trust_tier), which only saw the TOP
-- LEVEL: a NESTED `{"meta":{"evidenceTrustTier":...}}` slipped past it. codex
-- round-3 reached the (then-private) connection and persisted exactly such a
-- nested/obfuscated blob. To close the DB-layer half, we now walk the ENTIRE
-- key tree with json_tree() and RAISE if ANY key, after a (SQL-limited)
-- normalization, matches a forbidden token. SQL has no NFKC fold, but we strip
-- '_'/'-'/'.'/' ' and lowercase so the canonical snake_case AND the camelCase
-- nested forms codex used (`evidenceTrustTier`, `evidence_trust_tier`,
-- `evidence trust tier`, `evidence.trust.tier`, `strict_p3_core`, `trustTier`)
-- all collapse to a skeleton we substring-match. The engine's normalized
-- recursive scan remains the PRIMARY (it also catches full-width / zero-width /
-- NFKC variants SQL cannot); this trigger is the nested-key backstop.
-- (content-addressing still cannot be computed in SQL — sha256 lives only in
-- the engine, now the sole reachable write path.)
--
-- Normalization helper (inline): lower(replace(replace(replace(replace(k,
-- '_',''),'-',''),'.',''),' ','')) collapses underscores/dashes/dots/spaces and
-- lowercases. Forbidden skeletons: 'evidencetrusttier', 'strictp3', 'trusttier'
-- (the same tokens the engine's _FORBIDDEN_KEY_SUBSTRINGS uses).
-- ---------------------------------------------------------------------------
CREATE TRIGGER IF NOT EXISTS route_resolutions_blob_no_tier
BEFORE INSERT ON route_resolutions
WHEN (NEW.execution_policy IS NOT NULL AND json_valid(NEW.execution_policy)
      AND EXISTS (
        SELECT 1 FROM json_tree(NEW.execution_policy)
        WHERE json_tree.key IS NOT NULL
          AND (
            instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'evidencetrusttier') > 0
            OR instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'strictp3') > 0
            OR instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'trusttier') > 0
          )))
   OR (NEW.capability_record_ref IS NOT NULL AND json_valid(NEW.capability_record_ref)
       AND EXISTS (
        SELECT 1 FROM json_tree(NEW.capability_record_ref)
        WHERE json_tree.key IS NOT NULL
          AND (
            instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'evidencetrusttier') > 0
            OR instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'strictp3') > 0
            OR instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'trusttier') > 0
          )))
BEGIN
  SELECT RAISE(ABORT,
    'two-ledger wall: route_resolution JSON blob must not embed a trust-tier / strict-P3 key at ANY depth (run-state carries no trust tier)');
END;

CREATE TRIGGER IF NOT EXISTS run_event_log_blob_no_tier
BEFORE INSERT ON run_event_log
WHEN NEW.operator_decision IS NOT NULL AND json_valid(NEW.operator_decision)
     AND EXISTS (
        SELECT 1 FROM json_tree(NEW.operator_decision)
        WHERE json_tree.key IS NOT NULL
          AND (
            instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'evidencetrusttier') > 0
            OR instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'strictp3') > 0
            OR instr(lower(replace(replace(replace(replace(json_tree.key,'_',''),'-',''),'.',''),' ','')), 'trusttier') > 0
          ))
BEGIN
  SELECT RAISE(ABORT,
    'two-ledger wall: operator_decision JSON blob must not embed a trust-tier / strict-P3 key at ANY depth (run-state carries no trust tier)');
END;

-- ---------------------------------------------------------------------------
-- B-r2-1 (DB backstop) — blob JSON must be a JSON OBJECT (not a JSON string
-- scalar / number / array). The engine now json.loads a string-form blob and
-- stores the canonical OBJECT, but this BEFORE INSERT trigger is the DB-layer
-- wall so even a RAW-SQL string-blob insert via the internal _conn is caught:
-- a JSON string scalar ("...") has json_type='text', past which json_extract
-- of an object path returns NULL (the tier backstop above is blind to it). We
-- reject any non-'object' json_type so the string-scalar tier-smuggle path
-- (B-r2-1) cannot land a row at the SQL layer either. (length(blob) > 0 NOT
-- NULL columns: execution_policy is NOT NULL; the others are nullable, so the
-- WHEN guards on IS NOT NULL.)
-- ---------------------------------------------------------------------------
CREATE TRIGGER IF NOT EXISTS route_resolutions_blob_object_only
BEFORE INSERT ON route_resolutions
WHEN (NEW.execution_policy IS NOT NULL
      AND json_type(NEW.execution_policy) != 'object')
   OR (NEW.capability_record_ref IS NOT NULL
       AND json_type(NEW.capability_record_ref) != 'object')
BEGIN
  SELECT RAISE(ABORT,
    'two-ledger wall: route_resolution JSON blob must be a JSON object (a JSON string scalar / number / array can smuggle an embedded tier key past json_extract)');
END;

CREATE TRIGGER IF NOT EXISTS run_event_log_blob_object_only
BEFORE INSERT ON run_event_log
WHEN NEW.operator_decision IS NOT NULL
     AND json_type(NEW.operator_decision) != 'object'
BEGIN
  SELECT RAISE(ABORT,
    'two-ledger wall: operator_decision JSON blob must be a JSON object (a JSON string scalar / number / array can smuggle an embedded tier key past json_extract)');
END;

-- ---------------------------------------------------------------------------
-- B-r2-2 (DB backstop) — CAS monotonic-sequence allocation at the SQL layer.
-- The Python engine's CAS check (sequence == runs.next_sequence) lives only in
-- append_event(); a raw-SQL `INSERT INTO run_event_log ...` via the internal
-- _conn could insert a GAP or a non-monotonic sequence, bypassing it. This
-- BEFORE INSERT trigger makes the CAS predicate a DB-LAYER invariant:
--
--   * the inserted NEW.sequence MUST equal the run's current next_sequence
--     (RAISE(ABORT) on a gap / out-of-order / unknown-run insert), AND
--   * the run's next_sequence is advanced by exactly +1 in the SAME trigger.
--
-- The trigger is the SINGLE authority for advancing next_sequence — the engine
-- no longer issues its own `UPDATE runs SET next_sequence = next_sequence + 1`
-- (that would double-advance). So the gated method and a raw insert MUST both
-- satisfy CAS through the same wall, and a raw gap insert is REJECTED.
--
-- Error-message token `CAS sequence` is matched by the engine
-- (_is_sequence_cas_abort) so a concurrent appender that loses the CAS at the
-- DB layer surfaces as CASViolation (consistent with the PK-collision mapping).
-- A first append to an unknown run_id (next_sequence NULL) is also rejected.
-- ---------------------------------------------------------------------------
CREATE TRIGGER IF NOT EXISTS run_event_log_cas_sequence
BEFORE INSERT ON run_event_log
BEGIN
  SELECT CASE
    WHEN (SELECT next_sequence FROM runs WHERE run_id = NEW.run_id) IS NULL
      THEN RAISE(ABORT,
        'CAS sequence: unknown run_id for run_event_log insert (init_run first)')
    WHEN NEW.sequence != (SELECT next_sequence FROM runs WHERE run_id = NEW.run_id)
      THEN RAISE(ABORT,
        'CAS sequence: run_event_log.sequence must equal runs.next_sequence (append-only sequence must be gap-free and monotonic)')
  END;
  UPDATE runs SET next_sequence = next_sequence + 1 WHERE run_id = NEW.run_id;
END;
