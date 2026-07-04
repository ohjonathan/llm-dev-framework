#!/usr/bin/env python3
"""run_state_retrieval.py — v2 Wave 3 (C3) receipt -> attempt-chain retrieval.

WHAT THIS IS (S1 §4.4, closure #88)
-----------------------------------
A READ-ONLY helper: given a receipt's `route_resolution_sha256`, it
deterministically reconstructs the ordered dispatch-attempt / fallback / retry
chain under the parent dispatch from `run_event_log`. No engine change, no new
write path.

LOOKUP DIRECTION (S1 §4.5 #88): receipt -> held run-state -> binding, NEVER
re-derived from prompt text. #88 uses this so a round-2+ dispatch auto-binds the
prior round's artifact path from held state (reading the resolved chain off the
prior round's receipt), firing the drift guard ONLY on genuine drift — no false
`exit 64`.

THE RETRIEVAL WALK (S1 §4.4)
----------------------------
  1. Resolve the resolution: look up the route_resolutions row whose
     route_resolution_sha256 == the receipt's value, via the store's SUPPORTED
     read-only accessor `resolution_by_hash` (NOT the private `_ro`; S1 §4.4
     step 1). Absent row => DANGLING binding: return an explicit WARNING-class
     unresolved result (empty chain), never a hard failure, receipt NEVER
     restamped (L4 §1.2 dangling-hash policy; SC-7).
  2. Find the parent dispatch: read the resolved row's spine tuple
     (run_id, dispatch_id, attempt_id).
  3. Retrieve the ordered chain: read events(run_id) (already sequence-ordered)
     and filter to dispatch_id in Python. sequence order IS the authoritative
     chain order — no timestamp/id heuristic.
  4. Return: an ordered list of shadow_projection-shaped DICTS (run_id,
     sequence, event_type, emitted_at always; dispatch_id / attempt_id /
     route_resolution_id only when non-null).

A receipt binds to the chain ONLY by route_resolution_sha256 CONTENT, never by
run_id string equality (L4 §4 naming-collision rule).

TAMPER WALL (S1 §8): retrieval reads run-state to ANSWER A QUERY about a
receipt; it never promotes run-state into evidence and raises no
evidence_trust_tier. A forged / dangling hash changes NO strict-P3 verdict.

READ-ONLY / EH-8: imports run_state_store READ-ONLY, holds no writable handle,
raises (never bare-exits) in library code. STDLIB ONLY.
"""

# The chain event types read back under a dispatch (all frozen enum values).
_CHAIN_EVENT_TYPES = frozenset({
    "dispatch_created", "attempt_started", "route_resolved",
    "attempt_submitted", "attempt_succeeded", "attempt_failed",
    "retry_scheduled", "fallback_selected", "cancelled",
})

# S1 §4.4 writer-side dispatch-chain spine rule: a chain-participating
# retry_scheduled / fallback_selected MUST carry dispatch_id + attempt_id. The
# frozen event matrix permits these two WITHOUT dispatch_id, so a spine-less one
# would silently vanish from the dispatch-filtered chain. This set names the two
# event types the writer-side check guards.
_SPINE_RULE_EVENT_TYPES = frozenset({"retry_scheduled", "fallback_selected"})


class SpineRuleViolation(Exception):
    """Writer-side dispatch-chain spine rule (S1 §4.4): a chain-participating
    retry_scheduled / fallback_selected event lacking dispatch_id (and/or
    attempt_id) is out-of-contract for the C3 slice — rejected here, never
    silently admitted, so it cannot drop from the dispatch-filtered chain."""


def check_chain_event_spine(event):
    """Writer-side spine-rule check (S1 §4.4; negative fixture #6). Call this on
    a retry_scheduled / fallback_selected event BEFORE it is appended: it
    RAISEs SpineRuleViolation if the event omits dispatch_id or attempt_id.

    This is a strictly NARROWER writer rule layered on top of the frozen matrix
    (which lacks a required-field rule for these two types). It adds no schema
    column and loosens nothing. Non-chain event types pass through unchecked
    (the frozen matrix already governs them).
    """
    etype = event.get("event_type")
    if etype not in _SPINE_RULE_EVENT_TYPES:
        return
    missing = [f for f in ("dispatch_id", "attempt_id")
               if not event.get(f)]
    if missing:
        raise SpineRuleViolation(
            f"writer-side dispatch-chain spine rule (S1 §4.4): a "
            f"chain-participating {etype!r} event MUST carry dispatch_id + "
            f"attempt_id; missing {missing!r}. A spine-less chain event would "
            f"vanish from the dispatch-filtered retrieval chain and is rejected "
            f"(never silently admitted).")


def _projection_row(event):
    """Build one shadow_projection-shaped dict from an events(run_id) row
    (mirrors RunStateStore.shadow_projection EXACTLY, incl. run_id + emitted_at
    mapped from occurred_at). Optional spine ids appear only when non-null."""
    item = {
        "run_id": event["run_id"],
        "sequence": event["sequence"],
        "event_type": event["event_type"],
        "emitted_at": event["occurred_at"],
    }
    for opt in ("dispatch_id", "attempt_id", "route_resolution_id"):
        if event.get(opt) is not None:
            item[opt] = event[opt]
    return item


class RetrievalResult:
    """The result of a receipt -> attempt-chain retrieval (S1 §4.4 step 4).

    Attributes
    ----------
    resolved : bool
        True iff the route_resolution_sha256 resolved to a committed row.
        False for a DANGLING binding (well-formed but unresolvable hash).
    warning : str | None
        A WARNING-class message for a dangling binding, else None. A dangling
        binding is NOT a hard failure — the receipt is never restamped.
    chain : list[dict]
        The ordered (sequence) shadow_projection-shaped chain under the parent
        dispatch. EMPTY for a dangling binding.
    run_id / dispatch_id / attempt_id : str | None
        The resolved spine tuple (None when unresolved).
    route_resolution_sha256 : str
        The entry key (echoed for traceability; never mutated/restamped).
    """

    __slots__ = (
        "resolved", "warning", "chain",
        "run_id", "dispatch_id", "attempt_id", "route_resolution_sha256",
    )

    def __init__(self, route_resolution_sha256, resolved, warning=None,
                 chain=None, run_id=None, dispatch_id=None, attempt_id=None):
        self.route_resolution_sha256 = route_resolution_sha256
        self.resolved = resolved
        self.warning = warning
        self.chain = chain if chain is not None else []
        self.run_id = run_id
        self.dispatch_id = dispatch_id
        self.attempt_id = attempt_id

    @property
    def is_dangling(self):
        """True iff this is the WARNING-class unresolved (dangling) result."""
        return not self.resolved


def retrieve_chain(store, route_resolution_sha256):
    """Retrieve the ordered dispatch-attempt chain for a receipt's
    route_resolution_sha256 (S1 §4.4). Read-only; deterministic.

    Returns a RetrievalResult. A well-formed-but-unresolvable hash yields a
    WARNING-class dangling result (resolved=False, empty chain), NEVER a hard
    error and NEVER a receipt restamp.
    """
    if not isinstance(route_resolution_sha256, str) \
            or not route_resolution_sha256:
        # A malformed entry key is a caller bug (not a dangling binding).
        raise ValueError(
            "retrieve_chain requires a non-empty route_resolution_sha256 "
            "string (the receipt's content-addressed entry key)")

    # Step 1 — resolve the resolution via the SUPPORTED read-only accessor.
    row = store.resolution_by_hash(route_resolution_sha256)
    if row is None:
        # Dangling binding — L4 §1.2: accepted-but-warned, receipt untouched.
        return RetrievalResult(
            route_resolution_sha256=route_resolution_sha256,
            resolved=False,
            warning=(
                f"dangling route_resolution_sha256 {route_resolution_sha256}: "
                f"no committed route_resolutions row resolves it (WARNING-class "
                f"unresolved; receipt not restamped, no strict-P3 verdict "
                f"changed)."),
            chain=[],
        )

    # Step 2 — read the resolved row's spine tuple.
    run_id = row["run_id"]
    dispatch_id = row["dispatch_id"]
    attempt_id = row["attempt_id"]

    # Step 3 — ordered chain: events(run_id) is sequence-ordered; filter to the
    # parent dispatch_id in Python (S1 §4.4 step 3 recommended default). Include
    # events under this dispatch: dispatch-scoped (dispatch_created) and
    # attempt-scoped events for attempts under this dispatch.
    chain = [
        _projection_row(ev)
        for ev in store.events(run_id)
        if ev.get("dispatch_id") == dispatch_id
        and ev.get("event_type") in _CHAIN_EVENT_TYPES
    ]

    # Step 4 — return the ordered shadow_projection-shaped chain.
    return RetrievalResult(
        route_resolution_sha256=route_resolution_sha256,
        resolved=True,
        warning=None,
        chain=chain,
        run_id=run_id,
        dispatch_id=dispatch_id,
        attempt_id=attempt_id,
    )
