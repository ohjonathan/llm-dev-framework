#!/usr/bin/env python3
"""run_state_recovery.py — v2 Wave 3 (C3) run-state recovery classifier.

WHAT THIS IS (S1 §4.1 / §4.1.1)
-------------------------------
A READ-ONLY, non-mutating classifier that assigns each run in a committed
run-state store exactly ONE recovery state, using only the committed
`run_event_log` read through the frozen store's existing public/ supported
read-only surface (`events(run_id)`, `run_ids()`, `read_only_query`). It
NEVER writes, mutates, or auto-repairs the store — forward progress after
recovery is a NEW append authored by the runtime under the existing CAS
discipline, never by this module.

THE FOUR RECOVERY STATES (total + mutually-exclusive over a valid store)
-----------------------------------------------------------------------
  clean-terminal
      Last event is a run-terminal event (run_completed / run_aborted /
      run-scoped cancelled) AND every attempt under the run has an
      attempt-scoped terminal EVENT (attempt_succeeded / attempt_failed /
      attempt-scoped cancelled) in run_event_log.
  recoverable-open
      No run-terminal event yet, and no attempt is mid-flight — every started
      attempt reached an attempt-scoped terminal event (incl. attempt-scoped
      cancelled), or none started since the last dispatch. This includes the
      MID-CANCEL CRASH WINDOW (a crash between §4.2 cancel steps 2 and 3:
      every in-flight attempt already carries its attempt-scoped `cancelled`
      but the run-terminal event is not yet appended) — that store is
      recoverable-open, NOT quarantined.
  recoverable-interrupted-attempt
      An attempt has attempt_started (and possibly attempt_submitted) but NO
      attempt_succeeded / attempt_failed / cancelled, and no run-terminal
      event. The interrupted attempt is non-terminal-unknown: the runtime
      MUST NOT restamp it; forward progress mints a NEW attempt_id.
  terminal-unrecoverable
      Structural corruption (a UNIQUE(run_id, sequence) gap / non-monotonic
      sequence; a broken FK spine row; an event-type required-field-matrix
      violation; next_sequence != count(committed events for the run)) OR the
      run is internally inconsistent in the enumerated sense that a
      run-terminal event is present YET at least one attempt under that run has
      no attempt-scoped terminal event. Quarantined for operator inspection,
      NEVER auto-repaired.

TERMINALITY MODEL (faithful to the frozen engine — S1 §4.1)
-----------------------------------------------------------
Attempt terminality is read FROM THE EVENT LEDGER, not from
`attempts.terminal_status`: the frozen engine sets terminal_status once at
add_attempt INSERT and the frozen `attempts_no_update` trigger (GLM-004)
RAISE(ABORT)s any later change, so an attempt inserted None stays None for its
whole life; its terminal outcome is expressed SOLELY by an attempt-scoped
terminal event.

READ-ONLY / EH-8 discipline: this module imports run_state_store READ-ONLY for
its existing read API, holds no writable handle, and raises (never bare-exits)
in library code — a caller decides disposition. STDLIB ONLY.
"""

# Recovery-state enum values (S1 §4.1.1). Kept as module constants so callers
# (registry, verifier posture) name them symbolically, never as bare strings.
CLEAN_TERMINAL = "clean-terminal"
RECOVERABLE_OPEN = "recoverable-open"
RECOVERABLE_INTERRUPTED_ATTEMPT = "recoverable-interrupted-attempt"
TERMINAL_UNRECOVERABLE = "terminal-unrecoverable"

RECOVERY_STATES = frozenset({
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
    TERMINAL_UNRECOVERABLE,
})

# Event-type vocabulary the classifier reasons over (all frozen enum values;
# this module INTRODUCES no event type).
_RUN_TERMINAL_EVENTS = frozenset({"run_completed", "run_aborted", "cancelled"})
_ATTEMPT_TERMINAL_EVENTS = frozenset({
    "attempt_succeeded", "attempt_failed", "cancelled",
})
_ATTEMPT_START_EVENTS = frozenset({"attempt_started", "attempt_submitted"})

# The full event-type required-field matrix (mirrors the frozen
# run-state.schema.yaml `allOf` if/then rules + run_state_store
# _EVENT_REQUIRED_FIELDS EXACTLY). Used ONLY to DETECT a matrix violation in a
# committed row (a corruption signal) — never to admit a write.
_EVENT_REQUIRED_FIELDS = {
    "route_resolved": ("dispatch_id", "attempt_id", "route_resolution_id"),
    "attempt_started": ("dispatch_id", "attempt_id"),
    "attempt_submitted": ("dispatch_id", "attempt_id"),
    "attempt_succeeded": ("dispatch_id", "attempt_id"),
    "attempt_failed": ("dispatch_id", "attempt_id"),
    "dispatch_created": ("dispatch_id",),
    "operator_decision": ("operator_decision",),
}


class RecoveryClassificationError(Exception):
    """Raised (EH-8) when the classifier is handed something it cannot read as
    a committed store — a caller decides disposition, the library never
    bare-exits."""


def _is_attempt_scoped(event):
    """True iff the event carries an attempt spine (dispatch_id + attempt_id).
    An attempt-scoped `cancelled` is distinguished from a run-scoped `cancelled`
    solely by the presence of this spine (S1 §4.2)."""
    return bool(event.get("dispatch_id")) and bool(event.get("attempt_id"))


def _structural_break(events):
    """Return a human-readable reason string iff the run's committed events show
    a structural break (gap / non-monotonic sequence / matrix violation), else
    None. `events` is the sequence-ordered `events(run_id)` result.

    NOTE: FK-spine and next_sequence!=count checks that require reading OTHER
    tables are performed by `classify_store` (which has the store handle); this
    per-run helper covers the checks visible from the event list alone.
    """
    expected = 0
    for ev in events:
        seq = ev.get("sequence")
        # STRICT typing guarantees an int in a committed row; a non-int or a
        # gap/non-monotonic value is corruption.
        if not isinstance(seq, int) or isinstance(seq, bool):
            return f"non-integer sequence {seq!r}"
        if seq != expected:
            return (f"sequence gap / non-monotonic: expected {expected}, "
                    f"got {seq}")
        etype = ev.get("event_type")
        for field in _EVENT_REQUIRED_FIELDS.get(etype, ()):
            val = ev.get(field)
            if val is None or (isinstance(val, str) and val == ""):
                return (f"event-type matrix violation: {etype!r} at sequence "
                        f"{seq} missing required field {field!r}")
        expected += 1
    return None


def classify_events(events, next_sequence=None):
    """Classify ONE run from its sequence-ordered committed events (the
    `events(run_id)` shape) into a recovery state (S1 §4.1.1).

    `next_sequence`, when provided, is the run's `runs.next_sequence` cursor;
    the classifier asserts `next_sequence == len(events)` (the CAS recovery
    anchor — a mismatch is corruption). Read-only; deterministic.
    """
    # --- structural-corruption arm (fail-closed toward more terminal) -------
    reason = _structural_break(events)
    if reason is not None:
        return TERMINAL_UNRECOVERABLE
    if next_sequence is not None and next_sequence != len(events):
        return TERMINAL_UNRECOVERABLE

    # --- terminality signals read FROM THE EVENT LEDGER (never from a row) ---
    has_run_terminal = any(
        ev.get("event_type") in _RUN_TERMINAL_EVENTS and not _is_attempt_scoped(ev)
        for ev in events)

    # Per-attempt terminality: an attempt is terminal iff SOME attempt-scoped
    # terminal event names it. Track the started attempts and which reached a
    # terminal event.
    started = set()
    terminal = set()
    for ev in events:
        etype = ev.get("event_type")
        if not _is_attempt_scoped(ev):
            continue
        key = (ev.get("dispatch_id"), ev.get("attempt_id"))
        if etype in _ATTEMPT_START_EVENTS or etype == "route_resolved":
            started.add(key)
        if etype in _ATTEMPT_TERMINAL_EVENTS:
            terminal.add(key)
            # A terminal event also implies the attempt existed.
            started.add(key)

    non_terminal_attempts = started - terminal

    # --- classification (mutually exclusive, total over a valid store) ------
    if has_run_terminal:
        if non_terminal_attempts:
            # Enumerated internal-inconsistency arm: run claims done while an
            # attempt it owns is still non-terminal in the ledger.
            return TERMINAL_UNRECOVERABLE
        return CLEAN_TERMINAL

    # No run-terminal event.
    if non_terminal_attempts:
        return RECOVERABLE_INTERRUPTED_ATTEMPT
    # No attempt mid-flight (incl. the mid-cancel crash window, where every
    # in-flight attempt already carries its attempt-scoped `cancelled`).
    return RECOVERABLE_OPEN


def _fk_spine_break(store):
    """Return a reason string iff any committed row breaks the FK spine
    (an event / attempt / resolution referencing a parent that does not exist),
    else None. Uses the store's supported read-only query surface only.

    The frozen DDL declares these FKs and PRAGMA foreign_keys=ON is set, so a
    live INSERT cannot create a dangling FK; this backstop catches a store
    opened around externally-tampered rows (defense-in-depth for the
    terminal-unrecoverable corruption arm).
    """
    checks = (
        ("run_event_log referencing an unknown run",
         "SELECT count(*) c FROM run_event_log e "
         "LEFT JOIN runs r ON e.run_id = r.run_id WHERE r.run_id IS NULL"),
        ("attempt referencing an unknown dispatch",
         "SELECT count(*) c FROM attempts a "
         "LEFT JOIN dispatches d ON a.dispatch_id = d.dispatch_id "
         "WHERE d.dispatch_id IS NULL"),
        ("dispatch referencing an unknown run",
         "SELECT count(*) c FROM dispatches d "
         "LEFT JOIN runs r ON d.run_id = r.run_id WHERE r.run_id IS NULL"),
    )
    for label, sql in checks:
        rows = store.read_only_query(sql)
        if rows and rows[0]["c"]:
            return f"{label} ({rows[0]['c']} row(s))"
    return None


def classify_run(store, run_id):
    """Classify one run in a live store by run_id (read-only). Reads the run's
    events + next_sequence cursor through the store's public read surface."""
    try:
        events = store.events(run_id)
        rows = store.read_only_query(
            "SELECT next_sequence FROM runs WHERE run_id = ?", (run_id,))
    except Exception as e:  # noqa: BLE001 — surface as EH-8 classifier error.
        raise RecoveryClassificationError(
            f"could not read run {run_id!r} from store: {e}") from e
    if not rows:
        raise RecoveryClassificationError(
            f"unknown run_id {run_id!r} (no committed runs row)")
    return classify_events(events, next_sequence=rows[0]["next_sequence"])


def classify_store(store):
    """Classify EVERY run the committed store names (S1 §4.5 cross-run set):
    returns an ordered dict {run_id: recovery_state}. Read-only, deterministic
    (run_ids() is ORDER BY run_id). Never mutates the store.

    A store-wide FK-spine break is corruption: it forces EVERY run to
    terminal-unrecoverable (the store cannot be trusted as a whole).
    """
    fk_break = _fk_spine_break(store)
    result = {}
    for run_id in store.run_ids():
        if fk_break is not None:
            result[run_id] = TERMINAL_UNRECOVERABLE
        else:
            result[run_id] = classify_run(store, run_id)
    return result
