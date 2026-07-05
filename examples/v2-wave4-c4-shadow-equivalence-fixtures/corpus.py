"""corpus.py — v2 Wave-4 C4 (SC-4) shadow-equivalence fixture corpus.

ONE fixture per S5 §4.2 row (nine rows). Each fixture is a small,
hand-inspectable pair:

    { store-seed, reconstruction-input }

  * store-seed — the deterministic sequence of gated writer calls that builds a
    committed run-state store. The SHADOW side of the comparison is the REAL
    `run_state_store.shadow_projection(run_id)` over this store (never
    hand-retyped), so the `occurred_at` -> `emitted_at` rename, absent-optional
    omission, and sequence ordering are all exercised.

  * reconstruction-input — the INDEPENDENT artifact view of the SAME run,
    authored directly in the projection vocabulary (it emits `emitted_at`,
    never `occurred_at`). For a MATCHING fixture the reconstruction-input is a
    HAND-AUTHORED LITERAL golden projection: an explicit list of projection
    objects typed out by hand as the EXPECTED shadow_projection output, NOT
    computed by any transform of the store-seed `events`. Because the golden is
    an independent literal witness (S5 §4.5 bullets 1 & 3 — no same-source,
    no reimplemented-unit), a real projection bug (dropped field, renamed key,
    off-by-one sequence, mangled timestamp) DIVERGES from the golden and blocks;
    a shared events->projection transform would MIRROR the bug on both sides and
    hide it. For the negative controls the golden is likewise hand-authored and
    deliberately differs from the store's true projection in exactly one
    selected field.

There is DELIBERATELY no shared `events -> projection` helper for the
reconstruction side. Each golden below is written out by hand so it is an
independent oracle for what `shadow_projection` should produce, never a
same-source echo of it (the RP-3 Falsifier-B lesson).

Every store-seed is a CLEAN, gated-writer build: all four S1 recovery classes
(clean-terminal, recoverable-open, recoverable-interrupted-attempt,
terminal-unrecoverable) are reachable through the public write API alone, so no
external corruption / raw-SQL tampering is needed. The terminal-unrecoverable
row uses the S1 §4.1.1 internal-inconsistency arm (a run-terminal event over a
still-open attempt) — every individual event is matrix-legal, so the gated
writer admits the seed while `classify_run` reports terminal-unrecoverable.

READ-ONLY: this module only SEEDS a store (writes via the gated public API) and
projects it read-only. It imports run_state_store / run_state_recovery READ-ONLY
and never mutates a frozen contract.
"""

# The nine S5 §4.2 fixture rows, keyed by fixture class.
CLEAN_TERMINAL = "clean-terminal"
RECOVERABLE_OPEN = "recoverable-open"
RECOVERABLE_OPEN_MID_CANCEL = "recoverable-open-mid-cancel"
RECOVERABLE_INTERRUPTED_ATTEMPT = "recoverable-interrupted-attempt"
TERMINAL_UNRECOVERABLE = "terminal-unrecoverable"
RETRY_CHAIN_SPINE = "retry-chain-spine"
FALLBACK_CHAIN_SPINE = "fallback-chain-spine"
PARTIAL_STORE = "partial-store"
KNOWN_DIVERGENT_PAIR = "known-divergent-pair"

FIXTURE_CLASSES = (
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
    RECOVERABLE_OPEN_MID_CANCEL,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
    TERMINAL_UNRECOVERABLE,
    RETRY_CHAIN_SPINE,
    FALLBACK_CHAIN_SPINE,
    PARTIAL_STORE,
    KNOWN_DIVERGENT_PAIR,
)


# --------------------------------------------------------------------------
# A store-seed is a declarative dict the builder replays through the gated
# writer:
#   run_id      — the run id
#   dispatches  — [dispatch_id, ...]
#   attempts    — [(attempt_id, dispatch_id), ...]
#   resolutions — [route_resolution_id, ...]  (each bound to the FIRST attempt)
#   events      — [event-object, ...]  in append order (occurred_at, no
#                 sequence/run_id — the builder stamps those)
#
# A reconstruction-input is the independent artifact view: a HAND-AUTHORED
# LITERAL list of projection events, each with run_id, sequence, event_type,
# emitted_at (+ optionals present only when they should be). It is typed out by
# hand as the EXPECTED projection — NEVER derived from the store-seed events by
# a shared transform (S5 §4.5: no same-source, no reimplemented unit).
# --------------------------------------------------------------------------


# ==========================================================================
# Row builders. Each returns a fixture dict:
#   {class, run_id, store_seed, reconstruction_input,
#    expected_recovery, expected_pass, partial, note}
# ==========================================================================
def _clean_terminal():
    # Carries a `route_resolved` event so `route_resolution_id` is EXERCISED on
    # the shadow side of a PASSING case (S5 §4.1 selected field). Without a
    # passing fixture that carries it, a silent drop of route_resolution_id from
    # shadow_projection would stay green; here the hand-authored golden includes
    # it, so a hypothetical drop DIVERGES (optional-presence-mismatch) and
    # BLOCKS. The matching resolution id is seeded so the route_resolved event's
    # FK/gate passes.
    run_id = "run.clean-terminal"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T00:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T00:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "route_resolved", "occurred_at": "2026-07-01T00:00:03Z",
         "dispatch_id": "d0", "attempt_id": "a0", "route_resolution_id": "rr0"},
        {"event_type": "attempt_succeeded", "occurred_at": "2026-07-01T00:00:04Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "run_completed", "occurred_at": "2026-07-01T00:00:05Z"},
    ]
    # HAND-AUTHORED LITERAL golden projection (the independent witness of what
    # shadow_projection SHOULD produce). Typed out by hand — NOT derived from
    # `events`. Optionals appear ONLY where they should: dispatch_id from
    # seq 0 on, attempt_id from seq 1 on, route_resolution_id ONLY on the
    # route_resolved event (seq 2). run_completed (seq 4) carries no optionals.
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T00:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T00:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "route_resolved",
         "emitted_at": "2026-07-01T00:00:03Z", "dispatch_id": "d0",
         "attempt_id": "a0", "route_resolution_id": "rr0"},
        {"run_id": run_id, "sequence": 3, "event_type": "attempt_succeeded",
         "emitted_at": "2026-07-01T00:00:04Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 4, "event_type": "run_completed",
         "emitted_at": "2026-07-01T00:00:05Z"},
    ]
    return {
        "class": CLEAN_TERMINAL,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0")], "resolutions": ["rr0"],
                       "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "clean-terminal",
        "expected_pass": True,
        "partial": False,
        "note": ("complete run ending at run_completed; every attempt terminal. "
                 "Carries a route_resolved event so route_resolution_id is "
                 "exercised on the shadow side of a PASSING fixture."),
    }


def _recoverable_open():
    # No run-terminal event, no attempt mid-flight: a dispatch with no started
    # attempt -> recoverable-open (a structurally valid partial store).
    run_id = "run.recoverable-open"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T01:00:01Z",
         "dispatch_id": "d0"},
    ]
    # HAND-AUTHORED LITERAL golden (independent witness, not derived from events).
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T01:00:01Z", "dispatch_id": "d0"},
    ]
    return {
        "class": RECOVERABLE_OPEN,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [], "resolutions": [], "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "recoverable-open",
        "expected_pass": True,
        "partial": True,
        "note": "dispatch created, no attempt started, no run-terminal event.",
    }


def _recoverable_open_mid_cancel():
    # S1 mid-cancel crash window: attempt-scoped `cancelled` exists, no
    # run-terminal event -> recoverable-open. Also serves as a partial store.
    run_id = "run.mid-cancel"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T02:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T02:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "cancelled", "occurred_at": "2026-07-01T02:00:03Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
    ]
    # HAND-AUTHORED LITERAL golden (independent witness, not derived from events).
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T02:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T02:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "cancelled",
         "emitted_at": "2026-07-01T02:00:03Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
    ]
    return {
        "class": RECOVERABLE_OPEN_MID_CANCEL,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0")], "resolutions": [],
                       "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "recoverable-open",
        "expected_pass": True,
        "partial": True,
        "note": ("mid-cancel crash window: attempt-scoped cancelled present, "
                 "run-terminal event missing -> recoverable-open (also a "
                 "partial store)."),
    }


def _recoverable_interrupted_attempt():
    # attempt_started (and submitted) with no attempt-terminal event and no
    # run-terminal event -> recoverable-interrupted-attempt.
    run_id = "run.interrupted"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T03:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T03:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "attempt_submitted", "occurred_at": "2026-07-01T03:00:03Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
    ]
    # HAND-AUTHORED LITERAL golden (independent witness, not derived from events).
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T03:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T03:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "attempt_submitted",
         "emitted_at": "2026-07-01T03:00:03Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
    ]
    return {
        "class": RECOVERABLE_INTERRUPTED_ATTEMPT,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0")], "resolutions": [],
                       "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "recoverable-interrupted-attempt",
        "expected_pass": True,
        "partial": True,
        "note": ("attempt started+submitted, no attempt-terminal, no "
                 "run-terminal -> recoverable-interrupted-attempt."),
    }


def _terminal_unrecoverable():
    # S1 §4.1.1 internal-inconsistency arm: a run-terminal event (run_completed)
    # is present OVER an attempt that never reached an attempt-terminal event.
    # Every individual event is matrix-legal, so the gated writer admits the
    # seed; classify_run reports terminal-unrecoverable. The harness MUST treat
    # this as a BLOCKER (never a recorded-delta) — S5 §4.2.
    run_id = "run.terminal-unrecoverable"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T04:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T04:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        # run claims done while a0 is still non-terminal in the ledger:
        {"event_type": "run_completed", "occurred_at": "2026-07-01T04:00:03Z"},
    ]
    # HAND-AUTHORED LITERAL golden. It MATCHES the store's true projection
    # byte-for-byte (both sides encode the same corrupt history) — so the block
    # is attributable to the recovery CLASS (terminal-unrecoverable), NOT to a
    # projection-field mismatch. Typed by hand, not derived from events.
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T04:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T04:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "run_completed",
         "emitted_at": "2026-07-01T04:00:03Z"},
    ]
    return {
        "class": TERMINAL_UNRECOVERABLE,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0")], "resolutions": [],
                       "events": events},
        "reconstruction_input": reconstruction_input,
        # The projections still MATCH (both sides encode the same corrupt
        # history), so the byte comparison passes; the corruption is surfaced by
        # the recovery classifier, and the harness maps terminal-unrecoverable
        # to a BLOCKER disposition (never recorded-delta).
        "expected_recovery": "terminal-unrecoverable",
        "expected_pass": False,   # harness blocks on the corrupt recovery class
        "partial": False,
        "note": ("run_completed over a still-open attempt -> internal "
                 "inconsistency -> terminal-unrecoverable; harness BLOCKS."),
    }


def _retry_chain_spine():
    # A retry path: retry_scheduled carries dispatch_id + attempt_id (the S1/S2
    # writer-side spine rule). A spine-less chain event is rejected at the gate,
    # so the seed proves the spine is carried through to the projection.
    run_id = "run.retry-chain"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T05:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T05:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "attempt_failed", "occurred_at": "2026-07-01T05:00:03Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "retry_scheduled", "occurred_at": "2026-07-01T05:00:04Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T05:00:05Z",
         "dispatch_id": "d0", "attempt_id": "a1"},
        {"event_type": "attempt_succeeded", "occurred_at": "2026-07-01T05:00:06Z",
         "dispatch_id": "d0", "attempt_id": "a1"},
        {"event_type": "run_completed", "occurred_at": "2026-07-01T05:00:07Z"},
    ]
    # HAND-AUTHORED LITERAL golden (independent witness). The retry_scheduled
    # event (seq 3) MUST carry the dispatch_id + attempt_id spine (S1/S2); the
    # golden types it out so a dropped spine field on either side blocks.
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T05:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T05:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "attempt_failed",
         "emitted_at": "2026-07-01T05:00:03Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 3, "event_type": "retry_scheduled",
         "emitted_at": "2026-07-01T05:00:04Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 4, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T05:00:05Z", "dispatch_id": "d0",
         "attempt_id": "a1"},
        {"run_id": run_id, "sequence": 5, "event_type": "attempt_succeeded",
         "emitted_at": "2026-07-01T05:00:06Z", "dispatch_id": "d0",
         "attempt_id": "a1"},
        {"run_id": run_id, "sequence": 6, "event_type": "run_completed",
         "emitted_at": "2026-07-01T05:00:07Z"},
    ]
    return {
        "class": RETRY_CHAIN_SPINE,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0"), ("a1", "d0")],
                       "resolutions": [], "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "clean-terminal",
        "expected_pass": True,
        "partial": False,
        "note": ("retry_scheduled carries dispatch_id + attempt_id (S1/S2 "
                 "spine); the projection must carry the same spine on both "
                 "sides."),
    }


def _fallback_chain_spine():
    run_id = "run.fallback-chain"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T06:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T06:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "attempt_failed", "occurred_at": "2026-07-01T06:00:03Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "fallback_selected", "occurred_at": "2026-07-01T06:00:04Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T06:00:05Z",
         "dispatch_id": "d0", "attempt_id": "a1"},
        {"event_type": "attempt_succeeded", "occurred_at": "2026-07-01T06:00:06Z",
         "dispatch_id": "d0", "attempt_id": "a1"},
        {"event_type": "run_completed", "occurred_at": "2026-07-01T06:00:07Z"},
    ]
    # HAND-AUTHORED LITERAL golden (independent witness). The fallback_selected
    # event (seq 3) MUST carry the dispatch_id + attempt_id spine (S1/S2).
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T06:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T06:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "attempt_failed",
         "emitted_at": "2026-07-01T06:00:03Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 3, "event_type": "fallback_selected",
         "emitted_at": "2026-07-01T06:00:04Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 4, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T06:00:05Z", "dispatch_id": "d0",
         "attempt_id": "a1"},
        {"run_id": run_id, "sequence": 5, "event_type": "attempt_succeeded",
         "emitted_at": "2026-07-01T06:00:06Z", "dispatch_id": "d0",
         "attempt_id": "a1"},
        {"run_id": run_id, "sequence": 6, "event_type": "run_completed",
         "emitted_at": "2026-07-01T06:00:07Z"},
    ]
    return {
        "class": FALLBACK_CHAIN_SPINE,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0"), ("a1", "d0")],
                       "resolutions": [], "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "clean-terminal",
        "expected_pass": True,
        "partial": False,
        "note": ("fallback_selected carries dispatch_id + attempt_id (S1/S2 "
                 "spine)."),
    }


def _partial_store():
    # A distinct structurally-valid-but-incomplete store (recoverable-open):
    # attempt started then reached an attempt-terminal event, but no run-terminal
    # event was appended. The report must NAME it as partial.
    run_id = "run.partial"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T07:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T07:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "attempt_succeeded", "occurred_at": "2026-07-01T07:00:03Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        # NO run-terminal event: the run is operationally incomplete.
    ]
    # HAND-AUTHORED LITERAL golden (independent witness, not derived from events).
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T07:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T07:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "attempt_succeeded",
         "emitted_at": "2026-07-01T07:00:03Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
    ]
    return {
        "class": PARTIAL_STORE,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0")], "resolutions": [],
                       "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "recoverable-open",
        "expected_pass": True,
        "partial": True,
        "note": ("attempt succeeded but no run-terminal event appended: "
                 "structurally valid, operationally incomplete -> the report "
                 "names it partial; cannot look identical to a complete run."),
    }


def _known_divergent_pair():
    # The LIVE NEGATIVE CONTROL (S5 §4.5). The store-seed is a clean run; the
    # reconstruction-input is authored from the SAME history but deliberately
    # mutated in EXACTLY ONE selected field — route_resolution_id on the
    # route_resolved event — with all non-selected metadata held harmless. The
    # comparator MUST block and the report MUST name `route_resolution_id`.
    run_id = "run.known-divergent"
    events = [
        {"event_type": "dispatch_created", "occurred_at": "2026-07-01T08:00:01Z",
         "dispatch_id": "d0"},
        {"event_type": "attempt_started", "occurred_at": "2026-07-01T08:00:02Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "route_resolved", "occurred_at": "2026-07-01T08:00:03Z",
         "dispatch_id": "d0", "attempt_id": "a0", "route_resolution_id": "rr0"},
        {"event_type": "attempt_succeeded", "occurred_at": "2026-07-01T08:00:04Z",
         "dispatch_id": "d0", "attempt_id": "a0"},
        {"event_type": "run_completed", "occurred_at": "2026-07-01T08:00:05Z"},
    ]
    # HAND-AUTHORED LITERAL golden. It is typed out to MATCH the store's true
    # projection in every field EXCEPT ONE: route_resolution_id on the
    # route_resolved event (seq 2) is deliberately `rr-DIVERGENT` instead of the
    # store's true `rr0`. Every other field is identical to the true projection,
    # so the comparator's block is attributable to EXACTLY this selected field.
    # (Not derived from `events`: it is an independent literal that intentionally
    # disagrees in one place.)
    reconstruction_input = [
        {"run_id": run_id, "sequence": 0, "event_type": "dispatch_created",
         "emitted_at": "2026-07-01T08:00:01Z", "dispatch_id": "d0"},
        {"run_id": run_id, "sequence": 1, "event_type": "attempt_started",
         "emitted_at": "2026-07-01T08:00:02Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 2, "event_type": "route_resolved",
         "emitted_at": "2026-07-01T08:00:03Z", "dispatch_id": "d0",
         "attempt_id": "a0", "route_resolution_id": "rr-DIVERGENT"},
        {"run_id": run_id, "sequence": 3, "event_type": "attempt_succeeded",
         "emitted_at": "2026-07-01T08:00:04Z", "dispatch_id": "d0",
         "attempt_id": "a0"},
        {"run_id": run_id, "sequence": 4, "event_type": "run_completed",
         "emitted_at": "2026-07-01T08:00:05Z"},
    ]
    return {
        "class": KNOWN_DIVERGENT_PAIR,
        "run_id": run_id,
        "store_seed": {"run_id": run_id, "dispatches": ["d0"],
                       "attempts": [("a0", "d0")], "resolutions": ["rr0"],
                       "events": events},
        "reconstruction_input": reconstruction_input,
        "expected_recovery": "clean-terminal",
        "expected_pass": False,        # MUST block
        "diverging_field": "route_resolution_id",
        "partial": False,
        "note": ("live negative control: reconstruction differs from the store "
                 "in EXACTLY ONE selected field (route_resolution_id) on the "
                 "route_resolved event; comparator MUST block and name it."),
    }


_BUILDERS = {
    CLEAN_TERMINAL: _clean_terminal,
    RECOVERABLE_OPEN: _recoverable_open,
    RECOVERABLE_OPEN_MID_CANCEL: _recoverable_open_mid_cancel,
    RECOVERABLE_INTERRUPTED_ATTEMPT: _recoverable_interrupted_attempt,
    TERMINAL_UNRECOVERABLE: _terminal_unrecoverable,
    RETRY_CHAIN_SPINE: _retry_chain_spine,
    FALLBACK_CHAIN_SPINE: _fallback_chain_spine,
    PARTIAL_STORE: _partial_store,
    KNOWN_DIVERGENT_PAIR: _known_divergent_pair,
}


def all_fixtures():
    """Return the full corpus as an ordered list of fixture dicts (one per
    S5 §4.2 row, in FIXTURE_CLASSES order). Deterministic."""
    return [_BUILDERS[name]() for name in FIXTURE_CLASSES]


def fixture(name):
    """Return one fixture dict by class name."""
    if name not in _BUILDERS:
        raise KeyError(f"unknown fixture class {name!r}")
    return _BUILDERS[name]()


# ==========================================================================
# Store seeding — replay a store-seed through the GATED public writer and
# return the live store. Read/write only through the public API; no raw SQL.
# ==========================================================================
def seed_store(store_seed, store_factory):
    """Build a live run-state store from a declarative store-seed using ONLY the
    gated public writer. `store_factory()` returns a fresh RunStateStore (the
    caller supplies it so this module holds no store import responsibility and
    stays trivially read-only over the projection).

    Bulids the FK spine (run/dispatch/attempt), any route_resolutions, then
    replays the events in order under the CAS discipline (sequence == append
    index; expected_prior_sequence == index-1). Returns the store.
    """
    store = store_factory()
    run_id = store_seed["run_id"]
    store.init_run(run_id, "2026-07-01T00:00:00Z")
    for d in store_seed["dispatches"]:
        store.add_dispatch(d, run_id, "2026-07-01T00:00:00Z")
    for attempt_id, dispatch_id in store_seed["attempts"]:
        store.add_attempt(attempt_id, dispatch_id, run_id,
                          "2026-07-01T00:00:00Z")
    # Route resolutions bind to the FIRST attempt (the seeds that need a
    # route_resolved event have exactly one resolution on a0/d0).
    for rr_id in store_seed["resolutions"]:
        a0 = store_seed["attempts"][0]
        resolution = _base_resolution(run_id, rr_id, a0[1], a0[0], store)
        store.put_route_resolution(resolution)
    for i, ev in enumerate(store_seed["events"]):
        event = dict(ev)
        event["run_id"] = run_id
        event["sequence"] = i
        store.append_event(
            event, expected_prior_sequence=(i - 1 if i > 0 else None))
    return store


def _base_resolution(run_id, rr_id, dispatch_id, attempt_id, store):
    """A minimal content-addressed route_resolution for a route_resolved event.
    The content hash is computed by the store's own frozen helper so the seed
    passes Gate 1 unchanged."""
    from run_state_store import compute_route_resolution_sha256  # noqa: E402
    res = {
        "route_resolution_id": rr_id,
        "run_id": run_id,
        "dispatch_id": dispatch_id,
        "attempt_id": attempt_id,
        "plan_digest": "sha256:" + ("a" * 64),
        "policy_digest": "sha256:" + ("b" * 64),
        "catalog_snapshot_hash": "sha256:" + ("c" * 64),
        "resolver_version": "resolver.v1",
        "requested_model_id": "model.req",
        "selected_catalog_model_id": "model.sel",
        "provider_returned_model_id": "model.ret",
        "execution_policy": {
            "workspace_access": "read-only",
            "network_access": "provider-egress",
            "shell_permissions": "none",
            "secret_path_access": "env-refs-only",
            "sandbox_policy": "local-sandbox",
        },
    }
    res["route_resolution_sha256"] = compute_route_resolution_sha256(res)
    return res
