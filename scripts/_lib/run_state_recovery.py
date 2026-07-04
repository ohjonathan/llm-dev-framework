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


def classify_events(events, next_sequence=None, committed_attempt_keys=None):
    """Classify ONE run from its sequence-ordered committed events (the
    `events(run_id)` shape) into a recovery state (S1 §4.1.1).

    `next_sequence`, when provided, is the run's `runs.next_sequence` cursor;
    the classifier asserts `next_sequence == len(events)` (the CAS recovery
    anchor — a mismatch is corruption). Read-only; deterministic.

    `committed_attempt_keys`, when provided, is the set of (dispatch_id,
    attempt_id) tuples for EVERY committed `attempts` row under this run (read
    by `classify_run` from the store). The §4.1.1 internal-inconsistency arm is
    evaluated over the UNION of attempts named by attempt-scoped events AND
    committed attempts rows: a run-terminal event present over ANY attempt the
    run owns that has no attempt-scoped terminal event is
    `terminal-unrecoverable` — even when that attempt has no events at all
    (D2-1 / codex D.2 cat-2: `terminal-over-unstarted-attempt`). When None, the
    classifier falls back to the attempts named by events only.
    """
    # --- structural-corruption arm (fail-closed toward more terminal) -------
    reason = _structural_break(events)
    if reason is not None:
        return TERMINAL_UNRECOVERABLE
    if next_sequence is not None and next_sequence != len(events):
        return TERMINAL_UNRECOVERABLE

    # --- terminality signals read FROM THE EVENT LEDGER (never from a row) ---
    # A run-terminal event is a run-scoped (NOT attempt-scoped) run_completed /
    # run_aborted / cancelled (S1 §4.1.1). CLEAN-TERMINAL requires the LAST
    # event to be run-terminal (spec: "Last event is a run-terminal event");
    # ANY event committed AFTER a run-terminal event is corruption — the run
    # claimed done, then more history was appended over it (D2-1 / codex D.2
    # cat-2/"post-terminal-append"). We fail this closed to terminal-
    # unrecoverable rather than treating a mere presence-of-terminal as done.
    run_terminal_index = None
    for i, ev in enumerate(events):
        if (ev.get("event_type") in _RUN_TERMINAL_EVENTS
                and not _is_attempt_scoped(ev)):
            run_terminal_index = i
            break
    has_run_terminal = run_terminal_index is not None
    if has_run_terminal and run_terminal_index != len(events) - 1:
        # A non-terminal event exists AFTER the run-terminal event: the run is
        # internally inconsistent / corrupt (history appended past done).
        return TERMINAL_UNRECOVERABLE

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

    # Attempts non-terminal PER THE EVENT LEDGER (those with a start/route event
    # but no attempt-scoped terminal event). This drives the no-run-terminal
    # arm — unchanged so the mid-cancel / recoverable-open cases do not regress.
    non_terminal_attempts = started - terminal

    # --- classification (mutually exclusive, total over a valid store) ------
    if has_run_terminal:
        # §4.1.1 internal-inconsistency arm (narrow): a run-terminal event is
        # present, so EVERY attempt the run OWNS must be attempt-terminal in the
        # ledger. "Owns" is the UNION of attempts named by attempt-scoped events
        # AND every committed `attempts` row (an attempt row can exist with NO
        # events at all — the terminal-over-unstarted-attempt corruption, D2-1).
        # Terminality is read from the ledger (an attempt-scoped terminal
        # EVENT), never from attempts.terminal_status (S1 §4.1 terminality
        # model). This union is applied ONLY under has_run_terminal: with no
        # run-terminal event, an attempts-table row that never started is "none
        # started since the last dispatch" = recoverable-open, not interrupted.
        owned = set(started)
        if committed_attempt_keys is not None:
            owned |= set(committed_attempt_keys)
        if owned - terminal:
            # Run claims done while an attempt it owns is still non-terminal in
            # the ledger (incl. an attempts-table row with no terminal event).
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

    COMPLETE FK-SPINE COVERAGE (D2-1 / codex D.2 cat-2). Every FK the frozen DDL
    declares is checked, mirroring `manifest/run-state.ddl.sql` EXACTLY (composite
    keys included). A child column that is NULL does not participate in its FK
    (SQLite MATCH SIMPLE / SQL FK semantics), so each check is NULL-guarded: only
    a NON-NULL child spine that resolves to no parent row is a break. Prior
    coverage missed:
      * run_event_log -> dispatches / attempts / route_resolutions (the
        `broken-event-fk` repro: an event carrying dispatch_id/attempt_id whose
        parent rows do not exist classified recoverable-* instead of corrupt);
      * route_resolutions -> attempts (the `broken-resolution-fk` repro).
    The frozen DDL FK edges (run-state.ddl.sql):
      dispatches(run_id) -> runs
      attempts(run_id, dispatch_id) -> dispatches
      route_resolutions(run_id, dispatch_id, attempt_id) -> attempts
      run_event_log(run_id) -> runs
      run_event_log(run_id, dispatch_id) -> dispatches
      run_event_log(run_id, dispatch_id, attempt_id) -> attempts
      run_event_log(run_id, dispatch_id, attempt_id, route_resolution_id)
                                                       -> route_resolutions
    """
    checks = (
        # dispatches(run_id) -> runs
        ("dispatch referencing an unknown run",
         "SELECT count(*) c FROM dispatches d "
         "LEFT JOIN runs r ON d.run_id = r.run_id "
         "WHERE d.run_id IS NOT NULL AND r.run_id IS NULL"),
        # attempts(run_id, dispatch_id) -> dispatches (composite)
        ("attempt referencing an unknown (run, dispatch)",
         "SELECT count(*) c FROM attempts a "
         "LEFT JOIN dispatches d "
         "ON a.run_id = d.run_id AND a.dispatch_id = d.dispatch_id "
         "WHERE a.dispatch_id IS NOT NULL AND d.dispatch_id IS NULL"),
        # route_resolutions(run_id, dispatch_id, attempt_id) -> attempts
        ("route_resolution referencing an unknown (run, dispatch, attempt)",
         "SELECT count(*) c FROM route_resolutions rr "
         "LEFT JOIN attempts a "
         "ON rr.run_id = a.run_id AND rr.dispatch_id = a.dispatch_id "
         "AND rr.attempt_id = a.attempt_id "
         "WHERE rr.attempt_id IS NOT NULL AND a.attempt_id IS NULL"),
        # run_event_log(run_id) -> runs
        ("run_event_log referencing an unknown run",
         "SELECT count(*) c FROM run_event_log e "
         "LEFT JOIN runs r ON e.run_id = r.run_id "
         "WHERE e.run_id IS NOT NULL AND r.run_id IS NULL"),
        # run_event_log(run_id, dispatch_id) -> dispatches
        ("run_event_log event referencing an unknown (run, dispatch)",
         "SELECT count(*) c FROM run_event_log e "
         "LEFT JOIN dispatches d "
         "ON e.run_id = d.run_id AND e.dispatch_id = d.dispatch_id "
         "WHERE e.dispatch_id IS NOT NULL AND d.dispatch_id IS NULL"),
        # run_event_log(run_id, dispatch_id, attempt_id) -> attempts
        ("run_event_log event referencing an unknown (run, dispatch, attempt)",
         "SELECT count(*) c FROM run_event_log e "
         "LEFT JOIN attempts a "
         "ON e.run_id = a.run_id AND e.dispatch_id = a.dispatch_id "
         "AND e.attempt_id = a.attempt_id "
         "WHERE e.attempt_id IS NOT NULL AND a.attempt_id IS NULL"),
        # run_event_log(run_id, dispatch_id, attempt_id, route_resolution_id)
        #   -> route_resolutions
        ("run_event_log event referencing an unknown route_resolution",
         "SELECT count(*) c FROM run_event_log e "
         "LEFT JOIN route_resolutions rr "
         "ON e.run_id = rr.run_id AND e.dispatch_id = rr.dispatch_id "
         "AND e.attempt_id = rr.attempt_id "
         "AND e.route_resolution_id = rr.route_resolution_id "
         "WHERE e.route_resolution_id IS NOT NULL "
         "AND rr.route_resolution_id IS NULL"),
    )
    for label, sql in checks:
        rows = store.read_only_query(sql)
        if rows and rows[0]["c"]:
            return f"{label} ({rows[0]['c']} row(s))"
    return None


_UNSET = object()


def classify_run(store, run_id, _fk_break=_UNSET):
    """Classify one run in a live store by run_id (read-only). Reads the run's
    events + next_sequence cursor + committed attempt rows through the store's
    public read surface.

    The FK-spine check (`_fk_spine_break`) is evaluated store-wide here so a
    per-run classification also fails closed on a broken FK spine anywhere in
    the store (D2-1: the `broken-event-fk` / `broken-resolution-fk` repros open
    a single-run store; `classify_run` is what the repro + posture call). A
    store-wide spine break forces this run to terminal-unrecoverable.

    `_fk_break` is an INTERNAL fast-path: `classify_store` computes the store-
    wide FK-spine result ONCE and threads it in so a multi-run store does not
    re-run the (store-wide) FK checks per run. A direct caller omits it and the
    check runs here.
    """
    try:
        fk_break = (_fk_spine_break(store) if _fk_break is _UNSET
                    else _fk_break)
        events = store.events(run_id)
        rows = store.read_only_query(
            "SELECT next_sequence FROM runs WHERE run_id = ?", (run_id,))
        # Every committed attempts row under this run (the terminal-over-
        # unstarted-attempt corruption needs the attempts TABLE, not just the
        # attempts named by events). Keyed by the (dispatch_id, attempt_id)
        # tuple the event-ledger terminality check also keys on.
        attempt_rows = store.read_only_query(
            "SELECT dispatch_id, attempt_id FROM attempts WHERE run_id = ?",
            (run_id,))
    except Exception as e:  # noqa: BLE001 — surface as EH-8 classifier error.
        raise RecoveryClassificationError(
            f"could not read run {run_id!r} from store: {e}") from e
    if not rows:
        raise RecoveryClassificationError(
            f"unknown run_id {run_id!r} (no committed runs row)")
    if fk_break is not None:
        # A broken FK spine anywhere in the store is structural corruption: the
        # store cannot be trusted, so every run classifies terminal-unrecoverable
        # (S1 §4.1.1 corruption arm).
        return TERMINAL_UNRECOVERABLE
    committed_attempt_keys = {
        (r["dispatch_id"], r["attempt_id"]) for r in attempt_rows}
    return classify_events(
        events,
        next_sequence=rows[0]["next_sequence"],
        committed_attempt_keys=committed_attempt_keys)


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
            # Thread the (None) FK result so classify_run does not re-run the
            # store-wide FK checks per run.
            result[run_id] = classify_run(store, run_id, _fk_break=fk_break)
    return result
