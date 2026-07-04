#!/usr/bin/env python3
"""v2 Wave 3 C3 — recovery/retrieval NEGATIVE fixtures (S1 §6, the mandatory six).

Each of the six mandatory §6 negative fixtures MUST exist and fail CLOSED. This
suite exits NONZERO if ANY guard does not hold. It edits NO engine/frozen file:
it imports the C3 read-only modules + run_state_store + route_trust READ-ONLY and
ASSERTS.

  #1 sequence-gap store        -> classifier terminal-unrecoverable; posture FAIL
                                  (a gap is NEVER silently recovered).
  #2 silent-green guard        -> a structurally valid but operationally
                                  incomplete store NEVER yields an unqualified
                                  PASS (posture REPORTED-PARTIAL with a named
                                  partial run; a complete store's output differs).
  #3 restamp guard             -> UPDATE / DELETE of an attempt or event row is
                                  rejected by the frozen append-only triggers
                                  (recovery never rewrites history).
  #4 dangling-hash retrieval   -> a receipt with an unresolvable
                                  route_resolution_sha256 yields a WARNING-class
                                  unresolved result (empty chain), no hard
                                  failure, receipt untouched (no-restamp).
  #5 tamper-invariant guard    -> a forged route_resolution_sha256 changes NO
                                  strict-P3 verdict (run-state never feeds
                                  strict-P3).
  #6 writer-side spine-rule    -> a matrix-legal fallback_selected /
                                  retry_scheduled written WITHOUT dispatch_id for
                                  a chain-participating event is rejected/flagged
                                  by the writer-side check, never silently
                                  admitted.

Fake creds in fixtures are NON-secret-shaped (no real provider prefixes).
"""

import copy
import os
import sqlite3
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
from run_state_recovery import (  # noqa: E402
    classify_run,
    TERMINAL_UNRECOVERABLE,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
)
from run_state_posture import (  # noqa: E402
    assess_store,
    POSTURE_PASS,
    POSTURE_REPORTED_PARTIAL,
    POSTURE_FAIL,
)
from run_state_retrieval import (  # noqa: E402
    retrieve_chain,
    check_chain_event_spine,
    SpineRuleViolation,
)
from route_trust import (  # noqa: E402
    STRICT_P3_ELIGIBLE_TRUST_TIERS,
    derive_route_trust_tier,
    validate_route_trust_tier,
)

DDL_PATH = ROOT / "manifest" / "run-state.ddl.sql"

# A well-formed-but-unresolvable hash (NON-secret-shaped; plain hex).
DANGLING_SHA = "sha256:" + ("0" * 64)
FORGED_SHA = "sha256:" + ("1" * 64)


def _check(cond, label, failures):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def _raises(fn, exc_types):
    try:
        fn()
    except exc_types:
        return True
    except Exception:  # noqa: BLE001 — wrong type is NOT the expected raise.
        return False
    return False


def _base_resolution(run_id, dispatch_id, attempt_id, rid):
    res = {
        "route_resolution_id": rid,
        "run_id": run_id,
        "dispatch_id": dispatch_id,
        "attempt_id": attempt_id,
        "plan_digest": "sha256:" + ("a" * 64),
        "policy_digest": "sha256:" + ("b" * 64),
        "catalog_snapshot_hash": "sha256:" + ("c" * 64),
        "resolver_version": "resolver.v1",
        "requested_model_id": "model-req",
        "selected_catalog_model_id": "model-sel",
        "provider_returned_model_id": "model-ret",
        "execution_policy": {
            "workspace_access": "read-only",
            "network_access": "none",
            "shell_permissions": "none",
            "secret_path_access": "env-refs-only",
            "sandbox_policy": "local-sandbox",
        },
    }
    res["route_resolution_sha256"] = compute_route_resolution_sha256(res)
    return res


# ==========================================================================
# #1 — sequence-gap store -> terminal-unrecoverable; posture FAIL.
# ==========================================================================
def fixture1_sequence_gap(failures):
    print("--- #1 sequence-gap store -> terminal-unrecoverable / FAIL ---")
    # Build a GENUINE committed sequence-gap store. The frozen CAS trigger blocks
    # a gap at write time, so a gap can only arise from external corruption; we
    # reproduce that by loading the frozen DDL WITHOUT the runtime triggers on a
    # raw connection, INSERTing a gap (0 then 2), then reopening via
    # RunStateStore (which reinstalls the triggers idempotently but keeps rows).
    path = tempfile.mktemp(suffix=".c3gap.sqlite3")
    try:
        raw = sqlite3.connect(path)
        raw.execute("PRAGMA foreign_keys = ON;")
        raw.executescript(DDL_PATH.read_text(encoding="utf-8"))
        raw.execute(
            "INSERT INTO runs (run_id, schema_version, initialized_at, "
            "next_sequence) VALUES ('run.gap', 1, '2026-07-03T00:00:00Z', 2)")
        raw.execute(
            "INSERT INTO run_event_log (run_id, sequence, event_type, "
            "occurred_at) VALUES ('run.gap', 0, 'run_created', "
            "'2026-07-03T00:00:00Z')")
        # GAP: skip sequence 1.
        raw.execute(
            "INSERT INTO run_event_log (run_id, sequence, event_type, "
            "occurred_at) VALUES ('run.gap', 2, 'paused', "
            "'2026-07-03T00:00:00Z')")
        raw.commit()
        raw.close()
        with RunStateStore(path) as s:
            seqs = [e["sequence"] for e in s.events("run.gap")]
            _check(seqs == [0, 2],
                   "committed store has a genuine sequence gap [0, 2]", failures)
            _check(classify_run(s, "run.gap") == TERMINAL_UNRECOVERABLE,
                   "sequence-gap run classifies terminal-unrecoverable "
                   "(never silently recovered)", failures)
            r = assess_store(s)
            _check(r.posture == POSTURE_FAIL and r.exit_code == 1,
                   "sequence-gap store -> verifier posture FAIL (exit 1)",
                   failures)
    finally:
        if os.path.exists(path):
            os.remove(path)


# ==========================================================================
# #2 — silent-green guard: incomplete store never an unqualified PASS.
# ==========================================================================
def fixture2_silent_green(failures):
    print("--- #2 silent-green guard: incomplete store != unqualified PASS ---")
    # An operationally-incomplete store (an interrupted attempt): structurally
    # valid, so it is NOT corrupt; but it must NOT read as an unqualified PASS.
    with RunStateStore(":memory:") as s:
        s.init_run("run.incomplete", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.inc", "run.incomplete", "2026-07-03T00:00:00Z")
        s.add_attempt("a.inc", "d.inc", "run.incomplete", "2026-07-03T00:00:00Z")
        s.append_event({"run_id": "run.incomplete", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-07-03T00:00:00Z"})
        s.append_event({"run_id": "run.incomplete", "sequence": 1,
                        "event_type": "dispatch_created", "dispatch_id": "d.inc",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=0)
        s.append_event({"run_id": "run.incomplete", "sequence": 2,
                        "event_type": "attempt_started", "dispatch_id": "d.inc",
                        "attempt_id": "a.inc",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=1)
        r = assess_store(s)
        _check(r.posture == POSTURE_REPORTED_PARTIAL,
               "incomplete store -> REPORTED-PARTIAL (NOT PASS)", failures)
        _check(r.posture != POSTURE_PASS,
               "incomplete store is NOT an unqualified PASS (no silent green)",
               failures)
        joined = "\n".join(r.report_lines)
        _check("run.incomplete" in joined
               and RECOVERABLE_INTERRUPTED_ATTEMPT in joined,
               "the incomplete run is NAMED in the report line with its recovery "
               "state (loud, not silent)", failures)
        # A complete store produces DIFFERENT observable output (no partial line).
    with RunStateStore(":memory:") as s:
        s.init_run("run.done2", "2026-07-03T00:00:00Z")
        s.append_event({"run_id": "run.done2", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-07-03T00:00:00Z"})
        s.append_event({"run_id": "run.done2", "sequence": 1,
                        "event_type": "run_completed",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=0)
        rc = assess_store(s)
        _check(rc.posture == POSTURE_PASS and rc.report_lines == [],
               "complete store -> PASS with NO partial line (distinct observable "
               "output from the partial store)", failures)


# ==========================================================================
# #3 — restamp guard: UPDATE/DELETE of attempt/event rejected by triggers.
# ==========================================================================
def fixture3_restamp_guard(failures):
    print("--- #3 restamp guard: UPDATE/DELETE rejected by frozen triggers ---")
    # "Recovering" by restamping an attempt / rewriting an event must be blocked.
    # The store exposes no reachable connection, so we prove the frozen triggers
    # fire via a SEPARATE raw connection to the same durable file.
    path = tempfile.mktemp(suffix=".c3restamp.sqlite3")
    try:
        with RunStateStore(path) as s:
            s.init_run("run.rs", "2026-07-03T00:00:00Z")
            s.add_dispatch("d.rs", "run.rs", "2026-07-03T00:00:00Z")
            s.add_attempt("a.rs", "d.rs", "run.rs", "2026-07-03T00:00:00Z")
            s.append_event({"run_id": "run.rs", "sequence": 0,
                            "event_type": "run_created",
                            "occurred_at": "2026-07-03T00:00:00Z"})
        raw = sqlite3.connect(path)
        raw.execute("PRAGMA foreign_keys = ON;")

        def _raw_rejected(fn):
            rejected = _raises(fn, sqlite3.IntegrityError)
            if raw.in_transaction:
                raw.rollback()
            return rejected

        _check(_raw_rejected(lambda: raw.execute(
            "UPDATE attempts SET terminal_status='cancelled' "
            "WHERE attempt_id='a.rs'")),
            "restamp attempt.terminal_status via UPDATE is REJECTED "
            "(attempts_no_update / GLM-004)", failures)
        _check(_raw_rejected(lambda: raw.execute(
            "DELETE FROM attempts WHERE attempt_id='a.rs'")),
            "DELETE attempt is REJECTED (attempts_no_delete)", failures)
        _check(_raw_rejected(lambda: raw.execute(
            "UPDATE run_event_log SET event_type='attempt_succeeded' "
            "WHERE run_id='run.rs' AND sequence=0")),
            "rewrite a recorded event via UPDATE is REJECTED "
            "(run_event_log_no_update)", failures)
        _check(_raw_rejected(lambda: raw.execute(
            "DELETE FROM run_event_log WHERE run_id='run.rs' AND sequence=0")),
            "DELETE a recorded event is REJECTED (run_event_log_no_delete)",
            failures)
        raw.close()
    finally:
        if os.path.exists(path):
            os.remove(path)


# ==========================================================================
# #4 — dangling-hash retrieval: WARNING-class unresolved, receipt untouched.
# ==========================================================================
def fixture4_dangling_hash(failures):
    print("--- #4 dangling-hash retrieval: WARNING-class unresolved ---")
    with RunStateStore(":memory:") as s:
        s.init_run("run.dh", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.dh", "run.dh", "2026-07-03T00:00:00Z")
        s.add_attempt("a.dh", "d.dh", "run.dh", "2026-07-03T00:00:00Z")
        real = _base_resolution("run.dh", "d.dh", "a.dh", "rr.dh")
        s.put_route_resolution(real)
        # A receipt whose route_resolution_sha256 resolves to NO committed row.
        receipt = {"route_resolution_sha256": DANGLING_SHA,
                   "output_artifact_path": "artifacts/round-1.md"}
        receipt_before = copy.deepcopy(receipt)
        result = retrieve_chain(s, receipt["route_resolution_sha256"])
        _check(result.is_dangling and not result.resolved,
               "dangling hash -> unresolved result (resolved=False)", failures)
        _check(result.chain == [],
               "dangling hash -> empty chain (WARNING-class, not hard error)",
               failures)
        _check(result.warning is not None and "dangling" in result.warning.lower(),
               "dangling hash -> explicit WARNING message", failures)
        _check(not _raises(lambda: retrieve_chain(s, DANGLING_SHA), Exception),
               "dangling retrieval does NOT raise (accepted-but-warned, L4 §1.2)",
               failures)
        _check(receipt == receipt_before,
               "the receipt is NOT modified / restamped by retrieval (SC-7)",
               failures)


# ==========================================================================
# #5 — tamper-invariant: forged route_resolution_sha256 changes no verdict.
# ==========================================================================
def fixture5_tamper_invariant(failures):
    print("--- #5 tamper-invariant: forged sha256 changes NO strict-P3 verdict ---")
    # The strict-P3 verdict derives from route-trust lineage + receipts, NEVER
    # from run-state. A forged route_resolution_sha256 (a run-state binding) must
    # leave the derived tier byte-identical.
    route_args = dict(
        family="claude",
        execution_cli="claude",
        serving_provider="anthropic",
        wire_protocol="anthropic-native",
    )
    baseline_derived = derive_route_trust_tier(**route_args)
    baseline = validate_route_trust_tier(stored_tier="first-party-native",
                                         **route_args)
    baseline_eligible = (baseline["effective_tier"]
                         in STRICT_P3_ELIGIBLE_TRUST_TIERS)

    # Build a store, retrieve a chain, then FORGE the receipt's hash and retrieve
    # again — neither retrieval nor the forged hash touches the verdict inputs.
    with RunStateStore(":memory:") as s:
        s.init_run("run.ti", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.ti", "run.ti", "2026-07-03T00:00:00Z")
        s.add_attempt("a.ti", "d.ti", "run.ti", "2026-07-03T00:00:00Z")
        real = _base_resolution("run.ti", "d.ti", "a.ti", "rr.ti")
        real_sha = s.put_route_resolution(real)
        # Genuine binding resolves; a forged hash is dangling — either way the
        # strict-P3 verdict is recomputed from the SAME route-trust inputs.
        _ = retrieve_chain(s, real_sha)
        _ = retrieve_chain(s, FORGED_SHA)  # forged: dangling, no effect

    after_derived = derive_route_trust_tier(**route_args)
    after = validate_route_trust_tier(stored_tier="first-party-native",
                                      **route_args)
    after_eligible = (after["effective_tier"]
                      in STRICT_P3_ELIGIBLE_TRUST_TIERS)

    _check(baseline_derived == after_derived
           and baseline["effective_tier"] == after["effective_tier"],
           "forged route_resolution_sha256 altered NO derived strict-P3 tier "
           f"(stable: {after['effective_tier']})", failures)
    _check(baseline_eligible == after_eligible,
           "strict-P3 eligibility unchanged under a forged run-state hash "
           "(run-state never feeds strict-P3)", failures)


# ==========================================================================
# #6 — writer-side spine-rule: dispatch_id-less chain event rejected.
# ==========================================================================
def fixture6_spine_rule(failures):
    print("--- #6 writer-side spine-rule: dispatch_id-less chain event rejected ---")
    # A matrix-legal fallback_selected / retry_scheduled written WITHOUT
    # dispatch_id (chain-participating) must be rejected by the writer-side check
    # (it is legal under the frozen matrix, which has no required-field rule for
    # these two — so it would silently vanish from the dispatch-filtered chain).
    _check(_raises(lambda: check_chain_event_spine({
        "event_type": "fallback_selected", "run_id": "r", "sequence": 0,
        "occurred_at": "t"}), SpineRuleViolation),
        "spine-less fallback_selected REJECTED by writer-side check "
        "(never silently admitted)", failures)
    _check(_raises(lambda: check_chain_event_spine({
        "event_type": "retry_scheduled", "run_id": "r", "sequence": 0,
        "attempt_id": "a", "occurred_at": "t"}), SpineRuleViolation),
        "retry_scheduled missing dispatch_id REJECTED (attempt_id alone is "
        "insufficient)", failures)
    # A well-formed chain event (both spine ids) is ACCEPTED.
    _check(not _raises(lambda: check_chain_event_spine({
        "event_type": "fallback_selected", "dispatch_id": "d", "attempt_id": "a",
        "run_id": "r", "sequence": 0, "occurred_at": "t"}), SpineRuleViolation),
        "fallback_selected WITH dispatch_id + attempt_id is accepted", failures)
    # A non-chain event type is not governed by this rule (passes through).
    _check(not _raises(lambda: check_chain_event_spine({
        "event_type": "run_created", "run_id": "r", "sequence": 0,
        "occurred_at": "t"}), SpineRuleViolation),
        "non-chain event (run_created) is not spine-checked (frozen matrix "
        "governs it)", failures)

    # End-to-end: the spine-less event, if admitted, would vanish from the
    # dispatch-filtered chain — prove that (motivating the writer-side rule).
    with RunStateStore(":memory:") as s:
        s.init_run("run.sp", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.sp", "run.sp", "2026-07-03T00:00:00Z")
        s.add_attempt("a.sp", "d.sp", "run.sp", "2026-07-03T00:00:00Z")
        real = _base_resolution("run.sp", "d.sp", "a.sp", "rr.sp")
        sha = s.put_route_resolution(real)
        s.append_event({"run_id": "run.sp", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-07-03T00:00:00Z"})
        s.append_event({"run_id": "run.sp", "sequence": 1,
                        "event_type": "dispatch_created", "dispatch_id": "d.sp",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=0)
        # A matrix-legal fallback_selected WITHOUT dispatch_id (the writer-side
        # check would have rejected it; here we show the store's frozen matrix
        # permits it, and that it then vanishes from the dispatch-filtered chain).
        s.append_event({"run_id": "run.sp", "sequence": 2,
                        "event_type": "fallback_selected",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=1)
        result = retrieve_chain(s, sha)
        chain_types = [c["event_type"] for c in result.chain]
        _check("fallback_selected" not in chain_types,
               "a spine-less fallback_selected DOES vanish from the "
               "dispatch-filtered chain (why the writer-side rule is mandatory)",
               failures)


def main():
    print("::: v2-wave3-c3-recovery-negative-fixtures :::")
    failures = []
    fixture1_sequence_gap(failures)
    fixture2_silent_green(failures)
    fixture3_restamp_guard(failures)
    fixture4_dangling_hash(failures)
    fixture5_tamper_invariant(failures)
    fixture6_spine_rule(failures)
    if failures:
        print("v2-wave3-c3-recovery-negative-fixtures: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave3-c3-recovery-negative-fixtures: OK (all 6 §6 guards "
          "fail-closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
