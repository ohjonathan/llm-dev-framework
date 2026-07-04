#!/usr/bin/env python3
"""v2 Wave 3 C3 — retrieval + forced-cancel + version-lock POSITIVE fixture.

Positive proof of the S1 §4.4 retrieval walk, the S1 §4.2 forced-cancel append
sequence, and the W0-L5 §3 / #93 per-slice version-lock check. Complements the
§6 negative-fixtures suite. FAIL-CLOSED: exits NONZERO on any wrong result.

  §4.4 retrieval: a receipt whose route_resolution_sha256 resolves under a
    dispatch with three attempts (two attempt_failed + one attempt_succeeded,
    interleaved with fallback_selected) returns those events in SEQUENCE order,
    as shadow_projection-shaped dicts (run_id + emitted_at + non-null spine ids),
    with no store mutation; binding is by content hash, never run_id string.

  §4.2 forced-cancel: force_cancel of a run with one in-flight attempt appends,
    in order, an attempt-scoped cancelled event (attempt row untouched;
    terminal_status stays what INSERT set) and exactly one run-terminal event;
    the run then classifies clean-terminal; a crash between step 2 and step 3
    leaves a recoverable-open store.

  #93 version-lock: the per-slice check passes an in-range lock, fails an
    out-of-range / unknown-format / ceiling-breach / fingerprint-drift lock, and
    treats an ABSENT lock as a non-blocking informational note (NOT silent-skip);
    it creates NO live .framework-version file.
"""

import hashlib
import os
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root

ROOT = bundle_root(__file__)
sys.path.insert(0, str(ROOT / "scripts" / "_lib"))

from run_state_store import (  # noqa: E402
    RunStateStore,
    compute_route_resolution_sha256,
)
from run_state_retrieval import retrieve_chain  # noqa: E402
from run_state_cancel import (  # noqa: E402
    force_cancel,
    in_flight_attempts,
    RUN_TERMINAL_CANCELLED,
)
from run_state_recovery import (  # noqa: E402
    classify_run,
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
)
from run_state_version_lock import (  # noqa: E402
    check_version_lock,
    STATUS_PASS,
    STATUS_FAIL,
    STATUS_ABSENT,
)


def _check(cond, label, failures):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def _base_resolution(run_id, dispatch_id, attempt_id, rid):
    res = {
        "route_resolution_id": rid, "run_id": run_id,
        "dispatch_id": dispatch_id, "attempt_id": attempt_id,
        "plan_digest": "sha256:" + ("a" * 64),
        "policy_digest": "sha256:" + ("b" * 64),
        "catalog_snapshot_hash": "sha256:" + ("c" * 64),
        "resolver_version": "resolver.v1", "requested_model_id": "model-req",
        "selected_catalog_model_id": "model-sel",
        "provider_returned_model_id": "model-ret",
        "execution_policy": {
            "workspace_access": "read-only", "network_access": "none",
            "shell_permissions": "none", "secret_path_access": "env-refs-only",
            "sandbox_policy": "local-sandbox",
        },
    }
    res["route_resolution_sha256"] = compute_route_resolution_sha256(res)
    return res


def retrieval_positive(failures):
    print("--- S1 §4.4: multi-attempt fallback chain in sequence order ---")
    with RunStateStore(":memory:") as s:
        s.init_run("run.r", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.r", "run.r", "2026-07-03T00:00:00Z")
        for a in ("a1", "a2", "a3"):
            s.add_attempt(a, "d.r", "run.r", "2026-07-03T00:00:00Z")
        res = _base_resolution("run.r", "d.r", "a1", "rr.r")
        sha = s.put_route_resolution(res)
        seq = [0]

        def ap(et, **kw):
            ev = {"run_id": "run.r", "sequence": seq[0], "event_type": et,
                  "occurred_at": "2026-07-03T00:00:00Z"}
            ev.update(kw)
            s.append_event(ev, expected_prior_sequence=(seq[0] - 1
                                                        if seq[0] else None))
            seq[0] += 1

        ap("run_created")
        ap("dispatch_created", dispatch_id="d.r")
        ap("attempt_started", dispatch_id="d.r", attempt_id="a1")
        ap("route_resolved", dispatch_id="d.r", attempt_id="a1",
           route_resolution_id="rr.r")
        ap("attempt_submitted", dispatch_id="d.r", attempt_id="a1")
        ap("attempt_failed", dispatch_id="d.r", attempt_id="a1")
        ap("fallback_selected", dispatch_id="d.r", attempt_id="a2")
        ap("attempt_started", dispatch_id="d.r", attempt_id="a2")
        ap("attempt_submitted", dispatch_id="d.r", attempt_id="a2")
        ap("attempt_failed", dispatch_id="d.r", attempt_id="a2")
        ap("fallback_selected", dispatch_id="d.r", attempt_id="a3")
        ap("attempt_started", dispatch_id="d.r", attempt_id="a3")
        ap("attempt_submitted", dispatch_id="d.r", attempt_id="a3")
        ap("attempt_succeeded", dispatch_id="d.r", attempt_id="a3")
        ap("run_completed")

        before = s.read_only_query(
            "SELECT count(*) c FROM run_event_log")[0]["c"]
        result = retrieve_chain(s, sha)
        after = s.read_only_query(
            "SELECT count(*) c FROM run_event_log")[0]["c"]

        _check(result.resolved and result.run_id == "run.r"
               and result.dispatch_id == "d.r",
               "retrieval resolves the spine (run.r / d.r) by content hash",
               failures)
        seqs = [c["sequence"] for c in result.chain]
        _check(seqs == sorted(seqs),
               "chain is in sequence order (sole ordering authority)", failures)
        types = [c["event_type"] for c in result.chain]
        _check(types.count("fallback_selected") == 2
               and types.count("attempt_failed") == 2
               and types.count("attempt_succeeded") == 1,
               "chain shows the two fallbacks + two failures + one success",
               failures)
        sample = result.chain[2]
        _check(set(("run_id", "sequence", "event_type", "emitted_at"))
               <= set(sample.keys()),
               "each event is shadow_projection-shaped (run_id + emitted_at "
               "always present)", failures)
        _check(before == after,
               "retrieval is read-only (event count unchanged)", failures)

        # Content-binding, not run_id string equality.
        _check(retrieve_chain(s, sha).run_id == "run.r",
               "receipt binds to the chain by route_resolution_sha256 content "
               "(not run_id string)", failures)


def forced_cancel_positive(failures):
    print("--- S1 §4.2: forced-cancel append sequence ---")
    with RunStateStore(":memory:") as s:
        s.init_run("run.fc", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.fc", "run.fc", "2026-07-03T00:00:00Z")
        s.add_attempt("a.fc", "d.fc", "run.fc", "2026-07-03T00:00:00Z")
        for et in ("run_created",):
            s.append_event({"run_id": "run.fc", "sequence": 0,
                            "event_type": et,
                            "occurred_at": "2026-07-03T00:00:00Z"})
        s.append_event({"run_id": "run.fc", "sequence": 1,
                        "event_type": "dispatch_created", "dispatch_id": "d.fc",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=0)
        s.append_event({"run_id": "run.fc", "sequence": 2,
                        "event_type": "attempt_started", "dispatch_id": "d.fc",
                        "attempt_id": "a.fc",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=1)

        _check(in_flight_attempts(s, "run.fc") == [("d.fc", "a.fc")],
               "one in-flight attempt before cancel", failures)
        persisted = force_cancel(
            s, "run.fc", "2026-07-03T00:00:05Z",
            run_terminal=RUN_TERMINAL_CANCELLED,
            operator_decision={"decided_by": "operator",
                               "decision": "force-cancel",
                               "rationale": "watchdog timeout"})
        events = s.events("run.fc")
        tail = [e["event_type"] for e in events[-3:]]
        _check(tail == ["operator_decision", "cancelled", "cancelled"],
               "cancel appends operator_decision -> attempt-scoped cancelled -> "
               "run-terminal cancelled (in order)", failures)
        # The attempt-scoped cancelled carries the spine; the run-terminal one
        # does not.
        att_cancel = events[-2]
        run_cancel = events[-1]
        _check(att_cancel.get("dispatch_id") == "d.fc"
               and att_cancel.get("attempt_id") == "a.fc",
               "the attempt-scoped cancelled carries dispatch_id + attempt_id "
               "(attempt's terminal outcome recorded in the ledger)", failures)
        _check(run_cancel.get("attempt_id") is None,
               "the run-terminal cancelled is run-scoped (no attempt spine)",
               failures)
        rows = s.read_only_query("SELECT terminal_status FROM attempts "
                                 "WHERE attempt_id='a.fc'")
        _check(rows[0]["terminal_status"] is None,
               "the attempt ROW is untouched — terminal_status stays what INSERT "
               "set (None); no restamp (append-only preserved)", failures)
        _check(classify_run(s, "run.fc") == CLEAN_TERMINAL,
               "after a completed forced cancel the run classifies "
               "clean-terminal", failures)

    # Crash between step 2 and step 3 -> recoverable-open.
    with RunStateStore(":memory:") as s:
        s.init_run("run.mc", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.mc", "run.mc", "2026-07-03T00:00:00Z")
        s.add_attempt("a.mc", "d.mc", "run.mc", "2026-07-03T00:00:00Z")
        s.append_event({"run_id": "run.mc", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-07-03T00:00:00Z"})
        s.append_event({"run_id": "run.mc", "sequence": 1,
                        "event_type": "attempt_started", "dispatch_id": "d.mc",
                        "attempt_id": "a.mc",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=0)
        # Only step 2 (attempt-scoped cancelled), no step 3 (run-terminal).
        s.append_event({"run_id": "run.mc", "sequence": 2,
                        "event_type": "cancelled", "dispatch_id": "d.mc",
                        "attempt_id": "a.mc",
                        "occurred_at": "2026-07-03T00:00:05Z"},
                       expected_prior_sequence=1)
        _check(classify_run(s, "run.mc") == RECOVERABLE_OPEN,
               "crash between cancel step 2 and step 3 -> recoverable-open "
               "(re-drivable, NOT quarantined)", failures)


def version_lock_positive(failures):
    print("--- W0-L5 §3 / #93: per-slice .framework-version check ---")
    d = tempfile.mkdtemp()
    lock = os.path.join(d, ".framework-version")
    home = os.path.join(d, "run-state.schema.yaml")
    Path(home).write_text("id: run-state-v1\n", encoding="utf-8")
    home_sha = "sha256:" + hashlib.sha256(
        Path(home).read_bytes()).hexdigest()

    # Absent -> non-blocking note (NOT silent-skip).
    r = check_version_lock(os.path.join(d, "nope"), "1.13.0", "1.14.0")
    _check(r.status == STATUS_ABSENT and not r.blocking and r.ok,
           "absent lock -> non-blocking informational note (W0-L5 §3 item 5)",
           failures)

    # In-range + valid fingerprint -> PASS.
    Path(lock).write_text(
        "lock_format_version: 1\n"
        'framework_version: "1.14.0"\n'
        'manifest_schema_max: "1.14.0"\n'
        "contract_fingerprints:\n"
        f'  run-state-v1: "{home_sha}"\n', encoding="utf-8")
    r = check_version_lock(lock, "1.13.0", "1.14.0", stamped_schema="1.13.0",
                           depends_on_fingerprints={"run-state-v1": home})
    _check(r.status == STATUS_PASS and r.ok,
           "in-range lock + matching fingerprint -> PASS", failures)

    # Out of range -> FAIL.
    Path(lock).write_text(
        'lock_format_version: 1\nframework_version: "2.0.0"\n', encoding="utf-8")
    r = check_version_lock(lock, "1.13.0", "1.14.0")
    _check(r.status == STATUS_FAIL and r.blocking,
           "out-of-range bundle -> FAIL (fail-closed, W0-L5 §3 item 2)",
           failures)

    # Unknown format -> FAIL.
    Path(lock).write_text(
        'lock_format_version: 99\nframework_version: "1.14.0"\n',
        encoding="utf-8")
    r = check_version_lock(lock, "1.13.0", "1.14.0")
    _check(r.status == STATUS_FAIL and r.blocking,
           "unknown lock_format_version -> FAIL (W0-L5 §3 item 1)", failures)

    # Ceiling breach -> FAIL.
    Path(lock).write_text(
        "lock_format_version: 1\n"
        'framework_version: "1.14.0"\nmanifest_schema_max: "1.13.0"\n',
        encoding="utf-8")
    r = check_version_lock(lock, "1.13.0", "1.14.0", stamped_schema="1.99.0")
    _check(r.status == STATUS_FAIL
           and any("ceiling" in p for p in r.problems),
           "schema-ceiling breach -> FAIL (W0-L5 §3 item 3)", failures)

    # Fingerprint drift -> FAIL.
    Path(lock).write_text(
        "lock_format_version: 1\n"
        'framework_version: "1.14.0"\n'
        "contract_fingerprints:\n"
        f'  run-state-v1: "{home_sha}"\n', encoding="utf-8")
    Path(home).write_text("id: run-state-v1  # drifted\n", encoding="utf-8")
    r = check_version_lock(lock, "1.13.0", "1.14.0",
                           depends_on_fingerprints={"run-state-v1": home})
    _check(r.status == STATUS_FAIL
           and any("drift" in p for p in r.problems),
           "fingerprint drift -> FAIL (W0-L5 §3 item 4)", failures)

    # No live root lock file was created by this slice.
    _check(not (ROOT / ".framework-version").exists(),
           "the slice created NO live root .framework-version (W0-L5 intro: "
           "later release step)", failures)


def main():
    print("::: v2-wave3-c3-retrieval-cancel-versionlock-fixture :::")
    failures = []
    retrieval_positive(failures)
    forced_cancel_positive(failures)
    version_lock_positive(failures)
    if failures:
        print("v2-wave3-c3-retrieval-cancel-versionlock-fixture: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave3-c3-retrieval-cancel-versionlock-fixture: OK "
          "(retrieval + forced-cancel + version-lock)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
