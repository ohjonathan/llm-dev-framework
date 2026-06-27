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

  D.4 ROUND-2 BLOCKERS (codex re-review) — each FAILED pre-fix, PASSES post-fix:
    B-r2-1 a JSON-encoded STRING blob carrying a tier key is REJECTED (public
      API AND raw-SQL string-scalar insert), closing the json_extract bypass.
    B-r2-2 a raw-SQL sequence GAP is REJECTED by the DB-layer CAS-sequence
      BEFORE INSERT trigger (single next_sequence authority).
    B-r2-3 a boolean sequence (False/True) is REJECTED on the CAS path; a real
      int still works.

  D.4 ROUND-3 BLOCKER (codex converged finding) — FAILED pre-fix, PASSES post:
    B-r3-1 the live SQLite connection is UNREACHABLE: there is NO store._conn /
      store.conn attribute and the connection is not in store.__dict__, so
      codex's exact attack `store._conn.execute("INSERT ...")` raises
      AttributeError. ALL writes go through the gated public methods. The narrow
      read-only accessor (store._ro) cannot mutate. The DB-layer blob triggers
      now also reject a NESTED `evidenceTrustTier` key (json_tree backstop).

  D.4 ROUND-4 BLOCKER (codex remaining bypass) — FAILED pre-fix, PASSES post:
    B-r4-1 there is NO reachable write-capable HANDLE. Round-3 closured the
      connection but still bound `_execute`/`_commit`/`_rollback` onto the
      instance, so `store._execute("INSERT ...")` was a reachable raw-write path
      bypassing Gate 1 / Gate 3. Round-4 removes those bound helpers: the gated
      public methods are closures that call a closure-local `_write` with the
      gate logic inline, and the class uses __slots__ so the instance has no
      __dict__ and no `_conn`/`_execute`/`_commit`/`_rollback` slot. codex's
      exact attack `store._execute("INSERT ...")` raises AttributeError; a fresh
      `_conn`/`_execute` cannot even be monkeypatched on. HONEST RESIDUAL: a
      determined caller can still recover the Connection via deep closure / gc
      introspection — Python cannot fully seal in-process state; this closes the
      CASUAL / named handles, the only supported write path is the public API.

This fixture is FAIL-CLOSED: it exits NONZERO if any gate does not reject the
attack. It edits NO engine file: it imports run_state_store + route_redaction
READ-ONLY and ASSERTS.

ROUND-3 NOTE — the connection is now held in a CLOSURE (no reachable handle).
Tests that previously reached `store._conn` to (a) read internal state now use
the narrow read-only accessor `store._ro(...)`, and (b) prove a DB-layer trigger
fires now open a SEPARATE raw `sqlite3.connect(path)` to the SAME durable file
(an independent connection sees the same triggers) — because there is no longer
any reachable connection ON the store to abuse. This is the attack being closed.
"""

import json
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
    canonical_preimage_bytes,
    compute_route_resolution_sha256,
    RunStateError,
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


def _raises(fn, exc_types):
    """Return True iff calling fn() raises one of exc_types (used by the D.4
    boolean regression checks)."""
    try:
        fn()
    except exc_types:
        return True
    except Exception:  # noqa: BLE001 — wrong type is NOT the expected raise.
        return False
    return False


def _raw_conn(path):
    """Open a SEPARATE raw sqlite3 connection to the SAME durable file as a
    RunStateStore. ROUND-3: the store no longer exposes its connection (it is
    closured / unreachable), so a DB-layer trigger backstop can only be
    demonstrated by an INDEPENDENT connection to the same file — which sees the
    same installed triggers. This is the supported way to prove the SQL-layer
    walls fire WITHOUT a reachable store._conn to abuse. (A `:memory:` store
    cannot be reached this way; trigger-backstop tests therefore use a file.)"""
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON;")
    return c


def _raw_rejecting_raise(conn, sql, params=()):
    """Execute a raw write on the independent negative-proof connection,
    expecting the DB-layer trigger to RAISE(ABORT) (surfaced as
    sqlite3.IntegrityError). Re-RAISES the exception (so it composes with
    _expect_raise) AFTER rolling back the implicit transaction a failed raw DML
    leaves open. ROUND-3: used to prove a SQL-layer trigger fires WITHOUT a
    reachable store._conn — via a separate connection to the same file."""
    try:
        conn.execute(sql, params)
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    # No raise: the write was (wrongly) accepted — leave any tx for the caller.
    if conn.in_transaction:
        conn.commit()


def _raw_rejected(conn, fn):
    """True iff fn() (a raw write on `conn`) raises sqlite3.IntegrityError. A
    failed raw write leaves Python's implicit transaction open, so roll back to
    restore a clean state for the next call (raw writes are unsupported; this is
    hygiene for the negative-proof connection)."""
    rejected = _raises(fn, sqlite3.IntegrityError)
    if conn.in_transaction:
        conn.rollback()
    return rejected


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


def gate1(store, raw, failures):
    print("--- GATE 1: route_resolution immutability + content-address ---")
    _seed_spine(store, "g1")
    res = _base_resolution("g1")
    store.put_route_resolution(res)
    sha = res["route_resolution_sha256"]

    # (a) UPDATE blocked by the immutability trigger. ROUND-3: the store's
    # connection is unreachable (no store._conn), so we prove the SQL-layer
    # backstop via a SEPARATE raw connection to the same file — it sees the same
    # installed triggers. (raw.execute leaves an open tx on RAISE; roll back.)
    _expect_raise(
        lambda: _raw_rejecting_raise(raw,
            "UPDATE route_resolutions SET selected_catalog_model_id = 'x' "
            "WHERE route_resolution_sha256 = ?", (sha,)),
        sqlite3.IntegrityError, "g1a UPDATE route_resolutions", failures)

    # (b) DELETE blocked by trigger.
    _expect_raise(
        lambda: _raw_rejecting_raise(raw,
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


def gate2(store, raw, failures):
    print("--- GATE 2: run_event_log append-only + CAS + matrix ---")
    # seed one good event so there is a recorded row to attack.
    store.append_event({"run_id": "run.c1-fixture", "sequence": 0,
                        "event_type": "run_created",
                        "occurred_at": "2026-06-26T00:00:00Z"})

    # (a) UPDATE of a recorded event blocked by trigger (proven on the separate
    # raw connection — store has no reachable _conn now, ROUND-3).
    _expect_raise(
        lambda: _raw_rejecting_raise(raw,
            "UPDATE run_event_log SET reason = 'tamper' "
            "WHERE run_id = 'run.c1-fixture' AND sequence = 0"),
        sqlite3.IntegrityError, "g2a UPDATE run_event_log", failures)

    # (b) DELETE of a recorded event blocked by trigger.
    _expect_raise(
        lambda: _raw_rejecting_raise(raw,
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
        table: {r[1] for r in store._ro(f"PRAGMA table_info({table})")}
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

    tables = {r[0] for r in store._ro(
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
        t: store._ro(f"SELECT count(*) FROM {t}")[0][0]
        for t in ("run_event_log", "route_resolutions", "runs")
    }
    proj = store.shadow_projection("run.c1-fixture")
    after = {
        t: store._ro(f"SELECT count(*) FROM {t}")[0][0]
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


def _check(cond, label, failures):
    """Assert a boolean regression invariant (PASS when True)."""
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


# ==========================================================================
# D.4 REGRESSIONS — Board-A blockers B1/B2/B3 + should-fixes. Each asserts a
# behaviour that FAILED pre-fix and PASSES post-fix.
# ==========================================================================

def b1_durable_reopen(failures):
    """B1 (codex#1 + GLM-001) — a durable file store can be re-opened and the
    prior rows survive. PRE-FIX: second open raised
    `OperationalError: table runs already exists` (only :memory: worked)."""
    print("--- B1: durable store reopen preserves prior rows ---")
    path = tempfile.mktemp(suffix=".c1.sqlite3")
    try:
        with RunStateStore(path) as s1:
            s1.init_run("run.b1-durable", "2026-06-26T00:00:00Z")
            s1.append_event({"run_id": "run.b1-durable", "sequence": 0,
                             "event_type": "run_created",
                             "occurred_at": "2026-06-26T00:00:00Z"})
        # Reopen the SAME file — pre-fix this raised OperationalError.
        reopened = True
        try:
            with RunStateStore(path) as s2:
                rows = s2.events("run.b1-durable")
                runs_rows = s2._ro(
                    "SELECT run_id, next_sequence FROM runs "
                    "WHERE run_id = 'run.b1-durable'")
                runs = runs_rows[0] if runs_rows else None
                _check(reopened, "b1 reopen of existing file SUCCEEDS", failures)
                _check(len(rows) == 1 and rows[0]["event_type"] == "run_created",
                       "b1 prior run_event_log row survives reopen", failures)
                _check(runs is not None and runs["next_sequence"] == 1,
                       "b1 prior runs row + next_sequence survive reopen",
                       failures)
                # The reopen must still enforce the gates (triggers reinstalled):
                # proven on a SEPARATE raw connection (the store has no reachable
                # connection now — ROUND-3).
                raw = _raw_conn(path)
                try:
                    _check(_raw_rejected(raw,
                        lambda: raw.execute(
                            "DELETE FROM run_event_log "
                            "WHERE run_id='run.b1-durable'")),
                        "b1 immutability triggers active after reopen", failures)
                finally:
                    raw.close()
        except Exception as e:  # noqa: BLE001
            _check(False, f"b1 reopen raised {type(e).__name__}: {e}", failures)
    finally:
        if os.path.exists(path):
            os.remove(path)


def b2_preimage_excludes_spine_ids(failures):
    """B2 (codex#2 + GLM-002) — the §4.1 preimage is the explicit field list
    ONLY: run_id/dispatch_id are NOT preimage fields. A dict WITH them hashes
    IDENTICALLY to the same dict WITHOUT them; and the engine's stored
    route_resolution_sha256 round-trips (recompute from persisted canonical
    fields == stored PK). PRE-FIX both diverged."""
    print("--- B2: §4.1 preimage excludes denormalized spine ids ---")
    spec_fields = {
        "route_resolution_id": "rr.b2",
        "attempt_id": "att.b2",
        "plan_digest": "sha256:" + ("a" * 64),
        "policy_digest": "sha256:" + ("b" * 64),
        "catalog_snapshot_hash": "sha256:" + ("c" * 64),
        "resolver_version": "resolver.v1",
        "requested_model_id": "m1",
        "selected_catalog_model_id": "m2",
        "provider_returned_model_id": "m3",
        "execution_policy": {
            "workspace_access": "read-only", "network_access": "none",
            "shell_permissions": "none", "secret_path_access": "env-refs-only",
            "sandbox_policy": "local-sandbox",
        },
    }
    with_spine = dict(spec_fields, run_id="run.b2", dispatch_id="disp.b2")
    h_spec = compute_route_resolution_sha256(spec_fields)
    h_spine = compute_route_resolution_sha256(with_spine)
    _check(h_spec == h_spine,
           "b2 hash(with run_id/dispatch_id) == hash(without them)", failures)
    # The included-field set must be EXACTLY the §4.1 list (no run_id/dispatch_id).
    preimage = json.loads(canonical_preimage_bytes(with_spine).decode())
    _check("run_id" not in preimage and "dispatch_id" not in preimage,
           "b2 run_id/dispatch_id absent from canonical preimage", failures)
    _check(set(preimage) == set(spec_fields),
           "b2 preimage keys == exact §4.1 field set", failures)

    # Engine round-trip: store a row, recompute from the persisted canonical
    # fields, compare to the stored PK.
    with RunStateStore(":memory:") as store:
        store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
        _seed_spine(store, "b2rt")  # creates disp.c1-b2rt / att.c1-b2rt
        res = _base_resolution("b2rt")  # run_id=run.c1-fixture, matching spine
        stored_pk = store.put_route_resolution(res)
        row = store._ro(
            "SELECT route_resolution_sha256, route_resolution_id, attempt_id, "
            "plan_digest, policy_digest, catalog_snapshot_hash, resolver_version, "
            "requested_model_id, selected_catalog_model_id, "
            "provider_returned_model_id, execution_policy, capability_record_ref "
            "FROM route_resolutions WHERE route_resolution_id = 'rr.c1-b2rt'"
        )[0]
        # Rebuild the §4.1 canonical field set from the PERSISTED row (NOT the
        # caller dict) — a downstream verifier's view.
        recomputed_fields = {
            "route_resolution_id": row["route_resolution_id"],
            "attempt_id": row["attempt_id"],
            "plan_digest": row["plan_digest"],
            "policy_digest": row["policy_digest"],
            "catalog_snapshot_hash": row["catalog_snapshot_hash"],
            "resolver_version": row["resolver_version"],
            "requested_model_id": row["requested_model_id"],
            "selected_catalog_model_id": row["selected_catalog_model_id"],
            "provider_returned_model_id": row["provider_returned_model_id"],
            "execution_policy": json.loads(row["execution_policy"]),
        }
        if row["capability_record_ref"] is not None:
            recomputed_fields["capability_record_ref"] = json.loads(
                row["capability_record_ref"])
        recomputed = compute_route_resolution_sha256(recomputed_fields)
        _check(recomputed == stored_pk == row["route_resolution_sha256"],
               "b2 stored route_resolution_sha256 round-trips from persisted "
               "canonical fields", failures)


def b3_absent_optional_and_extra_key(failures):
    """B3 (codex#3 + GLM-003) — an absent OPTIONAL field is OMITTED (no `null`
    key); an extra non-contract key is REJECTED before hashing. PRE-FIX a
    capability_record_ref=None serialized as `null`, and a rogue extra key was
    hashed-but-not-persisted (round-trip break)."""
    print("--- B3: absent-optional omitted + extra-key rejected ---")
    base = {
        "route_resolution_id": "rr.b3", "attempt_id": "att.b3",
        "plan_digest": "sha256:" + ("a" * 64),
        "policy_digest": "sha256:" + ("b" * 64),
        "catalog_snapshot_hash": "sha256:" + ("c" * 64),
        "resolver_version": "resolver.v1", "requested_model_id": "m1",
        "selected_catalog_model_id": "m2", "provider_returned_model_id": "m3",
        "execution_policy": {
            "workspace_access": "read-only", "network_access": "none",
            "shell_permissions": "none", "secret_path_access": "env-refs-only",
            "sandbox_policy": "local-sandbox",
        },
    }
    # (a) capability_record_ref=None must NOT appear in the preimage at all.
    with_none = dict(base, capability_record_ref=None)
    preimage = canonical_preimage_bytes(with_none)
    _check(b"capability_record_ref" not in preimage,
           "b3 capability_record_ref=None omitted from preimage (no `null`)",
           failures)
    _check(canonical_preimage_bytes(with_none) == canonical_preimage_bytes(base),
           "b3 hash(cap_ref=None) == hash(cap_ref absent)", failures)

    # (b) an extra non-contract key is REJECTED (never silently hashed).
    rogue = dict(base, rogue_extra_key="ATTACKER")
    _check(_raises(lambda: canonical_preimage_bytes(rogue),
                   ContentAddressMismatch),
           "b3 extra non-contract key rejected by canonical_preimage_bytes",
           failures)

    # (c) end-to-end: the extra key is rejected by put_route_resolution too.
    with RunStateStore(":memory:") as store:
        store.init_run("run.b3", "2026-06-26T00:00:00Z")
        store.add_dispatch("disp.b3", "run.b3", "2026-06-26T00:00:00Z")
        store.add_attempt("att.b3", "disp.b3", "run.b3", "2026-06-26T00:00:00Z")
        # Build a complete, FK-valid resolution, then add a rogue extra key.
        # The hash is computed over the contract fields only (the engine would
        # too); the engine must REJECT the row because of the rogue key, before
        # it ever persists — proving the extra key cannot round-trip.
        rogue_res = dict(
            base, run_id="run.b3", dispatch_id="disp.b3",
            requested_model_id="m1")
        rogue_res["attempt_id"] = "att.b3"  # FK-valid attempt
        rogue_res["route_resolution_sha256"] = compute_route_resolution_sha256(
            rogue_res)
        rogue_res["rogue_extra_key"] = "ATTACKER"
        _check(_raises(lambda: store.put_route_resolution(rogue_res),
                       ContentAddressMismatch),
               "b3 put_route_resolution rejects extra non-contract key",
               failures)


def sf_b_r3_unreachable_connection(store, raw, failures):
    """B-r3-1 (codex round-3 CONVERGED BLOCKER) — the live SQLite connection is
    UNREACHABLE. codex round-3 reached `store._conn.execute("INSERT ...")` to
    persist a route_resolution whose stored hash != the §4.1 preimage AND to
    smuggle nested/obfuscated tier keys past the engine gates. The connection is
    now held in a CLOSURE (no instance attribute), so there is no handle to
    abuse and ALL writes route through the gated methods (where content-address,
    CAS, blob-coercion, nested/obfuscated scan, and secret scan live).

    PRE-FIX every assertion below FAILED (store._conn was a real attribute);
    POST-FIX all PASS.

    Also re-asserts the codex#4 + round-3 DB-layer blob backstop on the separate
    raw connection, now NESTED-key aware (json_tree)."""
    print("--- B-r3-1 (codex r3): SQLite connection is UNREACHABLE ---")

    # (1) No reachable connection attribute under any common name.
    _check(not hasattr(store, "_conn"),
           "br31 store has NO `_conn` attribute (codex's exact handle is gone)",
           failures)
    _check(not hasattr(store, "conn"),
           "br31 store has NO `conn` attribute", failures)
    _check(getattr(store, "_conn", None) is None,
           "br31 getattr(store,'_conn',None) is None", failures)

    # (2) The connection object is not bound under ANY instance attribute (no
    # sqlite3.Connection reachable by name). ROUND-4: the class uses __slots__,
    # so the instance has NO __dict__ (vars(store) raises TypeError) — we walk
    # the declared slot values instead, which is the EXHAUSTIVE instance surface.
    _check(not hasattr(store, "__dict__"),
           "br31 store has NO __dict__ (__slots__ pins the instance surface)",
           failures)
    slot_values = [getattr(store, sl, None)
                   for sl in type(store).__slots__]
    conn_in_attrs = any(isinstance(v, sqlite3.Connection) for v in slot_values)
    _check(not conn_in_attrs,
           "br31 no sqlite3.Connection in any instance slot (held in closure)",
           failures)
    # And name-mangled fallback is also absent (we chose closure, not mangling).
    _check(getattr(store, "_RunStateStore__conn", None) is None,
           "br31 no name-mangled __conn fallback either (pure closure design)",
           failures)

    # (3) codex's EXACT attack now raises AttributeError (not an IntegrityError
    # from a trigger — there is simply no connection to call .execute on).
    _check(_raises(
        lambda: store._conn.execute(
            "INSERT INTO route_resolutions DEFAULT VALUES"),
        AttributeError),
        "br31 codex's exact `store._conn.execute(...)` raises AttributeError",
        failures)

    # (4) The narrow read-only accessor cannot be turned into a write path: a
    # mutation passed to store._ro is REJECTED (RunStateError), so the only
    # connection-derived surface exposed has no write path.
    _check(_raises(
        lambda: store._ro(
            "UPDATE runs SET next_sequence = 99 WHERE run_id = 'run.c1-fixture'"),
        RunStateError),
        "br31 store._ro rejects a non-read (UPDATE) statement", failures)
    _check(_raises(
        lambda: store._ro(
            "INSERT INTO runs (run_id) VALUES ('x')"),
        RunStateError),
        "br31 store._ro rejects a non-read (INSERT) statement", failures)
    # A legitimate read through _ro still works.
    rows = store._ro("SELECT count(*) FROM runs")
    _check(rows and rows[0][0] >= 1,
           "br31 store._ro permits a SELECT read", failures)

    # (5) DB-layer blob backstop (codex#4 + round-3) on the SEPARATE raw
    # connection: a raw INSERT whose execution_policy embeds a TOP-LEVEL tier key
    # is rejected by the BEFORE INSERT trigger.
    _seed_spine(store, "sf4")
    tier_policy = json.dumps({
        "workspace_access": "read-only", "network_access": "none",
        "shell_permissions": "none", "secret_path_access": "env-refs-only",
        "sandbox_policy": "local-sandbox", "evidence_trust_tier": "strict-p3",
    })
    _check(_raw_rejected(raw,
        lambda: raw.execute(
            "INSERT INTO route_resolutions (route_resolution_sha256, "
            "route_resolution_id, run_id, dispatch_id, attempt_id, plan_digest, "
            "policy_digest, catalog_snapshot_hash, resolver_version, "
            "requested_model_id, selected_catalog_model_id, "
            "provider_returned_model_id, execution_policy) VALUES "
            "(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("sha256:" + ("d" * 64), "rr.sf4", "run.c1-fixture", "disp.c1-sf4",
             "att.c1-sf4", "sha256:" + ("a" * 64), "sha256:" + ("b" * 64),
             "sha256:" + ("c" * 64), "resolver.v1", "m1", "m2", "m3",
             tier_policy))),
        "br31 DB trigger rejects raw INSERT with top-level evidence_trust_tier",
        failures)

    # (6) ROUND-3 NESTED backstop: a raw INSERT whose execution_policy embeds a
    # NESTED camelCase `evidenceTrustTier` (codex's exact obfuscation) is now
    # rejected by the json_tree nested-key trigger — PRE-FIX json_extract only
    # saw the top level and this slipped through at the DB layer.
    nested_policy = json.dumps({
        "workspace_access": "read-only", "network_access": "none",
        "shell_permissions": "none", "secret_path_access": "env-refs-only",
        "sandbox_policy": "local-sandbox",
        "meta": {"audit": {"evidenceTrustTier": "strict-p3"}},  # nested camelCase
    })
    _check(_raw_rejected(raw,
        lambda: raw.execute(
            "INSERT INTO route_resolutions (route_resolution_sha256, "
            "route_resolution_id, run_id, dispatch_id, attempt_id, plan_digest, "
            "policy_digest, catalog_snapshot_hash, resolver_version, "
            "requested_model_id, selected_catalog_model_id, "
            "provider_returned_model_id, execution_policy) VALUES "
            "(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("sha256:" + ("e" * 64), "rr.sf4n", "run.c1-fixture", "disp.c1-sf4",
             "att.c1-sf4", "sha256:" + ("a" * 64), "sha256:" + ("b" * 64),
             "sha256:" + ("c" * 64), "resolver.v1", "m1", "m2", "m3",
             nested_policy))),
        "br31 DB trigger rejects raw INSERT with NESTED evidenceTrustTier "
        "(json_tree backstop)", failures)


def sf_b_r4_no_reachable_write_helper(store, failures):
    """B-r4-1 (codex round-4 BLOCKER) — there is NO reachable write-capable
    handle on the instance. ROUND-3 held the connection in a closure (no
    store._conn) but BOUND the raw write helpers `_execute`/`_commit`/`_rollback`
    onto the instance, so `store._execute("INSERT ...")` was STILL a reachable
    raw-write path that bypassed the engine-layer Gate 1 (content-hash) / Gate 3
    (blob scan). ROUND-4 removes those bound helpers: the gated public methods
    are closures that call the closure-local `_write` directly with the gate
    logic inline, so the ONLY supported write path is the gated public API.

    PRE-FIX (round-3) `store._execute(...)` succeeded and bypassed the gates;
    POST-FIX (round-4) every named write handle raises AttributeError / is
    absent, and codex's exact attack `store._execute("INSERT ...")` raises
    AttributeError.

    HONEST RESIDUAL (asserted as a documented limit, NOT a defended boundary):
    a determined in-process caller can still recover the Connection via deep
    closure / gc introspection — Python cannot fully seal in-process state. This
    test proves the CASUAL / named write handles are gone; it does NOT claim the
    closure is impossible to crack via __closure__ / gc."""
    print("--- B-r4-1 (codex r4): NO reachable write-capable handle ---")

    # (1) None of the round-3 bound write helpers are reachable by name.
    for name in ("_execute", "_commit", "_rollback", "_write", "_in_tx"):
        _check(getattr(store, name, None) is None,
               f"br41 store.{name} is absent / None (no bound write helper)",
               failures)
        _check(not hasattr(store, name),
               f"br41 store has NO `{name}` attribute", failures)

    # (2) No sqlite3.Connection anywhere in the (slot-only) instance surface.
    slot_values = [getattr(store, sl, None) for sl in type(store).__slots__]
    _check(not any(isinstance(v, sqlite3.Connection) for v in slot_values),
           "br41 no sqlite3.Connection in store.__slots__ values", failures)
    _check(not any(isinstance(v, sqlite3.Cursor) for v in slot_values),
           "br41 no sqlite3.Cursor bound on the instance either", failures)

    # (3) codex's EXACT round-4 attack raises AttributeError: store._execute is
    # not a bound helper anymore, so a raw INSERT through it cannot reach the DB.
    _check(_raises(
        lambda: store._execute(
            "INSERT INTO route_resolutions DEFAULT VALUES"),
        AttributeError),
        "br41 codex's exact `store._execute(\"INSERT ...\")` raises "
        "AttributeError", failures)
    # The companion handles are equally unreachable as callables.
    _check(_raises(lambda: store._commit(), AttributeError),
           "br41 `store._commit()` raises AttributeError", failures)
    _check(_raises(lambda: store._rollback(), AttributeError),
           "br41 `store._rollback()` raises AttributeError", failures)

    # (4) __slots__ also blocks MONKEYPATCHING a fresh write handle onto the
    # instance — a caller cannot bolt on their own `_conn` / `_execute`.
    def _try_patch_conn():
        store._conn = sqlite3.connect(":memory:")

    def _try_patch_execute():
        store._execute = lambda *a, **k: None

    _check(_raises(_try_patch_conn, AttributeError),
           "br41 cannot monkeypatch `store._conn` (no __dict__; __slots__)",
           failures)
    _check(_raises(_try_patch_execute, AttributeError),
           "br41 cannot monkeypatch `store._execute` (no __dict__; __slots__)",
           failures)

    # (5) The gated public API is STILL the working write path (the seal did not
    # break legitimate writes). Use a FRESH in-memory store so the assertion is
    # not coupled to the shared store's current CAS head: init + first append +
    # read-back, all through the gated public methods.
    with RunStateStore(":memory:") as fresh:
        fresh.init_run("run.r4", "2026-06-26T00:00:00Z")
        seq = fresh.append_event({
            "run_id": "run.r4", "sequence": 0,
            "event_type": "run_created",
            "occurred_at": "2026-06-26T00:00:01Z"})
        _check(seq == 0,
               "br41 gated append_event still works after the seal (returns "
               "sequence 0)", failures)
        ev = fresh.events("run.r4")
        _check(len(ev) == 1 and ev[0]["event_type"] == "run_created",
               "br41 the gated write is readable back (public API is the sole "
               "write path)", failures)


def sf_codex5_obfuscated_keys(store, failures):
    """codex#5 — Gate-3 key scan catches camelCase / spaced / dotted /
    zero-width obfuscations of the forbidden tier keys, while legitimate keys
    still pass. PRE-FIX every alternate spelling was ACCEPTED."""
    print("--- SHOULD-FIX codex#5: obfuscated forbidden-key spellings ---")
    obfuscations = [
        ("evidenceTrustTier", "camelCase"),
        ("trustTier", "camelCase short"),
        ("strictP3Core", "camelCase strict-P3"),
        ("evidence trust tier", "spaced"),
        ("evidence.trust.tier", "dotted"),
        ("evidence​trust​tier", "zero-width-space spliced"),
        ("EVIDENCE_TRUST_TIER", "uppercase"),
    ]
    # Each rejected append is blocked BEFORE persist, so the store head stays at
    # 0 — every attempt below claims sequence=0 (head) with no expected_prior.
    for key, why in obfuscations:
        _check(_raises(
            lambda k=key: store.append_event({
                "run_id": "run.c1-fixture", "sequence": 0,
                "event_type": "operator_decision",
                "occurred_at": "2026-06-26T00:00:10Z",
                "operator_decision": {"decided_by": "op", "decision": "ok",
                                      k: "strict-p3"},
            }),
            BlobWallViolation),
            f"codex5 obfuscation REJECTED: {key!r} ({why})", failures)
    # A legitimate key with an innocent substring-free name still passes (and
    # actually persists at sequence 0 — the head is still empty).
    _check(not _raises(
        lambda: store.append_event({
            "run_id": "run.c1-fixture", "sequence": 0,
            "event_type": "operator_decision",
            "occurred_at": "2026-06-26T00:00:11Z",
            "operator_decision": {"decided_by": "op", "decision": "approve",
                                  "rationale": "looks fine"},
        }),
        BlobWallViolation),
        "codex5 legitimate operator_decision key still passes the wall",
        failures)


def sf_glm004_attempt_immutability(store, raw, failures):
    """GLM-004 — attempts/dispatches now have UPDATE/DELETE immutability
    triggers matching the header claim. PRE-FIX a direct
    `UPDATE attempts SET terminal_status=...` succeeded. ROUND-3: proven on the
    separate raw connection (store has no reachable _conn)."""
    print("--- SHOULD-FIX GLM-004: attempts/dispatches UPDATE immutability ---")
    _seed_spine(store, "sf004")
    _check(_raw_rejected(raw,
        lambda: raw.execute(
            "UPDATE attempts SET terminal_status='succeeded' "
            "WHERE attempt_id='att.c1-sf004'")),
        "glm004 UPDATE attempts blocked by trigger", failures)
    _check(_raw_rejected(raw,
        lambda: raw.execute(
            "UPDATE dispatches SET intent='tampered' "
            "WHERE dispatch_id='disp.c1-sf004'")),
        "glm004 UPDATE dispatches blocked by trigger", failures)
    _check(_raw_rejected(raw,
        lambda: raw.execute(
            "DELETE FROM dispatches WHERE dispatch_id='disp.c1-sf004'")),
        "glm004 DELETE dispatches blocked by trigger", failures)


def b_r2_1_string_blob_tier_bypass(failures):
    """B-r2-1 (codex round-2 BLOCKER) — a JSON-encoded STRING blob must NOT slip
    a forbidden tier key past Gate 3. PRE-FIX: passing execution_policy /
    operator_decision as a pre-serialized JSON *string* containing
    evidence_trust_tier was ACCEPTED — the engine json.dumps'd the string into a
    JSON string scalar ("\"{...}\""), which the recursive scan never walked and
    json_extract could not see. POST-FIX: the engine json.loads a string blob
    FIRST (rejecting non-objects), so the tier scan sees the real structure; and
    a DB-layer json_type!='object' trigger catches a raw-SQL string-blob insert
    too."""
    print("--- B-r2-1: JSON-encoded STRING blob tier bypass ---")
    # (a) public API — execution_policy as a STRING with embedded tier key.
    with RunStateStore(":memory:") as store:
        store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
        _seed_spine(store, "br21a")
        res = _base_resolution("br21a")
        # Pre-serialize the policy to a STRING and smuggle the tier key in.
        res["execution_policy"] = (
            '{"sandbox_policy":"local-sandbox",'
            '"evidence_trust_tier":"strict-p3"}')
        # Recompute the claimed hash over the string-form (an attacker would).
        res["route_resolution_sha256"] = compute_route_resolution_sha256(res)
        _check(_raises(lambda: store.put_route_resolution(res),
                       BlobWallViolation),
               "br21a string execution_policy with embedded tier key REJECTED "
               "(public API)", failures)

    # (b) public API — operator_decision as a STRING with embedded tier key.
    with RunStateStore(":memory:") as store:
        store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
        _check(_raises(lambda: store.append_event({
            "run_id": "run.c1-fixture", "sequence": 0,
            "event_type": "operator_decision",
            "occurred_at": "2026-06-26T00:00:00Z",
            "operator_decision":
                '{"decided_by":"op","decision":"ok",'
                '"evidence_trust_tier":"strict-p3"}',
        }), BlobWallViolation),
            "br21b string operator_decision with embedded tier key REJECTED "
            "(public API)", failures)

    # (c) public API — a string blob that does NOT parse as a JSON object is
    # also rejected (a JSON number / array / bare scalar cannot carry the
    # contract object shape).
    with RunStateStore(":memory:") as store:
        store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
        _seed_spine(store, "br21c")
        res = _base_resolution("br21c")
        res["execution_policy"] = '["not", "an", "object"]'  # JSON array string
        res["route_resolution_sha256"] = compute_route_resolution_sha256(res)
        _check(_raises(lambda: store.put_route_resolution(res),
                       BlobWallViolation),
               "br21c non-object JSON string blob REJECTED (must be an object)",
               failures)

    # (d) DB backstop — a RAW-SQL insert of a JSON *string scalar* blob (the
    # exact byte shape the pre-fix engine stored) is REJECTED by the
    # json_type!='object' BEFORE INSERT trigger, even bypassing the engine.
    # ROUND-3: via a SEPARATE raw connection to a durable file (no store._conn).
    path = tempfile.mktemp(suffix=".c1blob.sqlite3")
    try:
        with RunStateStore(path) as store:
            store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
            _seed_spine(store, "br21d")
            raw = _raw_conn(path)
            try:
                # A JSON string scalar whose contents are an object w/ tier key.
                string_scalar_blob = json.dumps(
                    '{"sandbox_policy":"local-sandbox",'
                    '"evidence_trust_tier":"strict-p3"}')
                _check(_raw_rejected(raw, lambda: raw.execute(
                    "INSERT INTO route_resolutions (route_resolution_sha256, "
                    "route_resolution_id, run_id, dispatch_id, attempt_id, "
                    "plan_digest, policy_digest, catalog_snapshot_hash, "
                    "resolver_version, requested_model_id, "
                    "selected_catalog_model_id, provider_returned_model_id, "
                    "execution_policy) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    ("sha256:" + ("e" * 64), "rr.br21d", "run.c1-fixture",
                     "disp.c1-br21d", "att.c1-br21d", "sha256:" + ("a" * 64),
                     "sha256:" + ("b" * 64), "sha256:" + ("c" * 64),
                     "resolver.v1", "m1", "m2", "m3", string_scalar_blob))),
                    "br21d raw-SQL JSON-string-scalar blob REJECTED by DB "
                    "json_type trigger", failures)
            finally:
                raw.close()
    finally:
        if os.path.exists(path):
            os.remove(path)


def b_r2_2_raw_sql_cas_gap(failures):
    """B-r2-2 (codex round-2 BLOCKER) — a raw-SQL insert cannot create a sequence
    GAP. PRE-FIX the CAS check lived only in append_event(), so a raw
    `INSERT INTO run_event_log ... sequence 5` landed a gap. POST-FIX the
    run_event_log_cas_sequence BEFORE INSERT trigger REJECTS any sequence !=
    runs.next_sequence at the DB layer, and is the single authority advancing
    next_sequence. ROUND-3: the store no longer exposes its connection, so the
    raw inserts use a SEPARATE connection to the same durable file (it sees the
    same CAS trigger); the head read uses the narrow store._ro accessor."""
    print("--- B-r2-2: raw-SQL CAS sequence gap rejected at DB layer ---")
    path = tempfile.mktemp(suffix=".c1cas.sqlite3")
    try:
        with RunStateStore(path) as store:
            store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
            raw = _raw_conn(path)
            try:
                # (a) raw-SQL GAP insert (head 0; claim 5) REJECTED by CAS trigger.
                _check(_raw_rejected(raw, lambda: raw.execute(
                    "INSERT INTO run_event_log (run_id, sequence, event_type, "
                    "occurred_at) VALUES ('run.c1-fixture', 5, 'run_created', "
                    "'2026-06-26T00:00:00Z')")),
                    "br22a raw-SQL sequence GAP (5 != head 0) REJECTED by CAS "
                    "trigger", failures)
                # (b) the CAS trigger is the single authority advancing
                # next_sequence: a gated append at the head succeeds and advances
                # head to 1; a raw re-insert at 0 (now stale) is then REJECTED.
                store.append_event({"run_id": "run.c1-fixture", "sequence": 0,
                                    "event_type": "run_created",
                                    "occurred_at": "2026-06-26T00:00:01Z"})
                head = store._ro(
                    "SELECT next_sequence FROM runs "
                    "WHERE run_id='run.c1-fixture'")[0][0]
                _check(head == 1,
                       "br22b CAS trigger advanced next_sequence to 1 (single "
                       "authority; engine no longer double-advances)", failures)
                _check(_raw_rejected(raw, lambda: raw.execute(
                    "INSERT INTO run_event_log (run_id, sequence, event_type, "
                    "occurred_at) VALUES ('run.c1-fixture', 0, 'paused', "
                    "'2026-06-26T00:00:02Z')")),
                    "br22c raw-SQL non-monotonic re-insert at stale sequence 0 "
                    "REJECTED", failures)
                # (c) a raw insert for an UNKNOWN run_id is rejected (NULL head).
                _check(_raw_rejected(raw, lambda: raw.execute(
                    "INSERT INTO run_event_log (run_id, sequence, event_type, "
                    "occurred_at) VALUES ('run.nope', 0, 'run_created', "
                    "'2026-06-26T00:00:03Z')")),
                    "br22d raw-SQL insert for unknown run_id REJECTED by CAS "
                    "trigger", failures)
            finally:
                raw.close()
    finally:
        if os.path.exists(path):
            os.remove(path)


def b_r2_3_boolean_sequence(failures):
    """B-r2-3 (codex round-2 BLOCKER) — a boolean sequence is rejected. PRE-FIX
    sequence=False passed (`False == 0`, `int(False) == 0`) and persisted as 0;
    sequence=True passed at head 1. POST-FIX the CAS path requires a REAL int
    (isinstance int and not bool); a real int still works."""
    print("--- B-r2-3: boolean sequence rejected on the CAS path ---")
    with RunStateStore(":memory:") as store:
        store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
        _check(_raises(
            lambda: store.append_event({
                "run_id": "run.c1-fixture", "sequence": False,
                "event_type": "run_created",
                "occurred_at": "2026-06-26T00:00:00Z"}),
            CASViolation),
            "br23a sequence=False REJECTED (bool is not a real int)", failures)
        # head is still 0 (the False append was rejected before persist).
        head = store._ro(
            "SELECT next_sequence FROM runs WHERE run_id='run.c1-fixture'"
        )[0][0]
        _check(head == 0, "br23b False append did not persist (head still 0)",
               failures)
        # a REAL int at the head still works (advances to 1).
        _check(not _raises(
            lambda: store.append_event({
                "run_id": "run.c1-fixture", "sequence": 0,
                "event_type": "run_created",
                "occurred_at": "2026-06-26T00:00:01Z"}),
            CASViolation),
            "br23c real int sequence=0 still appends", failures)
        # sequence=True at head 1 is also REJECTED (would otherwise == 1).
        _check(_raises(
            lambda: store.append_event({
                "run_id": "run.c1-fixture", "sequence": True,
                "event_type": "paused",
                "occurred_at": "2026-06-26T00:00:02Z"},
                expected_prior_sequence=0),
            CASViolation),
            "br23d sequence=True REJECTED at head 1 (True == 1)", failures)


def sf_glm005_cas_race_maps_to_casviolation(failures):
    """GLM-005 — a sequence PK collision (the CAS race-loser) surfaces as
    CASViolation, not raw sqlite3.IntegrityError. We simulate the race by
    pre-occupying the next sequence via a SECOND connection to the same file,
    then appending through the engine: the engine's INSERT loses the PK and the
    error is mapped to CASViolation. PRE-FIX this raised IntegrityError."""
    print("--- SHOULD-FIX GLM-005: CAS race maps to CASViolation ---")
    path = tempfile.mktemp(suffix=".c1race.sqlite3")
    try:
        with RunStateStore(path) as store:
            store.init_run("run.race", "2026-06-26T00:00:00Z")
            # Race winner: a second raw connection inserts sequence 0 first and
            # advances next_sequence — but the engine's `store` still believes
            # the head is 0 (its CAS read happens before the lock). When the
            # engine inserts sequence 0 it collides on the (run_id, sequence) PK.
            other = sqlite3.connect(path)
            other.execute("PRAGMA foreign_keys = ON;")
            other.execute("BEGIN IMMEDIATE")
            other.execute(
                "INSERT INTO run_event_log (run_id, sequence, event_type, "
                "occurred_at) VALUES ('run.race', 0, 'run_created', "
                "'2026-06-26T00:00:00Z')")
            other.commit()
            other.close()
            # Now the engine appends, still believing head==0 -> PK collision.
            err = None
            try:
                store.append_event({"run_id": "run.race", "sequence": 0,
                                    "event_type": "run_created",
                                    "occurred_at": "2026-06-26T00:00:01Z"})
            except CASViolation as e:
                err = e
            except Exception as e:  # noqa: BLE001
                _check(False,
                       f"glm005 race surfaced {type(e).__name__} (want "
                       f"CASViolation): {e}", failures)
                return
            _check(err is not None,
                   "glm005 sequence PK race re-raised as CASViolation "
                   "(not raw IntegrityError)", failures)
    finally:
        if os.path.exists(path):
            os.remove(path)


def main():
    print("::: v2-wave1-c1-run-state-store-fixture :::")
    failures = []
    # ROUND-3: the shared store runs against a DURABLE FILE so the trigger-
    # backstop tests can prove a SQL-layer RAISE via a SEPARATE raw connection
    # to the same file (the store no longer exposes a reachable connection).
    shared_path = tempfile.mktemp(suffix=".c1main.sqlite3")
    try:
        with RunStateStore(shared_path) as store:
            store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
            raw = _raw_conn(shared_path)
            try:
                gate1(store, raw, failures)
                gate2(store, raw, failures)
                gate3(store, failures)
                sc7_no_restamp(store, failures)
                sc6_shadow_readonly(store, failures)
                sf_b_r3_unreachable_connection(store, raw, failures)
                sf_b_r4_no_reachable_write_helper(store, failures)
                sf_glm004_attempt_immutability(store, raw, failures)
            finally:
                raw.close()
    finally:
        if os.path.exists(shared_path):
            os.remove(shared_path)

    # codex#5 needs a clean store (its own sequence counter from 0).
    with RunStateStore(":memory:") as store:
        store.init_run("run.c1-fixture", "2026-06-26T00:00:00Z")
        sf_codex5_obfuscated_keys(store, failures)

    # B1/B2/B3 + GLM-005 manage their own stores (durable files / fresh memory).
    b1_durable_reopen(failures)
    b2_preimage_excludes_spine_ids(failures)
    b3_absent_optional_and_extra_key(failures)
    sf_glm005_cas_race_maps_to_casviolation(failures)

    # codex ROUND-2 BLOCKERS (D.4 r2) — each manages its own fresh store.
    b_r2_1_string_blob_tier_bypass(failures)
    b_r2_2_raw_sql_cas_gap(failures)
    b_r2_3_boolean_sequence(failures)

    if failures:
        print("v2-wave1-c1-run-state-store-fixture: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave1-c1-run-state-store-fixture: OK (all 3 gates + SC-6/SC-7 fail-closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
