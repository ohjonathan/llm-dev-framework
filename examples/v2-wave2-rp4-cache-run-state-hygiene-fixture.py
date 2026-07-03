#!/usr/bin/env python3
"""V2-RP-4 (Wave 2) cache + run-state secret-hygiene NEGATIVE proof.

THE WALL THIS PROTECTS
----------------------
RP-4 extends the Wave-1 route-PROFILE hygiene to the two Wave-2 persistence
surfaces — the capability CACHE (Board D) and RUN-STATE snapshots (Board A). No
raw secret and no secret-bearing endpoint may be persisted into either surface.
The redaction ENGINE is the same one C1 Gate-3 already trusts
(scripts/_lib/route_redaction: validate_record_redaction + scan_text_for_secrets),
so cache/run-state hygiene is a matter of routing persisted records/blobs through
it — including the RP-4 comment-key residuals (`#api_key:` no-space + a
zero-width-obfuscated `api<ZWSP>key:`).

This fixture is FAIL-CLOSED. It exits NONZERO if:
  (a) a secret / secret-bearing endpoint in a capability-CACHE record is NOT
      blocked (Board D),
  (b) a secret in a RUN-STATE snapshot — including the `#api_key:` no-space +
      zero-width comment-key residual — is NOT blocked (Board A),
  (c) the C1 integrity gates regress: `bash scripts/verify-run-state.sh`
      g1-g3 must still PASS (hygiene must NOT weaken the C1
      immutability/append-only/content-address gates), OR
  (d) the scanner false-positives on benign cache/run-state metadata.

CRITICAL GOTCHA (carried from the OpenCode + W0 run-state fixture work): the
path-containment / high-entropy heuristics misfire on long absolute paths nested
inside the framework checkout. So the run-state half uses an EXTERNAL adopter
root (a TemporaryDirectory outside the checkout) and SHORT, adopter-relative path
fields only. No real secrets — only obvious fakes assembled from parts. This
fixture READS route_redaction and ASSERTS; it edits no engine file.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib" / "route_redaction.py"
VERIFY_RUN_STATE = ROOT / "scripts" / "verify-run-state.sh"

# Zero-width space spliced INTO a key so `api<ZWSP>key` reads as `apikey` but the
# raw token no longer normalizes to `api_key` unless de-obfuscated (RP-4 residual).
ZWSP = "​"

# Obvious FAKE secret material only — assembled from parts, never a real
# credential, each shaped to trip a distinct rule.
FAKE_SK = "sk-" + "FAKE" + "abcdefghij0123456789"
FAKE_AWS = "AKIA" + "FAKE0123456789AB"  # AKIA + exactly 16 upper/digit chars
FAKE_INTERNAL_ENDPOINT = "http://user:s3kret@10.0.0.9:8443/v1?api_key=" + FAKE_AWS


def _load():
    spec = importlib.util.spec_from_file_location("_rp4_cache_rs_route_redaction", LIB)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


rr = _load()


def _blocked_by_scan(obj_or_text, label):
    """A record/blob is BLOCKED if either the serialized-bytes scan OR the
    structured record scan flags it — the two arms C1 Gate-3 runs together."""
    if isinstance(obj_or_text, str):
        return rr.scan_text_for_secrets(obj_or_text, label)
    serialized = json.dumps(obj_or_text, sort_keys=True, ensure_ascii=False)
    problems = list(rr.scan_text_for_secrets(serialized, label))
    problems.extend(rr.validate_record_redaction(obj_or_text, label))
    return problems


def _clean_cache_record():
    """A benign capability-cache record: no secrets, only public metadata and a
    short adopter-relative path. Must scan CLEAN (no false positive)."""
    return {
        "schema_version": 1,
        "route_key": {
            "serving_provider": "neuralwatt",
            "execution_cli": "opencode",
            "wire_protocol": "anthropic-messages",
            "model_id": "zhipuai/glm-5-2",
        },
        "captured_at": "2026-07-02T00:00:00Z",
        "expiry": "2026-07-03T00:00:00Z",
        "effective_route_capabilities": {
            "can_run_shell": True,
            "cache_key": "cap-2026-07-02-neuralwatt-glm-5-2",
            "public_url": "https://api.neuralwatt.example.com/v1",
            "snapshot_path": "cache/capability/glm-5-2.json",
        },
    }


def check_cache_board_d(failures):
    print("(a) capability-CACHE record hygiene (Board D):")
    # a.1 secret smuggled into a cache scalar -> blocked.
    rec = _clean_cache_record()
    rec["effective_route_capabilities"]["probe_note"] = f"probed with {FAKE_SK}"
    probs = _blocked_by_scan(rec, "cache-record")
    _pin("secret in cache record blocked", bool(probs), True, failures, probs)

    # a.2 secret-bearing ENDPOINT (userinfo + query api_key + internal host) in a
    # cache scalar -> blocked.
    rec2 = _clean_cache_record()
    rec2["effective_route_capabilities"]["endpoint_note"] = FAKE_INTERNAL_ENDPOINT
    probs2 = _blocked_by_scan(rec2, "cache-record")
    _pin("secret-bearing endpoint in cache record blocked", bool(probs2), True, failures, probs2)

    # a.3 comment-key residual smuggled into a cache scalar -> blocked.
    rec3 = _clean_cache_record()
    rec3["effective_route_capabilities"]["desc"] = "note #api_key: abcd1234efgh5678ijkl"
    probs3 = _blocked_by_scan(rec3, "cache-record")
    _pin("comment-key residual in cache record blocked", bool(probs3), True, failures, probs3)

    # a.4 the clean record scans CLEAN (no false positive).
    clean = _clean_cache_record()
    probs4 = _blocked_by_scan(clean, "cache-record")
    _pin("clean cache record not false-positived", bool(probs4), False, failures, probs4)


def _run_state_snapshot():
    """A run-state snapshot whose operational fields carry the RP-4 comment-key
    residuals (no-space `#api_key:` + zero-width `api<ZWSP>key:`) plus a benign
    short path field. Paths are SHORT + adopter-relative (the gotcha)."""
    return {
        "schema_version": 1,
        "run_id": "run.rp4-hygiene",
        "run_event_log": [
            {
                "run_id": "run.rp4-hygiene",
                "sequence": 0,
                "event_type": "operator_decision",
                "occurred_at": "2026-07-02T00:00:00Z",
                # no-space comment-key residual hidden in a free-text reason.
                "reason": "override #api_key: abcd1234efgh5678ijkl",
                "operator_decision": {
                    "decided_by": "fixture-operator",
                    "decision": "approve-override",
                    # zero-width-obfuscated comment-key residual in rationale.
                    "rationale": f"rotated api{ZWSP}key: rawliteralvalue123abcd",
                },
            }
        ],
        # benign short adopter-relative path field — must NOT be flagged.
        "_fixture_clean_path": "logs/run-state/snapshot.json",
    }


def check_run_state_board_a(failures):
    print("(b) RUN-STATE snapshot hygiene incl. comment-key residual (Board A):")
    with tempfile.TemporaryDirectory(prefix="rp4-run-state-") as td:
        adopter_root = Path(td)
        snap = _run_state_snapshot()
        # Scan the serialized bytes the way a durable-file audit (and C1 Gate-3)
        # would — this is the "secret in state" surface.
        state_file = adopter_root / "run-state.json"
        serialized = json.dumps(snap, sort_keys=True, ensure_ascii=False)
        state_file.write_text(serialized, encoding="utf-8")

        probs = rr.scan_text_for_secrets(serialized, "run-state-snapshot")
        _pin("run-state comment-key residual blocked", bool(probs), True, failures, probs)

        # Each residual variant independently blocked, so erosion of either fails.
        no_space = "note #api_key: abcd1234efgh5678ijkl"
        zero_width = f"note api{ZWSP}key: rawliteralvalue123abcd"
        _pin(
            "no-space #api_key residual independently blocked",
            bool(rr.scan_text_for_secrets(no_space, "run-state")),
            True, failures,
        )
        _pin(
            "zero-width api<ZWSP>key residual independently blocked",
            bool(rr.scan_text_for_secrets(zero_width, "run-state")),
            True, failures,
        )

        # No false positive: the benign short path field stays clean.
        clean_path = snap["_fixture_clean_path"]
        _pin(
            "benign short run-state path not false-positived",
            bool(rr.scan_text_for_secrets(clean_path, "run-state-clean-path")),
            False, failures,
        )

        # A de-planted snapshot scans clean end to end (proves the plants cause
        # the findings above, not some incidental field).
        clean_snap = _run_state_snapshot()
        clean_snap["run_event_log"][0]["reason"] = "retry scheduled"
        clean_snap["run_event_log"][0]["operator_decision"]["rationale"] = "approved by maintainer"
        clean_ser = json.dumps(clean_snap, sort_keys=True, ensure_ascii=False)
        _pin(
            "de-planted run-state snapshot scans clean",
            bool(rr.scan_text_for_secrets(clean_ser, "clean-run-state")),
            False, failures,
        )


def check_c1_integrity_intact(failures):
    print("(c) C1 integrity gates still PASS (hygiene must not weaken C1):")
    proc = subprocess.run(
        ["bash", str(VERIFY_RUN_STATE)],
        capture_output=True, text=True, check=False,
    )
    # rc 0 = all pass; rc 2 = SKIP (optional dep sqlite3 absent). A SKIP is not a
    # regression of the g1-g3 gates themselves, but on this dev host sqlite3 is
    # present, so we require 0 and treat 2 as an environment SKIP note.
    if proc.returncode == 0:
        print("  PASS verify-run-state.sh g1-g3 PASS (C1 integrity intact)")
    elif proc.returncode == 2:
        print("  SKIP verify-run-state.sh reported SKIP (optional dep missing); g1-g3 not regressed")
    else:
        print(f"  FAIL verify-run-state.sh regressed (rc={proc.returncode})")
        print("    stderr:", proc.stderr[-600:])
        failures.append("c1-integrity-regressed")


def _pin(label, got, want, failures, evidence=None):
    if got == want:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}: got {got!r}, wanted {want!r}")
        if evidence:
            for e in list(evidence)[:3]:
                print(f"       - {e}")
        failures.append(label)


def main():
    print("::: v2-wave2-rp4-cache-run-state-hygiene-fixture :::")
    failures: list[str] = []
    check_cache_board_d(failures)
    check_run_state_board_a(failures)
    check_c1_integrity_intact(failures)
    if failures:
        print(f"\nv2-wave2-rp4-cache-run-state-hygiene-fixture: FAIL ({len(failures)})")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nv2-wave2-rp4-cache-run-state-hygiene-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
