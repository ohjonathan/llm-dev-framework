#!/usr/bin/env python3
"""Reproductions for v2 Wave 3 C3 D.2 codex adversarial findings."""

import os
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "_lib"))

from run_state_posture import assess_store  # noqa: E402
from run_state_recovery import TERMINAL_UNRECOVERABLE, classify_run  # noqa: E402
from run_state_store import (  # noqa: E402
    DDL_PATH,
    RunStateStore,
    compute_route_resolution_sha256,
)


def broken_event_fk():
    path = tempfile.mktemp(suffix=".c3-broken-event-fk.sqlite3")
    try:
        raw = sqlite3.connect(path)
        raw.executescript(Path(DDL_PATH).read_text(encoding="utf-8"))
        raw.commit()
        raw.execute("PRAGMA foreign_keys = OFF")
        raw.execute(
            "INSERT INTO runs (run_id, schema_version, initialized_at, next_sequence) "
            "VALUES ('run.brokenfk', 1, '2026-07-03T00:00:00Z', 1)"
        )
        raw.execute(
            "INSERT INTO run_event_log "
            "(run_id, sequence, event_type, occurred_at, dispatch_id, attempt_id) "
            "VALUES ('run.brokenfk', 0, 'attempt_started', "
            "'2026-07-03T00:00:00Z', 'd.missing', 'a.missing')"
        )
        raw.commit()
        raw.close()
        with RunStateStore(path) as store:
            result = assess_store(store)
            print("case=broken-event-fk")
            print(f"observed_state={classify_run(store, 'run.brokenfk')}")
            print(f"observed_posture={result.posture} exit={result.exit_code}")
            print(f"expected_state={TERMINAL_UNRECOVERABLE}")
            print("expected_posture=FAIL exit=1")
    finally:
        if os.path.exists(path):
            os.remove(path)


def terminal_over_unstarted_attempt():
    with RunStateStore(":memory:") as store:
        store.init_run("run.doneoveropen", "2026-07-03T00:00:00Z")
        store.add_dispatch(
            "d.doneoveropen", "run.doneoveropen", "2026-07-03T00:00:00Z"
        )
        store.add_attempt(
            "a.doneoveropen",
            "d.doneoveropen",
            "run.doneoveropen",
            "2026-07-03T00:00:00Z",
        )
        store.append_event(
            {
                "run_id": "run.doneoveropen",
                "sequence": 0,
                "event_type": "run_created",
                "occurred_at": "2026-07-03T00:00:00Z",
            }
        )
        store.append_event(
            {
                "run_id": "run.doneoveropen",
                "sequence": 1,
                "event_type": "run_completed",
                "occurred_at": "2026-07-03T00:00:00Z",
            },
            expected_prior_sequence=0,
        )
        result = assess_store(store)
        print("case=terminal-over-unstarted-attempt")
        print(f"observed_state={classify_run(store, 'run.doneoveropen')}")
        print(f"observed_posture={result.posture} exit={result.exit_code}")
        print(f"expected_state={TERMINAL_UNRECOVERABLE}")
        print("expected_posture=FAIL exit=1")


def broken_resolution_fk():
    path = tempfile.mktemp(suffix=".c3-broken-resolution-fk.sqlite3")
    try:
        raw = sqlite3.connect(path)
        raw.executescript(Path(DDL_PATH).read_text(encoding="utf-8"))
        raw.commit()
        raw.execute("PRAGMA foreign_keys = OFF")
        raw.execute(
            "INSERT INTO runs (run_id, schema_version, initialized_at, next_sequence) "
            "VALUES ('run.brokenres', 1, '2026-07-03T00:00:00Z', 1)"
        )
        resolution = {
            "route_resolution_id": "rr.brokenres",
            "run_id": "run.brokenres",
            "dispatch_id": "d.missing",
            "attempt_id": "a.missing",
            "plan_digest": "sha256:" + "a" * 64,
            "policy_digest": "sha256:" + "b" * 64,
            "catalog_snapshot_hash": "sha256:" + "c" * 64,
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
        sha = compute_route_resolution_sha256(resolution)
        raw.execute(
            "INSERT INTO route_resolutions "
            "(route_resolution_sha256, route_resolution_id, run_id, dispatch_id, "
            "attempt_id, plan_digest, policy_digest, catalog_snapshot_hash, "
            "resolver_version, requested_model_id, selected_catalog_model_id, "
            "provider_returned_model_id, execution_policy) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                sha,
                resolution["route_resolution_id"],
                resolution["run_id"],
                resolution["dispatch_id"],
                resolution["attempt_id"],
                resolution["plan_digest"],
                resolution["policy_digest"],
                resolution["catalog_snapshot_hash"],
                resolution["resolver_version"],
                resolution["requested_model_id"],
                resolution["selected_catalog_model_id"],
                resolution["provider_returned_model_id"],
                (
                    '{"workspace_access":"read-only","network_access":"none",'
                    '"shell_permissions":"none","secret_path_access":"env-refs-only",'
                    '"sandbox_policy":"local-sandbox"}'
                ),
            ),
        )
        raw.execute(
            "INSERT INTO run_event_log (run_id, sequence, event_type, occurred_at) "
            "VALUES ('run.brokenres', 0, 'run_created', '2026-07-03T00:00:00Z')"
        )
        raw.commit()
        raw.close()
        with RunStateStore(path) as store:
            result = assess_store(store)
            print("case=broken-resolution-fk")
            print(f"observed_state={classify_run(store, 'run.brokenres')}")
            print(f"observed_posture={result.posture} exit={result.exit_code}")
            print(f"expected_state={TERMINAL_UNRECOVERABLE}")
            print("expected_posture=FAIL exit=1")
    finally:
        if os.path.exists(path):
            os.remove(path)


def post_terminal_append():
    with RunStateStore(":memory:") as store:
        store.init_run("run.postterminal", "2026-07-03T00:00:00Z")
        store.append_event(
            {
                "run_id": "run.postterminal",
                "sequence": 0,
                "event_type": "run_created",
                "occurred_at": "2026-07-03T00:00:00Z",
            }
        )
        store.append_event(
            {
                "run_id": "run.postterminal",
                "sequence": 1,
                "event_type": "run_completed",
                "occurred_at": "2026-07-03T00:00:00Z",
            },
            expected_prior_sequence=0,
        )
        store.append_event(
            {
                "run_id": "run.postterminal",
                "sequence": 2,
                "event_type": "paused",
                "occurred_at": "2026-07-03T00:00:01Z",
            },
            expected_prior_sequence=1,
        )
        result = assess_store(store)
        print("case=post-terminal-append")
        print(f"observed_state={classify_run(store, 'run.postterminal')}")
        print(f"observed_posture={result.posture} exit={result.exit_code}")
        print("expected_state=terminal-unrecoverable or at least not clean-terminal")
        print("expected_posture=FAIL or at least not PASS")


CASES = {
    "broken-event-fk": broken_event_fk,
    "broken-resolution-fk": broken_resolution_fk,
    "terminal-over-unstarted-attempt": terminal_over_unstarted_attempt,
    "post-terminal-append": post_terminal_append,
}


def main(argv):
    selected = argv[1:] or sorted(CASES)
    for name in selected:
        CASES[name]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
