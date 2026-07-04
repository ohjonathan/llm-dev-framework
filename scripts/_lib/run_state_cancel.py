#!/usr/bin/env python3
"""run_state_cancel.py — v2 Wave 3 (C3) forced-cancel (operator kill) semantics.

WHAT THIS IS (S1 §4.2)
----------------------
A forced cancel is a FORWARD APPEND, never a rewrite. This helper emits the
exact ordered cancel event sequence through the store's EXISTING gated
`append_event` API — it adds NO new write path, NO new event type, and NO
attempt-row mutation.

THE CANCEL APPEND SEQUENCE (S1 §4.2), in order:
  1. (OPTIONAL) `operator_decision` carrying {decided_by, decision, rationale?}
     when the kill is an operator decision needing a record. Gate-3 scanned;
     carries NO trust tier (two-ledger wall).
  2. For EACH in-flight attempt (attempt_started / attempt_submitted with no
     terminal event), an attempt-scoped `cancelled` EVENT naming that attempt's
     dispatch_id + attempt_id. This event IS the attempt's terminal outcome —
     recorded in run_event_log, NOT by mutating the attempt row. The frozen
     `attempts_no_update` trigger (GLM-004) forbids restamping terminal_status;
     this helper never attempts it.
  3. Exactly ONE run-terminal event: `cancelled` at run scope (orderly kill) or
     `run_aborted` (kill that abandons the run). Exactly one closes the run.

APPEND-ONLY DISCIPLINE PRESERVED: no step deletes or updates a prior event or
attempt row. If the process is killed BETWEEN step 2 and step 3, the store is
left in a valid partial state that classifies `recoverable-open` (S1 §4.1.1) —
re-drivable by appending the missing run-terminal event — NOT quarantined.

CONCURRENCY: single-operator-crash-safe — a serial append sequence by the
single writer; a concurrent appender losing CAS is the existing fail-closed
path (CASViolation).

EH-8: raises in library code (the gated append_event itself raises on any gate
violation); never bare-exits. STDLIB ONLY (imports run_state_store READ-ONLY
plus run_state_recovery for the in-flight-attempt definition).
"""

# Run-terminal event types a cancel may land (S1 §4.2 step 3). Both are frozen
# enum values.
RUN_TERMINAL_CANCELLED = "cancelled"      # orderly run-scoped cancel
RUN_TERMINAL_ABORTED = "run_aborted"      # kill that abandons the run

_ATTEMPT_START_EVENTS = frozenset({"attempt_started", "attempt_submitted",
                                   "route_resolved"})
_ATTEMPT_TERMINAL_EVENTS = frozenset({"attempt_succeeded", "attempt_failed",
                                      "cancelled"})


class ForcedCancelError(Exception):
    """Raised (EH-8) when a forced cancel cannot be composed (e.g. an invalid
    run-terminal event type). Gate violations surface as the store's own
    RunStateError subclasses from append_event."""


def _is_attempt_scoped(event):
    return bool(event.get("dispatch_id")) and bool(event.get("attempt_id"))


def in_flight_attempts(store, run_id):
    """Return the ordered list of (dispatch_id, attempt_id) tuples for attempts
    that are IN-FLIGHT for `run_id` — started (attempt_started / submitted /
    route_resolved) with NO attempt-scoped terminal event. Read-only; reads the
    committed event ledger via the store's public `events` method.

    This is the exact set step 2 of the cancel sequence must terminate.
    """
    started = []
    started_set = set()
    terminal = set()
    for ev in store.events(run_id):
        if not _is_attempt_scoped(ev):
            continue
        key = (ev.get("dispatch_id"), ev.get("attempt_id"))
        etype = ev.get("event_type")
        if etype in _ATTEMPT_START_EVENTS:
            if key not in started_set:
                started.append(key)
                started_set.add(key)
        if etype in _ATTEMPT_TERMINAL_EVENTS:
            terminal.add(key)
    return [k for k in started if k not in terminal]


def _next_sequence(store, run_id):
    rows = store.read_only_query(
        "SELECT next_sequence FROM runs WHERE run_id = ?", (run_id,))
    if not rows:
        raise ForcedCancelError(
            f"unknown run_id {run_id!r}: init_run first before force-cancel")
    return rows[0]["next_sequence"]


def _append(store, run_id, event):
    """Append one event through the gated public API, wiring the CAS
    expected_prior_sequence from the store's current head (so the sequence is
    always gap-free and monotonic). Returns the persisted sequence."""
    seq = _next_sequence(store, run_id)
    event = dict(event)
    event["run_id"] = run_id
    event["sequence"] = seq
    expected_prior = None if seq == 0 else seq - 1
    return store.append_event(event, expected_prior_sequence=expected_prior)


def force_cancel(store, run_id, occurred_at, run_terminal=RUN_TERMINAL_CANCELLED,
                 operator_decision=None, reason=None):
    """Emit the forced-cancel append sequence for `run_id` (S1 §4.2) through the
    gated append_event API only. Returns the ordered list of persisted
    sequences.

    Parameters
    ----------
    store : RunStateStore
        The live store (gated write path; this helper never touches a raw
        connection).
    run_id : str
    occurred_at : str
        Timestamp stamped on every appended event.
    run_terminal : str
        The run-terminal event type — RUN_TERMINAL_CANCELLED (default) or
        RUN_TERMINAL_ABORTED.
    operator_decision : dict | None
        When set, step 1 appends an `operator_decision` event carrying this
        payload ({decided_by, decision, rationale?}). Gate-3 scanned by the
        engine; MUST NOT carry a trust tier (the engine rejects one).
    reason : str | None
        Optional free-text reason stamped on the run-terminal event.

    Append-only discipline: no attempt row is mutated or deleted; the attempt's
    terminal outcome is the attempt-scoped `cancelled` EVENT.
    """
    if run_terminal not in (RUN_TERMINAL_CANCELLED, RUN_TERMINAL_ABORTED):
        raise ForcedCancelError(
            f"run-terminal event must be {RUN_TERMINAL_CANCELLED!r} or "
            f"{RUN_TERMINAL_ABORTED!r}, got {run_terminal!r} (S1 §4.2 step 3)")

    persisted = []

    # Step 1 — optional operator_decision record.
    if operator_decision is not None:
        persisted.append(_append(store, run_id, {
            "event_type": "operator_decision",
            "occurred_at": occurred_at,
            "operator_decision": operator_decision,
        }))

    # Step 2 — one attempt-scoped `cancelled` EVENT per in-flight attempt (the
    # attempt's terminal outcome; NOT a row mutation).
    for dispatch_id, attempt_id in in_flight_attempts(store, run_id):
        persisted.append(_append(store, run_id, {
            "event_type": "cancelled",
            "occurred_at": occurred_at,
            "dispatch_id": dispatch_id,
            "attempt_id": attempt_id,
        }))

    # Step 3 — exactly ONE run-terminal event closes the run.
    run_terminal_event = {
        "event_type": run_terminal,
        "occurred_at": occurred_at,
    }
    if reason is not None:
        run_terminal_event["reason"] = reason
    persisted.append(_append(store, run_id, run_terminal_event))

    return persisted
