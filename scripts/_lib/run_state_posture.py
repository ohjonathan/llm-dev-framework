#!/usr/bin/env python3
"""run_state_posture.py — v2 Wave 3 (C3) verify-all posture over partial state.

WHAT THIS IS (S1 §4.3)
----------------------
The `verify-run-state.sh` partial-state posture check. Over any structurally
committed store it resolves to exactly one of three postures, consuming the
§4.1 recovery classifier (run_state_recovery.classify_store):

  PASS (complete)     — structurally valid AND every run is clean-terminal.
  REPORTED-PARTIAL    — structurally valid but >= 1 run is recoverable-open /
                        recoverable-interrupted-attempt (a legitimately
                        incomplete store). NEVER a silent green: emits an
                        explicit partial-state report line naming EACH partial
                        run + its recovery state.
  FAIL (corrupt)      — structurally corrupt OR any run is
                        terminal-unrecoverable.

THE NO-SILENT-GREEN RULE (S1 §4.3): a partial store never resolves to an
unqualified PASS. Under Q1(b) the REPORTED-PARTIAL exit code EQUALS PASS, so the
distinguishing disposition is the report-line CONTENT (the named partial run(s)
+ recovery state), NOT the exit code — a complete store emits NO such line. A
consumer can always distinguish "complete and verified" from "structurally valid
but operationally incomplete" from report content alone.

Exit dispositions (Q1(b)):
  EXIT_OK    (0) — PASS or REPORTED-PARTIAL (both are exit-0; the partial store
                   is loud via its report line, not via a distinct exit code).
  EXIT_FAIL  (1) — FAIL (corrupt / terminal-unrecoverable).

READ-ONLY: opens each store through the store's existing read surface and
writes nothing (consistent with the two-ledger wall — a verifier never mutates
run-state). EH-8: raises in library code; the CLI entry point maps outcomes to
exit codes.
"""

import sys

from run_state_store import RunStateStore
from run_state_recovery import (
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
    TERMINAL_UNRECOVERABLE,
    classify_store,
)

# Posture names (S1 §4.3).
POSTURE_PASS = "PASS"
POSTURE_REPORTED_PARTIAL = "REPORTED-PARTIAL"
POSTURE_FAIL = "FAIL"

# Exit dispositions under Q1(b): PARTIAL shares PASS's exit code; the report
# line is the distinguishing signal.
EXIT_OK = 0
EXIT_FAIL = 1

_PARTIAL_STATES = frozenset({RECOVERABLE_OPEN, RECOVERABLE_INTERRUPTED_ATTEMPT})


class PostureResult:
    """Structured posture outcome (S1 §4.3).

    Attributes
    ----------
    posture : str
        POSTURE_PASS / POSTURE_REPORTED_PARTIAL / POSTURE_FAIL.
    by_run : dict
        {run_id: recovery_state} for every run in the store.
    report_lines : list[str]
        The explicit per-run partial/corrupt report lines. EMPTY for a fully
        clean PASS (no-silent-green: a complete store emits no such line).
    exit_code : int
        EXIT_OK for PASS / REPORTED-PARTIAL, EXIT_FAIL for FAIL (Q1(b)).
    """

    __slots__ = ("posture", "by_run", "report_lines", "exit_code")

    def __init__(self, posture, by_run, report_lines, exit_code):
        self.posture = posture
        self.by_run = by_run
        self.report_lines = report_lines
        self.exit_code = exit_code


def assess_store(store):
    """Assess one live store into a PostureResult (read-only). Consumes the
    §4.1 classifier over EVERY run (classify_store)."""
    by_run = classify_store(store)

    corrupt_runs = sorted(r for r, s in by_run.items()
                          if s == TERMINAL_UNRECOVERABLE)
    partial_runs = sorted(r for r, s in by_run.items()
                          if s in _PARTIAL_STATES)

    report_lines = []
    # FAIL takes precedence: any terminal-unrecoverable run fails the store.
    if corrupt_runs:
        for run_id in corrupt_runs:
            report_lines.append(
                f"FAIL run {run_id!r}: {by_run[run_id]} "
                f"(structurally corrupt or internally inconsistent — "
                f"quarantined, not auto-repaired)")
        return PostureResult(POSTURE_FAIL, by_run, report_lines, EXIT_FAIL)

    if partial_runs:
        # No-silent-green: name EACH partial run + its recovery state.
        for run_id in partial_runs:
            report_lines.append(
                f"REPORTED-PARTIAL run {run_id!r}: {by_run[run_id]} "
                f"(structurally valid but operationally incomplete — "
                f"re-drivable by a NEW forward append; not a build failure, "
                f"not a silent green)")
        return PostureResult(
            POSTURE_REPORTED_PARTIAL, by_run, report_lines, EXIT_OK)

    # PASS — every run clean-terminal; emit NO partial-state report line.
    return PostureResult(POSTURE_PASS, by_run, [], EXIT_OK)


def assess_store_path(path):
    """Open a store file read-only and assess it. Convenience for the verifier
    fixture-store invocation contract (S1 §4.3 / Q4a)."""
    with RunStateStore(path) as store:
        return assess_store(store)


def format_result(path, result):
    """Return the human-readable posture report for one store (used by the CLI
    and the verifier)."""
    lines = [f"posture[{result.posture}] {path} "
             f"({len(result.by_run)} run(s))"]
    lines.extend("  " + rl for rl in result.report_lines)
    if result.posture == POSTURE_PASS:
        lines.append("  (all runs clean-terminal; no partial-state line — "
                     "complete and verified)")
    return "\n".join(lines)


def main(argv=None):
    """CLI: assess each store path argument. Exit non-zero iff ANY store FAILs
    (Q1(b): REPORTED-PARTIAL is exit-0 but always prints its report line)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("usage: run_state_posture.py <store.sqlite3> [<store.sqlite3> ...]",
              file=sys.stderr)
        return 2
    worst_exit = EXIT_OK
    for path in argv:
        try:
            result = assess_store_path(path)
        except Exception as e:  # noqa: BLE001 — a store we cannot open FAILs.
            print(f"posture[FAIL] {path}: could not assess ({e})",
                  file=sys.stderr)
            worst_exit = EXIT_FAIL
            continue
        print(format_result(path, result))
        if result.exit_code != EXIT_OK:
            worst_exit = EXIT_FAIL
    return worst_exit


if __name__ == "__main__":
    sys.exit(main())
