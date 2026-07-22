#!/usr/bin/env python3
"""I129 (issue #129): opt-in capture-hygiene round-trip + verifier-rejection fixture.

Deterministic and network-free. Drives the REAL production entry points:

  * scripts/_lib/capture_hygiene.py  — finalize / load / validate (write-side
    determinism, boundaries, counts, gzip, binary, zip-bomb, malformed);
  * scripts/dispatch-family-review.sh — real dispatch producer path with a
    synthetic first-party `claude` CLI, exercising default-off byte-equality,
    the --gzip-threshold / --max-capture-bytes flags, exit-64 validation, and
    result/receipt binding of the FINAL committed bytes;
  * scripts/verify-lifecycle.sh — accepts a hygienized bundle and REJECTS
    tampered committed bytes, tampered counts/flags/mode/marker/extension,
    missing metadata, and a legacy bundle still validates unchanged;
  * scripts/_lib/route_redaction.scan_text_for_secrets — the redaction scan
    still examines the logical retained content (gunzipped), and the omitted
    middle is, by design, absent.

Non-vacuity: production-mutation controls copy the REAL capture_hygiene.py,
apply a one-line mutation (asserting the anchor exists first — guards production
drift), and prove the fixture's own PASS assertions FLIP to FAIL on the mutant
(hashing-before-finalization, and metadata dropped from the receipt).

Exit convention for scripts/verify-all.sh: 0 = pass, 2 = honest skip
(python3/pyyaml unavailable), any other = failure.
"""

from __future__ import annotations

import gzip as _gzip
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:
    print("i129-capture-fixture: SKIP (pyyaml missing)")
    sys.exit(2)

from _fixture_lib import bundle_root, run_expect, sha256_file  # noqa: E402

ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib"
DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
VLIFE = ROOT / "scripts" / "verify-lifecycle.sh"
CH_SRC = LIB / "capture_hygiene.py"

sys.path.insert(0, str(LIB))
import capture_hygiene as ch  # noqa: E402
import route_redaction  # noqa: E402

scan_text_for_secrets = route_redaction.scan_text_for_secrets

FAILURES: list[str] = []


def ck(cond, label):
    print(("  PASS " if cond else "  FAIL ") + label)
    if not cond:
        FAILURES.append(label)
    return bool(cond)


# --------------------------------------------------------------------------- #
# run_mutant: copy the REAL production module, apply one-line mutations
# (anchor-guarded for non-vacuity), import the mutant fresh.
# --------------------------------------------------------------------------- #
_MUTANT_SEQ = [0]


def load_mutant(workdir, mutations):
    src = CH_SRC.read_text(encoding="utf-8")
    for old, new in mutations:
        if old not in src:
            raise AssertionError(f"production drift? mutation anchor absent: {old!r}")
        src = src.replace(old, new, 1)
    _MUTANT_SEQ[0] += 1
    modname = f"capture_hygiene_mutant_{_MUTANT_SEQ[0]}"
    mpath = Path(workdir) / f"{modname}.py"
    mpath.write_text(src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(modname, mpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------------------- #
# Section A — capture_hygiene module API (write-side + read-back).
# --------------------------------------------------------------------------- #
def section_module(work: Path):
    print("--- [module] capture_hygiene write-side + read-back ---")

    def finalize(data, cap, thr, name):
        p = work / name
        p.write_bytes(data)
        return ch.finalize_capture(str(p), max_capture_bytes=cap, gzip_threshold=thr)

    ck(ch.MARKER_LEN == len(ch.build_marker(1, 2, 3, 4, "a" * 64)), "[marker] MARKER_LEN is a constant")

    # C1 default-off byte-equality (module).
    d = b"chatter line\n" * 40
    r = finalize(d, None, None, "a1.raw.txt")
    ck(Path(r["committed_path"]).read_bytes() == d and r["hygiene"]["truncated"] is False
       and r["hygiene"]["compression"] == "none", "[C1] default-off preserves bytes + none/false")
    ck(r["committed_sha256"] == ch.sha256_prefixed(d), "[C1] default-off hash binds committed bytes")

    # C2 below-cap unchanged.
    r = finalize(d, 100000, None, "a2.raw.txt")
    ck(Path(r["committed_path"]).read_bytes() == d and not r["hygiene"]["truncated"], "[C2] below-cap unchanged")

    # C3 exact-cap boundary.
    cap = 600
    r = finalize(b"Z" * cap, cap, None, "a3.raw.txt")
    ck(not r["hygiene"]["truncated"] and r["hygiene"]["final_uncompressed_bytes"] == cap, "[C3] exact-cap not truncated")

    # C4 cap+1 boundary.
    big = b"A" * 400 + b"m" * 400 + b"B" * 400
    r = finalize(big, cap, None, "a4.raw.txt")
    h = r["hygiene"]
    out = Path(r["committed_path"]).read_bytes()
    ck(h["truncated"] and len(out) == cap and h["final_uncompressed_bytes"] == cap, "[C4] cap+1 truncated to exactly cap")

    # C4/marker correctness + counts.
    ck(h["retained_bytes"] == h["head_bytes"] + h["tail_bytes"]
       and h["omitted_bytes"] == h["original_bytes"] - h["retained_bytes"]
       and out[:h["head_bytes"]] == big[:h["head_bytes"]]
       and out[-h["tail_bytes"]:] == big[len(big) - h["tail_bytes"]:]
       and out[h["head_bytes"]:h["head_bytes"] + len(h["marker"].encode())] == h["marker"].encode(),
       "[C4] head/tail/marker/counts correct")

    # C5 truncation-only determinism (repeat → identical).
    r2 = finalize(big, cap, None, "a4b.raw.txt")
    ck(Path(r["committed_path"]).read_bytes() == Path(r2["committed_path"]).read_bytes()
       and r["committed_sha256"] == r2["committed_sha256"], "[C5] truncation deterministic across runs")

    # C6 compression-only deterministic golden hash + canonical header.
    payload = bytes(range(256)) * 200
    g1 = ch.gzip_bytes(payload)
    g2 = ch.gzip_bytes(payload)
    ck(g1 == g2, "[C6] gzip byte-identical across calls")
    ck(g1[:4] == b"\x1f\x8b\x08\x00" and g1[4:8] == b"\x00\x00\x00\x00" and g1[9] == 0xFF and (g1[3] & 0x08) == 0,
       "[C6] gzip header canonical (mtime=0, OS=0xff, no FNAME)")
    ck(_gzip.decompress(g1) == payload, "[C6] gzip round-trips")
    rc = finalize(payload, None, 100, "a6.raw.txt")
    ck(rc["committed_path"].endswith(".gz") and rc["hygiene"]["compression"] == "gzip"
       and not (work / "a6.raw.txt").exists(), "[C6] compression-only: .gz committed, raw superseded")

    # gzip threshold is STRICT (>).
    ck(finalize(b"y" * 100, None, 100, "a6b.raw.txt")["hygiene"]["compression"] == "none", "[C6] ==threshold not compressed")
    ck(finalize(b"y" * 101, None, 100, "a6c.raw.txt")["hygiene"]["compression"] == "gzip", "[C6] >threshold compressed")

    # C7 truncation followed by compression.
    r = finalize(big, cap, 50, "a7.raw.txt")
    dec = _gzip.decompress(Path(r["committed_path"]).read_bytes())
    ck(r["hygiene"]["truncated"] and r["hygiene"]["compression"] == "gzip"
       and len(dec) == cap and r["hygiene"]["marker"].encode() in dec, "[C7] truncation-then-compression consistent")

    # C8 transcript/stderr independence: finalize each separately, differing policy.
    rt = finalize(b"T" * 5000, None, 100, "a8.raw.txt")          # gzip
    re_ = finalize(b"E" * 50, None, 100, "a8.stderr.txt")        # not gzip (below threshold)
    ck(rt["hygiene"]["compression"] == "gzip" and re_["hygiene"]["compression"] == "none",
       "[C8] transcript and stderr hygienized independently")

    # C9 invalid-UTF-8 / binary determinism.
    binv = bytes([0, 1, 2, 255, 254, 0x80, 0x81]) * 300
    b1 = finalize(binv, 500, 50, "a9a.raw.txt")
    b2 = finalize(binv, 500, 50, "a9b.raw.txt")
    ck(Path(b1["committed_path"]).read_bytes() == Path(b2["committed_path"]).read_bytes()
       and b1["committed_sha256"] == b2["committed_sha256"], "[C9] binary/invalid-UTF-8 deterministic")

    # C10 (module) round-trip load + validate clean.
    content, err = ch.load_committed_capture(r["committed_path"], declared_hygiene=r["hygiene"])
    ck(err is None and ch.validate_capture_hygiene(r["hygiene"], r["committed_path"], content) == [],
       "[C10] load + validate clean on a hygienized capture")

    # C13 tampered counts / flags / mode / extension caught by validate.
    def mutate(base, **kw):
        m = dict(base)
        m.update(kw)
        return m
    ck(any("count-inconsistent" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], retained_bytes=r["hygiene"]["retained_bytes"] + 1), r["committed_path"], content)),
       "[C13] tampered retained_bytes rejected")
    ck(any("flag-inconsistent" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], truncated=False), r["committed_path"], content)),
       "[C13] tampered truncated flag rejected")
    ck(any("committed-size-mismatch" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], committed_bytes=r["hygiene"]["committed_bytes"] + 1), r["committed_path"], content)),
       "[C13] tampered committed_bytes rejected")
    _mode_bad, _mode_err = ch.load_committed_capture(r["committed_path"], declared_hygiene=mutate(r["hygiene"], compression="none"))
    ck(_mode_err is not None and "mode-extension-mismatch" in _mode_err, "[C13] declared compression=none on gzip bytes rejected")
    ck(any("marker" in p or "final-size" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], marker=(r["hygiene"]["marker"] + "X")), r["committed_path"], content)),
       "[C13] tampered marker rejected")
    # [B2] the marker's embedded counts + original_sha256 must be consistent with
    # the metadata: forge original_sha256 so the reconstructed marker differs.
    ck(any("marker-inconsistent" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], original_sha256="sha256:" + "b" * 64), r["committed_path"], content)),
       "[B2] forged marker (reconstruction mismatch) rejected")
    ck(any("marker-unverifiable" in p for p in ch.validate_capture_hygiene({k: v for k, v in r["hygiene"].items() if k != "original_sha256"}, r["committed_path"], content)),
       "[B2] truncated block without original_sha256 rejected")
    # [N2] negative byte count rejected (defense-in-depth beyond schema minimum:0).
    ck(any("negative-count" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], omitted_bytes=-1), r["committed_path"], content)),
       "[N2] negative byte count rejected")

    # [D.2-B] a negative declared final_uncompressed_bytes must NOT drive an
    # unlimited (max_length=0) or negative (ValueError) decompress — the bound
    # guard ignores it and falls back to the absolute ceiling; no crash, no OOM.
    neg_gz = work / "neg.raw.txt.gz"
    neg_gz.write_bytes(ch.gzip_bytes(b"x" * 5000))
    d2_ok = True
    for nf in (-1, -2, -999999999999):
        c_neg, e_neg = ch.load_committed_capture(str(neg_gz), declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": nf})
        d2_ok = d2_ok and (e_neg is None and c_neg == b"x" * 5000)
    ck(d2_ok, "[D.2-B] negative final_uncompressed_bytes: no unlimited decompress / no ValueError crash")

    # [D.2-N] a complete capture that merely QUOTES a well-formed marker is NOT
    # flagged as truncated (no false positive), while a genuinely truncated
    # artifact (marker at its own head offset, lengths consistent) IS detected.
    quoted = (b"complete capture that quotes a marker: "
              + ch.build_marker(10, 10, 5, 100, "a" * 64)
              + b" ...and keeps going with much more real content so it is NOT structurally truncated.")
    ck(ch.content_has_truncation_marker(quoted) is False,
       "[D.2-N] quoted marker in a complete capture is NOT flagged (no false positive)")
    gen = finalize(b"H" * 400 + b"m" * 400 + b"T" * 400, 600, None, "genmark.raw.txt")
    ck(ch.content_has_truncation_marker(Path(gen["committed_path"]).read_bytes()) is True,
       "[D.2-N] a genuine truncated artifact IS detected")

    # C18 malformed / trailing / zip-bomb.
    bomb = ch.gzip_bytes(b"\x00" * (40 * 1024 * 1024))
    (work / "bomb.raw.txt.gz").write_bytes(bomb)
    _c, _e = ch.load_committed_capture(str(work / "bomb.raw.txt.gz"),
                                       declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": 1024})
    ck(_c is None and "overrun" in (_e or ""), "[C18] zip-bomb aborts (decompress-overrun, no OOM)")
    (work / "mal.raw.txt.gz").write_bytes(b"\x1f\x8b" + b"not a gzip stream")
    _c, _e = ch.load_committed_capture(str(work / "mal.raw.txt.gz"),
                                       declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": 1024})
    ck(_c is None and "malformed" in (_e or ""), "[C18] malformed gzip rejected")
    (work / "trail.raw.txt.gz").write_bytes(ch.gzip_bytes(b"hi") + b"EXTRA")
    _c, _e = ch.load_committed_capture(str(work / "trail.raw.txt.gz"),
                                       declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": 1024})
    ck(_c is None and "trailing" in (_e or ""), "[C18] trailing-bytes-after-member rejected")

    # C17 (module) finalization failure fails closed: no temp left, original intact.
    ro = work / "ro"
    ro.mkdir()
    src = ro / "cap.raw.txt"
    src.write_bytes(b"payload" * 1000)
    before = src.read_bytes()
    os.chmod(ro, 0o500)  # read+execute only: atomic write into ro must fail
    raised = False
    try:
        ch.finalize_capture(str(src), max_capture_bytes=None, gzip_threshold=10)
    except ch.CaptureHygieneError:
        raised = True
    except PermissionError:
        raised = True
    os.chmod(ro, 0o700)
    leftover = [p.name for p in ro.iterdir() if p.name != "cap.raw.txt"]
    ck(raised and src.read_bytes() == before and not leftover,
       "[C17] finalize failure fails closed (original intact, no temp)")


# --------------------------------------------------------------------------- #
# Section D — redaction still scans logical retained content (real scanner).
# --------------------------------------------------------------------------- #
def section_redaction(work: Path):
    print("--- [redaction] retained content scanned; omitted middle absent ---")
    head_secret = "AKIAIOSFODNN7EXAMPLE"          # AWS-style key, in the retained HEAD
    middle_secret = "ZZOMITTEDSECRETZZ0123456789"  # only in the OMITTED middle
    # Equal-size head/tail regions of exactly S bytes each, so a cap of
    # 2*S + MARKER_LEN retains precisely head+tail (deterministic split gives
    # head_len == tail_len == S) and omits the entire middle — no middle bytes
    # bleed into the retained tail.
    S = 256
    head = ("HEAD " + head_secret + " ").encode("ascii").ljust(S, b"H")[:S]
    tail = b"TAIL trailing chatter region ".ljust(S, b"T")[:S]
    middle = (middle_secret + " ").encode("ascii") * 400
    data = head + middle + tail
    cap = 2 * S + ch.MARKER_LEN
    p = work / "red.raw.txt"
    p.write_bytes(data)
    r = ch.finalize_capture(str(p), max_capture_bytes=cap, gzip_threshold=10)  # truncate + gzip
    text, err = ch.read_capture_for_scan(r["committed_path"], declared_hygiene=r["hygiene"])
    ck(err is None and head_secret in text and middle_secret not in text,
       "[C22] gunzipped retained text has head secret, omitted middle absent")
    probs = scan_text_for_secrets(text, "i129 redaction control")
    ck(len(probs) > 0, "[C22] real redaction scanner flags the retained secret through gunzip")


# --------------------------------------------------------------------------- #
# Section B/C — real dispatch producer path + verify-lifecycle round-trip.
# --------------------------------------------------------------------------- #
DELIVERABLE_ID = "i129cap"
DISPATCH_ID = "i129cap-B.1-peer"

CLAUDE_STUB = """#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "claude fake 1.0"; exit 0 ;;
  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
# Deterministic, sizeable stdout chatter (the raw transcript) + stderr.
i=1
while [ "$i" -le 500 ]; do
  printf 'LINE%04d verdict chatter payload for the raw transcript capture\\n' "$i"
  i=$((i+1))
done
i=1
while [ "$i" -le 80 ]; do
  printf 'STDERR%04d diagnostic chatter line\\n' "$i" 1>&2
  i=$((i+1))
done
cat > "$FIXTURE_ARTIFACT_ABS" <<'ART'
---
phase: B.1
role: peer
family: claude
deliverable_id: i129cap
status: completed
evidence_labels_used:
  - static-inspection
---

# I129 capture-hygiene fixture verdict

## Verdict

Approve
ART
exit 0
"""

DISPATCH_INTENT = """manifest_version: "1.13.0"
authoring_session_family: codex
meta_orchestrator_family: codex
deliverable_author_family: codex
artifact_root: review-board
deliverable_id: i129cap
lifecycle_receipt_inventory_path: review-board/receipts.yaml
dispatches:
  - dispatch_id: i129cap-B.1-peer
    family: claude
    role: peer
    review_mode: phase-b-spec-review
    expected_provider: claude
    expected_cli: claude
    expected_model: auto
    expected_artifact: review-board/artifacts/i129cap-B.1-peer.md
    prompt_path: review-board/.prompts/p.md
    evidence_cap: static-inspection
    dispatch_method: external-cli
    status: pending
"""

LIFECYCLE_MANIFEST = """manifest_version: "1.8.0"
id: i129cap
slug: i129-capture-fixture
summary: "I129 capture-hygiene producer round-trip; single B.1 peer receipt appended by a synthetic first-party --test-mode dispatch with capture hygiene enabled."
owners: ["Jonathan Oh"]
scope:
  allowed_paths: []
  forbidden_paths: []
  forbidden_symbols: []
  cardinality_assertions: []
artifacts:
  spec: i129-lifecycle-manifest.yaml
lifecycle_receipt_inventory_path: review-board/receipts.yaml
model_assignments:
  - phase: A
    assignments:
      codex: spec-author
  - phase: B.1
    assignments:
      claude: peer
fallback_evidence_mode: provider_limited_fallback
provider_limited_review_exception:
  scope: "B.1 peer role (single first-party fixture slot)"
  strict_p3_roles_unsatisfied: [peer]
  fallback_roles_used: [peer]
  evidence_type: framework_fallback_evidence
  strict_p3_certified: false
  authorization_ref: "synthetic fixture authorization: not real authorization"
  caveat_text: "Strict P3 is not certified for this fixture; provider-limited fallback is warning-only."
watch_item: "capture hygiene is opt-in and additive; it never upgrades evidence or certification."
gate_prerequisites: []
branch_map: { default: main }
"""


def build_repo(repo: Path) -> Path:
    (repo / "review-board" / ".prompts").mkdir(parents=True, exist_ok=True)
    (repo / "review-board" / "artifacts").mkdir(parents=True, exist_ok=True)
    (repo / "bin").mkdir(parents=True, exist_ok=True)
    (repo / "review-board" / ".prompts" / "p.md").write_text("Review please.\n", encoding="utf-8")
    stub = repo / "bin" / "claude"
    stub.write_text(CLAUDE_STUB, encoding="utf-8")
    stub.chmod(0o755)
    (repo / "review-board" / "i129-dispatch-intent.yaml").write_text(DISPATCH_INTENT, encoding="utf-8")
    (repo / "i129-lifecycle-manifest.yaml").write_text(LIFECYCLE_MANIFEST, encoding="utf-8")
    return repo / "review-board" / "artifacts" / "i129cap-B.1-peer.md"


def run_producer(repo: Path, artifact_abs: Path, extra_flags):
    env = {**os.environ, "FIXTURE_ARTIFACT_ABS": str(artifact_abs)}
    cmd = [
        "bash", str(DISPATCH),
        "--family", "claude", "--lens", "peer", "--phase", "B.1", "--round", "1",
        "--template-id", "04-review-lens", "--template-version", "1.0.0",
        "--prompt-file", str(repo / "review-board" / ".prompts" / "p.md"),
        "--model", "auto",
        "--dispatch-id", DISPATCH_ID,
        "--artifact-path", "review-board/artifacts/i129cap-B.1-peer.md",
        "--intent-file", str(repo / "review-board" / "i129-dispatch-intent.yaml"),
        "--result-file", str(repo / "review-board" / "i129-dispatch-result.yaml"),
        "--append-receipt", str(repo / "review-board" / "receipts.yaml"),
        "--artifact-root", "review-board", "--adopter-root", str(repo),
        "--cli-binary", str(repo / "bin" / "claude"), "--test-mode",
        *extra_flags,
    ]
    return subprocess.run(cmd, cwd=str(repo), env=env, capture_output=True, text=True, check=False)


def vlife_cmd(repo: Path):
    return ["bash", str(VLIFE), str(repo / "i129-lifecycle-manifest.yaml"),
            "--mode", "provider-limited-fallback", "--skip-dispatch-verification"]


def only_receipt(repo: Path):
    inv = yaml.safe_load((repo / "review-board" / "receipts.yaml").read_text(encoding="utf-8")) or {}
    receipts = inv.get("receipts") or []
    return receipts[0] if len(receipts) == 1 else None


def section_producer(workdir: Path):
    print("--- [producer] real dispatch-family-review.sh + verify-lifecycle round-trip ---")
    env_fix = {**os.environ, "LLM_DEV_TEST_FIXTURE": "1"}

    # C1 default-off byte-equality (e2e): no hygiene flags → no hygiene fields,
    # transcript is plain, hash binds the stub's stdout.
    off = workdir / "off"
    art_off = build_repo(off)
    p0 = run_producer(off, art_off, [])
    if not ck(p0.returncode == 0, "[C1] default-off dispatch rc=0"):
        print(f"    stderr: {p0.stderr[:400]}")
        return
    r_off = only_receipt(off)
    tpath_off = off / (r_off or {}).get("transcript_or_log_path", "")
    ck(r_off is not None and "capture_hygiene" not in r_off and "transcript_or_log_sha256" not in r_off
       and not str(r_off.get("transcript_or_log_path", "")).endswith(".gz")
       and tpath_off.is_file(),
       "[C1] default-off receipt has no hygiene fields, plain transcript")

    # C6/C10 hygiene ON (gzip): transcript+stderr gzipped, metadata present,
    # verify-lifecycle ACCEPTS.
    on = workdir / "on"
    art_on = build_repo(on)
    p1 = run_producer(on, art_on, ["--gzip-threshold", "200"])
    if not ck(p1.returncode == 0, "[C6/C10] hygiene(gzip) dispatch rc=0"):
        print(f"    stderr: {p1.stderr[:400]}")
        return
    r_on = only_receipt(on)
    hyg = (r_on or {}).get("capture_hygiene") or {}
    tpath = str((r_on or {}).get("transcript_or_log_path", ""))
    ok_shape = (
        r_on is not None
        and tpath.endswith(".gz")
        and (r_on.get("transcript_or_log_sha256") or "")
        and hyg.get("transcript", {}).get("compression") == "gzip"
        and hyg.get("stderr", {}).get("compression") == "gzip"
    )
    ck(ok_shape, "[C6/C10] hygiene receipt: .gz transcript, transcript_or_log_sha256, gzip metadata")
    # committed transcript hash matches the on-disk gzip file (binds final bytes).
    tfile = on / tpath
    declared = str(r_on.get("transcript_or_log_sha256", "")).removeprefix("sha256:")
    ck(tfile.is_file() and declared == sha256_file(tfile), "[C10] transcript_or_log_sha256 binds committed .gz bytes")
    run_expect(vlife_cmd(on), 0, "[C10] verify-lifecycle ACCEPTS the hygienized bundle", FAILURES, env=env_fix)

    # C10/C12 tampered committed gzip bytes → verify-lifecycle FAILS hash-mismatch.
    tamp = workdir / "tamper-bytes"
    shutil.copytree(on, tamp)
    tf = tamp / tpath
    raw = bytearray(tf.read_bytes())
    raw[-1] ^= 0x01
    tf.write_bytes(bytes(raw))
    pr = run_expect(vlife_cmd(tamp), 1, "[C12] tampered committed gzip bytes → verify FAILS", FAILURES, env=env_fix)
    ck("hash-mismatch" in (pr.stdout + pr.stderr), "[C12] failure diagnostic is hash-mismatch")

    # C13 tampered counts in the receipt hygiene block → FAILS capture-hygiene-*.
    tc = workdir / "tamper-counts"
    shutil.copytree(on, tc)
    inv_p = tc / "review-board" / "receipts.yaml"
    inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
    inv["receipts"][0]["capture_hygiene"]["transcript"]["committed_bytes"] += 7
    inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
    pr = run_expect(vlife_cmd(tc), 1, "[C13] tampered committed_bytes in receipt → verify FAILS", FAILURES, env=env_fix)
    ck("capture-hygiene" in (pr.stdout + pr.stderr), "[C13] failure diagnostic is capture-hygiene-*")

    # C13 tampered extension/mode: declare compression none on the .gz row.
    tm = workdir / "tamper-mode"
    shutil.copytree(on, tm)
    inv_p = tm / "review-board" / "receipts.yaml"
    inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
    inv["receipts"][0]["capture_hygiene"]["transcript"]["compression"] = "none"
    inv["receipts"][0]["capture_hygiene"]["transcript"]["extension"] = ".txt"
    inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
    run_expect(vlife_cmd(tm), 1, "[C13] tampered compression mode/extension → verify FAILS", FAILURES, env=env_fix)

    # C19 missing metadata: .gz transcript path but capture_hygiene block removed.
    mm = workdir / "missing-meta"
    shutil.copytree(on, mm)
    inv_p = mm / "review-board" / "receipts.yaml"
    inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
    inv["receipts"][0].pop("capture_hygiene", None)
    inv["receipts"][0].pop("transcript_or_log_sha256", None)
    inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
    pr = run_expect(vlife_cmd(mm), 1, "[C19] .gz path without hygiene metadata/hash → verify FAILS", FAILURES, env=env_fix)
    ck("capture-hygiene-missing-metadata" in (pr.stdout + pr.stderr), "[C19] failure diagnostic is missing-metadata")

    # C11 legacy bundle still validates unchanged (the default-off run above).
    run_expect(vlife_cmd(off), 0, "[C11] legacy (default-off) bundle validates unchanged", FAILURES, env=env_fix)

    # C3/C4 boundary + C7 through the producer (truncation + gzip together).
    tr = workdir / "trunc"
    art_tr = build_repo(tr)
    ptr = run_producer(tr, art_tr, ["--max-capture-bytes", "512", "--gzip-threshold", "50"])
    if ck(ptr.returncode == 0, "[C7] truncation+gzip dispatch rc=0"):
        r_tr = only_receipt(tr)
        tsub = (r_tr or {}).get("capture_hygiene", {}).get("transcript", {})
        ck(tsub.get("truncated") is True and tsub.get("compression") == "gzip"
           and tsub.get("final_uncompressed_bytes") == 512,
           "[C7] producer truncated-to-cap then gzipped; verify accepts")
        run_expect(vlife_cmd(tr), 0, "[C7] verify-lifecycle accepts truncated+gzipped bundle", FAILURES, env=env_fix)

    # B1 truncation-only (non-.gz) capture with the receipt's hygiene metadata
    # dropped: the marker is still in the committed .txt, so verify MUST fail
    # (truncated evidence never silently treated as complete).
    tro = workdir / "trunc-only"
    art_tro = build_repo(tro)
    ptro = run_producer(tro, art_tro, ["--max-capture-bytes", "512"])
    if ck(ptro.returncode == 0, "[B1] truncation-only dispatch rc=0"):
        r_tro = only_receipt(tro)
        tsub = (r_tro or {}).get("capture_hygiene", {}).get("transcript", {})
        ck(tsub.get("truncated") is True and tsub.get("compression") == "none"
           and not str((r_tro or {}).get("transcript_or_log_path", "")).endswith(".gz"),
           "[B1] producer made a truncation-only (.txt) transcript, truncated=true")
        run_expect(vlife_cmd(tro), 0, "[B1] verify accepts the truncation-only bundle", FAILURES, env=env_fix)
        dropm = workdir / "trunc-only-dropped"
        shutil.copytree(tro, dropm)
        inv_p = dropm / "review-board" / "receipts.yaml"
        inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
        inv["receipts"][0].pop("capture_hygiene", None)
        inv["receipts"][0].pop("transcript_or_log_sha256", None)
        inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
        pr = run_expect(vlife_cmd(dropm), 1, "[B1] truncation-only w/ dropped metadata -> verify FAILS", FAILURES, env=env_fix)
        ck("capture-hygiene-undeclared-truncation" in (pr.stdout + pr.stderr), "[B1] failure diagnostic is undeclared-truncation")

    # C16 invalid CLI value exits 64 and creates NO evidence / receipt.
    inv_repo = workdir / "invalid-cli"
    art_iv = build_repo(inv_repo)
    piv = run_producer(inv_repo, art_iv, ["--max-capture-bytes", "0"])
    raw_dir = inv_repo / "review-board" / ".raw"
    result_f = inv_repo / "review-board" / "i129-dispatch-result.yaml"
    receipts_f = inv_repo / "review-board" / "receipts.yaml"
    no_evidence = not result_f.exists() and not receipts_f.exists() and (
        not raw_dir.exists() or not any(raw_dir.iterdir())
    )
    ck(piv.returncode == 64 and no_evidence, "[C16] invalid --max-capture-bytes exits 64, no evidence/receipt created")


# --------------------------------------------------------------------------- #
# Section E — non-vacuous production mutation controls.
# --------------------------------------------------------------------------- #
def section_mutation(workdir: Path):
    print("--- [mutation] non-vacuous production-mutation controls ---")
    data = b"payload chatter " * 500
    src = workdir / "mut.raw.txt"

    # M1 hashing-before-finalization: hash the RAW bytes instead of the committed
    # (gzipped) bytes. The fixture's own "committed_sha256 binds committed bytes"
    # assertion must FLIP to FAIL on the mutant.
    mut1 = load_mutant(workdir, [('"committed_sha256": sha256_prefixed(committed),',
                                  '"committed_sha256": sha256_prefixed(data),')])
    src.write_bytes(data)
    r1 = mut1.finalize_capture(str(src), max_capture_bytes=None, gzip_threshold=50)
    committed_actual = ch.sha256_prefixed(Path(r1["committed_path"]).read_bytes())
    ck(r1["committed_sha256"] != committed_actual,
       "[C20-M1] hashing-before-finalization mutant produces a hash NOT matching committed bytes (caught)")

    # M2 metadata dropped: omit committed_bytes from the emitted hygiene block.
    # validate_capture_hygiene (real) must now flag it — proving the fixture's
    # clean-validate assertion is non-vacuous.
    mut2 = load_mutant(workdir, [('        "committed_bytes": len(committed),\n', "")])
    src2 = workdir / "mut2.raw.txt"
    src2.write_bytes(data)
    r2 = mut2.finalize_capture(str(src2), max_capture_bytes=None, gzip_threshold=50)
    content2, _ = ch.load_committed_capture(r2["committed_path"], declared_hygiene=None)
    probs = ch.validate_capture_hygiene(r2["hygiene"], r2["committed_path"], content2)
    ck("committed_bytes" not in r2["hygiene"] and any("committed-size-mismatch" in p or "committed_bytes" in p for p in probs),
       "[C20-M2] metadata-dropped mutant is caught by validate_capture_hygiene (non-vacuous)")


def main() -> int:
    workdir = Path(tempfile.mkdtemp(prefix="i129-capture-"))
    for name, fn in (("mod", section_module), ("red", section_redaction),
                     ("prod", section_producer), ("mut", section_mutation)):
        sub = workdir / name
        sub.mkdir()
        try:
            fn(sub)
        except Exception as exc:  # noqa: BLE001
            print(f"  FAIL section {name} raised: {exc!r}")
            FAILURES.append(f"section-{name}-exc")
    shutil.rmtree(workdir, ignore_errors=True)

    if FAILURES:
        print(f"i129-capture-fixture: FAIL ({len(FAILURES)} assertion(s): {', '.join(FAILURES)})")
        return 1
    print("i129-capture-fixture: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
