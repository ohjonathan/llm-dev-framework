#!/usr/bin/env python3
"""v2 Wave 0 Board A — no-secrets-in-state NEGATIVE proof.

THE WALL THIS PROTECTS
----------------------
The run-state store (manifest/run-state.schema.yaml) is operational, not an
evidence surface. A would-be raw secret that ever lands in a run-state
snapshot (a run_event `reason`, an operator-decision `rationale`, a
resolution model id, etc.) MUST be caught by the framework's secret scanner
(scripts/_lib/route_redaction.scan_text_for_secrets) — the same engine the
route-evidence path already trusts. Run-state must never persist live
secret-like bytes.

This fixture is FAIL-CLOSED. It exits NONZERO if:
  - a planted raw secret in a run-state snapshot is NOT flagged, or
  - the scanner false-positives on an ordinary short run-state path field.

CRITICAL GOTCHA (carried from the OpenCode fixture work): the
path-containment / high-entropy heuristics misfire on long absolute paths
nested inside the framework checkout. So this fixture uses an EXTERNAL
adopter root (tempfile.TemporaryDirectory outside the checkout) and SHORT,
adopter-relative path fields only. No real secrets — only obvious fakes.
It edits NO engine file: it READS route_redaction and ASSERTS.
"""

import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root

ROOT = bundle_root(__file__)
sys.path.insert(0, str(ROOT / "scripts" / "_lib"))
from route_redaction import scan_text_for_secrets  # noqa: E402

# Obvious FAKE tokens only — never a real credential. Each is shaped to trip a
# distinct scanner rule (sk-token / bearer / env-secret-key) so the proof is
# not reliant on one detector.
FAKE_SK_TOKEN = "sk-FAKE1234567890abcdefFAKE0987654321"
FAKE_BEARER = "Authorization: Bearer FAKEtokenabcdefghijklmnopqrstuv012345"
FAKE_ENV_LEAK = "OPENAI_API_KEY=sk-FAKEenvleak1234567890abcdef"


def planted_run_state(adopter_root):
    """A run-state snapshot whose operational free-text/id fields carry
    planted FAKE secrets — plus benign short path fields that must stay
    clean. Paths are SHORT and adopter-root-relative (the gotcha)."""
    return {
        "schema_version": 1,
        "run_id": "run.redaction-fixture",
        "run_event_log": [
            {
                "run_id": "run.redaction-fixture",
                "sequence": 0,
                "event_type": "operator_decision",
                "occurred_at": "2026-06-22T00:00:00Z",
                # planted: a secret hidden in a free-text operational reason.
                "reason": f"retrying after leak {FAKE_BEARER}",
                "operator_decision": {
                    "decided_by": "fixture-operator",
                    "decision": "approve-override",
                    # planted: a secret hidden in operator rationale.
                    "rationale": f"key was {FAKE_ENV_LEAK}",
                },
            }
        ],
        "route_resolutions": [
            {
                "route_resolution_id": "rr.redaction-0",
                "attempt_id": "att.redaction-0",
                "route_resolution_sha256": "sha256:" + ("a" * 64),
                "plan_digest": "sha256:" + ("b" * 64),
                "policy_digest": "sha256:" + ("c" * 64),
                "catalog_snapshot_hash": "sha256:" + ("d" * 64),
                "resolver_version": "resolver.v1",
                "requested_model_id": "claude-opus",
                # planted: a secret smuggled into a model-id scalar.
                "selected_catalog_model_id": FAKE_SK_TOKEN,
                "provider_returned_model_id": "claude-opus",
                "execution_policy": {
                    "workspace_access": "read-only",
                    "network_access": "provider-egress",
                    "shell_permissions": "none",
                    "secret_path_access": "env-refs-only",
                    "sandbox_policy": "local-sandbox",
                },
            }
        ],
        # benign, short, adopter-relative path field — must NOT be flagged.
        # (Short + no glued high-entropy segment = the gotcha-safe shape.)
        "_fixture_clean_path": "logs/run-state/snapshot.json",
    }


def main():
    print("::: v2-wave0-run-state-redaction-fixture :::")
    failures = []

    # EXTERNAL adopter root, outside the framework checkout (the gotcha).
    with tempfile.TemporaryDirectory(prefix="v2w0-run-state-redaction-") as td:
        adopter_root = Path(td)
        snapshot = planted_run_state(adopter_root)

        # Persist the snapshot to a SHORT path under the external root and
        # scan the serialized bytes the way a real audit of the durable file
        # would. This is the "secret in state" surface.
        state_file = adopter_root / "run-state.yaml"
        serialized = yaml.safe_dump(snapshot, sort_keys=False)
        state_file.write_text(serialized, encoding="utf-8")

        # (1) FAIL-CLOSED: the planted secrets MUST be flagged.
        problems = scan_text_for_secrets(serialized, "run-state-snapshot")
        if problems:
            print(f"  PASS planted run-state secrets flagged ({len(problems)} finding(s))")
            for p in problems:
                print(f"      - {p}")
        else:
            print("  FAIL planted run-state secrets were NOT flagged (wall breached)")
            failures.append("planted-secret-not-flagged")

        # Confirm each distinct planted shape was independently caught (not a
        # single lucky hit) so erosion of any one detector fails the wall.
        for label, leak in (
            ("sk-token-in-model-id", FAKE_SK_TOKEN),
            ("bearer-in-event-reason", FAKE_BEARER),
            ("env-secret-in-rationale", FAKE_ENV_LEAK),
        ):
            hits = scan_text_for_secrets(leak, f"run-state-{label}")
            if hits:
                print(f"  PASS {label} independently flagged")
            else:
                print(f"  FAIL {label} not flagged by scanner")
                failures.append(f"unflagged-{label}")

        # (2) NO FALSE POSITIVE: a normal short run-state path field must be
        # clean. (Short + adopter-relative = the gotcha-safe shape.)
        clean_path = snapshot["_fixture_clean_path"]
        clean_problems = scan_text_for_secrets(clean_path, "run-state-clean-path")
        if not clean_problems:
            print(f"  PASS benign short path field not false-flagged ({clean_path!r})")
        else:
            print(f"  FAIL benign path field false-positived: {clean_problems}")
            failures.append("clean-path-false-positive")

        # A clean snapshot (no planted leaks) must scan clean end-to-end,
        # proving the positive findings above are caused by the plants.
        clean_snapshot = planted_run_state(adopter_root)
        clean_snapshot["run_event_log"][0]["reason"] = "retry scheduled"
        clean_snapshot["run_event_log"][0]["operator_decision"]["rationale"] = (
            "approved by maintainer"
        )
        clean_snapshot["route_resolutions"][0]["selected_catalog_model_id"] = "claude-opus"
        clean_serialized = yaml.safe_dump(clean_snapshot, sort_keys=False)
        clean_state_problems = scan_text_for_secrets(clean_serialized, "clean-run-state")
        if not clean_state_problems:
            print("  PASS de-planted run-state snapshot scans clean")
        else:
            print(f"  FAIL clean run-state snapshot false-positived: {clean_state_problems}")
            failures.append("clean-snapshot-false-positive")

    if failures:
        print("v2-wave0-run-state-redaction-fixture: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave0-run-state-redaction-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
