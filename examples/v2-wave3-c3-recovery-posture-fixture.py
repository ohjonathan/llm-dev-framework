#!/usr/bin/env python3
"""v2 Wave 3 C3 — recovery classifier + verify-all posture fixture (S1 §4.1/§4.3).

POSITIVE proof that the C3 recovery classifier and the verify-run-state posture
check resolve the three verify-all postures correctly over per-posture
fixture-stores (S1 §4.3 Q4a invocation contract — dedicated stores built at
fixture time, enumerated read-only):

  COMPLETE store (all runs clean-terminal)      -> POSTURE_PASS, exit 0, NO
                                                   partial-state report line.
  PARTIAL store (>= 1 recoverable-* run)        -> POSTURE_REPORTED-PARTIAL,
                                                   exit 0, an explicit report
                                                   line NAMING each partial run
                                                   + its recovery state
                                                   (no-silent-green).
  CORRUPT store (sequence gap / unrecoverable)  -> POSTURE_FAIL, exit 1.

Also asserts the classifier's four states directly and its read-only /
determinism properties (S1 §4.1 acceptance criteria):
  * newest run ends at attempt_submitted -> recoverable-interrupted-attempt;
  * mid-cancel window (attempt-scoped cancelled, no run-terminal) ->
    recoverable-open (NOT quarantined);
  * newest run ends at run_completed -> clean-terminal;
  * deliberate sequence gap -> terminal-unrecoverable;
  * re-running the classifier is byte-identical (determinism) and the store row
    count is unchanged (read-only proof).

FAIL-CLOSED: exits NONZERO if any posture/classification is wrong. Edits NO
engine/frozen file: imports the C3 read-only modules + run_state_store and
ASSERTS.
"""

import os
import sqlite3
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root

ROOT = bundle_root(__file__)
sys.path.insert(0, str(ROOT / "scripts" / "_lib"))

from run_state_store import RunStateStore  # noqa: E402
from run_state_recovery import (  # noqa: E402
    classify_run,
    classify_store,
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
    TERMINAL_UNRECOVERABLE,
)
from run_state_registry import (  # noqa: E402
    build_registry,
    IN_FLIGHT,
    COMPLETED_INVENTORY,
    QUARANTINED,
)
from run_state_posture import (  # noqa: E402
    assess_store,
    POSTURE_PASS,
    POSTURE_REPORTED_PARTIAL,
    POSTURE_FAIL,
    EXIT_OK,
    EXIT_FAIL,
)


def _check(cond, label, failures):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


class _Builder:
    """Tiny helper to append gap-free events to a run via the gated API."""

    def __init__(self, store, run_id):
        self.store = store
        self.run_id = run_id
        self.seq = 0

    def ev(self, event_type, **kw):
        event = {"run_id": self.run_id, "sequence": self.seq,
                 "event_type": event_type, "occurred_at": "2026-07-03T00:00:00Z"}
        event.update(kw)
        prior = None if self.seq == 0 else self.seq - 1
        self.store.append_event(event, expected_prior_sequence=prior)
        self.seq += 1


def _seed(store, run_id, dispatch_id="d1", *attempts):
    store.init_run(run_id, "2026-07-03T00:00:00Z")
    store.add_dispatch(dispatch_id, run_id, "2026-07-03T00:00:00Z")
    for att in attempts:
        store.add_attempt(att, dispatch_id, run_id, "2026-07-03T00:00:00Z")
    return _Builder(store, run_id)


def _ids(run_id):
    """Per-run-unique dispatch/attempt ids (dispatch_id/attempt_id are globally
    unique PKs, so multi-run stores must not reuse 'd1'/'a1')."""
    slug = run_id.replace(".", "-")
    return f"d.{slug}", f"a.{slug}"


def build_clean_terminal(store, run_id="run.clean"):
    d, a = _ids(run_id)
    b = _seed(store, run_id, d, a)
    b.ev("run_created")
    b.ev("dispatch_created", dispatch_id=d)
    b.ev("attempt_started", dispatch_id=d, attempt_id=a)
    b.ev("attempt_submitted", dispatch_id=d, attempt_id=a)
    b.ev("attempt_succeeded", dispatch_id=d, attempt_id=a)
    b.ev("run_completed")


def build_interrupted_attempt(store, run_id="run.interrupted"):
    d, a = _ids(run_id)
    b = _seed(store, run_id, d, a)
    b.ev("run_created")
    b.ev("dispatch_created", dispatch_id=d)
    b.ev("attempt_started", dispatch_id=d, attempt_id=a)
    b.ev("attempt_submitted", dispatch_id=d, attempt_id=a)  # no terminal


def build_recoverable_open_midcancel(store, run_id="run.midcancel"):
    d, a = _ids(run_id)
    b = _seed(store, run_id, d, a)
    b.ev("run_created")
    b.ev("dispatch_created", dispatch_id=d)
    b.ev("attempt_started", dispatch_id=d, attempt_id=a)
    # attempt-scoped cancelled written (step 2) but NO run-terminal event (step 3
    # crash) -> recoverable-open, not quarantined.
    b.ev("cancelled", dispatch_id=d, attempt_id=a)


def classifier_state_checks(failures):
    print("--- S1 §4.1: four recovery states (direct) ---")
    with RunStateStore(":memory:") as s:
        build_clean_terminal(s)
        _check(classify_run(s, "run.clean") == CLEAN_TERMINAL,
               "run_completed -> clean-terminal", failures)
    with RunStateStore(":memory:") as s:
        build_interrupted_attempt(s)
        _check(classify_run(s, "run.interrupted") == RECOVERABLE_INTERRUPTED_ATTEMPT,
               "attempt_submitted (no terminal) -> recoverable-interrupted-attempt",
               failures)
    with RunStateStore(":memory:") as s:
        build_recoverable_open_midcancel(s)
        _check(classify_run(s, "run.midcancel") == RECOVERABLE_OPEN,
               "mid-cancel window (attempt cancelled, no run-terminal) -> "
               "recoverable-open (NOT quarantined)", failures)


def determinism_and_readonly(failures):
    print("--- S1 §4.1: determinism + read-only proof ---")
    with RunStateStore(":memory:") as s:
        build_clean_terminal(s, "run.a")
        build_interrupted_attempt(s, "run.b")
        before = {t: s.read_only_query(f"SELECT count(*) c FROM {t}")[0]["c"]
                  for t in ("runs", "dispatches", "attempts", "run_event_log",
                            "route_resolutions")}
        first = classify_store(s)
        second = classify_store(s)
        after = {t: s.read_only_query(f"SELECT count(*) c FROM {t}")[0]["c"]
                 for t in ("runs", "dispatches", "attempts", "run_event_log",
                           "route_resolutions")}
        _check(first == second, "classify_store is deterministic (identical "
               "output twice)", failures)
        _check(before == after, "classify_store is read-only (row counts "
               "unchanged)", failures)


def posture_checks(failures):
    print("--- S1 §4.3: verify-all posture (PASS / REPORTED-PARTIAL / FAIL) ---")

    # COMPLETE -> PASS, exit 0, no partial-state line.
    with RunStateStore(":memory:") as s:
        build_clean_terminal(s, "run.c1")
        build_clean_terminal(s, "run.c2")
        r = assess_store(s)
        _check(r.posture == POSTURE_PASS and r.exit_code == EXIT_OK,
               "complete store -> POSTURE_PASS, exit 0", failures)
        _check(r.report_lines == [],
               "complete store emits NO partial-state report line "
               "(no-silent-green: absence is the PASS signal)", failures)

    # PARTIAL -> REPORTED-PARTIAL, exit 0, names each partial run.
    with RunStateStore(":memory:") as s:
        build_clean_terminal(s, "run.ok")
        build_interrupted_attempt(s, "run.partial")
        build_recoverable_open_midcancel(s, "run.open")
        r = assess_store(s)
        _check(r.posture == POSTURE_REPORTED_PARTIAL and r.exit_code == EXIT_OK,
               "partial store -> POSTURE_REPORTED-PARTIAL, exit 0 (Q1(b): not a "
               "build failure)", failures)
        joined = "\n".join(r.report_lines)
        _check("run.partial" in joined and RECOVERABLE_INTERRUPTED_ATTEMPT in joined,
               "partial report NAMES 'run.partial' + its recovery state "
               "(no-silent-green)", failures)
        _check("run.open" in joined and RECOVERABLE_OPEN in joined,
               "partial report NAMES 'run.open' + recoverable-open", failures)
        _check("run.ok" not in joined,
               "clean run is NOT named in the partial report", failures)

    # CORRUPT (sequence gap) -> FAIL, exit 1.
    path = tempfile.mktemp(suffix=".c3corrupt.sqlite3")
    try:
        with RunStateStore(path) as s:
            b = _seed(s, "run.gap", "d1", "a1")
            b.ev("run_created")
        # Inject a GAP via a SEPARATE raw connection (the store has no reachable
        # connection). The append-only triggers block UPDATE/DELETE, but a raw
        # INSERT at a non-head sequence is blocked by CAS too — so to build a
        # committed-but-corrupt store we disable the CAS trigger on THIS raw
        # connection's view is not possible; instead we craft the gap by
        # dropping the CAS trigger is a frozen file. So we simulate corruption
        # the classifier must detect: tamper next_sequence to mismatch count.
        raw = sqlite3.connect(path)
        raw.execute("PRAGMA foreign_keys = ON;")
        # next_sequence != count(events) is a corruption signal the classifier
        # detects (S1 §4.1 recovery anchor). runs.next_sequence is the ONE
        # mutable column (no immutability trigger), so this raw UPDATE lands and
        # produces a genuinely internally-inconsistent committed store.
        raw.execute("UPDATE runs SET next_sequence = 5 WHERE run_id = 'run.gap'")
        raw.commit()
        raw.close()
        r = assess_store_path_readonly(path)
        _check(r.posture == POSTURE_FAIL and r.exit_code == EXIT_FAIL,
               "corrupt store (next_sequence != count) -> POSTURE_FAIL, exit 1",
               failures)
        _check(classify_run_via_path(path, "run.gap") == TERMINAL_UNRECOVERABLE,
               "corrupt run classifies terminal-unrecoverable (gap not silently "
               "recovered)", failures)
    finally:
        if os.path.exists(path):
            os.remove(path)


def assess_store_path_readonly(path):
    with RunStateStore(path) as store:
        return assess_store(store)


def classify_run_via_path(path, run_id):
    with RunStateStore(path) as store:
        return classify_run(store, run_id)


def registry_checks(failures):
    print("--- S1 §4.5 (#89): cross-run in-flight registry partition ---")
    with RunStateStore(":memory:") as s:
        build_clean_terminal(s, "run.done")
        build_interrupted_attempt(s, "run.flight1")
        build_recoverable_open_midcancel(s, "run.flight2")
        reg = build_registry(s)
        _check(reg[COMPLETED_INVENTORY] == ["run.done"],
               "completed-inventory == [run.done] (clean-terminal)", failures)
        _check(sorted(reg[IN_FLIGHT]) == ["run.flight1", "run.flight2"],
               "in-flight == the two recoverable-* runs (cross-run, not just "
               "newest)", failures)
        _check(reg[QUARANTINED] == [],
               "quarantined empty (no terminal-unrecoverable run)", failures)


def main():
    print("::: v2-wave3-c3-recovery-posture-fixture :::")
    failures = []
    classifier_state_checks(failures)
    determinism_and_readonly(failures)
    posture_checks(failures)
    registry_checks(failures)
    if failures:
        print("v2-wave3-c3-recovery-posture-fixture: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave3-c3-recovery-posture-fixture: OK "
          "(classifier 4 states + posture PASS/PARTIAL/FAIL + registry)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
