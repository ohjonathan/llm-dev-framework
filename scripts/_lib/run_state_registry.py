#!/usr/bin/env python3
"""run_state_registry.py — v2 Wave 3 (C3) cross-run in-flight registry (#89).

WHAT THIS IS (S1 §4.5, closure #89)
-----------------------------------
#89 is: a dispatch through the wrapper self-collides with its own in-flight
inventory entry because nothing distinguishes in-flight runs from completed
inventory. S1's recovery classifier (run_state_recovery.py) supplies the
IN-FLIGHT DEFINITION this registry needs, defined ACROSS ALL RUNS in the store
(not just the newest). This module is the registry OBJECT that partitions the
whole committed store so the wrapper no longer self-collides.

THE PARTITION (S1 §4.5)
-----------------------
  in-flight            <=> recovery state is recoverable-open OR
                           recoverable-interrupted-attempt (no run-terminal
                           event yet).
  completed-inventory  <=> recovery state is clean-terminal (a run-terminal
                           event present with every attempt attempt-terminal).
  quarantined          <=> recovery state is terminal-unrecoverable (neither
                           in-flight nor completed; held for operator
                           inspection).

Because the classifier runs over EVERY `runs` row the store names, the
in-flight/completed partition is a CROSS-RUN property of the whole committed
store — exactly what a registry distinguishing in-flight runs from completed
inventory requires.

This is a CLASSIFICATION, not a scheduling-authority decision — it does not
decide when to retry/abandon (that is S2 policy) and does not flip C5
scheduling authority. READ-ONLY: it consumes the classifier's read-only output
and adds no write path. EH-8: raises in library code, never bare-exits.
"""

from run_state_recovery import (
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
    TERMINAL_UNRECOVERABLE,
    classify_store,
)

# Registry bucket names (S1 §4.5).
IN_FLIGHT = "in-flight"
COMPLETED_INVENTORY = "completed-inventory"
QUARANTINED = "quarantined"

REGISTRY_BUCKETS = frozenset({IN_FLIGHT, COMPLETED_INVENTORY, QUARANTINED})

# The recovery-state -> registry-bucket mapping (S1 §4.5). Total over the four
# recovery states; a state missing here is a contract drift the classifier
# would have to introduce.
_STATE_TO_BUCKET = {
    RECOVERABLE_OPEN: IN_FLIGHT,
    RECOVERABLE_INTERRUPTED_ATTEMPT: IN_FLIGHT,
    CLEAN_TERMINAL: COMPLETED_INVENTORY,
    TERMINAL_UNRECOVERABLE: QUARANTINED,
}


class RegistryError(Exception):
    """Raised (EH-8) when the registry cannot partition the store."""


def bucket_for_state(recovery_state):
    """Map one recovery state to its registry bucket (S1 §4.5). Raises
    RegistryError on an unknown state (fail-closed — a new recovery state must
    be explicitly bucketed, never silently dropped)."""
    try:
        return _STATE_TO_BUCKET[recovery_state]
    except KeyError as e:
        raise RegistryError(
            f"unmapped recovery state {recovery_state!r}: every recovery state "
            f"must map to exactly one registry bucket (S1 §4.5)") from e


def build_registry(store):
    """Partition EVERY run in the committed store into the three registry
    buckets (S1 §4.5). Returns a dict:

        {
          "in-flight":            [run_id, ...],   # recoverable-*
          "completed-inventory":  [run_id, ...],   # clean-terminal
          "quarantined":          [run_id, ...],   # terminal-unrecoverable
          "by_run":               {run_id: recovery_state, ...},
        }

    Lists are ordered by run_id (classify_store is deterministic). Read-only;
    never mutates the store. This is the surface a wrapper consults to know
    whether a run is already in-flight (and must therefore NOT be re-dispatched
    as if it were fresh inventory), closing the #89 self-collision.
    """
    by_run = classify_store(store)
    registry = {
        IN_FLIGHT: [],
        COMPLETED_INVENTORY: [],
        QUARANTINED: [],
        "by_run": by_run,
    }
    for run_id, state in by_run.items():
        registry[bucket_for_state(state)].append(run_id)
    return registry


def is_in_flight(store, run_id):
    """True iff `run_id` classifies in-flight (recoverable-*). The #89
    predicate: a wrapper calls this before treating a run as fresh inventory so
    it does not self-collide with its own in-flight entry. Read-only."""
    from run_state_recovery import classify_run
    return bucket_for_state(classify_run(store, run_id)) == IN_FLIGHT
