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
                                  by the writer-side check, AND is now REJECTED by
                                  the GATED public append_event (wired into the
                                  producer path — codex B1-1), never silently
                                  admitted.
  #7 structural-corruption      -> the four D2-1 (codex D.2 cat-2) corruption
     classes (D2-1)                classes — broken-event-fk, broken-resolution-fk,
                                  post-terminal-append, terminal-over-unstarted-
                                  attempt — ALL classify terminal-unrecoverable +
                                  posture FAIL exit 1, permanently fail-closed
                                  (S1 §4.1.1 corruption / internal-inconsistency
                                  arm), independent of the review-board repro.
  #8 missing/empty store       -> `assess_store_path` on a MISSING path or an
     (B1-2)                        EMPTY (zero-byte) file FAILs closed (exit 1,
                                  "missing/invalid store") and does NOT create
                                  the file. A missing/empty store is at least
                                  corrupt: it can NEVER read as a silent
                                  `PASS (0 run(s))`, and a read-only verifier
                                  never mutates run-state (no create-on-open).
                                  Guards the B.1 B1-2 create-and-green defect.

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
    assess_store_path,
    main as posture_main,
    MissingOrInvalidStore,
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

    # WIRED into the producer path (codex B1-1 / D.2 cat-3): the GATED public
    # writer append_event now REJECTS a spine-less chain event, not merely the
    # standalone helper. A direct writer can no longer admit one via the public
    # API.
    path = tempfile.mktemp(suffix=".c3spine.sqlite3")
    try:
        with RunStateStore(path) as s:
            s.init_run("run.sp", "2026-07-03T00:00:00Z")
            s.add_dispatch("d.sp", "run.sp", "2026-07-03T00:00:00Z")
            s.add_attempt("a.sp", "d.sp", "run.sp", "2026-07-03T00:00:00Z")
            real = _base_resolution("run.sp", "d.sp", "a.sp", "rr.sp")
            sha = s.put_route_resolution(real)
            s.append_event({"run_id": "run.sp", "sequence": 0,
                            "event_type": "run_created",
                            "occurred_at": "2026-07-03T00:00:00Z"})
            s.append_event({"run_id": "run.sp", "sequence": 1,
                            "event_type": "dispatch_created",
                            "dispatch_id": "d.sp",
                            "occurred_at": "2026-07-03T00:00:00Z"},
                           expected_prior_sequence=0)
            # The GATED public writer now rejects a matrix-legal but spine-less
            # fallback_selected (B1-1 wiring proof): a direct caller of the
            # public API cannot admit one.
            _check(_raises(lambda: s.append_event(
                {"run_id": "run.sp", "sequence": 2,
                 "event_type": "fallback_selected",
                 "occurred_at": "2026-07-03T00:00:00Z"},
                expected_prior_sequence=1), SpineRuleViolation),
                "gated append_event REJECTS a spine-less fallback_selected "
                "(writer-side spine rule WIRED into the producer path, B1-1)",
                failures)
            # The rejected append persisted NOTHING (append is atomic / gated
            # before any DB write): the ledger head is still sequence 1.
            seqs = [e["sequence"] for e in s.events("run.sp")]
            _check(seqs == [0, 1],
                   "the rejected spine-less append committed no row (ledger "
                   "head unchanged at sequence 1)", failures)

        # End-to-end motivation: the frozen MATRIX still permits a spine-less
        # chain event, so if one ever reached the ledger (e.g. an external raw
        # write bypassing the engine) it WOULD vanish from the dispatch-filtered
        # chain — which is exactly why the writer-side rule is mandatory. We
        # inject it via a SEPARATE raw connection (the store exposes no reachable
        # connection), through the frozen matrix + CAS trigger, to prove the
        # drop and that the matrix alone does not catch it.
        raw = sqlite3.connect(path)
        raw.execute("PRAGMA foreign_keys = ON;")
        # sequence 2 is the head (CAS trigger requires it) and the frozen matrix
        # has no required-field arm for fallback_selected, so this raw insert is
        # admitted at the DB layer (dispatch_id NULL) — only the engine's wired
        # spine rule would have caught it.
        raw.execute(
            "INSERT INTO run_event_log (run_id, sequence, event_type, "
            "occurred_at) VALUES ('run.sp', 2, 'fallback_selected', "
            "'2026-07-03T00:00:00Z')")
        raw.commit()
        raw.close()
        with RunStateStore(path) as s:
            result = retrieve_chain(s, sha)
            chain_types = [c["event_type"] for c in result.chain]
            _check("fallback_selected" not in chain_types,
                   "a spine-less fallback_selected (frozen-matrix-legal) DOES "
                   "vanish from the dispatch-filtered chain (why the writer-side "
                   "rule is mandatory)", failures)
    finally:
        if os.path.exists(path):
            os.remove(path)


# ==========================================================================
# #7 — structural-corruption classes (D2-1 / codex D.2 cat-2): four classes
#      that formerly UNDER-classified as recoverable-*/clean-terminal now all
#      classify terminal-unrecoverable + posture FAIL, PERMANENTLY fail-closed
#      (independent of the review-board repro script). S1 §4.1.1 corruption arm.
# ==========================================================================
def _raw_ddl_store(path):
    """Open a raw sqlite3 connection over the frozen DDL (no runtime triggers)
    so a corrupt/tampered committed store can be built that the live gated
    engine would never admit. Caller closes + reopens via RunStateStore."""
    raw = sqlite3.connect(path)
    raw.executescript(DDL_PATH.read_text(encoding="utf-8"))
    raw.commit()
    return raw


def _assert_corrupt(label, path, run_id, failures):
    """Reopen a raw-built store via RunStateStore and assert the run classifies
    terminal-unrecoverable AND the verifier posture is FAIL / exit 1."""
    with RunStateStore(path) as s:
        _check(classify_run(s, run_id) == TERMINAL_UNRECOVERABLE,
               f"{label}: classifies terminal-unrecoverable "
               f"(structural corruption, never silently recovered)", failures)
        r = assess_store(s)
        _check(r.posture == POSTURE_FAIL and r.exit_code == 1,
               f"{label}: verifier posture FAIL exit 1 (corrupt => FAIL, "
               f"never silent-green)", failures)


def fixture7_structural_corruption_classes(failures):
    print("--- #7 structural-corruption classes -> terminal-unrecoverable / "
          "FAIL (D2-1) ---")

    # (a) broken-event-fk: an event carries dispatch_id/attempt_id whose parent
    #     rows do NOT exist (FK spine break on run_event_log -> dispatches /
    #     attempts). Injected with FKs OFF on a raw connection.
    path = tempfile.mktemp(suffix=".c7-broken-event-fk.sqlite3")
    try:
        raw = _raw_ddl_store(path)
        raw.execute("PRAGMA foreign_keys = OFF")
        raw.execute(
            "INSERT INTO runs (run_id, schema_version, initialized_at, "
            "next_sequence) VALUES ('run.brokenevfk', 1, "
            "'2026-07-03T00:00:00Z', 1)")
        raw.execute(
            "INSERT INTO run_event_log (run_id, sequence, event_type, "
            "occurred_at, dispatch_id, attempt_id) VALUES ('run.brokenevfk', 0, "
            "'attempt_started', '2026-07-03T00:00:00Z', 'd.nope', 'a.nope')")
        raw.commit()
        raw.close()
        _assert_corrupt("broken-event-fk", path, "run.brokenevfk", failures)
    finally:
        if os.path.exists(path):
            os.remove(path)

    # (b) broken-resolution-fk: a route_resolutions row references a
    #     (run, dispatch, attempt) with no parent attempts row (FK spine break
    #     on route_resolutions -> attempts).
    path = tempfile.mktemp(suffix=".c7-broken-res-fk.sqlite3")
    try:
        raw = _raw_ddl_store(path)
        raw.execute("PRAGMA foreign_keys = OFF")
        raw.execute(
            "INSERT INTO runs (run_id, schema_version, initialized_at, "
            "next_sequence) VALUES ('run.brokenresfk', 1, "
            "'2026-07-03T00:00:00Z', 1)")
        res = _base_resolution("run.brokenresfk", "d.nope", "a.nope",
                               "rr.brokenresfk")
        exec_policy_text = (
            '{"network_access":"none","sandbox_policy":"local-sandbox",'
            '"secret_path_access":"env-refs-only","shell_permissions":"none",'
            '"workspace_access":"read-only"}')
        raw.execute(
            "INSERT INTO route_resolutions (route_resolution_sha256, "
            "route_resolution_id, run_id, dispatch_id, attempt_id, plan_digest, "
            "policy_digest, catalog_snapshot_hash, resolver_version, "
            "requested_model_id, selected_catalog_model_id, "
            "provider_returned_model_id, execution_policy) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (res["route_resolution_sha256"], res["route_resolution_id"],
             res["run_id"], res["dispatch_id"], res["attempt_id"],
             res["plan_digest"], res["policy_digest"],
             res["catalog_snapshot_hash"], res["resolver_version"],
             res["requested_model_id"], res["selected_catalog_model_id"],
             res["provider_returned_model_id"], exec_policy_text))
        raw.execute(
            "INSERT INTO run_event_log (run_id, sequence, event_type, "
            "occurred_at) VALUES ('run.brokenresfk', 0, 'run_created', "
            "'2026-07-03T00:00:00Z')")
        raw.commit()
        raw.close()
        _assert_corrupt("broken-resolution-fk", path, "run.brokenresfk",
                        failures)
    finally:
        if os.path.exists(path):
            os.remove(path)

    # (c) post-terminal-append: an event committed AFTER the run-terminal event
    #     (run_created, run_completed, then paused). The LAST event is NOT
    #     run-terminal -> corrupt (history appended over a done run). Built via
    #     the GATED engine (all three appends are individually matrix/CAS legal).
    with RunStateStore(":memory:") as s:
        s.init_run("run.postterm", "2026-07-03T00:00:00Z")
        s.append_event({"run_id": "run.postterm", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-07-03T00:00:00Z"})
        s.append_event({"run_id": "run.postterm", "sequence": 1,
                        "event_type": "run_completed",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=0)
        s.append_event({"run_id": "run.postterm", "sequence": 2,
                        "event_type": "paused",
                        "occurred_at": "2026-07-03T00:00:01Z"},
                       expected_prior_sequence=1)
        _check(classify_run(s, "run.postterm") == TERMINAL_UNRECOVERABLE,
               "post-terminal-append: a non-terminal event AFTER a run-terminal "
               "event is corrupt (last event must be run-terminal for "
               "clean-terminal) -> terminal-unrecoverable", failures)
        r = assess_store(s)
        _check(r.posture == POSTURE_FAIL and r.exit_code == 1,
               "post-terminal-append: verifier posture FAIL exit 1", failures)

    # (d) terminal-over-unstarted-attempt: a run-terminal event over an attempts
    #     ROW that has NO attempt-scoped terminal event at all (the run claims
    #     done while an attempt it owns is still non-terminal in the ledger).
    #     Built via the GATED engine (add_attempt then run_created/run_completed).
    with RunStateStore(":memory:") as s:
        s.init_run("run.termover", "2026-07-03T00:00:00Z")
        s.add_dispatch("d.termover", "run.termover", "2026-07-03T00:00:00Z")
        s.add_attempt("a.termover", "d.termover", "run.termover",
                      "2026-07-03T00:00:00Z")
        s.append_event({"run_id": "run.termover", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-07-03T00:00:00Z"})
        s.append_event({"run_id": "run.termover", "sequence": 1,
                        "event_type": "run_completed",
                        "occurred_at": "2026-07-03T00:00:00Z"},
                       expected_prior_sequence=0)
        _check(classify_run(s, "run.termover") == TERMINAL_UNRECOVERABLE,
               "terminal-over-unstarted-attempt: run-terminal event over a "
               "committed attempts row with no attempt-scoped terminal event "
               "-> terminal-unrecoverable (internal-inconsistency arm, §4.1.1)",
               failures)
        r = assess_store(s)
        _check(r.posture == POSTURE_FAIL and r.exit_code == 1,
               "terminal-over-unstarted-attempt: verifier posture FAIL exit 1",
               failures)


# ==========================================================================
# #8 — missing / empty store path (B1-2): assess_store_path fails CLOSED and
#      creates NO file. A missing/empty store is at least corrupt -> it can
#      never read as a silent PASS, and a read-only verifier never mutates
#      run-state (no create-on-open). Guards the B.1 B1-2 create-and-green
#      defect: `RunStateStore(path)` -> `sqlite3.connect(path)` would otherwise
#      CREATE the missing/empty file and report `posture[PASS] (0 run(s))`.
# ==========================================================================
def fixture8_missing_or_empty_store(failures):
    print("--- #8 missing/empty store -> posture FAIL exit 1, file NOT created "
          "(B1-2) ---")

    # (a) MISSING path (parent dir exists, file absent): the pre-fix defect
    #     created the DB and reported PASS (0 run(s)). Now it must fail-closed
    #     WITHOUT creating the file.
    missing = tempfile.mktemp(suffix=".c8-missing.sqlite3")
    if os.path.exists(missing):
        os.remove(missing)
    try:
        _check(_raises(lambda: assess_store_path(missing),
                       MissingOrInvalidStore),
               "assess_store_path on a MISSING path raises MissingOrInvalidStore "
               "(missing store FAILs, never a silent PASS)", failures)
        _check(not os.path.exists(missing),
               "assess_store_path did NOT create the missing store file "
               "(read-only verifier: no create-on-open)", failures)
        # The CLI entry point maps it to a non-zero exit and still no file.
        rc = posture_main([missing])
        _check(rc == 1,
               "posture CLI on a MISSING path exits 1 (fail-closed)", failures)
        _check(not os.path.exists(missing),
               "posture CLI did NOT create the missing store file", failures)
    finally:
        if os.path.exists(missing):
            os.remove(missing)

    # (b) EMPTY (zero-byte) file: sqlite3.connect would materialize the schema
    #     into it and read as PASS (0 run(s)). An empty store is at least
    #     corrupt -> FAIL.
    empty = tempfile.mktemp(suffix=".c8-empty.sqlite3")
    with open(empty, "w", encoding="utf-8"):
        pass  # create a genuine zero-byte file
    try:
        _check(os.path.exists(empty) and os.path.getsize(empty) == 0,
               "empty store fixture is a genuine zero-byte file", failures)
        _check(_raises(lambda: assess_store_path(empty),
                       MissingOrInvalidStore),
               "assess_store_path on an EMPTY (zero-byte) file raises "
               "MissingOrInvalidStore (empty store is corrupt -> FAIL, never "
               "PASS)", failures)
        _check(os.path.getsize(empty) == 0,
               "assess_store_path did NOT write into the empty store file "
               "(still zero bytes — no schema materialized)", failures)
        rc = posture_main([empty])
        _check(rc == 1,
               "posture CLI on an EMPTY file exits 1 (fail-closed)", failures)
        _check(os.path.getsize(empty) == 0,
               "posture CLI left the empty file at zero bytes (no create/write)",
               failures)
    finally:
        if os.path.exists(empty):
            os.remove(empty)


def main():
    print("::: v2-wave3-c3-recovery-negative-fixtures :::")
    failures = []
    fixture1_sequence_gap(failures)
    fixture2_silent_green(failures)
    fixture3_restamp_guard(failures)
    fixture4_dangling_hash(failures)
    fixture5_tamper_invariant(failures)
    fixture6_spine_rule(failures)
    fixture7_structural_corruption_classes(failures)
    fixture8_missing_or_empty_store(failures)
    if failures:
        print("v2-wave3-c3-recovery-negative-fixtures: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave3-c3-recovery-negative-fixtures: OK (all 6 §6 guards + the "
          "4 D2-1 structural-corruption classes + the B1-2 missing/empty-store "
          "cases fail-closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
