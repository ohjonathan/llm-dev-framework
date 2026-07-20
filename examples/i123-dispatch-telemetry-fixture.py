#!/usr/bin/env python3
"""I123 (issue #123): advisory dispatch-telemetry roll-up fixture.

Pins, deterministically and network-free, that the REAL user-facing entrypoint

    scripts/llm-dev dispatch-telemetry --root <synthetic> [--format json|table] [--strict]

produces the exact advisory roll-up the spec requires over crafted
`*-dispatch-result.yaml` inputs, WITHOUT mutating any input file and WITHOUT
leaking any evidence/trust/credential/endpoint/model/prompt/artifact/raw-row
data into its output.

The command is observational only: it seeds `estimated_duration` (advisory p90)
but is NEVER certification evidence and never alters timeout/lifecycle/run-state.

This fixture proves all 18 required coverage points (labelled [1]..[18] below)
plus a mutation/non-vacuity control, so it cannot pass vacuously.

Exit convention for scripts/verify-all.sh: 0 = pass, 2 = honest skip
(python3/pyyaml unavailable), any other = failure.
"""

from __future__ import annotations

import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:
    print("i123-dispatch-telemetry-fixture: SKIP (pyyaml missing)")
    sys.exit(2)

from _fixture_lib import bundle_root, sha256_file

ROOT = bundle_root(__file__)
LLM_DEV = ROOT / "scripts" / "llm-dev"
VERIFY_ALL = ROOT / "scripts" / "verify-all.sh"

# Fixed base instant -> deterministic timestamps (no wall-clock reads).
T0 = dt.datetime(2026, 7, 3, 0, 0, 0, tzinfo=dt.timezone.utc)

# A canary that must NEVER appear in output: it tags every forbidden field on a
# successful row (prompt path, argv, model id, endpoint, credential, trust tier,
# capability score, artifact hash). If the tool echoed any source-row content,
# this string would leak. [16]
CANARY = "LEAKCANARY"

# A canary embedded in a CONFLICTING capture_id. A capture_id may be
# attacker-controlled or accidentally secret-bearing, so the conflict diagnostic
# must cite source locations only and never echo the raw capture_id [P2].
CAPID_CANARY = "CAPTUREIDCANARY"


def ts(offset_seconds: int) -> str:
    return (T0 + dt.timedelta(seconds=offset_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


def ok_row(cid, family, role, dur, round_=1, extra=None):
    """A clean, successful dispatch row lasting `dur` seconds."""
    row = {
        "capture_id": cid,
        "round": round_,
        "family": family,
        "actual_executed_family": family,
        "role": role,
        "status": "completed",
        "exit_code": 0,
        "test_mode": False,
        "started_at": ts(0),
        "ended_at": ts(dur),
    }
    if extra:
        row.update(extra)
    return row


def write_results(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"results": rows}, sort_keys=False), encoding="utf-8")


# Forbidden fields carrying the canary — attached to one otherwise-successful row.
LEAK_FIELDS = {
    "prompt_path": f"review-board/.prompts/{CANARY}.md",
    "command_argv_redacted": ["codex", "exec", CANARY],
    "model_id": f"{CANARY}-model",
    "resolved_model": f"{CANARY}-resolved",
    "serving_provider": f"{CANARY}-provider",
    "wire_protocol": "openai-compatible",
    "evidence_trust_tier": "attested-third-party",
    "route_attestation_profile_id": f"{CANARY}-profile",
    "endpoint_origin_hash": f"sha256:{CANARY}",
    "opencode_api_key_env": f"{CANARY}_KEY",
    "capability_score": 0.99,
    "artifact_sha256": f"sha256:{CANARY}",
}


def build_main_root(base: Path) -> Path:
    """Materialize the comprehensive synthetic review-board root."""
    root = base / "review-board"

    # G1 = (D.2, verifier, codex): 10 successful across TWO rounds (distinct-
    # rounds + superseded attempts all counted [4]; .rN-suffixed file discovered
    # [4]). Durations chosen so median = 55.5 (even-count mean, half-integer [2])
    # and p90 = 90 via nearest-rank (rank ceil(0.9*10)=9) which is DISTINCT from
    # max = 1000 [1]. One row carries the leak canary [16].
    g1_durs = [10, 20, 30, 40, 50, 61, 70, 80, 90, 1000]
    r1 = [ok_row(f"g1-r1-{i}", "codex", "verifier", d, round_=1) for i, d in enumerate(g1_durs[:6])]
    r1[0].update(LEAK_FIELDS)  # forbidden fields on a successful row
    r2 = [ok_row(f"g1-r2-{i}", "codex", "verifier", d, round_=2) for i, d in enumerate(g1_durs[6:])]
    write_results(root / "probe" / "D.2-dispatch-result.yaml", r1)
    write_results(root / "probe" / "D.2-dispatch-result.r2.yaml", r2)

    # G2 = (B.1, peer, gemini): 5 successful, ODD count -> median 30, p90 50
    # (rank 5 = max), seed 50 [1]. Plus one IDENTICAL duplicate capture_id that
    # must be counted once [5].
    g2 = [ok_row(f"g2-{i}", "gemini", "peer", d) for i, d in enumerate([10, 20, 30, 40, 50])]
    dup = ok_row("g2-2", "gemini", "peer", 30)  # byte-identical repeat of g2[2]
    write_results(root / "probe" / "B.1-peer-dispatch-result.yaml", g2 + [dup])

    # G3 = (B.1, adversarial, glm): NO successful rows -> null metrics, counts
    # shown. Proves wedged/failed classification:
    #   - timed_out: true  -> wedged, excluded from timing [7]
    #   - exit 124 WITHOUT timed_out -> failed, NOT wedged [8]
    #   - status != completed -> failed [9]
    g3 = [
        {
            "capture_id": "g3-wedged", "family": "glm", "actual_executed_family": "glm",
            "role": "adversarial", "status": "completed", "exit_code": 0,
            "timed_out": True, "test_mode": False,
            "started_at": ts(0), "ended_at": ts(900),
        },
        {
            "capture_id": "g3-nat124", "family": "glm", "actual_executed_family": "glm",
            "role": "adversarial", "status": "failed", "exit_code": 124, "test_mode": False,
            "started_at": ts(0), "ended_at": ts(120),
        },
        {
            "capture_id": "g3-status-err", "family": "glm", "actual_executed_family": "glm",
            "role": "adversarial", "status": "error", "exit_code": 0, "test_mode": False,
            "started_at": ts(0), "ended_at": ts(30),
        },
    ]
    write_results(root / "probe" / "B.1-adv-dispatch-result.yaml", g3)

    # D.5 file: a CONFLICTING duplicate capture_id (same id, different content
    # -> diagnosed + strict-fail [6]); ALL of its occurrences are excluded from
    # every statistic, not just the later one [P1a]. The capture_id embeds a
    # canary that must not leak into the diagnostic [P2]. Plus one test_mode row
    # (excluded + counted [10]); four INVALID-timestamp rows [11]; and two
    # MALFORMED exit_code rows (`false`, `0.0`) that must NOT fabricate a success
    # [P1b].
    conflict_a = ok_row(f"dup-conflict-{CAPID_CANARY}", "glm", "verifier", 40)
    conflict_b = ok_row(f"dup-conflict-{CAPID_CANARY}", "glm", "verifier", 41)  # same id, diff ended_at
    test_row = ok_row("d5-testmode", "codex", "verifier", 25)
    test_row["test_mode"] = True
    malformed_rows = [
        # exit_code: false -> Python False == 0, but must be rejected, not a success
        {"capture_id": "malformed-exit-false", "family": "codex", "role": "verifier",
         "status": "completed", "exit_code": False, "test_mode": False,
         "started_at": ts(0), "ended_at": ts(50)},
        # exit_code: 0.0 (float) -> 0.0 == 0, but must be rejected, not a success
        {"capture_id": "malformed-exit-float", "family": "codex", "role": "verifier",
         "status": "completed", "exit_code": 0.0, "test_mode": False,
         "started_at": ts(0), "ended_at": ts(50)},
    ]
    invalid_rows = [
        # missing started_at
        {"capture_id": "inv-missing", "family": "codex", "role": "verifier",
         "status": "completed", "exit_code": 0, "test_mode": False, "ended_at": ts(50)},
        # malformed started_at
        {"capture_id": "inv-malformed", "family": "codex", "role": "verifier",
         "status": "completed", "exit_code": 0, "test_mode": False,
         "started_at": "not-a-timestamp", "ended_at": ts(50)},
        # timezone-naive started_at (no Z / offset)
        {"capture_id": "inv-naive", "family": "codex", "role": "verifier",
         "status": "completed", "exit_code": 0, "test_mode": False,
         "started_at": "2026-07-03T00:00:00", "ended_at": ts(50)},
        # reversed (ended < started)
        {"capture_id": "inv-reversed", "family": "codex", "role": "verifier",
         "status": "completed", "exit_code": 0, "test_mode": False,
         "started_at": ts(100), "ended_at": ts(0)},
    ]
    # [R2a] absent-vs-null exit_code under one capture_id. Field PRESENCE
    # differs (one omits exit_code, one sets it to null), so the two rows are a
    # conflict — ALL excluded + strict-fail — not a collapsed "identical"
    # duplicate. A `row.get()`-based signature would erase this difference.
    presence_absent = ok_row("presence-conflict", "codex", "verifier", 30)
    del presence_absent["exit_code"]              # exit_code ABSENT
    presence_null = ok_row("presence-conflict", "codex", "verifier", 30)
    presence_null["exit_code"] = None             # exit_code explicit null
    # [R2b] same capture_id + byte-identical row content declared under two
    # different phases (this D.5 twin + the B.1 twin written below). Resolved
    # phase (D.5 vs B.1) differs, so it is a conflict, not a collapsed duplicate.
    phase_twin_d5 = ok_row("phase-conflict", "gemini", "peer", 20)
    write_results(
        root / "probe" / "D.5-dispatch-result.yaml",
        [conflict_a, conflict_b, test_row, presence_absent, presence_null, phase_twin_d5]
        + invalid_rows + malformed_rows,
    )
    # [R2b] the B.1 twin — byte-identical row content, same capture_id, different
    # phase (B.1 vs the D.5 twin above). If phase were absent from the signature
    # these would collapse into one B.1/peer/gemini sample (inflating G2).
    write_results(
        root / "probe" / "B.1-pc-dispatch-result.yaml",
        [ok_row("phase-conflict", "gemini", "peer", 20)],
    )

    # G4 = unknown phase: filename carries NO canonical token -> phase 'unknown'
    # (explicit, not dropped) [12].
    write_results(
        root / "misc" / "pipeline-dispatch-result.yaml",
        [ok_row("g4-unknownphase", "codex", "peer", 15)],
    )

    # G5 = (B.2, unknown, unknown): missing role + family -> explicit 'unknown'
    # buckets + diagnostics [12].
    write_results(
        root / "probe" / "B.2-dispatch-result.yaml",
        [{"capture_id": "g5-unknown", "status": "completed", "exit_code": 0,
          "test_mode": False, "started_at": ts(0), "ended_at": ts(15)}],
    )
    return root


def run_cli(root, fmt="json", strict=False):
    cmd = ["bash", str(LLM_DEV), "dispatch-telemetry", "--root", str(root), "--format", fmt]
    if strict:
        cmd.append("--strict")
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def snapshot(root: Path):
    """Return {relpath: (sha256, size)} for every file under root, for a
    byte-for-byte no-mutation proof [17]."""
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            out[str(p.relative_to(root))] = (sha256_file(p), p.stat().st_size)
    return out


def gget(report, phase, role, family):
    for g in report["groups"]:
        if (g["phase"], g["role"], g["family"]) == (phase, role, family):
            return g
    return None


def main() -> int:
    failures: list[str] = []

    def check(cond, label):
        if cond:
            print(f"  PASS {label}")
        else:
            print(f"  FAIL {label}")
            failures.append(label)

    workdir = Path(tempfile.mkdtemp(prefix="i123-tele-"))
    try:
        base = workdir / "main"
        root = build_main_root(base)

        # Snapshot BEFORE any run (read-only proof at the end). [17]
        before = snapshot(root)

        # --- primary run (JSON, non-strict) ---
        proc = run_cli(root, "json", strict=False)
        check(proc.returncode == 0, "non-strict JSON run exits 0")
        if proc.returncode != 0:
            print(f"    stderr: {proc.stderr[:400]}")
            print("i123-dispatch-telemetry-fixture: FAIL")
            return 1
        report = json.loads(proc.stdout)

        s = report["summary"]
        # [summary tallies] — the three conflicting capture_ids (dup / presence /
        # phase) contribute 0 successful samples (ALL occurrences excluded); the
        # two malformed exit_code rows land in invalid, not successful. If any
        # conflict collapsed instead of excluding, these counts would shift
        # (successful 18, or failed 3, or invalid 7).
        check(s["files_scanned"] == 8, f"files_scanned == 8 (got {s['files_scanned']})")
        check(s["rows_seen"] == 34, f"rows_seen == 34 (got {s['rows_seen']})")
        check(s["successful_count"] == 17, f"successful_count == 17 (got {s['successful_count']})")
        check(s["failed_count"] == 2, f"failed_count == 2 (got {s['failed_count']})")
        check(s["wedged_count"] == 1, f"wedged_count == 1 (got {s['wedged_count']})")
        check(s["invalid_count"] == 6, f"invalid_count == 6 (4 timestamp + 2 malformed exit_code) (got {s['invalid_count']})")
        check(s["excluded_test_count"] == 1, f"excluded_test_count == 1 (got {s['excluded_test_count']})")

        # [1] odd-count median/p90/max/seed (G2) + [1] p90-distinct-from-max (G1)
        g1 = gget(report, "D.2", "verifier", "codex")
        check(g1 is not None and g1["count"] == 10, "[1/4] G1 counts all 10 rows across both rounds")
        check(g1 is not None and g1["median_seconds"] == 55.5, "[2] G1 even-count median == 55.5 (mean of two middles)")
        check(g1 is not None and g1["p90_seconds"] == 90, "[1] G1 p90 == 90 (nearest-rank, rank 9)")
        check(g1 is not None and g1["max_seconds"] == 1000, "[1] G1 max == 1000")
        check(g1 is not None and g1["p90_seconds"] != g1["max_seconds"], "[1] G1 p90 (90) is DISTINCT from max (1000) — nearest-rank, not max")
        check(g1 is not None and g1["estimated_duration_seed_seconds"] == g1["p90_seconds"], "[1] G1 seed == p90")

        g2 = gget(report, "B.1", "peer", "gemini")
        check(g2 is not None and g2["count"] == 5, "[1/5] G2 count == 5 (identical duplicate counted once)")
        check(g2 is not None and g2["median_seconds"] == 30, "[1] G2 odd-count median == 30")
        check(g2 is not None and g2["p90_seconds"] == 50 and g2["max_seconds"] == 50, "[1] G2 p90 == max == 50")
        check(g2 is not None and g2["estimated_duration_seed_seconds"] == 50, "[1] G2 seed == 50")

        # [3] distinct phase/role/family groups present and separate
        check(g1 is not None and g2 is not None and (g1 is not g2), "[3] distinct (phase,role,family) groups are separate")

        # [7/8/9] wedged vs failed classification (G3, zero successful)
        g3 = gget(report, "B.1", "adversarial", "glm")
        check(g3 is not None and g3["count"] == 0, "[7/8/9] G3 has 0 successful samples")
        check(g3 is not None and g3["wedged_count"] == 1, "[7] G3 wedged_count == 1 (timed_out:true)")
        check(g3 is not None and g3["failed_count"] == 2, "[8/9] G3 failed_count == 2 (exit124-no-timeout + status-error)")
        check(
            g3 is not None and g3["median_seconds"] is None and g3["p90_seconds"] is None
            and g3["max_seconds"] is None and g3["estimated_duration_seed_seconds"] is None,
            "[7] zero-successful group has null median/p90/max/seed",
        )

        # [5] duplicate collapse diagnostic
        codes = {d["code"] for d in report["diagnostics"]}
        check("duplicate_capture_id_collapsed" in codes, "[5] duplicate_capture_id_collapsed diagnostic present")

        # [6] conflicting capture_id diagnosed
        check("conflicting_capture_id" in codes, "[6] conflicting_capture_id diagnostic present")

        # [P1a] ALL occurrences of a conflicting capture_id are excluded — not
        # just the later one. The conflict rows are the only D.5/verifier/glm
        # rows, so that group must NOT exist and successful_count (17) reflects
        # BOTH being dropped (an 18 here would mean the first row still counted).
        check(gget(report, "D.5", "verifier", "glm") is None, "[P1a] conflicting capture_id creates NO group (all occurrences excluded)")

        # [R2] three distinct conflicting capture_ids are all detected: the
        # content conflict (dup-conflict), the absent-vs-null exit_code conflict
        # (presence-conflict), and the differing-phase conflict (phase-conflict).
        # A row.get()-based / phase-omitting signature would collapse the latter
        # two and report only ONE conflict here.
        conflict_diags = [d for d in report["diagnostics"] if d["code"] == "conflicting_capture_id"]
        check(len(conflict_diags) == 3, f"[R2] three conflicting capture_ids detected (got {len(conflict_diags)})")

        # [R2a] absent-vs-null exit_code is a conflict, not an identical
        # duplicate: the null-exit row is NOT counted as invalid and the
        # absent-exit row is NOT counted as failed (invalid stays 6, failed 2).
        # (Both asserted in the summary tallies above; the conflict count proves
        # detection.)

        # [R2b] byte-identical rows under different phases do NOT collapse into a
        # single sample: no D.5/peer/gemini group appears, and G2 (B.1/peer/
        # gemini) stays at 5 rather than absorbing the B.1 twin as a 6th sample.
        check(gget(report, "D.5", "peer", "gemini") is None, "[R2b] differing-phase conflict creates no D.5/peer/gemini group")
        check(g2 is not None and g2["count"] == 5, "[R2b] differing-phase conflict does not inflate the B.1/peer/gemini sample count")

        # [P1b] malformed exit_code (`false`, `0.0`) is diagnosed + excluded,
        # never a fabricated success. The malformed rows are D.5/verifier/codex;
        # if wrongly counted they would form that group (see [10] below).
        check("malformed_field" in codes, "[P1b] malformed_field diagnostic present for exit_code false/0.0")

        # [11] invalid-timestamp diagnostics
        check("invalid_timestamp" in codes, "[11] invalid_timestamp diagnostic present")

        # [12] unknown phase/role/family explicit (not guessed, not dropped)
        g4 = gget(report, "unknown", "peer", "codex")
        check(g4 is not None and g4["count"] == 1, "[12] unknown-phase attempt bucketed explicitly (not dropped)")
        g5 = gget(report, "B.2", "unknown", "unknown")
        check(g5 is not None and g5["count"] == 1, "[12] unknown role+family bucketed explicitly")
        check("unknown_role" in codes and "unknown_family" in codes, "[12] unknown_role + unknown_family diagnostics present")

        # [10/P1b] test_mode + invalid + malformed rows excluded from every
        # group. The only D.5/verifier/codex source rows are the test_mode row,
        # the four invalid-timestamp rows, and the two malformed exit_code rows;
        # none are successful, so no such populated group may exist.
        check(gget(report, "D.5", "verifier", "codex") is None, "[10/P1b] test_mode + invalid + malformed rows create no D.5/verifier/codex group")

        # [6/11/P1b] --strict returns nonzero (65) on malformed/ambiguous input
        proc_strict = run_cli(root, "json", strict=True)
        check(proc_strict.returncode == 65, f"[6/11/P1b] --strict exits 65 on conflict+invalid+malformed (got {proc_strict.returncode})")
        # non-strict over the SAME root exits 0 (already checked above)

        # [16] no evidence/trust/credential/endpoint/model/prompt/artifact/raw-row
        # leakage; [P2] a conflicting capture_id (with an embedded canary) is
        # never echoed — the diagnostic cites source locations only.
        table = run_cli(root, "table", strict=False).stdout
        leak_terms = [
            CANARY, "evidence_trust_tier", "serving_provider", "prompt_path",
            "capability_score", "route_attestation_profile_id", "command_argv_redacted",
            "attested-third-party", "opencode_api_key_env",
        ]
        json_leaks = [t for t in leak_terms if t in proc.stdout]
        table_leaks = [t for t in leak_terms if t in table]
        check(not json_leaks, f"[16] no forbidden field/content leaks in JSON (found: {json_leaks})")
        check(not table_leaks, f"[16] no forbidden field/content leaks in table (found: {table_leaks})")
        check(CAPID_CANARY not in proc.stdout and CAPID_CANARY not in table,
              "[P2] conflicting capture_id (canary) is NOT echoed in JSON or table output")

        # [15] JSON byte-identical across two unchanged runs
        run_a = run_cli(root, "json").stdout
        run_b = run_cli(root, "json").stdout
        check(run_a == run_b and run_a == proc.stdout, "[15] JSON output byte-identical across repeated runs")

        # [13] empty input -> stable, valid no-data report, exit 0
        empty = workdir / "empty" / "review-board"
        empty.mkdir(parents=True)
        proc_empty = run_cli(empty, "json")
        check(proc_empty.returncode == 0, "[13] empty root exits 0")
        empty_report = json.loads(proc_empty.stdout)
        check(
            empty_report["groups"] == []
            and empty_report["summary"]["files_scanned"] == 0
            and empty_report["summary"]["rows_seen"] == 0,
            "[13] empty root -> no-data report (empty groups, zero summary)",
        )

        # [14] invalid arguments exit 64
        bad_fmt = subprocess.run(
            ["bash", str(LLM_DEV), "dispatch-telemetry", "--root", str(root), "--format", "xml"],
            capture_output=True, text=True, check=False,
        )
        check(bad_fmt.returncode == 64, f"[14] invalid --format exits 64 (got {bad_fmt.returncode})")
        bad_flag = subprocess.run(
            ["bash", str(LLM_DEV), "dispatch-telemetry", "--nonsense"],
            capture_output=True, text=True, check=False,
        )
        check(bad_flag.returncode == 64, f"[14] unknown flag exits 64 (got {bad_flag.returncode})")

        # [17] input files + directory set are byte-for-byte unchanged
        after = snapshot(root)
        check(after == before, "[17] every input file is byte-for-byte unchanged after all runs")

        # [18] fixture registered exactly once through the EH-12 table-driven runner
        va = VERIFY_ALL.read_text(encoding="utf-8")
        occ = va.count("i123-dispatch-telemetry-fixture.py")
        check(occ == 1, f"[18] registered exactly once in scripts/verify-all.sh (got {occ})")

        # --- NON-VACUITY / mutation control: the metric must track its input ---
        m1 = workdir / "mut1" / "review-board"
        write_results(m1 / "B.1-dispatch-result.yaml",
                      [ok_row(f"m-{i}", "codex", "peer", d) for i, d in enumerate([10, 20, 30, 40, 50])])
        m2 = workdir / "mut2" / "review-board"
        write_results(m2 / "B.1-dispatch-result.yaml",
                      [ok_row(f"m-{i}", "codex", "peer", d) for i, d in enumerate([10, 20, 60, 40, 50])])
        r_m1 = json.loads(run_cli(m1, "json").stdout)
        r_m2 = json.loads(run_cli(m2, "json").stdout)
        med1 = gget(r_m1, "B.1", "peer", "codex")["median_seconds"]
        med2 = gget(r_m2, "B.1", "peer", "codex")["median_seconds"]
        check(med1 == 30 and med2 == 40, f"[mutation] median tracks input (30 -> 40, got {med1} -> {med2})")

    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    if failures:
        print(f"i123-dispatch-telemetry-fixture: FAIL ({len(failures)} assertion(s): {', '.join(failures)})")
        return 1
    print("i123-dispatch-telemetry-fixture: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
