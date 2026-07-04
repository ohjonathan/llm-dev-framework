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
import re
import sqlite3
import unicodedata

# READ-ONLY import of the framework secret scanner. We import the scanner
# functions and call them; we never modify route_redaction.
from route_redaction import scan_text_for_secrets, validate_structured_redaction

# V2-C3 (S1 §4.4) — the writer-side dispatch-chain spine rule. The rule (a
# chain-participating retry_scheduled / fallback_selected MUST carry
# dispatch_id + attempt_id) lives in the C3 retrieval module as the single
# source of truth; the producer write path (append_event) WIRES it so a
# spine-less chain event is rejected at the gate, not merely by a standalone
# helper a direct writer could skip (codex B1-1 / D.2 cat-3). This is a
# strictly NARROWER writer rule over the frozen matrix — no schema column, no
# event type, nothing loosened; the frozen contract is byte-unchanged. The
# import is safe from circular import: run_state_retrieval has NO top-level
# imports (the store is passed to it as a parameter), so it never imports back.
from run_state_retrieval import check_chain_event_spine, SpineRuleViolation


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
#
# codex#5 — the matcher normalizes a key to its alphanumeric skeleton (strip
# ALL non-alphanumerics incl. dashes/underscores/dots/spaces and zero-width /
# unicode separators, lowercase, NFKC-fold) BEFORE substring-matching the
# forbidden tokens. So camelCase / spaced / dotted / zero-width obfuscations
# (`evidenceTrustTier`, `trustTier`, `strictP3Core`, `evidence trust tier`,
# `evidence.trust.tier`, `evidence​trust​tier`) all reduce to the same
# skeleton as the canonical key and are caught. The forbidden tokens below are
# therefore stored in their own alphanumeric-skeleton form.
# --------------------------------------------------------------------------
_FORBIDDEN_KEY_SUBSTRINGS = (
    "evidencetrusttier",
    "strictp3",
    "trusttier",
)

# Match any character that is NOT an ASCII alphanumeric. After NFKC folding and
# lowercasing we strip every such character (dashes, underscores, dots, spaces,
# zero-width joiners/spaces, and any other unicode separator/format char) so an
# obfuscated key collapses to its bare alphanumeric skeleton.
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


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

# B2/B3 (codex#2 + GLM-002/003) — the §4.1 preimage is built from the EXPLICIT
# included-field allowlist, NOT by exclusion-of-one. §4.1 step 1 enumerates the
# canonical preimage as "every route_resolution PROPERTY except
# route_resolution_sha256": i.e. the schema's
# definitions.route_resolution.properties minus the hash field. The
# denormalized spine ids `run_id` / `dispatch_id` (DDL-only columns the engine
# carries for the composite FK) are NOT route_resolution schema properties, so
# they are NOT preimage fields — a verifier recomputing the hash from the
# canonical §4.1 field set must get the same bytes.
#
# Order here is irrelevant (json.dumps sort_keys re-sorts), but listed in §4.1
# order for readability. `capability_record_ref` is the only OPTIONAL field; it
# is OMITTED (key absent) when None — never serialized as `null`.
_PREIMAGE_REQUIRED_FIELDS = (
    "route_resolution_id",
    "attempt_id",
    "plan_digest",
    "policy_digest",
    "catalog_snapshot_hash",
    "resolver_version",
    "requested_model_id",
    "selected_catalog_model_id",
    "provider_returned_model_id",
    "execution_policy",
)
_PREIMAGE_OPTIONAL_FIELDS = (
    "capability_record_ref",
)
# The full §4.1 included-field set (allowlist for the preimage).
_PREIMAGE_FIELDS = frozenset(_PREIMAGE_REQUIRED_FIELDS + _PREIMAGE_OPTIONAL_FIELDS)

# Keys the engine accepts on a caller `resolution` dict but that are NOT §4.1
# preimage fields: the content-address hash itself, plus the two denormalized
# spine ids the engine persists for the composite FK. Any key outside
# (_PREIMAGE_FIELDS | _NON_PREIMAGE_CALLER_KEYS) is rejected before hashing so a
# forgetful/malicious caller cannot land a stored row whose PK != hash of the
# persisted canonical bytes (additionalProperties:false mirror).
_NON_PREIMAGE_CALLER_KEYS = frozenset({
    "route_resolution_sha256",
    "run_id",
    "dispatch_id",
})
_ALLOWED_CALLER_KEYS = _PREIMAGE_FIELDS | _NON_PREIMAGE_CALLER_KEYS


def _assert_no_extra_keys(resolution):
    """Reject any caller key outside the §4.1 field set + the engine's known
    denormalized spine ids / hash field (B2/B3 additionalProperties:false
    mirror). Prevents an extra non-contract key from being hashed (or silently
    dropped from the persisted row), which would break content-address
    round-trip (stored PK != hash-of-persisted-bytes)."""
    extra = set(resolution) - _ALLOWED_CALLER_KEYS
    if extra:
        raise ContentAddressMismatch(
            f"route_resolution carries non-contract key(s) {sorted(extra)!r}: "
            f"only §4.1 route_resolution properties (+ denormalized run_id/"
            f"dispatch_id) are permitted (additionalProperties:false)")


def canonical_preimage_bytes(resolution):
    """Return the RFC-8785 (JCS) canonical UTF-8 preimage bytes for a
    route_resolution dict, built from the EXPLICIT §4.1 included-field allowlist
    (L1 spec §4.1 step 1) — NOT by excluding the hash field from whatever the
    caller passed.

    §4.1 rules applied:
      * Included fields = the §4.1 list ONLY (`_PREIMAGE_FIELDS`). The
        content-address hash and the denormalized spine ids run_id/dispatch_id
        (DDL-only columns, not route_resolution schema properties) are EXCLUDED.
      * An absent OPTIONAL field (capability_record_ref) is OMITTED — its key
        does NOT appear; it is never serialized as `null`.
      * Any caller key outside the allowed set is REJECTED before hashing.
    JCS rules (the subset this value space exercises):
      * object keys sorted lexicographically by Unicode code point at EVERY
        level (nested execution_policy / capability_record_ref included);
      * no insignificant whitespace (no space after ':' or ',');
      * UTF-8 bytes, NO trailing newline, no BOM.
    All route_resolution scalar values are strings / fixed enum strings, so JCS
    number canonicalization is not exercised; json.dumps with sort_keys and the
    compact (',', ':') separators and ensure_ascii=False is JCS-equivalent for
    this value space.
    """
    if not isinstance(resolution, dict):
        raise ContentAddressMismatch(
            "route_resolution must be an object to content-address")
    # additionalProperties:false mirror — no rogue key may slip into the hash.
    _assert_no_extra_keys(resolution)
    # Build the preimage from the §4.1 allowlist ONLY. Required fields are taken
    # as-is; the OPTIONAL field is included ONLY when present and non-None
    # (absent optional => key omitted, never `null`).
    preimage_obj = {}
    for k in _PREIMAGE_REQUIRED_FIELDS:
        if k in resolution:
            preimage_obj[k] = resolution[k]
    for k in _PREIMAGE_OPTIONAL_FIELDS:
        v = resolution.get(k)
        if v is not None:
            preimage_obj[k] = v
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
    """Reduce a JSON key to its bare alphanumeric skeleton for forbidden-token
    matching (codex#5): NFKC-fold (so full-width / compatibility variants
    collapse), lowercase, then strip EVERY non-ASCII-alphanumeric character
    (dashes, underscores, dots, spaces, zero-width joiners/spaces, and any other
    unicode separator/format char). `evidence_trust_tier`, `evidenceTrustTier`,
    `evidence trust tier`, `evidence.trust.tier`, and the zero-width-spliced
    variant all reduce to `evidencetrusttier`."""
    if not isinstance(key, str):
        return ""
    folded = unicodedata.normalize("NFKC", key).lower()
    return _NON_ALNUM_RE.sub("", folded)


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


def coerce_blob_object(blob, where):
    """B-r2-1 — normalize a Gate-3 JSON-text blob field to a parsed JSON OBJECT
    BEFORE scanning/persisting, closing the JSON-encoded-STRING bypass.

    The bug: a caller could pass a blob field as a PRE-SERIALIZED JSON *string*
    (e.g. execution_policy='{"evidence_trust_tier":"strict-p3"}'). The engine
    then `json.dumps()`'d that string, producing a JSON *string scalar*
    ("\"{...}\"") in the column. The recursive key scan only walks parsed
    dict/list, so it never saw the smuggled key; and the SQL json_extract
    backstop returns NULL for object paths on a JSON string scalar — so the
    forbidden tier key slipped past BOTH walls and was stored.

    Fix: if a blob is given as a `str`, json.loads it FIRST and REQUIRE the
    result to be a JSON object (dict). A string that does not parse as JSON, or
    parses to a non-object (number / string / array / bool / null), is REJECTED
    — every run-state JSON-text blob field is an object per the schema. A blob
    already given as a dict is returned as-is. The returned OBJECT is what the
    caller then scans (scan_json_blob) and persists (canonical object JSON), so
    a JSON string scalar can never reach the column.
    """
    if blob is None:
        return None
    if isinstance(blob, str):
        try:
            parsed = json.loads(blob)
        except (ValueError, TypeError) as e:
            raise BlobWallViolation(
                f"{where} JSON-text blob string does not parse as JSON "
                f"({e}); run-state blob fields must be JSON objects") from e
        blob = parsed
    if not isinstance(blob, dict):
        raise BlobWallViolation(
            f"{where} JSON-text blob must be a JSON object, got "
            f"{type(blob).__name__}; a non-object blob (incl. a JSON string "
            f"scalar) cannot carry the contract's object shape and is rejected "
            f"(closes the JSON-encoded-string tier bypass)")
    return blob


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
# GLM-005 — map the run_event_log sequence PK race to CASViolation.
# ==========================================================================

def _is_sequence_pk_collision(exc):
    """True iff `exc` is the run_event_log (run_id, sequence) PRIMARY KEY /
    UNIQUE collision (the CAS race-loser path), as opposed to any other
    IntegrityError (a real FK/CHECK/NOT-NULL violation we must surface as-is).

    SQLite's message for the composite PK is
    `UNIQUE constraint failed: run_event_log.run_id, run_event_log.sequence`.
    We match on that table+column signature, not on a fragile exact string."""
    msg = str(exc).lower()
    return (
        "unique constraint failed" in msg
        and "run_event_log.run_id" in msg
        and "run_event_log.sequence" in msg
    )


def _is_sequence_cas_abort(exc):
    """True iff `exc` is the DB-layer CAS-sequence trigger ABORT (B-r2-2): the
    `run_event_log_cas_sequence` trigger RAISE(ABORT)s with a message beginning
    `CAS sequence: ...` when NEW.sequence != runs.next_sequence (a gap /
    out-of-order / race-lost insert). `RAISE(ABORT, msg)` surfaces as
    sqlite3.IntegrityError carrying that message verbatim, so we match on the
    stable `cas sequence:` token the trigger emits — distinguishing it from any
    OTHER IntegrityError (a genuine FK/CHECK violation we must surface as-is)."""
    return "cas sequence:" in str(exc).lower()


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
        .resolution_by_hash(sha256) -> dict|None READ-ONLY by-hash route_resolutions
                                                lookup (V2-C3 / S1 §4.4 step 1)
        .read_only_query(sql, params) -> list   READ-ONLY SELECT/PRAGMA surface
                                                (V2-C3 / S1 §4.4 step 1)
        .run_ids() -> list                      READ-ONLY committed run_id list
                                                (V2-C3 / S1 §4.5 cross-run set)
        .close()
    Use as a context manager (`with RunStateStore(path) as s:`).

    Durability (B1): `RunStateStore(path)` opens OR creates a real file store —
    re-opening an existing store preserves prior rows (the engine introspects
    sqlite_master and skips the frozen CREATE TABLE DDL when the tables already
    exist). `:memory:` is the ephemeral (non-durable) mode.

    UNREACHABLE connection AND no reachable write helper (codex round-3 +
    round-4 BLOCKER — converged finding): the raw sqlite3 connection is held in
    a CLOSURE, NOT as an instance attribute, AND there is NO instance-bound raw
    write helper (`_execute` / `_commit` / `_rollback`) a caller can reach.
    After construction `store.__dict__` contains NO `sqlite3.Connection` and NO
    bound write helper; `getattr(store, "_conn", None)`,
    `getattr(store, "conn", None)`, `getattr(store, "_execute", None)`,
    `getattr(store, "_commit", None)`, `getattr(store, "_rollback", None)` are
    all None. ALL writes therefore MUST route through the gated public methods
    below (init_run / add_dispatch / add_attempt / put_route_resolution /
    append_event), each of which performs its INSERT by calling the closured
    connection DIRECTLY inside the method body — with the gate logic inline —
    so there is no intermediate named write surface to reach.

    EVOLUTION OF THE SEAL:
      * round-1/2 shipped the connection as a private attribute (`_conn`):
        `store._conn.execute(...)` was reachable (REJECTED).
      * round-3 moved the connection into a closure but bound the raw write
        helpers `_execute`/`_commit`/`_rollback` onto the instance:
        `store._execute("INSERT ...")` was STILL a reachable raw-write path that
        bypassed the engine-layer Gate 1 (content-hash) / Gate 3 (blob scan)
        checks (codex round-4 BLOCKER).
      * round-4 (THIS pass) removes those bound write helpers entirely. The
        gated public methods are now CLOSURES defined in __init__ that capture
        `conn` directly; the only connection-derived instance surfaces are the
        gated methods themselves, the NARROW read-only accessor `_ro`, and
        `_close` (lifecycle). No standalone write helper is exposed under any
        name.

    HONEST RESIDUAL (Python cannot fully seal in-process state): a truly
    determined in-process caller can STILL reach the connection via deep
    introspection — e.g. walking a gated method's closure cells
    (`store.init_run.__func__` is not it; the bound methods are stored as
    instance attributes, so `vars(store)["init_run"].__closure__[i].cell_contents`
    or a `gc.get_referents(...)` traversal can recover the Connection). This
    sealing pass does NOT claim that is impossible. Its GOAL is narrower and
    achievable: remove every CASUAL / named reachable write handle (`_conn`,
    `conn`, `_execute`, `_commit`, `_rollback`) so the ONLY supported write path
    is the gated public API. Casual / named bypasses are closed; closure/gc
    introspection remains a residual that no pure-Python design can prevent.

    NARROW READ accessor (`_ro`): the legitimate internal/observability read
    path (and the Board-A fixture's introspection) needs SELECT/PRAGMA, not the
    writable connection. `_ro(sql, params=())` is a closure-bound, READ-ONLY
    cursor: it rejects any statement that is not a single SELECT / PRAGMA
    table_info / PRAGMA-style read, so it cannot be used to mutate. It returns
    sqlite3.Row rows. It is the ONLY connection-derived read surface exposed,
    and it has no write path.

    DB-LAYER backstops vs. ENGINE-LAYER enforcement (honest boundary). Several
    gates ALSO have a DB-layer trigger as defense-in-depth, but the engine layer
    is now the SOLE casual write path (no reachable raw connection / helper), so:
      * CAS sequence (B-r2-2): the `run_event_log_cas_sequence` BEFORE INSERT
        trigger is the SINGLE authority that advances `runs.next_sequence`.
      * Blob object-shape + tier (B-r2-1 + codex r3): BEFORE INSERT triggers
        reject a non-object JSON blob (`json_type != 'object'`) and now walk the
        FULL key tree (`json_tree`) to reject `evidence_trust_tier` /
        `strict_p3_core` / `trust_tier` and the camelCase `evidenceTrustTier`
        form at ANY depth — the engine's recursive normalized scan remains the
        primary, the trigger is the nested-key backstop.
      * route_resolution CONTENT-HASH: SQLite has NO sha256, so the content
        address is enforced ONLY in put_route_resolution(). With no named write
        handle there is no casual raw path around it.

    __slots__ — the class declares __slots__ so the ONLY instance attributes
    that can exist are `path` plus the gated-method / read / lifecycle closures
    bound in __init__. A caller cannot monkey-patch a fresh `_conn`/`_execute`
    onto the instance, and the slot set is the auditable, exhaustive list of
    every instance surface.
    """

    # __slots__ pins the EXACT instance surface: `path`, the gated write-method
    # closures, the narrow read accessor, and the lifecycle closer. There is no
    # `_conn` / `_execute` / `_commit` / `_rollback` slot — those names cannot be
    # set on an instance at all (AttributeError), so codex's exact attack
    # `store._execute("INSERT ...")` raises AttributeError because the name is
    # not a slot AND was never bound.
    #
    # V2-C3 (S1 §4.4 step 1) — SUPPORTED read-only accessors added below:
    # `resolution_by_hash`, `read_only_query`, and `run_ids`. These are the
    # public, documented read-only surface the run-state recovery/retrieval
    # slice consumes so it never depends on the PRIVATE `_ro` name (S1 §4.4
    # step 1; §11 anchor "a supported read-only accessor"). They are strictly
    # additive and read-only: each is a closure over the SELECT/PRAGMA-only
    # `_ro` primitive and holds no writable handle (no new write path).
    __slots__ = (
        "path",
        "init_run", "add_dispatch", "add_attempt",
        "put_route_resolution", "append_event",
        "events", "shadow_projection",
        "resolution_by_hash", "read_only_query", "run_ids",
        "_ro", "_close",
    )

    # The set of tables the frozen DDL creates. Used to decide whether an
    # existing file already holds the run-state schema (B1 durable reopen).
    # NOTE: a class attribute, NOT an instance slot — read-only constant.
    _DDL_TABLES = frozenset({
        "runs", "dispatches", "attempts", "route_resolutions", "run_event_log",
    })

    def __init__(self, path=":memory:", _ddl_path=None, _triggers_path=None):
        self._assert_sqlite_new_enough()
        self.path = path

        # codex round-3/4 (converged BLOCKER) — the raw connection is held in
        # this LOCAL variable and captured by the closures defined below; it is
        # NEVER stored as self._conn / self.conn / any instance attribute, and
        # there is NO bound _execute/_commit/_rollback helper either. The
        # closures (gated methods + _ro + _close) are the ONLY references to
        # `conn` that survive __init__, and only the gated methods can write —
        # each with its gate logic inline.
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")

        def _apply_sql_file(sql_path):
            with open(sql_path, "r", encoding="utf-8") as f:
                conn.executescript(f.read())

        def _schema_present():
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            existing = {r["name"] for r in rows}
            return self._DDL_TABLES.issubset(existing)

        # B1 (codex#1 + GLM-001) — durable reopen. The frozen DDL uses plain
        # `CREATE TABLE` (no IF NOT EXISTS) and may NOT be re-edited (frozen
        # contract). Re-running it on an existing store raises
        # `OperationalError: table runs already exists`, so the durable store
        # could only ever be CREATED, never re-opened (only `:memory:` worked).
        # Fix engine-side: introspect sqlite_master and apply the CREATE TABLE
        # DDL ONLY when the run-state tables are not already present. The
        # triggers file is idempotent (CREATE TRIGGER IF NOT EXISTS), so it is
        # always (re-)applied and a reopen restores the runtime immutability
        # backstops without disturbing prior rows.
        if not _schema_present():
            _apply_sql_file(_ddl_path or DDL_PATH)
        _apply_sql_file(_triggers_path or TRIGGERS_PATH)
        conn.commit()

        # ---- closure-local state + helpers ------------------------------
        # `state` is the ONLY mutable handle on whether the store is open; the
        # connection itself never escapes these closures. `_require_open`,
        # `_write`, `_commit`, `_rollback` are LOCAL functions (NOT bound onto
        # the instance) — they exist only as free variables of the gated method
        # closures below, so there is no named write surface on the instance.
        state = {"open": True}

        def _require_open():
            if not state["open"]:
                raise RunStateError("run-state store is closed")

        def _write(sql, params=()):
            # CLOSURE-LOCAL write primitive: reachable ONLY from inside the
            # gated method closures defined below. It is NEVER assigned to a
            # `self.` attribute, so `store._execute` / `store._write` do not
            # exist as reachable handles (codex round-4 seal).
            _require_open()
            return conn.execute(sql, params)

        def _commit():
            _require_open()
            conn.commit()

        def _rollback():
            if state["open"]:
                conn.rollback()

        def _ro(sql, params=()):
            """NARROW READ-ONLY accessor (the only connection-derived read
            surface exposed on the instance). Rejects anything that is not a
            read: only a single SELECT or PRAGMA table_info(...) is permitted,
            so it can never mutate. Returns a list of sqlite3.Row."""
            _require_open()
            stripped = sql.lstrip().rstrip(";").lstrip()
            head = stripped[:6].lower()
            is_select = head.startswith("select")
            is_table_info = stripped.lower().startswith("pragma table_info")
            if not (is_select or is_table_info):
                raise RunStateError(
                    "_ro is a READ-ONLY accessor: only SELECT / PRAGMA "
                    "table_info reads are permitted (no mutation path)")
            if ";" in stripped:
                raise RunStateError(
                    "_ro rejects multi-statement SQL (read-only single "
                    "statement only)")
            return conn.execute(sql, params).fetchall()

        def _close():
            if state["open"]:
                conn.close()
                state["open"] = False

        # ---- gated WRITE methods (closures) -----------------------------
        # Each gated method runs its gate logic inline, then performs its write
        # by calling the closure-local `_write`/`_commit` (NOT a bound helper).
        # These are bound onto the instance so the public API works; the raw
        # `conn` and the `_write` primitive are NOT — they survive solely as
        # free variables of these closures.

        def init_run(run_id, initialized_at, route_profile_id=None,
                     plan_digest=None, policy_digest=None,
                     catalog_snapshot_hash=None):
            """Create a run row (top of the FK spine, next_sequence=0)."""
            _write(
                "INSERT INTO runs (run_id, schema_version, initialized_at, "
                "route_profile_id, plan_digest, policy_digest, "
                "catalog_snapshot_hash, next_sequence) "
                "VALUES (?, 1, ?, ?, ?, ?, ?, 0)",
                (run_id, initialized_at, route_profile_id, plan_digest,
                 policy_digest, catalog_snapshot_hash),
            )
            _commit()

        def add_dispatch(dispatch_id, run_id, created_at, intent=None):
            _write(
                "INSERT INTO dispatches (dispatch_id, run_id, created_at, "
                "intent) VALUES (?, ?, ?, ?)",
                (dispatch_id, run_id, created_at, intent),
            )
            _commit()

        def add_attempt(attempt_id, dispatch_id, run_id, created_at,
                        terminal_status=None):
            _write(
                "INSERT INTO attempts (attempt_id, dispatch_id, run_id, "
                "created_at, terminal_status) VALUES (?, ?, ?, ?, ?)",
                (attempt_id, dispatch_id, run_id, created_at, terminal_status),
            )
            _commit()

        def put_route_resolution(resolution):
            """Insert an immutable, content-addressed route_resolution.

            Gate 1: route_resolution_sha256 MUST equal the §4.1
            canonical-preimage hash of the record (hash field excluded). A
            content<->hash mismatch is REJECTED before persist.
            Gate 3: execution_policy / capability_record_ref JSON blobs are
            scanned for forbidden tier keys + raw secrets.

            The write is performed by the closure-local `_write` (no reachable
            raw handle) so the gate logic ALWAYS runs first.
            """
            if not isinstance(resolution, dict):
                raise ContentAddressMismatch("resolution must be a dict")

            # B2/B3 (additionalProperties:false mirror) — reject any
            # non-contract key BEFORE hashing/persisting so a caller cannot land
            # a row whose stored PK != hash of the persisted canonical bytes.
            _assert_no_extra_keys(resolution)

            # B-r2-1 — coerce blob fields to parsed JSON OBJECTS BEFORE hashing,
            # scanning, OR persisting. A blob passed as a pre-serialized JSON
            # string is json.loads'd here (and rejected unless it is a JSON
            # object), so the tier scan below sees the real structure and the
            # persisted column holds a canonical OBJECT (never a JSON string
            # scalar that slips both walls). Copy first: never mutate caller's.
            resolution = dict(resolution)
            resolution["execution_policy"] = coerce_blob_object(
                resolution.get("execution_policy"),
                "route_resolution.execution_policy")
            if resolution.get("capability_record_ref") is not None:
                resolution["capability_record_ref"] = coerce_blob_object(
                    resolution.get("capability_record_ref"),
                    "route_resolution.capability_record_ref")

            # Gate 3 — scan the (now-parsed-object) JSON-text blobs.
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

            _write(
                "INSERT INTO route_resolutions ("
                "route_resolution_sha256, route_resolution_id, run_id, "
                "dispatch_id, attempt_id, plan_digest, policy_digest, "
                "catalog_snapshot_hash, resolver_version, requested_model_id, "
                "selected_catalog_model_id, provider_returned_model_id, "
                "execution_policy, capability_record_ref"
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
            _commit()
            return computed

        def append_event(event, expected_prior_sequence=None):
            """Append one operational event under the CAS predicate.

            Gate 2:
              * event-type required-field matrix (§3.1) validated before persist;
              * CAS monotonic sequence: the claimed sequence MUST equal the
                run's current next_sequence (gap-free). For the first append
                this is 0 (expected_prior absent); for a subsequent append it
                must be expected_prior_sequence + 1. next_sequence is advanced
                atomically by the DB-layer CAS trigger.
            Gate 3: the operator_decision JSON blob is scanned for forbidden
            tier keys + raw secrets.

            The write is performed by the closure-local `_write`/`_commit`/
            `_rollback` (no reachable raw handle).

            Returns the persisted sequence.
            """
            # B-r2-1 — coerce the operator_decision blob to a parsed JSON OBJECT
            # BEFORE matrix-validation, scanning, OR persisting (a pre-serialized
            # JSON string is json.loads'd here and rejected unless it is an
            # object), so a JSON string scalar can never reach the column past
            # the tier scan / json_extract backstop. Copy first: never mutate.
            event = dict(event)
            if event.get("operator_decision") is not None:
                event["operator_decision"] = coerce_blob_object(
                    event.get("operator_decision"),
                    "run_event.operator_decision")

            _validate_event_matrix(event)

            # V2-C3 (S1 §4.4) writer-side dispatch-chain spine rule — WIRED into
            # the producer path (codex B1-1 / D.2 cat-3). A chain-participating
            # retry_scheduled / fallback_selected that omits dispatch_id (and/or
            # attempt_id) is matrix-legal (the frozen matrix has no required-field
            # arm for these two) yet would silently VANISH from the dispatch-
            # filtered retrieval chain. Rejecting it here — at the gated public
            # writer, not only via the standalone helper — closes the "a direct
            # writer could admit a spine-less chain event" gap. Non-chain event
            # types pass through untouched (check is a no-op for them). This adds
            # no schema column and loosens nothing; SpineRuleViolation is a
            # RunStateError-adjacent hard rejection, fail-closed.
            check_chain_event_spine(event)

            # Gate 3 — scan operator_decision blob before persist.
            if event.get("operator_decision") is not None:
                scan_json_blob(event.get("operator_decision"),
                               "run_event.operator_decision")

            run_id = event["run_id"]
            # CAS read: the authoritative next_sequence for this run (via _ro).
            rows = _ro(
                "SELECT next_sequence FROM runs WHERE run_id = ?", (run_id,))
            row = rows[0] if rows else None
            if row is None:
                raise CASViolation(f"unknown run_id {run_id!r}; init_run first")
            next_seq = row["next_sequence"]

            claimed_seq = event.get("sequence")
            if claimed_seq is None:
                claimed_seq = next_seq  # convenience: claim the head when omitted.

            # B-r2-3 — a boolean sequence must be REJECTED. In Python `bool` is
            # a subclass of `int`, so `False == 0` and `int(False) == 0`: a
            # caller passing sequence=False/True would otherwise pass the
            # `claimed_seq == next_seq` CAS predicate (at head 0/1) and persist
            # as 0/1, laundering a non-integer claim into the gap-free ordering
            # surface. Require a REAL int (excluding bool) on the CAS path.
            if isinstance(claimed_seq, bool) or not isinstance(claimed_seq, int):
                raise CASViolation(
                    f"CAS sequence for run {run_id!r} must be a real int, got "
                    f"{claimed_seq!r} ({type(claimed_seq).__name__}); a boolean "
                    f"sequence is rejected (bool is an int subclass: False==0)")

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
                        f"not extend store head {next_seq} (must be "
                        f"{next_seq - 1})")

            # Persist event + advance next_sequence atomically. STRICT typing on
            # `sequence` is enforced by the DDL; INTEGER cast is just hygiene.
            #
            # GLM-005 — BEGIN IMMEDIATE takes the write lock up front so the CAS
            # read+insert is one atomic unit; if a concurrent appender still
            # wins the (run_id, sequence) PK, the loser hits
            # `IntegrityError: UNIQUE constraint failed: run_event_log.run_id,
            # run_event_log.sequence`. We map that PK-race specifically to
            # CASViolation. Fail-closed: any other IntegrityError (a genuine
            # FK/CHECK violation) is re-raised unchanged.
            #
            # B-r2-2 — next_sequence is advanced by the DB-layer CAS trigger
            # (run_event_log_cas_sequence), the SINGLE authority for the advance
            # so the gated method and a raw insert satisfy the SAME CAS wall.
            # The engine therefore NO LONGER issues its own
            # `UPDATE runs SET next_sequence = next_sequence + 1`.
            try:
                _write("BEGIN IMMEDIATE")
                _write(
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
                         if event.get("operator_decision") is not None
                         else None),
                    ),
                )
                _commit()
            except sqlite3.IntegrityError as e:
                _rollback()
                # GLM-005 (PK collision) AND B-r2-2 (DB CAS-trigger ABORT) are
                # both the CAS race-loser path. Map BOTH to CASViolation; any
                # OTHER IntegrityError (a genuine FK/CHECK/blob-wall violation)
                # is re-raised unchanged (fail-closed).
                if _is_sequence_pk_collision(e) or _is_sequence_cas_abort(e):
                    raise CASViolation(
                        f"CAS sequence collision for run {run_id!r} at sequence "
                        f"{int(claimed_seq)}: another append advanced the "
                        f"sequence first (append-only sequence must be gap-free "
                        f"and monotonic)") from e
                raise
            except Exception:
                _rollback()
                raise
            return int(claimed_seq)

        # ---- read-only methods (closures) -------------------------------
        def events(run_id):
            """Read the append-only event ledger for a run (ordered)."""
            return [dict(r) for r in _ro(
                "SELECT * FROM run_event_log WHERE run_id = ? ORDER BY sequence",
                (run_id,))]

        def shadow_projection(run_id):
            """READ-ONLY shadow-emitter projection (SC-6).

            A pure projection of the operational events into the
            `shadow_emitter_event` field shape (run-state.schema.yaml). It has
            NO write path: it only SELECTs (via _ro) and returns dicts. There is
            no scheduler, no executor, no fsm, no wire protocol here.
            """
            projection = []
            for r in _ro(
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

        # ---- V2-C3 (S1 §4.4 step 1) SUPPORTED read-only accessors -------
        # These promote the store's narrow read primitive to a documented,
        # public read-only surface the recovery/retrieval slice consumes, so
        # it never freezes the PRIVATE `_ro` name into its contract. All three
        # are SELECT/PRAGMA-only (they route through `_ro`, which rejects any
        # non-read statement) and add NO write path.

        def resolution_by_hash(route_resolution_sha256):
            """READ-ONLY by-hash lookup of a route_resolutions row (S1 §4.4
            step 1). Returns the resolved row as a plain dict, or None when the
            hash resolves to no committed row (a DANGLING binding — the caller
            honors the L4 dangling-hash policy; this accessor never raises for a
            well-formed-but-unresolvable hash and never restamps anything).

            `route_resolution_sha256` is the content-addressed PK of the
            immutable route_resolutions record. The read is a single ordered
            SELECT through `_ro`, so it cannot mutate.
            """
            if not isinstance(route_resolution_sha256, str) \
                    or not route_resolution_sha256:
                raise RunStateError(
                    "resolution_by_hash requires a non-empty "
                    "route_resolution_sha256 string (content address)")
            rows = _ro(
                "SELECT * FROM route_resolutions "
                "WHERE route_resolution_sha256 = ?",
                (route_resolution_sha256,))
            return dict(rows[0]) if rows else None

        def read_only_query(sql, params=()):
            """SUPPORTED read-only query surface (S1 §4.4 step 1 option i): a
            single SELECT / PRAGMA table_info statement, returned as a list of
            plain dicts. This is the documented public form of the private
            `_ro` primitive — it delegates to `_ro` (which rejects any non-read
            statement and multi-statement SQL), so it has NO write path. Use it
            when a caller needs a `(run_id, dispatch_id)`-narrowed ordered read
            without minting a new bespoke store method.
            """
            return [dict(r) for r in _ro(sql, params)]

        def run_ids():
            """READ-ONLY list of every run_id the store's committed `runs`
            rows name, ordered by run_id (S1 §4.5 / §4.3: the classifier and
            the verifier posture enumerate EVERY run, not just the newest).
            Deterministic; read-only.
            """
            return [r["run_id"] for r in _ro(
                "SELECT run_id FROM runs ORDER BY run_id")]

        # Bind ONLY the gated public methods, the narrow read accessor, and the
        # lifecycle closer. The raw `conn`, the closure-local `_write`/`_commit`/
        # `_rollback` write primitives, and `state` are NOT bound anywhere —
        # they survive solely as free variables of these closures. There is no
        # `self._execute` / `self._conn` / `self._commit` to reach (codex r4).
        self.init_run = init_run
        self.add_dispatch = add_dispatch
        self.add_attempt = add_attempt
        self.put_route_resolution = put_route_resolution
        self.append_event = append_event
        self.events = events
        self.shadow_projection = shadow_projection
        # V2-C3 (S1 §4.4 step 1) supported read-only accessors — additive,
        # read-only; each closes over `_ro` (SELECT/PRAGMA only) so no write
        # path is added and the recovery/retrieval slice never depends on the
        # private `_ro` name.
        self.resolution_by_hash = resolution_by_hash
        self.read_only_query = read_only_query
        self.run_ids = run_ids
        self._ro = _ro
        self._close = _close

    # ---- lifecycle ------------------------------------------------------
    @staticmethod
    def _assert_sqlite_new_enough():
        ver = tuple(int(p) for p in sqlite3.sqlite_version.split("."))
        if ver < MIN_SQLITE:
            raise SqliteTooOldError(
                f"sqlite {sqlite3.sqlite_version} < 3.37; STRICT tables "
                f"(and this run-state DDL) require >= 3.37")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        self._close()
