#!/usr/bin/env python3
"""v2 Wave 1 C1 — run-state store enforcement NEGATIVE proof (Board A).

THE THREE RUNTIME GATES THIS PROVES ENFORCED
--------------------------------------------
The frozen declarative DDL (manifest/run-state.ddl.sql) declares the
structural invariants but DEFERS the live runtime enforcement to Wave 1. The
Wave-1 engine (scripts/_lib/run_state_store.py) plus its triggers
(manifest/run-state.triggers.sql) supply that enforcement. This fixture proves
each gate fails CLOSED:

  GATE 1 — route_resolution immutability + content-address.
    (a) BEFORE UPDATE trigger REJECTS an UPDATE of a route_resolutions row.
    (b) BEFORE DELETE trigger REJECTS a DELETE of a route_resolutions row.
    (c) The engine REJECTS an insert whose route_resolution_sha256 does not
        match the §4.1 canonical-preimage hash of its content.

  GATE 2 — run_event_log append-only + CAS + event-type matrix.
    (a) BEFORE UPDATE trigger REJECTS an UPDATE of a recorded event.
    (b) BEFORE DELETE trigger REJECTS a DELETE of a recorded event.
    (c) The CAS predicate REJECTS an out-of-order / gap sequence.
    (d) The event-type matrix REJECTS an event missing a required field.

  GATE 3 — JSON-text-blob scan.
    (a) An operator_decision blob with an embedded evidence_trust_tier key is
        REJECTED (two-ledger wall).
    (b) An execution_policy blob with an embedded strict-P3 key is REJECTED.
    (c) A route_resolution carrying a raw secret-shaped value is FLAGGED
        (secret scan; gotcha-safe genuinely-secret-shaped fake value).

  SC-7 — grandfathering: using the store restamps nothing; a rewritten
    run-state object alters no strict_p3_core verdict (the engine never writes
    an evidence_trust_tier and never feeds route_trust).

  SC-6 — read-only shadow emitter: the projection helper has a SELECT-only path
    (asserted here; the grep half lives in verify-run-state.sh).

This fixture is FAIL-CLOSED: it exits NONZERO if any gate does not reject the
attack. It edits NO engine file: it imports run_state_store + route_redaction
READ-ONLY and ASSERTS.
"""

import sqlite3
import sys
from pathlib import Path

from _fixture_lib import bundle_root

ROOT = bundle_root(__file__)
sys.path.insert(0, str(ROOT / "scripts" / "_lib"))

from run_state_store import (  # noqa: E402
    RunStateStore,
    compute_route_resolution_sha256,
    ContentAddressMismatch,
    CASViolation,
    EventMatrixViolation,
    BlobWallViolation,
    SecretInStateError,
)

# Obvious FAKE secret only — never a real credential. Shaped to trip the
# scanner's sk-token rule. (Short, no long-path nesting — gotcha-safe.)
FAKE_SK_TOKEN = "sk-FAKE1234567890abcdefFAKE0987654321"


def _base_resolution(suffix="0", **overrides):
    res = {
        "route_resolution_id": f"rr.c1-{suffix}",
        "run_id": "run.c1-fixture",
        "dispatch_id": f"disp.c1-{suffix}",
        "attempt_id": f"att.c1-{suffix}",
        "plan_digest": "sha256:" + ("a" * 64),
        "policy_digest": "sha256:" + ("b" * 64),
        "catalog_snapshot_hash": "sha256:" + ("c" * 64),
        "resolver_version": "resolver.v1",
        "requested_model_id": "claude-opus",
        "selected_catalog_model_id": "claude-opus-4",
        "provider_returned_model_id": "claude-opus-4",
        "execution_policy": {
            "workspace_access": "read-only",
            "network_access": "provider-egress",
            "shell_permissions": "none",
            "secret_path_access": "env-refs-only",
            "sandbox_policy": "local-sandbox",
        },
    }
    res.update(overrides)
    res["route_resolution_sha256"] = compute_route_resolution_sha256(res)
    return res


def _seed_spine(store, suffix="0"):
    """Create run/dispatch/attempt for one resolution so FKs resolve."""
    store.add_dispatch(f"disp.c1-{suffix}", "run.c1-fixture", "2026-06-26T00:00:00Z")
    store.add_attempt(f"att.c1-{suffix}", f"disp.c1-{suffix}", "run.c1-fixture",
                      "2026-06-26T00:00:00Z")


def _expect_raise(fn, exc_types, label, failures):
    try:
        fn()
    except exc_types as e:
        print(f"  PASS {label} REJECTED -> {type(e).__name__}: {str(e)[:70]}")
        return
    except Exception as e:  # wrong exception type still counts as a miss
        print(f"  FAIL {label} raised UNEXPECTED {type(e).__name__}: {e}")
        failures.append(label)
        return
    print(f"  FAIL {label} was NOT rejected (gate breached)")
    failures.append(label)


def gate1(store, failures):
    print("--- GATE 1: route_resolution immutability + content-address ---")
    _seed_spine(store, "g1")
    res = _base_resolution("g1")
    store.put_route_resolution(res)
    sha = res["route_resolution_sha256"]

    # (a) UPDATE blocked by trigger.
    _expect_raise(
        lambda: store.conn.execute(
            "UPDATE route_resolutions SET selected_catalog_model_id = 'x' "
            "WHERE route_resolution_sha256 = ?", (sha,)),
        sqlite3.IntegrityError, "g1a UPDATE route_resolutions", failures)

    # (b) DELETE blocked by trigger.
    _expect_raise(
        lambda: store.conn.execute(
            "DELETE FROM route_resolutions WHERE route_resolution_sha256 = ?",
            (sha,)),
        sqlite3.IntegrityError, "g1b DELETE route_resolutions", failures)

    # (c) content<->hash mismatch rejected by the preimage check.
    _seed_spine(store, "g1c")
    tampered = _base_resolution("g1c")
    # mutate content AFTER hashing so claimed hash no longer matches content.
    tampered["selected_catalog_model_id"] = "claude-sonnet-tampered"
    _expect_raise(
        lambda: store.put_route_resolution(tampered),
        ContentAddressMismatch, "g1c tampered content<->hash mismatch", failures)


def gate2(store, failures):
    print("--- GATE 2: run_event_log append-only + CAS + matrix ---")
    # seed one good event so there is a recorded row to attack.
    store.append_event({"run_id": "run.c1-fixture", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-06-26T00:00:00Z"})

    # (a) UPDATE of a recorded event blocked by trigger.
    _expect_raise(
        lambda: store.conn.execute(
            "UPDATE run_event_log SET reason = 'tamper' "
            "WHERE run_id = 'run.c1-fixture' AND sequence = 0"),
        sqlite3.IntegrityError, "g2a UPDATE run_event_log", failures)

    # (b) DELETE of a recorded event blocked by trigger.
    _expect_raise(
        lambda: store.conn.execute(
            "DELETE FROM run_event_log "
            "WHERE run_id = 'run.c1-fixture' AND sequence = 0"),
        sqlite3.IntegrityError, "g2b DELETE run_event_log", failures)

    # (c) out-of-order / gap sequence rejected by CAS (head is now 1; claim 5).
    _expect_raise(
        lambda: store.append_event(
            {"run_id": "run.c1-fixture", "sequence": 5,
             "event_type": "paused", "occurred_at": "2026-06-26T00:00:02Z"},
            expected_prior_sequence=0),
        CASViolation, "g2c gap sequence", failures)

    # (d) event missing a required field (route_resolved w/o the spine).
    _expect_raise(
        lambda: store.append_event(
            {"run_id": "run.c1-fixture", "sequence": 1,
             "event_type": "route_resolved",
             "occurred_at": "2026-06-26T00:00:03Z"},
            expected_prior_sequence=0),
        EventMatrixViolation, "g2d route_resolved missing required spine",
        failures)


def gate3(store, failures):
    print("--- GATE 3: JSON-text-blob scan ---")

    # (a) operator_decision with an embedded evidence_trust_tier key REJECTED.
    _expect_raise(
        lambda: store.append_event({
            "run_id": "run.c1-fixture", "sequence": 1,
            "event_type": "operator_decision",
            "occurred_at": "2026-06-26T00:00:04Z",
            "operator_decision": {
                "decided_by": "fixture-operator",
                "decision": "approve-override",
                "evidence_trust_tier": "strict-p3",  # smuggled tier key
            },
        }, expected_prior_sequence=0),
        BlobWallViolation, "g3a embedded evidence_trust_tier in operator_decision",
        failures)

    # (b) execution_policy carrying an embedded strict-P3 key REJECTED.
    _seed_spine(store, "g3b")
    bad = _base_resolution("g3b")
    bad["execution_policy"]["strict_p3_core"] = True  # smuggled strict-P3 key
    bad["route_resolution_sha256"] = compute_route_resolution_sha256(bad)
    _expect_raise(
        lambda: store.put_route_resolution(bad),
        BlobWallViolation, "g3b embedded strict_p3 key in execution_policy",
        failures)

    # (c) a raw secret-shaped value in a resolution blob is FLAGGED.
    _seed_spine(store, "g3c")
    leaky = _base_resolution("g3c")
    # plant a fake secret into the capability_record_ref blob (a JSON-text blob
    # the engine must scan). model_id is a free string field there.
    leaky["capability_record_ref"] = {
        "family": "anthropic",
        "serving_provider": "anthropic",
        "execution_cli": "claude-cli",
        "wire_protocol": "anthropic-messages",
        "model_id": FAKE_SK_TOKEN,  # planted secret
        "captured_at": "2026-06-26T00:00:00Z",
    }
    leaky["route_resolution_sha256"] = compute_route_resolution_sha256(leaky)
    _expect_raise(
        lambda: store.put_route_resolution(leaky),
        SecretInStateError, "g3c raw secret in capability_record_ref", failures)


def sc7_no_restamp(store, failures):
    print("--- SC-7: grandfathering / no-restamp ---")
    # The engine NEVER writes an evidence_trust_tier column and the store has
    # no evidence_receipts table. Prove the run-state object cannot carry tier.
    cols = {
        table: {r[1] for r in store.conn.execute(f"PRAGMA table_info({table})")}
        for table in ("runs", "dispatches", "attempts",
                      "route_resolutions", "run_event_log")
    }
    tier_cols = {t: c for t, c in cols.items()
                 if any("trust_tier" in col or "strict_p3" in col for col in c)}
    if tier_cols:
        print(f"  FAIL run-state grew a tier/strict-P3 column: {tier_cols}")
        failures.append("sc7-tier-column")
    else:
        print("  PASS no evidence_trust_tier / strict_p3 column on any table")

    tables = {r[0] for r in store.conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    if "evidence_receipts" in tables:
        print("  FAIL run-state grew an evidence_receipts table")
        failures.append("sc7-receipts-table")
    else:
        print("  PASS no evidence_receipts table in the run-state store")

    # route_trust (the strict_p3_core engine) does not import run_state_store:
    # rewriting run-state can therefore alter no strict_p3_core verdict.
    rt = (ROOT / "scripts" / "_lib" / "route_trust.py").read_text()
    if "run_state_store" in rt or "run_event_log" in rt:
        print("  FAIL route_trust reads a run-state construct (wall breached)")
        failures.append("sc7-route-trust-reads-run-state")
    else:
        print("  PASS route_trust does not read any run-state construct")


def sc6_shadow_readonly(store, failures):
    print("--- SC-6: read-only shadow emitter ---")
    # The projection must be SELECT-only: calling it must not change the row
    # counts of any table.
    before = {
        t: store.conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        for t in ("run_event_log", "route_resolutions", "runs")
    }
    proj = store.shadow_projection("run.c1-fixture")
    after = {
        t: store.conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        for t in ("run_event_log", "route_resolutions", "runs")
    }
    if before != after:
        print(f"  FAIL shadow_projection mutated state: {before} -> {after}")
        failures.append("sc6-shadow-mutated")
    else:
        print(f"  PASS shadow_projection is read-only ({len(proj)} event(s) mirrored)")
    # No tier key may appear in the projection.
    if any("trust_tier" in k or "strict_p3" in k
           for item in proj for k in item):
        print("  FAIL shadow projection carries a tier key")
        failures.append("sc6-shadow-tier")
    else:
        print("  PASS shadow projection carries no tier key")


def main():
    print("::: v2-wave1-c1-run-state-store-fixture :::")
    failures = []
    with RunStateStore(":memory:") as store:
        store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
        gate1(store, failures)
        gate2(store, failures)
        gate3(store, failures)
        sc7_no_restamp(store, failures)
        sc6_shadow_readonly(store, failures)

    if failures:
        print("v2-wave1-c1-run-state-store-fixture: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave1-c1-run-state-store-fixture: OK (all 3 gates + SC-6/SC-7 fail-closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
