#!/usr/bin/env python3
"""EH-4 run_state_store gate-edge regression pins (v2 Wave 2 / RP-2).

FIXTURES ONLY — this makes NO change to scripts/_lib/run_state_store.py. It
imports the shipped C1 run-state engine READ-ONLY and re-pins the gate edges the
V2-RP-2 capability-cache design leans on (the cache mirrors the C1 store's JCS
content-address discipline and the EH-4 raw-connect closure discipline). If a
future edit to the run-state engine regresses any of these edges, this pin fails
CLOSED — protecting the invariants the durable capability cache depends on.

PINS
----
  1. JCS-PREIMAGE include/exclude edge (Gate 1 canonical preimage):
     (a) an EXTRA non-contract key is REJECTED before hashing
         (additionalProperties:false mirror), and
     (b) an ABSENT optional field (capability_record_ref) is OMITTED from the
         canonical preimage — never serialized as `null`. hash(absent) ==
         hash(=None), and the byte `capability_record_ref` is not in the preimage.

  2. CAS SEQUENCE conflict -> CASViolation (Gate 2): an out-of-order / gap
     sequence append is rejected as CASViolation (not a raw error).

  3. EVENT-TYPE MATRIX negative -> EventMatrixViolation (Gate 2): an event missing
     a field its event_type requires (route_resolved without the spine) is
     rejected as EventMatrixViolation.

  4. RAW-CONNECT CLOSURE pin (EH-4 sealed surface): after construction the store
     exposes NO reachable raw write handle — getattr(store,"_conn",None),
     getattr(store,"_execute",None), getattr(store,"_commit",None),
     getattr(store,"_rollback",None) are ALL None, and codex's exact attack
     `store._execute("INSERT ...")` raises AttributeError. This is the same
     no-raw-connect discipline the capability cache honors (it has NO
     sqlite3.connect at all).

FAIL-CLOSED: exits nonzero if any pinned edge regresses.
"""

from __future__ import annotations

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
    ContentAddressMismatch,
    CASViolation,
    EventMatrixViolation,
)


def _base_resolution(suffix="0", **overrides):
    """A complete, contract-valid route_resolution (mirrors the C1 fixture's
    _base_resolution). The hash is computed over the §4.1 field set."""
    res = {
        "route_resolution_id": f"rr.eh4-{suffix}",
        "run_id": "run.eh4-fixture",
        "dispatch_id": f"disp.eh4-{suffix}",
        "attempt_id": f"att.eh4-{suffix}",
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


def _raises(fn, exc_types):
    try:
        fn()
    except exc_types:
        return True
    except Exception:  # noqa: BLE001 — a wrong type is NOT the pinned raise.
        return False
    return False


def _check(cond, label, failures):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def pin_jcs_preimage_edges(failures):
    print("--- PIN 1: JCS-preimage include/exclude edge ---")
    base = {
        "route_resolution_id": "rr.eh4",
        "attempt_id": "att.eh4",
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

    # (a) EXTRA non-contract key REJECTED before hashing.
    rogue = dict(base, rogue_extra_key="ATTACKER")
    _check(_raises(lambda: canonical_preimage_bytes(rogue), ContentAddressMismatch),
           "eh4-jcs extra non-contract key REJECTED (additionalProperties:false "
           "mirror)", failures)

    # (b) ABSENT optional field omitted (never `null`): hash(absent) == hash(=None),
    # and the key does not appear in the canonical preimage bytes.
    with_none = dict(base, capability_record_ref=None)
    preimage_none = canonical_preimage_bytes(with_none)
    _check(b"capability_record_ref" not in preimage_none,
           "eh4-jcs capability_record_ref=None OMITTED from preimage (no `null`)",
           failures)
    _check(canonical_preimage_bytes(with_none) == canonical_preimage_bytes(base),
           "eh4-jcs hash(cap_ref=None) == hash(cap_ref absent)", failures)


def pin_cas_and_matrix(failures):
    print("--- PIN 2+3: CAS sequence conflict + event-type matrix negative ---")
    with RunStateStore(":memory:") as store:
        store.init_run("run.eh4-fixture", "2026-06-26T00:00:00Z")
        # Seed one good event so the head advances to 1.
        store.append_event({"run_id": "run.eh4-fixture", "sequence": 0,
                            "event_type": "run_created",
                            "occurred_at": "2026-06-26T00:00:00Z"})

        # PIN 2 — out-of-order / gap sequence -> CASViolation (head is 1; claim 5).
        _check(_raises(
            lambda: store.append_event(
                {"run_id": "run.eh4-fixture", "sequence": 5,
                 "event_type": "paused", "occurred_at": "2026-06-26T00:00:02Z"},
                expected_prior_sequence=0),
            CASViolation),
            "eh4-cas out-of-order sequence (5 != head 1) -> CASViolation",
            failures)

        # PIN 3 — event missing a required field -> EventMatrixViolation
        # (route_resolved requires dispatch_id/attempt_id/route_resolution_id).
        _check(_raises(
            lambda: store.append_event(
                {"run_id": "run.eh4-fixture", "sequence": 1,
                 "event_type": "route_resolved",
                 "occurred_at": "2026-06-26T00:00:03Z"},
                expected_prior_sequence=0),
            EventMatrixViolation),
            "eh4-matrix route_resolved missing required spine -> "
            "EventMatrixViolation", failures)


def pin_raw_connect_closure(failures):
    print("--- PIN 4: EH-4 raw-connect closure (sealed surface) ---")
    with RunStateStore(":memory:") as store:
        store.init_run("run.eh4-fixture", "2026-06-26T00:00:00Z")

        # Every named raw write handle is None / absent (the sealed surface).
        for name in ("_conn", "_execute", "_commit", "_rollback"):
            _check(getattr(store, name, None) is None,
                   f"eh4-seal getattr(store,{name!r},None) is None", failures)

        # codex's exact attack raises AttributeError (there is no raw handle).
        _check(_raises(
            lambda: store._execute("INSERT INTO run_event_log DEFAULT VALUES"),
            AttributeError),
            "eh4-seal codex's exact `store._execute(\"INSERT ...\")` raises "
            "AttributeError", failures)
        _check(_raises(
            lambda: store._conn.execute("INSERT INTO runs DEFAULT VALUES"),
            AttributeError),
            "eh4-seal `store._conn.execute(...)` raises AttributeError", failures)

        # The gated public API is STILL the working write path (seal did not break
        # legitimate writes): the seeded event is readable back.
        events = store.events("run.eh4-fixture")
        _check(len(events) == 0,  # nothing appended yet in this store
               "eh4-seal fresh store starts empty (gated read works)", failures)
        store.append_event({"run_id": "run.eh4-fixture", "sequence": 0,
                            "event_type": "run_created",
                            "occurred_at": "2026-06-26T00:00:00Z"})
        events = store.events("run.eh4-fixture")
        _check(len(events) == 1 and events[0]["event_type"] == "run_created",
               "eh4-seal gated append_event is the sole working write path",
               failures)


def main() -> int:
    print("::: v2-wave2-rp2-eh4-run-state-gate-edges-fixture :::")
    failures: list[str] = []
    pin_jcs_preimage_edges(failures)
    pin_cas_and_matrix(failures)
    pin_raw_connect_closure(failures)

    if failures:
        print("FAIL v2-wave2-rp2-eh4-run-state-gate-edges-fixture:",
              ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp2-eh4-run-state-gate-edges-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
