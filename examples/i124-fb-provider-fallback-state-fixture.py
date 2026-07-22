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

Proves the kickoff's 13 required behaviors (labelled [1]..[13]); the maintainer
PR-review (R1) hardening — usability on the REAL default corpus [U], deliverable-
scoped grouping / cross-deliverable non-merge [X], route identity incl.
execution_cli + model_id so distinct connectors/models never collapse [RID],
graceful handling of missing capture_id/round [G], multi-node supersession-cycle
fail-closed [CY], and identical-vs-conflicting duplicate handling [DUP]; and three
PRODUCTION-MUTATION controls ([M1]/[M2]/[M3]) that must FAIL on a mutated copy of
the real production script, so no check can pass vacuously.

Exit convention for scripts/verify-all.sh: 0 = pass, 2 = honest skip
(python3/pyyaml unavailable), any other = failure.
"""

from __future__ import annotations

import datetime as dt
import json
import os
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

T0 = dt.datetime(2026, 7, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
HEAD = "head0000000000000000000000000000000000cur"
OLD = "old1111111111111111111111111111111111prev"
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


# Route bundles: identity is provider + CLI + serving_provider + wire + model_id
# (NOT evidence_trust_tier). AGY vs GEM share family "gemini" + model but differ by
# execution_cli/serving_provider -> distinct seats.
AGY = {"execution_provider": "gemini", "execution_cli": "agy", "serving_provider": "agy",
       "wire_protocol": "gemini-native", "model_id": "gemini-2.5-pro",
       "evidence_trust_tier": "attested-third-party"}
NW = {"execution_provider": "glm", "execution_cli": "opencode", "serving_provider": "neuralwatt",
      "wire_protocol": "openai-compatible", "model_id": "glm-5.2",
      "evidence_trust_tier": "attested-third-party"}
CDX = {"execution_provider": "codex", "execution_cli": "codex", "serving_provider": "codex",
       "wire_protocol": "openai-native", "model_id": "gpt-5.5",
       "evidence_trust_tier": "first-party-native"}
GEM = {"execution_provider": "gemini", "execution_cli": "gemini", "serving_provider": "gemini",
       "wire_protocol": "gemini-native", "model_id": "gemini-2.5-pro",
       "evidence_trust_tier": "first-party-native"}

LEAK_FIELDS = {
    "command_env_redacted": {"NEURALWATT_API_KEY": CANARY, "NEURALWATT_BASE_URL": CANARY},
    "endpoint_origin_hash": f"sha256:{CANARY}",
    "opencode_api_key_env": f"{CANARY}_KEY",
    "prompt_path": f"review-board/.prompts/{CANARY}.md",
    "command_argv_redacted": ["opencode", "run", CANARY],
    "provider_config_redacted": {"baseURL": CANARY},
}


def build_main_root(base: Path) -> Path:
    """Synthetic review-board root: several INDEPENDENT seats in per-deliverable
    subdirectories (subdir == deliverable), exercising died/recovered patterns and
    seat isolation."""
    rb = base / "review-board"

    # S_died = (died, verifier, gemini, agy): D.5 r1-5 succeeded, then r6/r7/r8
    # timed out — DIED mid-lifecycle. r5 reviewed an OLD target. One row leaks-canary.
    died = []
    for rnd in range(1, 6):
        extra = dict(AGY, artifact_path=f"review-board/died/D.5-gemini-verifier.r{rnd}.md",
                     artifact_sha256=f"sha256:died-ok-r{rnd}")
        if rnd == 5:
            extra["reviewed_target_sha"] = OLD
        if rnd == 1:
            extra.update(LEAK_FIELDS)
        died.append(row(f"died.r{rnd}", rnd, "gemini", "verifier", "completed", off=rnd * 100, **extra))
    for rnd in range(6, 9):
        died.append(row(f"died.r{rnd}", rnd, "gemini", "verifier", "failed", exit_code=1,
                        off=rnd * 100, opencode_dispatch_failure_class="timeout",
                        artifact_path=f"review-board/died/D.5-gemini-verifier.r{rnd}.md",
                        artifact_sha256=f"sha256:died-fail-r{rnd}", **AGY))
    write_results(rb / "died" / "D.5-dispatch-result.yaml", died)

    # S_flip = (flip, peer, glm, neuralwatt): blocked->recovered->blocked->recovered
    # across (B.1 r1, B.1 r2, D.2 r1, D.2 r2). Each attempt has its own artifact.
    write_results(rb / "flip" / "B.1-dispatch-result.yaml", [
        row("flip.b1.r1", 1, "glm", "peer", "failed", exit_code=1, off=10,
            provider_limited_fallback=True, opencode_dispatch_failure_class="auth-401-403",
            artifact_path="review-board/flip/B.1-glm-peer.r1.md", artifact_sha256="sha256:flip-b1r1-FAIL", **NW),
        row("flip.b1.r2", 2, "glm", "peer", "completed", off=20,
            artifact_path="review-board/flip/B.1-glm-peer.r2.md", artifact_sha256="sha256:flip-b1r2-OK", **NW),
    ])
    write_results(rb / "flip" / "D.2-dispatch-result.yaml", [
        row("flip.d2.r1", 1, "glm", "peer", "failed", exit_code=1, off=30,
            provider_limited_fallback=True, opencode_dispatch_failure_class="timeout",
            artifact_path="review-board/flip/D.2-glm-peer.r1.md", artifact_sha256="sha256:flip-d2r1-FAIL", **NW),
        row("flip.d2.r2", 2, "glm", "peer", "completed", off=40,
            artifact_path="review-board/flip/D.2-glm-peer.r2.md", artifact_sha256="sha256:flip-d2r2-OK",
            reviewed_target_sha=OLD, **NW),
    ])
    # S_cross_adv = (flip, adversarial, glm, neuralwatt): SAME deliverable + family +
    # provider as the peer seat but DIFFERENT role -> distinct seat that stays blocked.
    write_results(rb / "flip" / "D.2-adv-dispatch-result.yaml", [
        row("cross.d2.r1", 1, "glm", "adversarial", "failed", exit_code=1, off=30,
            provider_limited_fallback=True, opencode_dispatch_failure_class="timeout",
            artifact_path="review-board/flip/D.2-glm-adversarial.r1.md", artifact_sha256="sha256:cross-d2r1-FAIL", **NW),
        row("cross.d2.r2", 2, "glm", "adversarial", "failed", exit_code=1, off=40,
            provider_limited_fallback=True, opencode_dispatch_failure_class="timeout",
            artifact_path="review-board/flip/D.2-glm-adversarial.r2.md", artifact_sha256="sha256:cross-d2r2-FAIL", **NW),
    ])

    # S_retry = (retry, adversarial, codex, codex): within D.2 r1, attempt A FAILS and
    # is superseded by attempt B, which SUCCEEDS. Retry = new immutable attempt/lineage.
    write_results(rb / "retry" / "D.2-dispatch-result.yaml", [
        row("retry.a", 1, "codex", "adversarial", "failed", exit_code=1, off=10,
            opencode_dispatch_failure_class="hard-fail",
            artifact_path="review-board/retry/D.2-codex-adversarial.a.md", artifact_sha256="sha256:retry-a-FAIL",
            superseded_by_capture_id="retry.b", **CDX),
        row("retry.b", 1, "codex", "adversarial", "completed", off=20,
            artifact_path="review-board/retry/D.2-codex-adversarial.b.md", artifact_sha256="sha256:retry-b-OK",
            supersedes_capture_ids=["retry.a"], **CDX),
    ])

    # S_xphase = (xphase, alignment, gemini, gemini): blocked at B.1 -> recovered at a
    # LATER phase D.5. D.5 success carries NO reviewed target -> coverage 'unknown'.
    write_results(rb / "xphase" / "B.1-dispatch-result.yaml", [
        row("xphase.b1", 1, "gemini", "alignment", "failed", exit_code=1, off=10,
            provider_limited_fallback=True, opencode_dispatch_failure_class="auth-401-403",
            artifact_path="review-board/xphase/B.1-gemini-alignment.md", artifact_sha256="sha256:xphase-b1-FAIL", **GEM),
    ])
    write_results(rb / "xphase" / "D.5-dispatch-result.yaml", [
        row("xphase.d5", 1, "gemini", "alignment", "completed", off=500,
            artifact_path="review-board/xphase/D.5-gemini-alignment.md", artifact_sha256="sha256:xphase-d5-OK", **GEM),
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


def get_seat(report, deliverable, role, family, **filters):
    for s in report["seats"]:
        k = s["seat_key"]
        if k["deliverable"] == deliverable and k["role"] == role and k["family"] == family:
            if all(k.get(fk) == fv for fk, fv in filters.items()):
                return s
    return None


def all_keys(obj):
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
            print(f"    stderr: {proc.stderr[:600]}")
            print("i124-fb-provider-fallback-state-fixture: FAIL")
            return 1
        report = json.loads(proc.stdout)

        # ---- [1] last-good preserved + explicitly NOT covering HEAD ----
        died = get_seat(report, "died", "verifier", "gemini", serving_provider="agy")
        check(died is not None, "[1] S_died seat present (deliverable=died)")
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
              == ["available"] * 5 + ["failed"] * 3,
              "[2] transition history = 5x available then 3x failed")
        check(died is not None and all(o["failure_class"] == "timeout" for o in died["observations"][5:]),
              "[2] the trailing failures are classified 'timeout'")
        check(died is not None and died["blockage"] == "observed-failures",
              "[2/8] no explicit block declared -> blockage reported as observed-failures (no invented threshold)")

        # ---- [3] blocked -> recovered at a LATER phase/round ----
        xphase = get_seat(report, "xphase", "alignment", "gemini")
        check(xphase is not None and xphase["transitions"] == ["blocked", "recovered"],
              "[3] cross-phase seat: blocked at B.1 -> recovered at D.5")
        check(xphase is not None and xphase["last_good"]["covers_head"] == "unknown",
              "[3/7] recovered success with no reviewed target -> coverage 'unknown' (never claimed)")

        # ---- [4] blocked -> recovered -> blocked -> recovered, same seat ----
        flip = get_seat(report, "flip", "peer", "glm")
        check(flip is not None and flip["transitions"] == ["blocked", "recovered", "blocked", "recovered"],
              "[4] same seat flips blocked->recovered->blocked->recovered across phases/rounds")

        # ---- [5] two seats, same deliverable/family/provider, different role/state ----
        cross = get_seat(report, "flip", "adversarial", "glm")
        check(flip is not None and cross is not None and flip is not cross,
              "[5] peer/glm and adversarial/glm in the same deliverable are DISTINCT seats")
        check(cross is not None and cross["blockage"] == "declared" and cross["consecutive_failures_trailing"] == 2,
              "[5] the adversarial seat stays blocked while the peer seat recovered — no cross-seat contamination")
        check(flip is not None and flip["observations"][-1]["outcome"] == "succeeded",
              "[5] peer seat's final observation is a success, independent of the adversarial seat")

        # ---- [6] retry = NEW immutable attempt/lineage; old unmutated ----
        retry = get_seat(report, "retry", "adversarial", "codex")
        check(retry is not None and len(retry["observations"]) == 2, "[6] retry seat has two distinct immutable attempts")
        if retry:
            a, b = retry["observations"][0], retry["observations"][1]
            check(a["capture_id"] == "retry.a" and a["outcome"] == "failed"
                  and a["artifact_sha256"] == "sha256:retry-a-FAIL" and a["superseded_by"] == "retry.b",
                  "[6] the failed attempt is preserved unchanged (own hash) + points forward via superseded_by")
            check(b["capture_id"] == "retry.b" and b["outcome"] == "succeeded" and b["supersedes"] == ["retry.a"],
                  "[6] the retry is a new attempt with its own lineage (supersedes the old)")

        # ---- [7] recovery does not rewrite historical artifacts ----
        if flip:
            b1_fail = next(o for o in flip["observations"] if o["capture_id"] == "flip.b1.r1")
            b1_ok = next(o for o in flip["observations"] if o["capture_id"] == "flip.b1.r2")
            check(b1_fail["outcome"] == "failed" and b1_fail["artifact_sha256"] == "sha256:flip-b1r1-FAIL"
                  and b1_ok["artifact_sha256"] == "sha256:flip-b1r2-OK",
                  "[7] the recovered attempt has its own artifact; the prior failure's artifact/hash is untouched")

        # ---- [11] NO provider-wide / slice-wide availability boolean ----
        keys = all_keys(report)
        forbidden = {"available", "provider_available", "slice_available", "unavailable",
                     "is_available", "provider_up", "provider_state", "availability"}
        check(not (keys & forbidden), f"[11] no availability key emitted (found: {sorted(keys & forbidden)})")
        check(not any("available" in k for k in keys), "[11] no key contains 'available' anywhere in the envelope")

        # ---- [L] no credential/endpoint/env/prompt/argv leakage ----
        table = run_cli(rb, head=HEAD, fmt="table").stdout
        check(CANARY not in proc.stdout and CANARY not in table,
              "[L] no forbidden env/endpoint/api-key/prompt/argv content leaks into output")

        # ---- [9] determinism: repeated run byte-identical + row-order independent ----
        check(run_cli(rb, head=HEAD, fmt="json").stdout == proc.stdout,
              "[9] repeated run over unchanged input is byte-identical")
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
        check(snapshot(rb) == before, "[10] every source file is byte-for-byte unchanged after all runs")

        # ---- [RID] route identity includes execution_cli + model_id (drop trust tier) ----
        sk = died["seat_key"]
        check("execution_cli" in sk and "model_id" in sk and "evidence_trust_tier" not in sk,
              "[RID] seat_key carries execution_cli + model_id and NOT evidence_trust_tier")
        model_root = workdir / "model" / "review-board"
        # same deliverable/role/family/provider/cli, DIFFERENT model_id: X fails, Y succeeds.
        write_results(model_root / "mdl" / "D.5-dispatch-result.yaml", [
            row("m.x", 1, "gemini", "verifier", "failed", exit_code=1, off=10,
                execution_provider="gemini", execution_cli="agy", serving_provider="agy",
                wire_protocol="gemini-native", model_id="gemini-2.5-pro",
                artifact_sha256="sha256:mx-FAIL"),
            row("m.y", 1, "gemini", "verifier", "completed", off=20,
                execution_provider="gemini", execution_cli="agy", serving_provider="agy",
                wire_protocol="gemini-native", model_id="gemini-3.0-ultra",
                artifact_sha256="sha256:my-OK"),
        ])
        rep_m = json.loads(run_cli(model_root, head=HEAD, fmt="json").stdout)
        seat_x = get_seat(rep_m, "mdl", "verifier", "gemini", model_id="gemini-2.5-pro")
        seat_y = get_seat(rep_m, "mdl", "verifier", "gemini", model_id="gemini-3.0-ultra")
        check(seat_x is not None and seat_y is not None and seat_x is not seat_y,
              "[RID] distinct model_id -> distinct seats (connectors/models never collapse)")
        check(seat_x is not None and seat_x["observations"][-1]["outcome"] == "failed"
              and seat_y is not None and seat_y["observations"][-1]["outcome"] == "succeeded",
              "[RID] a success on model Y does NOT mark model X recovered (no false recovery)")

        # ---- [X] cross-deliverable non-merge ----
        xd = workdir / "xd" / "review-board"
        for deliv in ("alpha", "beta"):
            write_results(xd / deliv / "B.1-dispatch-result.yaml", [
                row(f"{deliv}.p", 1, "glm", "peer", "completed", off=10,
                    artifact_sha256=f"sha256:{deliv}-ok", **NW)])
        rep_xd = json.loads(run_cli(xd, head=HEAD, fmt="json").stdout)
        check(get_seat(rep_xd, "alpha", "peer", "glm") is not None
              and get_seat(rep_xd, "beta", "peer", "glm") is not None
              and rep_xd["summary"]["seats"] == 2 and rep_xd["summary"]["deliverables"] == 2,
              "[X] identical (role,family,route) in two deliverables -> two distinct seats (no merge)")

        # ---- [G] graceful: missing capture_id / round -> usable (exit 0) ----
        leg = workdir / "legacy" / "review-board"
        write_results(leg / "eh-legacy-D.2-dispatch-result.yaml", [
            {"family": "codex", "role": "peer", "status": "completed", "exit_code": 0,
             "started_at": ts(0), "ended_at": ts(60), "execution_cli": "codex",
             "execution_provider": "codex", "model_id": "auto"},  # no capture_id, no round
        ])
        p_leg = run_cli(leg, head=HEAD, fmt="json")
        rep_leg = json.loads(p_leg.stdout) if p_leg.returncode == 0 else None
        codes = {d["code"] for d in rep_leg["diagnostics"]} if rep_leg else set()
        check(p_leg.returncode == 0 and rep_leg["summary"]["observations"] == 1
              and {"synthetic_identity", "missing_round"} <= codes,
              "[G] a legacy row missing capture_id + round is handled gracefully (exit 0, unknown, synthetic id)")

        # ---- [U] usability on the REAL default review-board corpus ----
        p_real = run_cli(ROOT / "review-board", head=HEAD, fmt="json")
        rep_real = json.loads(p_real.stdout) if p_real.returncode == 0 else None
        check(p_real.returncode == 0 and rep_real is not None
              and rep_real["summary"]["deliverables"] > 1 and rep_real["summary"]["seats"] > 1,
              f"[U] the documented default command is usable on the REAL review-board (rc={p_real.returncode})")

        # ---- [DUP] identical/linkage-evolving duplicate collapses; conflicting fails closed ----
        dup = workdir / "dup" / "review-board"
        write_results(dup / "snapA" / "B.1-dispatch-result.yaml", [
            row("d.a", 1, "glm", "peer", "completed", off=0, artifact_sha256="sha256:d-a", **NW),
            row("d.b", 2, "glm", "peer", "completed", off=100, artifact_sha256="sha256:d-b", **NW)])
        write_results(dup / "snapA" / "B.1.r2-dispatch-result.yaml", [
            row("d.a", 1, "glm", "peer", "completed", off=0, artifact_sha256="sha256:d-a",
                superseded_by_capture_id="d.b", superseded_at=ts(200), supersession_reason="redispatch", **NW),
            row("d.b", 2, "glm", "peer", "completed", off=100, artifact_sha256="sha256:d-b",
                supersedes_capture_ids=["d.a"], **NW)])
        p_dup = run_cli(dup, head=HEAD, fmt="json")
        rep_dup = json.loads(p_dup.stdout) if p_dup.returncode == 0 else None
        dup_seat = get_seat(rep_dup, "snapA", "peer", "glm") if rep_dup else None
        da = next((o for o in dup_seat["observations"] if o["capture_id"] == "d.a"), None) if dup_seat else None
        check(p_dup.returncode == 0 and da is not None and da["superseded_by"] == "d.b"
              and any(d["code"] == "duplicate_identity_collapsed" for d in rep_dup["diagnostics"]),
              "[DUP] identical duplicate (linkage-only divergence) collapses to the richest representative (exit 0)")

        conf = workdir / "conf" / "review-board"
        write_results(conf / "c1-B.1-dispatch-result.yaml", [
            row("c.x", 1, "glm", "peer", "completed", off=0, **NW)])
        write_results(conf / "c2-B.1-dispatch-result.yaml", [
            row("c.x", 1, "glm", "peer", "failed", exit_code=1, off=0, **NW)])  # same id, DIFFERENT immutable status
        p_conf = run_cli(conf, head=HEAD, fmt="json")
        check(p_conf.returncode == 65 and p_conf.stdout == "",
              "[DUP] conflicting duplicate (immutable field differs) fails closed (exit 65, nothing written)")

        # R2: the conflict signature is the FULL row minus supersession-linkage, so a
        # difference in ANY other field (dispatch_id, artifact, reviewed target,
        # blockage, ...) — not just a hand-picked subset — is a conflict.
        did = workdir / "dupdid" / "review-board"
        write_results(did / "s1" / "B.1-dispatch-result.yaml", [
            row("dd.x", 1, "glm", "peer", "completed", off=0, dispatch_id="disp-A", **NW)])
        write_results(did / "s2" / "B.1-dispatch-result.yaml", [
            row("dd.x", 1, "glm", "peer", "completed", off=0, dispatch_id="disp-B", **NW)])
        p_did = run_cli(did, head=HEAD, fmt="json")
        check(p_did.returncode == 65 and p_did.stdout == "",
              "[DUP] same capture_id with a different dispatch_id fails closed (full-row signature)")

        art = workdir / "dupart" / "review-board"
        write_results(art / "s1" / "B.1-dispatch-result.yaml", [
            row("ar.x", 1, "glm", "peer", "completed", off=0, artifact_path="a.md",
                artifact_sha256="sha256:a", reviewed_target_sha=OLD, **NW)])
        write_results(art / "s2" / "B.1-dispatch-result.yaml", [
            row("ar.x", 1, "glm", "peer", "completed", off=0, artifact_path="b.md",
                artifact_sha256="sha256:b", reviewed_target_sha=HEAD, **NW)])
        p_art = run_cli(art, head=HEAD, fmt="json")
        check(p_art.returncode == 65 and p_art.stdout == "",
              "[DUP] same capture_id with a different artifact_path/reviewed target fails closed")

        # R2: competing successor ids for one capture_id -> non-monotonic linkage.
        succ = workdir / "dupsucc" / "review-board"
        write_results(succ / "s1" / "B.1-dispatch-result.yaml", [
            row("sc.x", 1, "glm", "peer", "completed", off=0, superseded_by_capture_id="succ-A", **NW),
            row("succ-A", 2, "glm", "peer", "completed", off=100, **NW)])
        write_results(succ / "s2" / "B.1-dispatch-result.yaml", [
            row("sc.x", 1, "glm", "peer", "completed", off=0, superseded_by_capture_id="succ-B", **NW),
            row("succ-B", 2, "glm", "peer", "completed", off=100, **NW)])
        p_succ = run_cli(succ, head=HEAD, fmt="json")
        check(p_succ.returncode == 65 and p_succ.stdout == "",
              "[DUP] competing successor ids for one capture_id fail closed (non-monotonic linkage)")

        # R3: a present-but-MALFORMED supersession-linkage value fails closed at
        # parse time — never silently dropped (wrong-type scalar) or mis-iterated
        # into characters (a string where a list is expected).
        ml_cases = [
            ("superseded_by_capture_id as a list", {"superseded_by_capture_id": ["a", "b"]}),
            ("superseded_by_capture_id as an int", {"superseded_by_capture_id": 7}),
            ("supersedes_capture_ids as a string", {"supersedes_capture_ids": "cap-a"}),
            ("supersedes_capture_ids with a non-string element", {"supersedes_capture_ids": ["ok", 123]}),
            ("superseded_at as a non-string", {"superseded_at": 12345}),
        ]
        for i, (label, extra) in enumerate(ml_cases):
            r = workdir / f"ml{i}" / "review-board"
            write_results(r / "d" / "B.1-dispatch-result.yaml",
                          [row("ml.x", 1, "glm", "peer", "completed", off=0, **extra)])
            p = run_cli(r, head=HEAD, fmt="json")
            check(p.returncode == 65 and p.stdout == "",
                  f"[ML] malformed linkage — {label} — fails closed (exit 65, nothing written)")
        # explicit-null linkage is NOT malformed (it means "no linkage") -> usable.
        rn = workdir / "mlnull" / "review-board"
        write_results(rn / "d" / "B.1-dispatch-result.yaml", [
            row("ml.n", 1, "glm", "peer", "completed", off=0,
                superseded_by_capture_id=None, supersedes_capture_ids=None, **NW)])
        check(run_cli(rn, head=HEAD, fmt="json").returncode == 0,
              "[ML] explicit-null linkage is treated as no-linkage (exit 0)")

        # ------- R4: regressions for the advisory-board (codex) findings -------
        def write_raw(path, text):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))

        # [F1] flat filenames with the phase NOT the last token (family after phase)
        # still map to ONE cross-phase deliverable/seat -> [failed, recovered].
        f1 = workdir / "f1" / "review-board"
        write_results(f1 / "thing-B.1-gemini-dispatch-result.yaml", [
            row("f1.b1", 1, "gemini", "verifier", "failed", exit_code=1, off=0, **GEM)])
        write_results(f1 / "thing-D.5-gemini-dispatch-result.yaml", [
            row("f1.d5", 1, "gemini", "verifier", "completed", off=1000, **GEM)])
        rep_f1 = json.loads(run_cli(f1, head=HEAD, fmt="json").stdout)
        check(rep_f1["summary"]["seats"] == 1 and rep_f1["seats"][0]["transitions"] == ["failed", "recovered"]
              and rep_f1["seats"][0]["seat_key"]["deliverable"] == "thing-gemini",
              "[F1] flat phase-in-middle files map to one cross-phase deliverable/seat [failed, recovered]")

        # [F2] competing successors (A.superseded_by=B while another supersedes:[A]) -> fail closed.
        f2 = workdir / "f2" / "review-board" / "d"
        write_results(f2 / "B.1-dispatch-result.yaml", [
            row("f2.A", 1, "glm", "peer", "failed", exit_code=1, off=0, superseded_by_capture_id="f2.B", **NW),
            row("f2.B", 1, "glm", "peer", "completed", off=100, **NW),
            row("f2.C", 1, "glm", "peer", "completed", off=200, supersedes_capture_ids=["f2.A"], **NW)])
        pf2 = run_cli(workdir / "f2" / "review-board", head=HEAD, fmt="json")
        check(pf2.returncode == 65 and pf2.stdout == "",
              "[F2] competing successors for one capture_id fail closed")

        # [F3] on a timestamp tie, the supersession chain orders predecessor first.
        f3 = workdir / "f3" / "review-board" / "d"
        write_results(f3 / "B.1-dispatch-result.yaml", [
            row("a-new", 1, "glm", "peer", "completed", off=0, dur=0, supersedes_capture_ids=["z-old"], **NW),
            row("z-old", 1, "glm", "peer", "failed", exit_code=1, off=0, dur=0, superseded_by_capture_id="a-new", **NW)])
        s_f3 = get_seat(json.loads(run_cli(workdir / "f3" / "review-board", head=HEAD, fmt="json").stdout), "d", "peer", "glm")
        check(s_f3 is not None and s_f3["transitions"] == ["failed", "recovered"] and s_f3["consecutive_failures_trailing"] == 0,
              "[F3] supersession chain orders predecessor before successor on a timestamp tie")

        # [F4] two id-less rows tying on all ordering keys -> derived state is
        # INPUT-ORDER-INDEPENDENT (content-addressed identity, not row index).
        f4a = workdir / "f4a" / "review-board" / "d"
        f4b = workdir / "f4b" / "review-board" / "d"
        r_ok = {"round": 1, "family": "glm", "role": "peer", "status": "completed", "exit_code": 0,
                "started_at": ts(0), "ended_at": ts(0), **NW}
        r_fail = {"round": 1, "family": "glm", "role": "peer", "status": "failed", "exit_code": 1,
                  "started_at": ts(0), "ended_at": ts(0), **NW}
        write_results(f4a / "B.1-dispatch-result.yaml", [dict(r_ok), dict(r_fail)])
        write_results(f4b / "B.1-dispatch-result.yaml", [dict(r_fail), dict(r_ok)])
        ta = get_seat(json.loads(run_cli(workdir / "f4a" / "review-board", head=HEAD, fmt="json").stdout), "d", "peer", "glm")["transitions"]
        tb = get_seat(json.loads(run_cli(workdir / "f4b" / "review-board", head=HEAD, fmt="json").stdout), "d", "peer", "glm")["transitions"]
        check(ta == tb, f"[F4] id-less tied rows: derived transitions are input-order-independent ({ta} == {tb})")

        # [F5] the conflict signature must not collapse distinct non-JSON-native values
        # via str(): same capture_id, `!!binary YWJj` (bytes) vs the string "b'abc'".
        f5 = workdir / "f5" / "review-board" / "d"
        write_raw(f5 / "B.1-dispatch-result.yaml",
                  "results:\n"
                  "- {capture_id: f5, round: 1, family: glm, role: peer, status: completed, exit_code: 0,"
                  " started_at: '2026-07-01T00:00:00Z', ended_at: '2026-07-01T00:01:00Z', opaque: !!binary YWJj}\n"
                  "- {capture_id: f5, round: 1, family: glm, role: peer, status: completed, exit_code: 0,"
                  " started_at: '2026-07-01T00:00:00Z', ended_at: '2026-07-01T00:01:00Z', opaque: \"b'abc'\"}\n")
        pf5 = run_cli(workdir / "f5" / "review-board", head=HEAD, fmt="json")
        check(pf5.returncode == 65 and pf5.stdout == "",
              "[F5] distinct non-JSON-native values (bytes vs str) are NOT collapsed as a duplicate (conflict, exit 65)")

        # [F6] an empty-string supersedes element is malformed (not silently dropped).
        f6 = workdir / "f6" / "review-board" / "d"
        write_results(f6 / "B.1-dispatch-result.yaml", [
            row("f6", 1, "glm", "peer", "completed", off=0, supersedes_capture_ids=[""], **NW)])
        pf6 = run_cli(workdir / "f6" / "review-board", head=HEAD, fmt="json")
        check(pf6.returncode == 65 and pf6.stdout == "",
              "[F6] empty-string supersedes element fails closed (not silently dropped)")

        # [F7] an unreadable/invalid-UTF-8 file fails closed with a diagnostic, not a traceback.
        f7 = workdir / "f7" / "review-board" / "d"
        write_raw(f7 / "B.1-dispatch-result.yaml", b"results:\n- {capture_id: f7, round: 1, note: \"\xff\xfe\"}\n")
        pf7 = run_cli(workdir / "f7" / "review-board", head=HEAD, fmt="json")
        check(pf7.returncode == 65 and pf7.stdout == "" and "Traceback" not in pf7.stderr,
              "[F7] invalid-UTF-8 file fails closed (exit 65, diagnostic, no traceback)")

        # ------- R6: regressions for the round-2 advisory (codex) findings -------
        NWf = dict(NW)

        # [G1] two byte-identical id-less FAILED rows are TWO attempts (not collapsed)
        # -> trailing failures = 2 (the "N timeouts" are not undercounted).
        g1 = workdir / "g1" / "review-board" / "d"
        rf = {"round": 1, "family": "glm", "role": "peer", "status": "failed", "exit_code": 1,
              "started_at": ts(0), "ended_at": ts(0), **NWf}
        write_results(g1 / "B.1-dispatch-result.yaml", [dict(rf), dict(rf)])
        rep_g1 = json.loads(run_cli(workdir / "g1" / "review-board", head=HEAD, fmt="json").stdout)
        s_g1 = get_seat(rep_g1, "d", "peer", "glm")
        check(rep_g1["summary"]["observations"] == 2 and s_g1 is not None
              and s_g1["consecutive_failures_trailing"] == 2,
              "[G1] two identical id-less failed rows -> 2 observations, trailing=2 (no undercount)")

        # [G2] ordering is by INSTANT, not lexical isoformat: fail @13:30Z then success
        # @09:00-05:00 (=14:00Z) -> [failed, recovered], not [available, failed].
        g2 = workdir / "g2" / "review-board" / "d"
        write_results(g2 / "B.1-dispatch-result.yaml", [
            row("g2.f", 1, "glm", "peer", "failed", exit_code=1, **NWf,
                started_at="2026-07-01T13:30:00Z", ended_at="2026-07-01T13:31:00Z"),
            row("g2.s", 1, "glm", "peer", "completed", **NWf,
                started_at="2026-07-01T09:00:00-05:00", ended_at="2026-07-01T09:05:00-05:00")])
        # row() sets started_at/ended_at from off/dur; override via extra below:
        gg2 = json.loads(run_cli(workdir / "g2" / "review-board", head=HEAD, fmt="json").stdout)
        s_g2 = get_seat(gg2, "d", "peer", "glm")
        check(s_g2 is not None and s_g2["transitions"] == ["failed", "recovered"],
              "[G2] mixed-timezone rows order by instant (13:30Z before 14:00Z) -> [failed, recovered]")

        # [G3a] a successor that starts BEFORE its predecessor fails closed (supersedes
        # direction, not just superseded_by).
        g3a = workdir / "g3a" / "review-board" / "d"
        write_results(g3a / "B.1-dispatch-result.yaml", [
            row("g3a.new", 1, "glm", "peer", "completed", off=0, dur=0, supersedes_capture_ids=["g3a.old"], **NWf),
            row("g3a.old", 1, "glm", "peer", "failed", exit_code=1, off=3600, dur=0, **NWf)])
        p_g3a = run_cli(workdir / "g3a" / "review-board", head=HEAD, fmt="json")
        check(p_g3a.returncode == 65 and p_g3a.stdout == "",
              "[G3a] supersedes-direction: successor before predecessor fails closed")

        # [G3b] a cycle spread across a duplicate snapshot (X carries X->B in one file
        # and A->X in another) is still detected — linkage is UNIONed on collapse.
        g3b = workdir / "g3b" / "review-board" / "d"
        base_g = dict(round=1, family="glm", role="peer", status="completed", exit_code=0,
                      started_at=ts(0), ended_at=ts(0), **NWf)
        write_results(g3b / "f1-B.1-dispatch-result.yaml", [
            dict(base_g, capture_id="gA"),
            dict(base_g, capture_id="gB", superseded_by_capture_id="gA"),
            dict(base_g, capture_id="gX", superseded_by_capture_id="gB")])
        write_results(g3b / "f2-B.1-dispatch-result.yaml", [
            dict(base_g, capture_id="gX", supersedes_capture_ids=["gA"])])
        p_g3b = run_cli(workdir / "g3b" / "review-board", head=HEAD, fmt="json")
        check(p_g3b.returncode == 65 and p_g3b.stdout == "",
              "[G3b] cycle hidden across a duplicate snapshot is caught (linkage unioned on collapse)")

        # [G4a] int vs str dict key must NOT collapse in the conflict signature.
        g4a = workdir / "g4a" / "review-board" / "d"
        write_raw(g4a / "B.1-dispatch-result.yaml",
                  "results:\n"
                  "- {capture_id: g4, round: 1, family: glm, role: peer, status: completed, exit_code: 0,"
                  " started_at: '2026-07-01T00:00:00Z', ended_at: '2026-07-01T00:01:00Z', opaque: {1: x}}\n"
                  "- {capture_id: g4, round: 1, family: glm, role: peer, status: completed, exit_code: 0,"
                  " started_at: '2026-07-01T00:00:00Z', ended_at: '2026-07-01T00:01:00Z', opaque: {'1': x}}\n")
        p_g4a = run_cli(workdir / "g4a" / "review-board", head=HEAD, fmt="json")
        check(p_g4a.returncode == 65 and p_g4a.stdout == "",
              "[G4a] int dict key {1:x} vs str key {'1':x} is a conflict (not collapsed)")

        # [G4b] a set-valued field yields DETERMINISTIC output across PYTHONHASHSEED.
        g4b = workdir / "g4b" / "review-board" / "d"
        write_raw(g4b / "B.1-dispatch-result.yaml",
                  "results:\n"
                  "- {capture_id: g4b, round: 1, family: glm, role: peer, status: completed, exit_code: 0,"
                  " started_at: '2026-07-01T00:00:00Z', ended_at: '2026-07-01T00:01:00Z',"
                  " tags: !!set {alpha: null, beta: null, gamma: null, delta: null}}\n")

        def run_seed(seed):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            return subprocess.run(["python3", str(SCRIPT), "--root", str(g4b.parent), "--format", "json"],
                                  capture_output=True, text=True, check=False, env=env)
        o0, o1 = run_seed("0"), run_seed("1")
        check(o0.returncode == 0 and o1.returncode == 0 and o0.stdout == o1.stdout,
              "[G4b] set-valued field -> byte-identical output across PYTHONHASHSEED (deterministic signature)")

        # [G5a] round: null (present-but-null) fails closed.
        g5a = workdir / "g5a" / "review-board" / "d"
        write_raw(g5a / "B.1-dispatch-result.yaml",
                  "results:\n- {capture_id: g5a, round: null, family: glm, role: peer, status: completed,"
                  " exit_code: 0, started_at: '2026-07-01T00:00:00Z', ended_at: '2026-07-01T00:01:00Z'}\n")
        p_g5a = run_cli(workdir / "g5a" / "review-board", head=HEAD, fmt="json")
        check(p_g5a.returncode == 65 and p_g5a.stdout == "",
              "[G5a] round: null (present-but-null) fails closed")

        # [G5b] duplicate YAML keys fail closed (not silently last-wins).
        g5b = workdir / "g5b" / "review-board" / "d"
        write_raw(g5b / "B.1-dispatch-result.yaml",
                  "results:\n- capture_id: g5b\n  round: 1\n  family: glm\n  role: peer\n"
                  "  status: failed\n  status: completed\n  exit_code: 0\n"
                  "  started_at: '2026-07-01T00:00:00Z'\n  ended_at: '2026-07-01T00:01:00Z'\n")
        p_g5b = run_cli(workdir / "g5b" / "review-board", head=HEAD, fmt="json")
        check(p_g5b.returncode == 65 and p_g5b.stdout == "",
              "[G5b] duplicate YAML keys (status twice) fail closed")

        # [G6] blockage reflects the FINAL observation: success -> declared-block failure
        # -> undeclared failure => observed-failures (NOT declared).
        g6 = workdir / "g6" / "review-board" / "d"
        write_results(g6 / "B.1-dispatch-result.yaml", [
            row("g6.ok", 1, "glm", "peer", "completed", off=0, **NWf),
            row("g6.blk", 2, "glm", "peer", "failed", exit_code=1, off=100,
                provider_limited_fallback=True, **NWf),
            row("g6.fail", 3, "glm", "peer", "failed", exit_code=1, off=200, **NWf)])
        s_g6 = get_seat(json.loads(run_cli(workdir / "g6" / "review-board", head=HEAD, fmt="json").stdout), "d", "peer", "glm")
        check(s_g6 is not None and s_g6["blockage"] == "observed-failures",
              "[G6] blockage from the final observation: undeclared-final trailing -> observed-failures")

        # [G7] contradictory reviewed-target aliases fail closed.
        g7 = workdir / "g7" / "review-board" / "d"
        write_results(g7 / "B.1-dispatch-result.yaml", [
            row("g7", 1, "glm", "peer", "completed", off=0, reviewed_target_sha=HEAD, target_sha=OLD, **NWf)])
        p_g7 = run_cli(workdir / "g7" / "review-board", head=HEAD, fmt="json")
        check(p_g7.returncode == 65 and p_g7.stdout == "",
              "[G7] contradictory reviewed-target aliases fail closed")

        # [G8] `model_used` is NOT a model-identity fallback: a model_used-only failure
        # and a model-less success are ONE unknown-model seat that recovers.
        g8 = workdir / "g8" / "review-board" / "d"
        g8base = dict(execution_provider="gemini", execution_cli="gemini",
                      serving_provider="gemini", wire_protocol="gemini-native")
        write_results(g8 / "B.1-dispatch-result.yaml", [
            row("g8.f", 1, "gemini", "verifier", "failed", exit_code=1, off=0, model_used="m", **g8base),
            row("g8.s", 2, "gemini", "verifier", "completed", off=100, **g8base)])
        rep_g8 = json.loads(run_cli(workdir / "g8" / "review-board", head=HEAD, fmt="json").stdout)
        check(rep_g8["summary"]["seats"] == 1 and rep_g8["seats"][0]["seat_key"]["model_id"] == "unknown"
              and rep_g8["seats"][0]["transitions"] == ["failed", "recovered"],
              "[G8] model_used is not an identity fallback -> one unknown-model seat recovers")

        # ---- [13] empty root -> stable no-data report, exit 0; [14] usage errors exit 64 ----
        empty = workdir / "empty" / "review-board"
        empty.mkdir(parents=True)
        p_empty = run_cli(empty, head=HEAD, fmt="json")
        rep_empty = json.loads(p_empty.stdout)
        check(p_empty.returncode == 0 and rep_empty["seats"] == [] and rep_empty["summary"]["files_scanned"] == 0,
              "[13] empty root -> no-data report, exit 0")
        bad = subprocess.run(["bash", str(LLM_DEV), "provider-fallback-state", "--nonsense"],
                             capture_output=True, text=True, check=False)
        check(bad.returncode == 64, f"[14] unknown flag exits 64 (got {bad.returncode})")

        # ---- [12b] positive control: reviewed target == HEAD -> match (still advisory) ----
        cov = workdir / "cover" / "review-board"
        write_results(cov / "cov" / "D.5-dispatch-result.yaml", [
            row("cov.ok", 1, "codex", "verifier", "completed", off=10, reviewed_target_sha=HEAD,
                artifact_path="review-board/cover/x.md", artifact_sha256="sha256:cov-ok", **CDX)])
        rep_cov = json.loads(run_cli(cov, head=HEAD, fmt="json").stdout)
        cov_seat = get_seat(rep_cov, "cov", "verifier", "codex")
        check(cov_seat is not None and cov_seat["last_good"]["covers_head"] == "target-matches-head",
              "[12b] a last-good whose reviewed target == HEAD reports target-matches-head")
        check("certified" not in run_cli(cov, head=HEAD, fmt="json").stdout.lower(),
              "[12b] the report never emits the word 'certified'")

        # ---- [8] fail-closed on contradictory/malformed/ambiguous input ----
        def fc_root(name, files_map):
            rootd = workdir / name / "review-board"
            for rel, rows in files_map.items():
                d = rootd / rel
                d.parent.mkdir(parents=True, exist_ok=True)
                d.write_text(yaml.safe_dump({"results": rows}, sort_keys=False), encoding="utf-8")
            return rootd

        fc = {
            "nonint-round": {"probe/B.1-dispatch-result.yaml": [row("x", "two", "glm", "peer", "completed", off=0)]},
            "reversed-ts": {"probe/B.1-dispatch-result.yaml": [row("x", 1, "glm", "peer", "completed", off=100, dur=-50)]},
            "ambiguous-phase": {"probe/B.1-and-D.2-dispatch-result.yaml": [row("x", 1, "glm", "peer", "completed", off=0)]},
            "dangling-supersession": {"probe/B.1-dispatch-result.yaml": [
                row("x", 1, "glm", "peer", "completed", off=0, superseded_by_capture_id="ghost")]},
        }
        for name, fm in fc.items():
            p = run_cli(fc_root(name, fm), head=HEAD, fmt="json")
            check(p.returncode == 65 and p.stdout == "",
                  f"[8] fail-closed on {name}: exit 65, nothing written (got rc={p.returncode}, {len(p.stdout)}b)")
        # non-mapping row + no results[] list
        nm = workdir / "nonmap" / "review-board" / "probe"
        nm.mkdir(parents=True)
        (nm / "B.1-dispatch-result.yaml").write_text("results:\n- just-a-string\n", encoding="utf-8")
        check(run_cli(workdir / "nonmap" / "review-board").returncode == 65, "[8] fail-closed on non-mapping row")

        # ---- [CY] multi-node supersession cycle fails closed ----
        cyc = fc_root("cycle", {"probe/B.1-dispatch-result.yaml": [
            row("cy.x", 1, "glm", "peer", "completed", off=0, superseded_by_capture_id="cy.y", **NW),
            row("cy.y", 1, "glm", "peer", "completed", off=0, superseded_by_capture_id="cy.z", **NW),
            row("cy.z", 1, "glm", "peer", "completed", off=0, superseded_by_capture_id="cy.x", **NW),
        ]})
        p_cy = run_cli(cyc, head=HEAD, fmt="json")
        check(p_cy.returncode == 65 and p_cy.stdout == "",
              "[CY] a multi-node supersession cycle (x->y->z->x) fails closed")

        # ---- [M1] production mutation: collapse per-seat grouping ----
        mut1 = run_mutant(src_text,
                          '_seat_key(obs["deliverable"], obs["role"], obs["family"], obs["route"])',
                          '("collapsed", "collapsed", "collapsed", "u", "u", "u", "u", "u")',
                          rb, head=HEAD)
        real_seats = report["summary"]["seats"]
        mut1_seats = json.loads(mut1.stdout)["summary"]["seats"] if mut1.returncode == 0 else -1
        check(real_seats >= 5 and mut1_seats == 1 and mut1_seats != real_seats,
              f"[M1] collapsing seat grouping is caught: real seats={real_seats}, mutant seats={mut1_seats}")

        # ---- [M2] production mutation: force HEAD-coverage true ----
        mut2 = run_mutant(src_text, 'covers = "does-not-cover-head"', 'covers = "target-matches-head"', rb, head=HEAD)
        mut2_died = get_seat(json.loads(mut2.stdout), "died", "verifier", "gemini") if mut2.returncode == 0 else None
        check(died["last_good"]["covers_head"] == "does-not-cover-head"
              and mut2_died is not None and mut2_died["last_good"]["covers_head"] == "target-matches-head",
              "[M2] forcing HEAD-coverage true is caught (real=does-not-cover-head, mutant=target-matches-head)")

        # ---- [M3] production mutation: disable identity-conflict fail-closed ----
        mut3 = run_mutant(src_text, 'if len(entry["sigs"]) > 1:', "if False:", conf, head=HEAD)
        check(p_conf.returncode == 65 and mut3.returncode == 0,
              f"[M3] disabling identity-conflict fail-closed is caught (real rc={p_conf.returncode}, mutant rc={mut3.returncode})")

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
