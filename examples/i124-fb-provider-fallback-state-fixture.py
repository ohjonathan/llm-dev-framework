#!/usr/bin/env python3
"""I124-fb (issue #124): per-seat provider/route state timeline fixture.

Pins, deterministically and network-free, that the REAL user-facing entrypoint

    scripts/llm-dev provider-fallback-state --root <synthetic> [--head <sha>] [--format json|table]

derives the exact "substrate died/recovered mid-lifecycle" bookkeeping issue #124
requires over crafted immutable `*-dispatch-result.yaml` records, WITHOUT mutating
any input file and WITHOUT leaking credentials/endpoints/env/prompt content.

The command is observational only: it never selects a route, adjudicates
certification, or upgrades trust/evidence. A last-good artifact it surfaces is
advisory historical material only and is NEVER current certification evidence.

This fixture proves the kickoff's 13 required behaviors (labelled [1]..[13]) plus
three PRODUCTION-MUTATION controls ([M1]/[M2]/[M3]): a mutated copy of the real
production script — with (M1) per-seat grouping collapsed, (M2) HEAD-coverage
forced true, or (M3) identity-conflict fail-closed removed — must FAIL the
corresponding guarantee, so no check can pass vacuously. The mutation controls
run the real production module directly (a mutated copy), never a reimplementation.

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
    print("i124-fb-provider-fallback-state-fixture: SKIP (pyyaml missing)")
    sys.exit(2)

from _fixture_lib import bundle_root, sha256_file

ROOT = bundle_root(__file__)
LLM_DEV = ROOT / "scripts" / "llm-dev"
VERIFY_ALL = ROOT / "scripts" / "verify-all.sh"
SCRIPT = ROOT / "scripts" / "provider-fallback-state.py"

# Fixed base instant -> deterministic timestamps (no wall-clock reads).
T0 = dt.datetime(2026, 7, 1, 0, 0, 0, tzinfo=dt.timezone.utc)

# Current target/HEAD and an OLDER reviewed target that must NOT be claimed to
# cover HEAD.
HEAD = "head0000000000000000000000000000000000cur"
OLD = "old1111111111111111111111111111111111prev"

# A canary that must NEVER appear in output: it tags forbidden fields (env,
# endpoint, api-key env, provider config, prompt path, argv) on a real row.
CANARY = "LEAKCANARY124"


def ts(offset_seconds: int) -> str:
    return (T0 + dt.timedelta(seconds=offset_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


def row(cid, round_, family, role, status, *, exit_code=0, dur=60, off=0, **extra):
    r = {
        "capture_id": cid,
        "round": round_,
        "family": family,
        "actual_executed_family": family,
        "role": role,
        "status": status,
        "exit_code": exit_code,
        "started_at": ts(off),
        "ended_at": ts(off + dur),
    }
    r.update(extra)
    return r


def write_results(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"results": rows}, sort_keys=False), encoding="utf-8")


# Route field bundles (seat identity beyond role+family).
AGY = {"execution_provider": "gemini", "serving_provider": "agy",
       "wire_protocol": "gemini-native", "evidence_trust_tier": "attested-third-party"}
NW = {"execution_provider": "glm", "serving_provider": "neuralwatt",
      "wire_protocol": "openai-compatible", "evidence_trust_tier": "attested-third-party"}
CDX = {"execution_provider": "codex", "serving_provider": "codex",
       "wire_protocol": "openai-native", "evidence_trust_tier": "first-party-native"}
GEM = {"execution_provider": "gemini", "serving_provider": "gemini",
       "wire_protocol": "gemini-native", "evidence_trust_tier": "first-party-native"}

# Forbidden fields carrying the canary, attached to one otherwise-normal row.
LEAK_FIELDS = {
    "command_env_redacted": {"NEURALWATT_API_KEY": CANARY, "NEURALWATT_BASE_URL": CANARY},
    "endpoint_origin_hash": f"sha256:{CANARY}",
    "opencode_api_key_env": f"{CANARY}_KEY",
    "prompt_path": f"review-board/.prompts/{CANARY}.md",
    "command_argv_redacted": ["opencode", "run", CANARY],
    "provider_config_redacted": {"baseURL": CANARY},
}


def build_main_root(base: Path) -> Path:
    """One synthetic review-board root holding several INDEPENDENT seats that,
    together, exercise the died/recovered patterns and seat isolation."""
    rb = base / "review-board"

    # S_died = (verifier, gemini, agy): D.5 r1-5 succeeded, then r6/r7/r8 timed
    # out — a substrate that DIED mid-lifecycle. The r5 success reviewed an OLD
    # target. [1] last-good preserved + not-covering-HEAD; [2] repeated-timeout
    # consecutive failures. One success row carries the leak canary [L].
    died = []
    for rnd in range(1, 6):
        extra = dict(AGY, artifact_path=f"review-board/died/D.5-gemini-verifier.r{rnd}.md",
                     artifact_sha256=f"sha256:died-ok-r{rnd}")
        if rnd == 5:
            extra["reviewed_target_sha"] = OLD  # last-good reviewed an older commit [12]
        if rnd == 1:
            extra.update(LEAK_FIELDS)
        died.append(row(f"died.r{rnd}", rnd, "gemini", "verifier", "completed",
                        off=rnd * 100, **extra))
    for rnd in range(6, 9):
        died.append(row(f"died.r{rnd}", rnd, "gemini", "verifier", "failed", exit_code=1,
                        off=rnd * 100, opencode_dispatch_failure_class="timeout",
                        artifact_path=f"review-board/died/D.5-gemini-verifier.r{rnd}.md",
                        artifact_sha256=f"sha256:died-fail-r{rnd}", **AGY))
    write_results(rb / "died" / "D.5-dispatch-result.yaml", died)

    # S_flip = (peer, glm, neuralwatt): blocked -> recovered -> blocked ->
    # recovered across (B.1 r1, B.1 r2, D.2 r1, D.2 r2) [4]. Each blocked/
    # recovered attempt has its OWN capture_id + artifact, so a recovery never
    # rewrites the prior failure's record [7].
    flip_b1 = [
        row("flip.b1.r1", 1, "glm", "peer", "failed", exit_code=1, off=10,
            provider_limited_fallback=True, opencode_dispatch_failure_class="auth-401-403",
            artifact_path="review-board/flip/B.1-glm-peer.r1.md",
            artifact_sha256="sha256:flip-b1r1-FAIL", **NW),
        row("flip.b1.r2", 2, "glm", "peer", "completed", off=20,
            artifact_path="review-board/flip/B.1-glm-peer.r2.md",
            artifact_sha256="sha256:flip-b1r2-OK", **NW),
    ]
    flip_d2 = [
        row("flip.d2.r1", 1, "glm", "peer", "failed", exit_code=1, off=30,
            provider_limited_fallback=True, opencode_dispatch_failure_class="timeout",
            artifact_path="review-board/flip/D.2-glm-peer.r1.md",
            artifact_sha256="sha256:flip-d2r1-FAIL", **NW),
        row("flip.d2.r2", 2, "glm", "peer", "completed", off=40,
            artifact_path="review-board/flip/D.2-glm-peer.r2.md",
            artifact_sha256="sha256:flip-d2r2-OK", reviewed_target_sha=OLD, **NW),
    ]
    write_results(rb / "flip" / "B.1-dispatch-result.yaml", flip_b1)
    write_results(rb / "flip" / "D.2-dispatch-result.yaml", flip_d2)

    # S_cross_adv = (adversarial, glm, neuralwatt): SAME family + provider as
    # S_flip's peer seat but a DIFFERENT role -> a distinct seat that stays
    # blocked while the peer seat recovers [5] (no cross-seat contamination).
    write_results(rb / "flip" / "D.2-adv-dispatch-result.yaml", [
        row("cross.d2.r1", 1, "glm", "adversarial", "failed", exit_code=1, off=30,
            provider_limited_fallback=True, opencode_dispatch_failure_class="timeout",
            artifact_path="review-board/flip/D.2-glm-adversarial.r1.md",
            artifact_sha256="sha256:cross-d2r1-FAIL", **NW),
        row("cross.d2.r2", 2, "glm", "adversarial", "failed", exit_code=1, off=40,
            provider_limited_fallback=True, opencode_dispatch_failure_class="timeout",
            artifact_path="review-board/flip/D.2-glm-adversarial.r2.md",
            artifact_sha256="sha256:cross-d2r2-FAIL", **NW),
    ])

    # S_retry = (adversarial, codex, codex): within D.2 round 1, attempt A FAILS
    # and is superseded by attempt B, which SUCCEEDS. A retry is a NEW immutable
    # attempt/lineage; the old attempt is never mutated/reused [6].
    write_results(rb / "retry" / "D.2-dispatch-result.yaml", [
        row("retry.a", 1, "codex", "adversarial", "failed", exit_code=1, off=10,
            opencode_dispatch_failure_class="hard-fail",
            artifact_path="review-board/retry/D.2-codex-adversarial.a.md",
            artifact_sha256="sha256:retry-a-FAIL",
            superseded_by_capture_id="retry.b", **CDX),
        row("retry.b", 1, "codex", "adversarial", "completed", off=20,
            artifact_path="review-board/retry/D.2-codex-adversarial.b.md",
            artifact_sha256="sha256:retry-b-OK",
            supersedes_capture_ids=["retry.a"], **CDX),
    ])

    # S_xphase = (alignment, gemini, gemini): blocked at B.1, recovered at a
    # LATER phase D.5 [3]. Its D.5 success carries NO reviewed target -> coverage
    # 'unknown' (never claimed as covering HEAD) [7].
    write_results(rb / "xphase" / "B.1-dispatch-result.yaml", [
        row("xphase.b1", 1, "gemini", "alignment", "failed", exit_code=1, off=10,
            provider_limited_fallback=True, opencode_dispatch_failure_class="auth-401-403",
            artifact_path="review-board/xphase/B.1-gemini-alignment.md",
            artifact_sha256="sha256:xphase-b1-FAIL", **GEM),
    ])
    write_results(rb / "xphase" / "D.5-dispatch-result.yaml", [
        row("xphase.d5", 1, "gemini", "alignment", "completed", off=500,
            artifact_path="review-board/xphase/D.5-gemini-alignment.md",
            artifact_sha256="sha256:xphase-d5-OK", **GEM),
    ])
    return rb


def run_cli(root, head=None, fmt="json"):
    cmd = ["bash", str(LLM_DEV), "provider-fallback-state", "--root", str(root), "--format", fmt]
    if head is not None:
        cmd += ["--head", head]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def run_mutant(src_text, old, new, root, head=None):
    """Run a MUTATED copy of the real production script (production entry point)."""
    assert old in src_text, f"mutation anchor not found (production drift?): {old!r}"
    mtext = src_text.replace(old, new)
    assert mtext != src_text, "mutation was a no-op"
    mpath = Path(tempfile.mkstemp(prefix="pfs-mutant-", suffix=".py")[1])
    mpath.write_text(mtext, encoding="utf-8")
    try:
        cmd = ["python3", str(mpath), "--root", str(root), "--format", "json"]
        if head is not None:
            cmd += ["--head", head]
        return subprocess.run(cmd, capture_output=True, text=True, check=False)
    finally:
        mpath.unlink(missing_ok=True)


def snapshot(root: Path):
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            out[str(p.relative_to(root))] = (sha256_file(p), p.stat().st_size)
    return out


def get_seat(report, role, family, serving_provider=None):
    for s in report["seats"]:
        k = s["seat_key"]
        if k["role"] == role and k["family"] == family:
            if serving_provider is None or k.get("serving_provider") == serving_provider:
                return s
    return None


def all_keys(obj):
    """Every mapping key appearing anywhere in the JSON object."""
    found = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.add(k)
            found |= all_keys(v)
    elif isinstance(obj, list):
        for v in obj:
            found |= all_keys(v)
    return found


def strip_sources(report):
    r = json.loads(json.dumps(report))
    for s in r["seats"]:
        for o in s["observations"]:
            o.pop("source", None)
    return r


def main() -> int:  # noqa: C901 - a fixture is intentionally a long linear script
    failures: list[str] = []

    def check(cond, label):
        print(f"  {'PASS' if cond else 'FAIL'} {label}")
        if not cond:
            failures.append(label)

    src_text = SCRIPT.read_text(encoding="utf-8")
    workdir = Path(tempfile.mkdtemp(prefix="i124-fb-"))
    try:
        base = workdir / "main"
        rb = build_main_root(base)

        before = snapshot(rb)
        proc = run_cli(rb, head=HEAD, fmt="json")
        check(proc.returncode == 0, "main run exits 0")
        if proc.returncode != 0:
            print(f"    stderr: {proc.stderr[:500]}")
            print("i124-fb-provider-fallback-state-fixture: FAIL")
            return 1
        report = json.loads(proc.stdout)

        # ---- [1] last-good preserved + explicitly NOT covering HEAD ----
        died = get_seat(report, "verifier", "gemini", "agy")
        check(died is not None, "[1] S_died seat present")
        lg = died["last_good"] if died else None
        check(lg is not None and lg["capture_id"] == "died.r5",
              "[1] last-good is the most recent success (D.5 r5), preserved after later failures")
        check(lg is not None and lg["covered_target"] == OLD and lg["covers_head"] == "does-not-cover-head",
              "[1/12] last-good reviewed an OLD target and is marked does-not-cover-head")
        check(lg is not None and "NOT current certification evidence" in lg["advisory_note"],
              "[1] last-good carries the advisory / not-certification note")

        # ---- [2] repeated-timeout: successes then consecutive failures ----
        check(died is not None and died["consecutive_failures_trailing"] == 3,
              "[2] three trailing consecutive failures (r6/r7/r8)")
        check(died is not None and [o["transition_state"] for o in died["observations"]]
              == ["available", "available", "available", "available", "available", "failed", "failed", "failed"],
              "[2] transition history = 5x available then 3x failed")
        check(died is not None and all(o["failure_class"] == "timeout" for o in died["observations"][5:]),
              "[2] the trailing failures are classified 'timeout'")
        check(died is not None and died["blockage"] == "observed-failures",
              "[2/8] no explicit block declared -> blockage reported as observed-failures (no invented threshold)")

        # ---- [3] blocked -> recovered at a LATER phase/round ----
        xphase = get_seat(report, "alignment", "gemini", "gemini")
        check(xphase is not None and xphase["transitions"] == ["blocked", "recovered"],
              "[3] cross-phase seat: blocked at B.1 -> recovered at D.5")
        check(xphase is not None and xphase["last_good"]["covers_head"] == "unknown",
              "[3/7] recovered success with no reviewed target -> coverage 'unknown' (never claimed)")

        # ---- [4] blocked -> recovered -> blocked -> recovered, same seat ----
        flip = get_seat(report, "peer", "glm", "neuralwatt")
        check(flip is not None and flip["transitions"] == ["blocked", "recovered", "blocked", "recovered"],
              "[4] same seat flips blocked->recovered->blocked->recovered across phases/rounds")

        # ---- [5] two seats, same family/provider, different states ----
        cross = get_seat(report, "adversarial", "glm", "neuralwatt")
        check(flip is not None and cross is not None and flip is not cross,
              "[5] peer/glm/neuralwatt and adversarial/glm/neuralwatt are DISTINCT seats")
        check(cross is not None and cross["blockage"] == "declared" and cross["consecutive_failures_trailing"] == 2,
              "[5] the adversarial seat stays blocked while the peer seat recovered — no cross-seat contamination")
        check(flip is not None and flip["observations"][-1]["outcome"] == "succeeded",
              "[5] peer seat's final observation is a success, independent of the adversarial seat")

        # ---- [6] retry = NEW immutable attempt/lineage; old unmutated ----
        retry = get_seat(report, "adversarial", "codex", "codex")
        check(retry is not None and len(retry["observations"]) == 2,
              "[6] retry seat has two distinct immutable attempts")
        if retry:
            a, b = retry["observations"][0], retry["observations"][1]
            check(a["capture_id"] == "retry.a" and a["outcome"] == "failed"
                  and a["artifact_sha256"] == "sha256:retry-a-FAIL" and a["superseded_by"] == "retry.b",
                  "[6] the failed attempt is preserved unchanged (own hash) and points forward via superseded_by")
            check(b["capture_id"] == "retry.b" and b["outcome"] == "succeeded"
                  and b["supersedes"] == ["retry.a"],
                  "[6] the retry is a new attempt with its own lineage (supersedes the old)")

        # ---- [7] recovery does not rewrite historical artifacts ----
        if flip:
            b1_fail = next(o for o in flip["observations"] if o["capture_id"] == "flip.b1.r1")
            b1_ok = next(o for o in flip["observations"] if o["capture_id"] == "flip.b1.r2")
            check(b1_fail["outcome"] == "failed" and b1_fail["artifact_sha256"] == "sha256:flip-b1r1-FAIL"
                  and b1_ok["artifact_sha256"] == "sha256:flip-b1r2-OK",
                  "[7] the recovered attempt has its own artifact; the prior failure's artifact/hash is untouched")

        # ---- [10] source files byte-for-byte unchanged after all runs (below too) ----
        # ---- [11] NO provider-wide / slice-wide availability boolean ----
        keys = all_keys(report)
        forbidden = {"available", "provider_available", "slice_available", "unavailable",
                     "is_available", "provider_up", "provider_state", "availability"}
        leaked_keys = keys & forbidden
        check(not leaked_keys, f"[11] no provider/slice availability key emitted (found: {sorted(leaked_keys)})")
        check(not any("available" in k for k in keys),
              "[11] no key contains 'available' anywhere in the envelope")

        # ---- [L] no credential/endpoint/env/prompt/argv leakage ----
        table = run_cli(rb, head=HEAD, fmt="table").stdout
        check(CANARY not in proc.stdout and CANARY not in table,
              "[L] no forbidden env/endpoint/api-key/prompt/argv content leaks into output")

        # ---- [9] determinism: repeated run byte-identical ----
        run_b = run_cli(rb, head=HEAD, fmt="json").stdout
        check(run_b == proc.stdout, "[9] repeated run over unchanged input is byte-identical")

        # ---- [9] determinism: input row ORDER does not change derived content ----
        shuffled = workdir / "shuffled"
        for f in sorted(rb.rglob("*-dispatch-result.yaml")):
            doc = yaml.safe_load(f.read_text(encoding="utf-8"))
            doc["results"] = list(reversed(doc["results"]))
            dest = shuffled / f.relative_to(base)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
        rep_shuf = json.loads(run_cli(shuffled / "review-board", head=HEAD, fmt="json").stdout)
        check(strip_sources(rep_shuf) == strip_sources(report),
              "[9] reversing input row order yields identical derived seats/transitions/last-good")

        # ---- [10] input files byte-for-byte unchanged ----
        after = snapshot(rb)
        check(after == before, "[10] every source file is byte-for-byte unchanged after all runs")

        # ---- [12b] positive control: reviewed target == HEAD -> match (still advisory) ----
        cov = workdir / "cover" / "review-board"
        write_results(cov / "D.5-dispatch-result.yaml", [
            row("cov.ok", 1, "codex", "verifier", "completed", off=10,
                reviewed_target_sha=HEAD, artifact_path="review-board/cover/x.md",
                artifact_sha256="sha256:cov-ok", **CDX)])
        rep_cov = json.loads(run_cli(cov, head=HEAD, fmt="json").stdout)
        cov_seat = get_seat(rep_cov, "verifier", "codex", "codex")
        check(cov_seat is not None and cov_seat["last_good"]["covers_head"] == "target-matches-head",
              "[12b] a last-good whose reviewed target == HEAD reports target-matches-head")
        check(cov_seat is not None and "NOT current certification evidence" in cov_seat["last_good"]["advisory_note"],
              "[12b] even a HEAD-matching last-good stays advisory (never certification)")
        check("certified" not in run_cli(cov, head=HEAD, fmt="json").stdout.lower(),
              "[12b] the report never emits the word 'certified'")

        # ---- [13] empty root -> stable, valid no-data report, exit 0 ----
        empty = workdir / "empty" / "review-board"
        empty.mkdir(parents=True)
        proc_empty = run_cli(empty, head=HEAD, fmt="json")
        rep_empty = json.loads(proc_empty.stdout)
        check(proc_empty.returncode == 0 and rep_empty["seats"] == []
              and rep_empty["summary"]["files_scanned"] == 0,
              "[13] empty root -> no-data report, exit 0")

        # ---- [14] usage errors exit 64 ----
        bad = subprocess.run(["bash", str(LLM_DEV), "provider-fallback-state", "--nonsense"],
                             capture_output=True, text=True, check=False)
        check(bad.returncode == 64, f"[14] unknown flag exits 64 (got {bad.returncode})")

        # ---- [8] fail-closed on malformed/contradictory/ambiguous/duplicate ----
        def fc_root(name, rows, fname="B.1-dispatch-result.yaml"):
            d = workdir / name / "review-board" / "probe"
            d.mkdir(parents=True, exist_ok=True)
            (d / fname).write_text(yaml.safe_dump({"results": rows}, sort_keys=False), encoding="utf-8")
            return workdir / name / "review-board"

        fc_cases = {
            "conflict": [row("dup", 1, "glm", "peer", "completed", off=0),
                         row("dup", 1, "glm", "peer", "failed", exit_code=1, off=0)],
            "missing-round": [{"capture_id": "x", "family": "glm", "role": "peer",
                               "status": "completed", "exit_code": 0,
                               "started_at": ts(0), "ended_at": ts(60)}],
            "bool-round": [row("x", True, "glm", "peer", "completed", off=0)],
            "naive-ts": [{"capture_id": "x", "round": 1, "family": "glm", "role": "peer",
                          "status": "completed", "exit_code": 0,
                          "started_at": "2026-07-01T00:00:00", "ended_at": ts(60)}],
            "reversed-ts": [row("x", 1, "glm", "peer", "completed", off=100, dur=-50)],
            "missing-id": [{"round": 1, "family": "glm", "role": "peer", "status": "completed",
                            "exit_code": 0, "started_at": ts(0), "ended_at": ts(60)}],
            "dangling-supersession": [row("x", 1, "glm", "peer", "completed", off=0,
                                          superseded_by_capture_id="does-not-exist")],
        }
        for name, rows in fc_cases.items():
            root = fc_root(f"fc-{name}", rows)
            p = run_cli(root, head=HEAD, fmt="json")
            check(p.returncode == 65 and p.stdout == "",
                  f"[8] fail-closed on {name}: exit 65 and NOTHING written to stdout (got rc={p.returncode}, {len(p.stdout)}b)")

        # ambiguous phase: two canonical tokens in the path
        amb = workdir / "fc-ambig" / "review-board" / "probe"
        amb.mkdir(parents=True, exist_ok=True)
        (amb / "B.1-and-D.2-dispatch-result.yaml").write_text(
            yaml.safe_dump({"results": [row("x", 1, "glm", "peer", "completed", off=0)]}, sort_keys=False),
            encoding="utf-8")
        p = run_cli(workdir / "fc-ambig" / "review-board", head=HEAD, fmt="json")
        check(p.returncode == 65 and p.stdout == "", "[8] fail-closed on ambiguous phase token in path")

        # ---- [M1] production mutation: collapse per-seat grouping ----
        mut1 = run_mutant(src_text,
                          '_seat_key(obs["role"], obs["family"], obs["route"])',
                          '("collapsed", "collapsed", "u", "u", "u", "u")',
                          rb, head=HEAD)
        real_seats = report["summary"]["seats"]
        mut1_seats = json.loads(mut1.stdout)["summary"]["seats"] if mut1.returncode == 0 else -1
        check(real_seats >= 5 and mut1_seats == 1 and mut1_seats != real_seats,
              f"[M1] collapsing seat grouping is caught: real seats={real_seats}, mutant seats={mut1_seats}")

        # ---- [M2] production mutation: force HEAD-coverage true ----
        mut2 = run_mutant(src_text,
                          'covers = "does-not-cover-head"', 'covers = "target-matches-head"',
                          rb, head=HEAD)
        mut2_died = get_seat(json.loads(mut2.stdout), "verifier", "gemini", "agy") if mut2.returncode == 0 else None
        check(died["last_good"]["covers_head"] == "does-not-cover-head"
              and mut2_died is not None and mut2_died["last_good"]["covers_head"] == "target-matches-head",
              "[M2] forcing HEAD-coverage true is caught (real=does-not-cover-head, mutant=target-matches-head)")

        # ---- [M3] production mutation: disable identity-conflict fail-closed ----
        conflict_root = fc_root("m3-conflict",
                                [row("dup", 1, "glm", "peer", "completed", off=0),
                                 row("dup", 1, "glm", "peer", "failed", exit_code=1, off=0)])
        real_conflict = run_cli(conflict_root, head=HEAD, fmt="json")
        mut3 = run_mutant(src_text, 'if len(entry["sigs"]) > 1:', "if False:", conflict_root, head=HEAD)
        check(real_conflict.returncode == 65 and mut3.returncode == 0,
              f"[M3] disabling identity-conflict fail-closed is caught (real rc={real_conflict.returncode}, mutant rc={mut3.returncode})")

        # ---- [reg] registered exactly once through the EH-12 runner ----
        occ = VERIFY_ALL.read_text(encoding="utf-8").count("i124-fb-provider-fallback-state-fixture.py")
        check(occ == 1, f"[reg] registered exactly once in scripts/verify-all.sh (got {occ})")

    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    if failures:
        print(f"i124-fb-provider-fallback-state-fixture: FAIL ({len(failures)} assertion(s): {', '.join(failures)})")
        return 1
    print("i124-fb-provider-fallback-state-fixture: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
