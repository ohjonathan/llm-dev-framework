"""run_state_store.py — v2 Wave 1 (C1) run-state SQLite engine.

WHAT THIS IS
------------
The Wave-1 runtime engine for the L1 durable run-state store. It opens (or
creates) the SQLite store from the FROZEN declarative DDL
(`manifest/run-state.ddl.sql`), installs the runtime immutability triggers
(`manifest/run-state.triggers.sql`), and implements the compare-and-swap
append plus the three write-time enforcement gates the DDL header explicitly
DEFERS to Wave 1 (DDL header lines 10-37; L1 spec §4, §4.1, §6, §7).

It changes NO frozen contract shape: it does not author or alter any
CREATE TABLE column, and it adds no column. It ADDS the runtime enforcement
layer on top of the frozen structural invariants.

THE THREE ENFORCEMENT GATES
---------------------------
Gate 1 (route_resolution immutability + content-address):
  * SQL: BEFORE UPDATE / BEFORE DELETE triggers on route_resolutions RAISE.
  * Engine: every route_resolution insert recomputes route_resolution_sha256
    from the RFC-8785 (JCS) canonical preimage of the record with the hash
    field EXCLUDED (L1 spec §4.1) and REJECTS a content<->hash mismatch.

Gate 2 (run_event_log append-only + CAS sequence + event-type matrix):
  * SQL: BEFORE UPDATE / BEFORE DELETE triggers on run_event_log RAISE.
  * Engine: every event insert is validated against the schema's event-type
    required-field matrix (L1 spec §3.1) AND the CAS monotonic sequence
    (sequence == runs.next_sequence at insert; gap-free, strictly +1).

Gate 3 (JSON-text-blob scan):
  * Engine: before persisting, the JSON-text blobs
    (route_resolutions.execution_policy, route_resolutions.capability_record_ref,
    run_event_log.operator_decision) are parsed and REJECTED if they embed an
    evidence_trust_tier / strict-P3 key, and the same payload is run through the
    framework secret scanner (scripts/_lib/route_redaction, READ-ONLY import).

STDLIB ONLY (sqlite3, json, hashlib, re, os). Minimum SQLite 3.37 (STRICT
tables). The only non-stdlib import is the framework's own route_redaction
secret scanner, imported READ-ONLY (never mutated).

READ-ONLY SHADOW-EMITTER (SC-6): this module is schema/projection only. It does
NOT import any fsm/scheduler/executor, ships NO wire protocol, and has NO
execution loop. `shadow_projection()` is a pure read-only projection helper
(schema mirror of run-state.schema.yaml `shadow_emitter_event`) with no write
path of any kind.
"""

import hashlib
import json
import os
import sqlite3

# READ-ONLY import of the framework secret scanner. We import the scanner
# functions and call them; we never modify route_redaction.
from route_redaction import scan_text_for_secrets, validate_structured_redaction


# --------------------------------------------------------------------------
# Locations of the frozen contract artifacts (resolved relative to this file:
# scripts/_lib/run_state_store.py -> repo root -> manifest/...).
# --------------------------------------------------------------------------
_LIB_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(os.path.dirname(_LIB_DIR))
DDL_PATH = os.path.join(_REPO_ROOT, "manifest", "run-state.ddl.sql")
TRIGGERS_PATH = os.path.join(_REPO_ROOT, "manifest", "run-state.triggers.sql")

MIN_SQLITE = (3, 37, 0)

# --------------------------------------------------------------------------
# Forbidden keys (Gate 3): the two-ledger wall. No run-state JSON blob may
# carry an evidence trust-tier / strict-P3 promotion key — operational state is
# never strict-P3 evidence (L1 spec §3, §7; run-state.schema.yaml header).
# Matched case-insensitively against normalized keys (dashes -> underscores) so
# `evidence-trust-tier`, `strict-p3`, `strict_p3_core` etc. are all caught.
# --------------------------------------------------------------------------
_FORBIDDEN_KEY_SUBSTRINGS = (
    "evidence_trust_tier",
    "strict_p3",
    "trust_tier",
)


class RunStateError(Exception):
    """Base class for run-state enforcement rejections (fail-closed)."""


class ContentAddressMismatch(RunStateError):
    """Gate 1: route_resolution_sha256 != computed canonical preimage hash."""


class CASViolation(RunStateError):
    """Gate 2: append-only / monotonic-sequence compare-and-swap failure."""


class EventMatrixViolation(RunStateError):
    """Gate 2: event missing a field its event_type requires (§3.1 matrix)."""


class BlobWallViolation(RunStateError):
    """Gate 3: a JSON blob embedded a forbidden tier/strict-P3 key."""


class SecretInStateError(RunStateError):
    """Gate 3: a JSON blob carried a raw secret-shaped value."""


class SqliteTooOldError(RunStateError):
    """The host sqlite3 predates STRICT-table support (3.37)."""


# ==========================================================================
# §4.1 — route_resolution_sha256 canonical preimage (RFC-8785 / JCS).
# ==========================================================================

# Every route_resolution property EXCEPT route_resolution_sha256 itself.
# An absent OPTIONAL field is OMITTED from the preimage (never serialized as
# null). The hash field is always excluded (a hash cannot include itself).
_PREIMAGE_EXCLUDED = frozenset({"route_resolution_sha256"})


def canonical_preimage_bytes(resolution):
    """Return the RFC-8785 (JCS) canonical UTF-8 preimage bytes for a
    route_resolution dict, with route_resolution_sha256 EXCLUDED (L1 spec §4.1).

    JCS rules applied (the subset the route_resolution schema exercises):
      * object keys sorted lexicographically by Unicode code point at EVERY
        level (nested execution_policy / capability_record_ref included);
      * no insignificant whitespace (no space after ':' or ',');
      * UTF-8 bytes, NO trailing newline, no BOM.
    All route_resolution scalar values are strings / fixed enum strings, so JCS
    number canonicalization is not exercised; json.dumps with sort_keys and the
    compact (',', ':') separators and ensure_ascii=False is JCS-equivalent for
    this value space. Absent optional fields are dropped by the caller building
    `resolution` (they simply do not appear as keys).
    """
    if not isinstance(resolution, dict):
        raise ContentAddressMismatch(
            "route_resolution must be an object to content-address")
    preimage_obj = {
        k: v for k, v in resolution.items() if k not in _PREIMAGE_EXCLUDED
    }
    # sort_keys=True sorts recursively at every object level (JCS lexicographic
    # by code point for ASCII keys, which all run-state keys are). Compact
    # separators remove insignificant whitespace. ensure_ascii=False keeps the
    # UTF-8 bytes canonical (no \uXXXX escaping of non-ASCII).
    text = json.dumps(
        preimage_obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return text.encode("utf-8")


def compute_route_resolution_sha256(resolution):
    """Return 'sha256:' + lowercase-hex SHA-256 of the §4.1 canonical preimage
    (the content address for a route_resolution)."""
    digest = hashlib.sha256(canonical_preimage_bytes(resolution)).hexdigest()
    return "sha256:" + digest


# ==========================================================================
# Gate 3 — JSON-text-blob scan (forbidden keys + secret scan).
# ==========================================================================

def _normalize_key(key):
    return key.strip().lower().replace("-", "_") if isinstance(key, str) else ""


def _scan_blob_keys(value, where):
    """Recursively reject any forbidden tier/strict-P3 key anywhere in a parsed
    JSON blob (Gate 3, two-ledger wall)."""
    if isinstance(value, dict):
        for key, child in value.items():
            norm = _normalize_key(key)
            for bad in _FORBIDDEN_KEY_SUBSTRINGS:
                if bad in norm:
                    raise BlobWallViolation(
                        f"forbidden key {key!r} in {where}: run-state JSON blobs "
                        f"must not carry an evidence trust-tier / strict-P3 key "
                        f"(two-ledger wall)")
            _scan_blob_keys(child, where)
    elif isinstance(value, list):
        for item in value:
            _scan_blob_keys(item, where)


def scan_json_blob(blob, where):
    """Gate 3 backstop for one JSON-text blob value (already a python object).

    1. Reject any embedded evidence_trust_tier / strict-P3 key (wall).
    2. Reject any raw secret-shaped value via the framework scanner.

    Raises BlobWallViolation / SecretInStateError; returns None when clean.
    """
    if blob is None:
        return
    _scan_blob_keys(blob, where)
    # Structured secret scan over the parsed object (catches secret-named keys
    # with unredacted values), plus a serialized-bytes scan (catches secrets
    # smuggled into free-text values like a rationale string).
    problems = list(validate_structured_redaction(blob, where))
    serialized = json.dumps(blob, sort_keys=True, ensure_ascii=False)
    problems.extend(scan_text_for_secrets(serialized, where))
    if problems:
        raise SecretInStateError(
            f"secret-shaped content in {where}: " + "; ".join(problems))


# ==========================================================================
# §3.1 — event-type required-field matrix (Gate 2 engine half).
# ==========================================================================

# event_type -> tuple of additionally-required (non-null) columns. Mirrors the
# run-state.schema.yaml `run_event` allOf and the DDL CHECK constraints exactly.
_EVENT_REQUIRED_FIELDS = {
    "route_resolved": ("dispatch_id", "attempt_id", "route_resolution_id"),
    "attempt_started": ("dispatch_id", "attempt_id"),
    "attempt_submitted": ("dispatch_id", "attempt_id"),
    "attempt_succeeded": ("dispatch_id", "attempt_id"),
    "attempt_failed": ("dispatch_id", "attempt_id"),
    "dispatch_created": ("dispatch_id",),
    "operator_decision": ("operator_decision",),
}

_EVENT_TYPES = frozenset({
    "run_created", "run_setup_recorded", "dispatch_created", "attempt_started",
    "route_resolved", "attempt_submitted", "attempt_succeeded", "attempt_failed",
    "retry_scheduled", "fallback_selected", "paused", "resumed", "cancelled",
    "operator_decision", "run_completed", "run_aborted",
})


def _validate_event_matrix(event):
    """Reject an event missing a field its event_type requires (§3.1)."""
    etype = event.get("event_type")
    if etype not in _EVENT_TYPES:
        raise EventMatrixViolation(f"unknown event_type {etype!r}")
    for field in _EVENT_REQUIRED_FIELDS.get(etype, ()):
        val = event.get(field)
        if val is None or (isinstance(val, str) and val == ""):
            raise EventMatrixViolation(
                f"event_type {etype!r} requires field {field!r} "
                f"(event-type required-field matrix, L1 spec §3.1)")


# ==========================================================================
# The store engine.
# ==========================================================================

class RunStateStore:
    """A live run-state store: frozen DDL + Wave-1 triggers + the three gates.

    API surface
    -----------
        RunStateStore(path=":memory:")          open/create the store
        .init_run(run_id, initialized_at, **setup)   create a run (next_seq=0)
        .add_dispatch(dispatch_id, run_id, created_at, intent=None)
        .add_attempt(attempt_id, dispatch_id, run_id, created_at, terminal_status=None)
        .put_route_resolution(resolution: dict) -> route_resolution_sha256
                                                Gate 1 (content-address) + Gate 3
        .append_event(event: dict, expected_prior_sequence=None) -> sequence
                                                Gate 2 (CAS + matrix) + Gate 3
        .shadow_projection(run_id) -> list      READ-ONLY observability mirror
        .close()
    Use as a context manager (`with RunStateStore(path) as s:`).
    """

    def __init__(self, path=":memory:", _ddl_path=None, _triggers_path=None):
        self._assert_sqlite_new_enough()
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self._apply_sql_file(_ddl_path or DDL_PATH)
        self._apply_sql_file(_triggers_path or TRIGGERS_PATH)
        self.conn.commit()

    # ---- lifecycle ------------------------------------------------------
    @staticmethod
    def _assert_sqlite_new_enough():
        ver = tuple(int(p) for p in sqlite3.sqlite_version.split("."))
        if ver < MIN_SQLITE:
            raise SqliteTooOldError(
                f"sqlite {sqlite3.sqlite_version} < 3.37; STRICT tables "
                f"(and this run-state DDL) require >= 3.37")

    def _apply_sql_file(self, sql_path):
        with open(sql_path, "r", encoding="utf-8") as f:
            self.conn.executescript(f.read())

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    # ---- runs / dispatches / attempts (spine) ---------------------------
    def init_run(self, run_id, initialized_at, route_profile_id=None,
                 plan_digest=None, policy_digest=None,
                 catalog_snapshot_hash=None):
        """Create a run row (top of the FK spine, next_sequence=0)."""
        self.conn.execute(
            "INSERT INTO runs (run_id, schema_version, initialized_at, "
            "route_profile_id, plan_digest, policy_digest, "
            "catalog_snapshot_hash, next_sequence) "
            "VALUES (?, 1, ?, ?, ?, ?, ?, 0)",
            (run_id, initialized_at, route_profile_id, plan_digest,
             policy_digest, catalog_snapshot_hash),
        )
        self.conn.commit()

    def add_dispatch(self, dispatch_id, run_id, created_at, intent=None):
        self.conn.execute(
            "INSERT INTO dispatches (dispatch_id, run_id, created_at, intent) "
            "VALUES (?, ?, ?, ?)",
            (dispatch_id, run_id, created_at, intent),
        )
        self.conn.commit()

    def add_attempt(self, attempt_id, dispatch_id, run_id, created_at,
                    terminal_status=None):
        self.conn.execute(
            "INSERT INTO attempts (attempt_id, dispatch_id, run_id, "
            "created_at, terminal_status) VALUES (?, ?, ?, ?, ?)",
            (attempt_id, dispatch_id, run_id, created_at, terminal_status),
        )
        self.conn.commit()

    # ---- Gate 1: route_resolution write (content-address + Gate 3 scan) -
    def put_route_resolution(self, resolution):
        """Insert an immutable, content-addressed route_resolution.

        Gate 1: route_resolution_sha256 MUST equal the §4.1 canonical-preimage
        hash of the record (hash field excluded). A content<->hash mismatch is
        REJECTED before persist.
        Gate 3: execution_policy / capability_record_ref JSON blobs are scanned
        for forbidden tier keys + raw secrets.
        """
        if not isinstance(resolution, dict):
            raise ContentAddressMismatch("resolution must be a dict")

        # Gate 3 — scan the JSON-text blobs BEFORE persist.
        scan_json_blob(resolution.get("execution_policy"),
                       "route_resolution.execution_policy")
        if resolution.get("capability_record_ref") is not None:
            scan_json_blob(resolution.get("capability_record_ref"),
                           "route_resolution.capability_record_ref")

        # Gate 1 — content-address check: recompute and compare.
        claimed = resolution.get("route_resolution_sha256")
        computed = compute_route_resolution_sha256(resolution)
        if claimed is None:
            raise ContentAddressMismatch(
                "route_resolution_sha256 is required (content address)")
        if claimed != computed:
            raise ContentAddressMismatch(
                f"route_resolution_sha256 mismatch: claimed {claimed} != "
                f"computed {computed} (canonical preimage, L1 spec §4.1)")

        # The JSON-text blob columns are stored as canonical JSON text.
        exec_policy_text = json.dumps(
            resolution["execution_policy"], sort_keys=True,
            separators=(",", ":"), ensure_ascii=False)
        cap_ref = resolution.get("capability_record_ref")
        cap_ref_text = (
            json.dumps(cap_ref, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False)
            if cap_ref is not None else None)

        self.conn.execute(
            "INSERT INTO route_resolutions ("
            "route_resolution_sha256, route_resolution_id, run_id, dispatch_id, "
            "attempt_id, plan_digest, policy_digest, catalog_snapshot_hash, "
            "resolver_version, requested_model_id, selected_catalog_model_id, "
            "provider_returned_model_id, execution_policy, capability_record_ref"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                computed,
                resolution["route_resolution_id"],
                resolution["run_id"],
                resolution["dispatch_id"],
                resolution["attempt_id"],
                resolution["plan_digest"],
                resolution["policy_digest"],
                resolution["catalog_snapshot_hash"],
                resolution["resolver_version"],
                resolution["requested_model_id"],
                resolution["selected_catalog_model_id"],
                resolution["provider_returned_model_id"],
                exec_policy_text,
                cap_ref_text,
            ),
        )
        self.conn.commit()
        return computed

    # ---- Gate 2: run_event_log append (CAS + matrix + Gate 3 scan) ------
    def append_event(self, event, expected_prior_sequence=None):
        """Append one operational event under the CAS predicate.

        Gate 2:
          * event-type required-field matrix (§3.1) validated before persist;
          * CAS monotonic sequence: the claimed sequence MUST equal the run's
            current next_sequence (gap-free). For the first append this is 0
            (expected_prior absent); for a subsequent append it must be
            expected_prior_sequence + 1. next_sequence is advanced atomically.
        Gate 3: the operator_decision JSON blob is scanned for forbidden tier
        keys + raw secrets.

        Returns the persisted sequence.
        """
        _validate_event_matrix(event)

        # Gate 3 — scan operator_decision blob before persist.
        if event.get("operator_decision") is not None:
            scan_json_blob(event.get("operator_decision"),
                           "run_event.operator_decision")

        run_id = event["run_id"]
        # CAS read: the authoritative next_sequence for this run.
        row = self.conn.execute(
            "SELECT next_sequence FROM runs WHERE run_id = ?", (run_id,)
        ).fetchone()
        if row is None:
            raise CASViolation(f"unknown run_id {run_id!r}; init_run first")
        next_seq = row["next_sequence"]

        claimed_seq = event.get("sequence")
        if claimed_seq is None:
            claimed_seq = next_seq  # convenience: claim the head when omitted.

        # CAS predicate: the claimed sequence must be exactly the head.
        if claimed_seq != next_seq:
            raise CASViolation(
                f"CAS sequence mismatch for run {run_id!r}: claimed "
                f"{claimed_seq}, store head is {next_seq} "
                f"(append-only sequence must be gap-free and monotonic)")

        # expected_prior assertion (compare-and-swap on the last seq).
        if next_seq == 0:
            if expected_prior_sequence is not None:
                raise CASViolation(
                    "first append (empty log) must carry no expected_prior "
                    "sequence (kind=absent, new_sequence=0)")
        else:
            if expected_prior_sequence is None:
                raise CASViolation(
                    f"append to non-empty log for run {run_id!r} must assert "
                    f"expected_prior_sequence (the last sequence to extend)")
            if expected_prior_sequence != next_seq - 1:
                raise CASViolation(
                    f"expected_prior_sequence {expected_prior_sequence} does "
                    f"not extend store head {next_seq} (must be {next_seq - 1})")

        # Persist event + advance next_sequence atomically. STRICT typing on
        # `sequence` is enforced by the DDL; INTEGER cast is just hygiene.
        try:
            self.conn.execute("BEGIN")
            self.conn.execute(
                "INSERT INTO run_event_log ("
                "run_id, sequence, event_type, occurred_at, dispatch_id, "
                "attempt_id, route_resolution_id, reason, operator_decision"
                ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    run_id,
                    int(claimed_seq),
                    event["event_type"],
                    event["occurred_at"],
                    event.get("dispatch_id"),
                    event.get("attempt_id"),
                    event.get("route_resolution_id"),
                    event.get("reason"),
                    (json.dumps(event["operator_decision"], sort_keys=True,
                                separators=(",", ":"), ensure_ascii=False)
                     if event.get("operator_decision") is not None else None),
                ),
            )
            self.conn.execute(
                "UPDATE runs SET next_sequence = next_sequence + 1 "
                "WHERE run_id = ?", (run_id,))
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        return int(claimed_seq)

    # ---- read-only helpers ---------------------------------------------
    def events(self, run_id):
        """Read the append-only event ledger for a run (ordered)."""
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM run_event_log WHERE run_id = ? ORDER BY sequence",
            (run_id,))]

    def shadow_projection(self, run_id):
        """READ-ONLY shadow-emitter projection (SC-6).

        A pure projection of the operational events into the
        `shadow_emitter_event` field shape (run-state.schema.yaml). It has NO
        write path: it only SELECTs and returns dicts. There is no scheduler,
        no executor, no fsm, no wire protocol here — observability only.
        """
        projection = []
        for r in self.conn.execute(
            "SELECT run_id, sequence, event_type, occurred_at, dispatch_id, "
            "attempt_id, route_resolution_id FROM run_event_log "
            "WHERE run_id = ? ORDER BY sequence", (run_id,)):
            item = {
                "run_id": r["run_id"],
                "sequence": r["sequence"],
                "event_type": r["event_type"],
                "emitted_at": r["occurred_at"],
            }
            for opt in ("dispatch_id", "attempt_id", "route_resolution_id"):
                if r[opt] is not None:
                    item[opt] = r[opt]
            projection.append(item)
        return projection
