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
# V2-I228 (#228), D.2 board correction: a review dispatch MUST name the
# manifest governing its review-cycle budget. Post-board P1-A: that manifest
# must also be IDENTITY-BOUND — its `id` must equal this dispatch's
# deliverable_id — so this names the per-deliverable manifest under
# examples/cb-gate-manifests/ rather than a manifest shared across fixtures.
CB_GATE_MANIFEST = ROOT / "examples" / "cb-gate-manifests" / "i129cap.yaml"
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
    ck(_mode_err is not None and "extension-mismatch" in _mode_err, "[C13] declared compression=none on a .gz committed path rejected")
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

    # ---- maintainer falsification-review regressions (target 9e53603) ----
    # [P1-2] a same-path finalize (truncation-only) whose os.replace fails must
    # leave the ORIGINAL intact and no temp behind (no pre-unlink data loss).
    p12dir = work / "p1_2_dir"
    p12dir.mkdir()
    p12 = p12dir / "cap.raw.txt"
    p12.write_bytes(b"original payload bytes " * 100)  # > cap => truncation-only, same-path commit
    before = p12.read_bytes()
    _orig_replace = os.replace

    def _boom_replace(*_a, **_k):
        raise OSError("injected os.replace failure")

    os.replace = _boom_replace
    _p12_raised = False
    try:
        ch.finalize_capture(str(p12), max_capture_bytes=512, gzip_threshold=None)
    except (ch.CaptureHygieneError, OSError):
        _p12_raised = True
    finally:
        os.replace = _orig_replace
    _p12_leftover = [q.name for q in p12dir.iterdir() if q.name != "cap.raw.txt"]
    ck(_p12_raised and p12.read_bytes() == before and not _p12_leftover,
       "[P1-2] same-path replace failure leaves original intact + no temp")

    # [P1-3] an EARLIER quoted marker (fully inside the retained head) must not
    # hide the REAL structural marker at its own head offset. cap=1024 => head=382
    # (>= MARKER_LEN 261), so a full quoted marker fits in the head near offset 2
    # while the real truncation marker lands at offset 382. The old first-match
    # code returned False here; finditer must find the later structural match.
    quoted_m = ch.build_marker(3, 3, 3, 33, "e" * 64)
    p13 = finalize(b"XX" + quoted_m + b"Y" * 3000, 1024, None, "p1_3.raw.txt")
    tb = Path(p13["committed_path"]).read_bytes()
    ck(quoted_m in tb and p13["hygiene"]["head_bytes"] >= len(quoted_m),
       "[P1-3] (setup) retained head fully contains an earlier quoted marker")
    ck(ch.content_has_truncation_marker(tb) is True,
       "[P1-3] real structural marker detected past an earlier quoted marker in the head")

    # [P2-1] binary content beginning with the gzip magic, compression=none, must
    # finalize verbatim AND read back (no false mode-extension-mismatch).
    magic_bin = b"\x1f\x8b" + bytes(range(256)) * 4
    rp21 = finalize(magic_bin, None, None, "p2_1.raw.txt")
    ck(Path(rp21["committed_path"]).read_bytes() == magic_bin and rp21["hygiene"]["compression"] == "none", "[P2-1] binary-1f8b finalized verbatim as none")
    _c21, _e21 = ch.load_committed_capture(rp21["committed_path"], declared_hygiene=rp21["hygiene"])
    ck(_e21 is None and _c21 == magic_bin, "[P2-1] binary-1f8b reads back (declared mode honored over magic)")
    ck(ch.validate_capture_hygiene(rp21["hygiene"], rp21["committed_path"], _c21) == [], "[P2-1] binary-1f8b validates clean")

    # [P2-2] the producer must refuse a gzip capture larger than the verifier can
    # read back (final_uncompressed > ABS_MAX). Shrink ABS_MAX to make it testable.
    _orig_absmax = ch.ABS_MAX_DECOMPRESS_BYTES
    ch.ABS_MAX_DECOMPRESS_BYTES = 1000
    p22 = work / "p2_2.raw.txt"
    p22.write_bytes(b"Q" * 5000)  # 5000 > 1000 ceiling; gzip-only
    _p22_raised = False
    try:
        ch.finalize_capture(str(p22), max_capture_bytes=None, gzip_threshold=100)
    except ch.CaptureHygieneError:
        _p22_raised = True
    finally:
        ch.ABS_MAX_DECOMPRESS_BYTES = _orig_absmax
    ck(_p22_raised and p22.read_bytes() == b"Q" * 5000, "[P2-2] producer refuses gzip capture exceeding the verifier ceiling (original intact)")

    # [P2-3] an untruncated capture's original_sha256 must equal sha256(content).
    r23 = finalize(b"untruncated content bytes " * 20, None, None, "p2_3.raw.txt")
    c23 = Path(r23["committed_path"]).read_bytes()
    ck(ch.validate_capture_hygiene(r23["hygiene"], r23["committed_path"], c23) == [], "[P2-3] untruncated original_sha256 clean")
    ck(any("original-sha-mismatch" in p for p in ch.validate_capture_hygiene(mutate(r23["hygiene"], original_sha256="sha256:" + "0" * 64), r23["committed_path"], c23)),
       "[P2-3] forged original_sha256 on an untruncated capture rejected")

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
        "--circuit-breaker-manifest", str(CB_GATE_MANIFEST),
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


def section_repair(work: Path):
    # P1-4: repair-redispatch --freeze-new-captures must stamp the MATCHED NEW
    # result row's capture-hygiene block onto the repaired receipt (it describes
    # the copied new bytes), NOT the OLD receipt's block. Old/new sizes differ.
    print("--- [repair] repair-redispatch stamps the NEW capture's hygiene block (P1-4) ---")
    import hashlib
    # repair-redispatch binds the adopter root to the tree that OWNS its wrapper
    # (via .llm-dev/config.yaml), so make the temp tree a self-contained adopter:
    # copy scripts/ (llm-dev + _lib) in and run THAT wrapper, so path-containment
    # resolves against the temp tree (not this worktree).
    root = (work / "tree").resolve()
    root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "scripts", root / "scripts")
    (root / ".llm-dev").mkdir(exist_ok=True)
    (root / ".llm-dev" / "config.yaml").write_text("version: 1\n", encoding="utf-8")
    llm_dev = root / "scripts" / "llm-dev"
    (root / "review-board" / ".raw").mkdir(parents=True, exist_ok=True)
    (root / "review-board" / ".prompts").mkdir(parents=True, exist_ok=True)

    def sha(b):
        return hashlib.sha256(b).hexdigest()

    def rel(p):
        return str(Path(p).relative_to(root))

    prompt = root / "review-board" / ".prompts" / "p.md"
    prompt.write_bytes(b"prompt body\n")
    artifact = root / "review-board" / "art.md"
    artifact.write_bytes(b"---\nphase: B.1\nrole: peer\nfamily: gemini\ndeliverable_id: repairhyg\nstatus: completed\n---\nApprove\n")

    # NEW capture = gzip of 360 logical bytes (committed size A). OLD receipt will
    # carry a DIFFERENT (3600 / 57) block; the repaired receipt must take NEW.
    new_payload = b"N" * 360
    new_gz = ch.gzip_bytes(new_payload)
    raw_out = root / "review-board" / ".raw" / "new.raw.txt.gz"
    raw_out.write_bytes(new_gz)
    err_payload = b"E" * 120
    err_gz = ch.gzip_bytes(err_payload)
    stderr_f = root / "review-board" / ".raw" / "new.stderr.txt.gz"
    stderr_f.write_bytes(err_gz)

    def entry(orig, comp_bytes, payload):
        return {"truncated": False, "compression": "gzip", "original_bytes": orig,
                "retained_bytes": orig, "omitted_bytes": 0, "head_bytes": orig, "tail_bytes": 0,
                "final_uncompressed_bytes": orig, "committed_bytes": comp_bytes, "extension": ".gz",
                "original_sha256": "sha256:" + sha(payload)}
    new_hygiene = {"policy_version": 1, "transcript": entry(360, len(new_gz), new_payload),
                   "stderr": entry(120, len(err_gz), err_payload)}
    old_hygiene = {"policy_version": 1,
                   "transcript": {"truncated": False, "compression": "gzip", "original_bytes": 3600,
                                  "retained_bytes": 3600, "omitted_bytes": 0, "head_bytes": 3600,
                                  "tail_bytes": 0, "final_uncompressed_bytes": 3600, "committed_bytes": 57,
                                  "extension": ".gz", "original_sha256": "sha256:" + "a" * 64}}

    dispatch_id = "repairhyg-B.1-gemini-peer"
    result = root / "review-board" / "dispatch-result.yaml"
    result.write_text(yaml.safe_dump({"results": [{
        "dispatch_id": dispatch_id, "family": "gemini", "role": "peer", "status": "completed",
        "prompt_path": rel(prompt), "prompt_sha256": "sha256:" + sha(prompt.read_bytes()),
        "raw_output_path": rel(raw_out), "raw_output_hash": "sha256:" + sha(new_gz),
        "stderr_path": rel(stderr_f), "stderr_hash": "sha256:" + sha(err_gz),
        "artifact_path": rel(artifact), "artifact_sha256": "sha256:" + sha(artifact.read_bytes()),
        "capture_hygiene": new_hygiene, "transcript_or_log_sha256": "sha256:" + sha(new_gz),
    }]}, sort_keys=False), encoding="utf-8")

    base = {"deliverable_id": "repairhyg", "phase": "B.1", "role": "peer", "family": "gemini",
            "provider": "gemini", "template_id": "t", "template_version": "1.0.0",
            "prompt_sha256": sha(prompt.read_bytes()), "input_artifact_sha256": sha(prompt.read_bytes()),
            "output_artifact_path": rel(artifact), "output_artifact_sha256": sha(artifact.read_bytes()),
            "transcript_or_log_path": rel(raw_out), "stderr_path": rel(stderr_f), "stderr_sha256": sha(err_gz),
            "started_at": "2026-05-26T00:00:00Z", "ended_at": "2026-05-26T00:00:30Z", "exit_code": 0,
            "strict_p3_candidate": True, "provider_limited_fallback": False,
            "dispatch_intent_path": "review-board/intent.yaml", "dispatch_result_path": rel(result),
            "dispatch_id": dispatch_id}
    old = {**base, "run_id": "repair-old", "round": 1, "capture_hygiene": old_hygiene, "transcript_or_log_sha256": "a" * 64}
    new = {**base, "run_id": "repair-new", "round": 2, "capture_hygiene": new_hygiene, "transcript_or_log_sha256": sha(new_gz)}
    inv = root / "review-board" / "receipts.yaml"
    inv.write_text(yaml.safe_dump({"schema_version": 1, "deliverable_id": "repairhyg", "receipts": [old, new]}, sort_keys=False), encoding="utf-8")
    (root / "review-board" / "intent.yaml").write_text("dispatches: []\n", encoding="utf-8")
    (root / "manifest.yaml").write_text(yaml.safe_dump({"id": "repairhyg", "lifecycle_receipt_inventory_path": "review-board/receipts.yaml"}), encoding="utf-8")

    proc = subprocess.run(
        ["bash", str(llm_dev), "repair-redispatch", "--manifest", str(root / "manifest.yaml"),
         "--old-run-id", "repair-old", "--new-run-id", "repair-new",
         "--reason", "i129 hygiene repair fixture", "--issue-ref", "#129", "--freeze-new-captures"],
        cwd=str(root), capture_output=True, text=True, check=False,
    )
    if not ck(proc.returncode == 0, "[P1-4] repair-redispatch --freeze-new-captures rc=0"):
        print(f"    stderr: {proc.stderr[:500]}")
        return
    inv2 = yaml.safe_load(inv.read_text(encoding="utf-8"))
    new_after = next((r for r in inv2.get("receipts", []) if r.get("run_id") == "repair-new"), None)
    th = (new_after or {}).get("capture_hygiene", {}).get("transcript", {})
    ck(th.get("original_bytes") == 360 and th.get("committed_bytes") == len(new_gz),
       "[P1-4] repaired receipt carries the NEW (360-byte) hygiene block, not the old 3600-byte one")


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

        # [P1-1] KEEP the capture_hygiene block but DROP transcript_or_log_sha256
        # on a truncation-only (plain) receipt: without the committed-content hash
        # the retained bytes could be swapped, so verify MUST fail (block-requires-hash).
        nohash = workdir / "trunc-only-nohash"
        shutil.copytree(tro, nohash)
        inv_p = nohash / "review-board" / "receipts.yaml"
        inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
        inv["receipts"][0].pop("transcript_or_log_sha256", None)  # keep capture_hygiene
        inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
        pr = run_expect(vlife_cmd(nohash), 1, "[P1-1] plain truncation receipt w/ hygiene block but no hash -> verify FAILS", FAILURES, env=env_fix)
        ck("capture-hygiene-block-requires-hash" in (pr.stdout + pr.stderr) or "undeclared-truncation" in (pr.stdout + pr.stderr),
           "[P1-1] failure diagnostic is block-requires-hash (or undeclared-truncation)")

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


# --------------------------------------------------------------------------- #
# Section R2 — second maintainer falsification re-review (PR #248 round 2).
# R2-1 hidden gzip declared none; R2-2 stderr block without a path; R2-3 a
# default-off .txt that coincidentally begins with the 2-byte gzip magic.
# --------------------------------------------------------------------------- #
R2_MAGIC_STUB = r"""#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "claude fake 1.0"; exit 0 ;;
  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
# Plain stdout that COINCIDENTALLY begins with the 2-byte gzip magic (1f 8b)
# but is NOT a gzip member — a binary-ish default-off capture.
printf '\037\213plain-binary-not-a-gzip-member\n'
i=1
while [ "$i" -le 500 ]; do
  printf 'LINE%04d verdict chatter payload for the raw transcript capture\n' "$i"
  i=$((i+1))
done
i=1
while [ "$i" -le 80 ]; do
  printf 'STDERR%04d diagnostic chatter line\n' "$i" 1>&2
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


def section_r2(work: Path):
    print("--- [R2] hidden-gzip-as-none, stderr-coupling, 1f8b default-off (2nd PR re-review) ---")
    env_fix = {**os.environ, "LLM_DEV_TEST_FIXTURE": "1"}

    # ---- R2-1 (module): a COMPLETE gzip member declared compression:none is
    # rejected (its decompressed content would escape the redaction scan); a
    # coincidental 2-byte 1f8b prefix that is NOT a valid member stays allowed.
    secret = "AKIAIOSFODNN7EXAMPLE"
    plaintext = ("HEAD " + secret + " chatter ").encode("ascii") * 8
    gz = ch.gzip_bytes(plaintext)
    hidden = work / "hidden.raw.txt"                 # .txt path, real gzip bytes
    hidden.write_bytes(gz)
    ck(ch.is_complete_gzip_member(str(hidden)) is True,
       "[R2-1] is_complete_gzip_member True for a real gzip member on a .txt path")
    none_block = {"truncated": False, "compression": "none", "original_bytes": len(gz),
                  "retained_bytes": len(gz), "omitted_bytes": 0, "head_bytes": len(gz),
                  "tail_bytes": 0, "final_uncompressed_bytes": len(gz), "committed_bytes": len(gz),
                  "extension": ".txt"}
    _c, err = ch.load_committed_capture(str(hidden), declared_hygiene=none_block,
                                        max_decompressed_bytes=ch.ABS_MAX_DECOMPRESS_BYTES)
    ck(_c is None and err is not None and "mode-mismatch" in err,
       "[R2-1] load_committed_capture rejects a gzip member declared compression:none")
    probs = ch.validate_capture_hygiene(none_block, str(hidden), gz)
    ck(any("mode-mismatch" in p for p in probs),
       "[R2-1] validate_capture_hygiene flags mode-mismatch for gzip-declared-none")
    coincident = work / "coincident.raw.txt"
    coincident.write_bytes(b"\x1f\x8bplain-binary-not-a-gzip-member\n")
    ck(ch.is_complete_gzip_member(str(coincident)) is False,
       "[R2-1] is_complete_gzip_member False for a coincidental 1f8b prefix")
    _c2, e2 = ch.load_committed_capture(str(coincident), declared_hygiene=None,
                                        max_decompressed_bytes=ch.ABS_MAX_DECOMPRESS_BYTES)
    ck(e2 is None and _c2 is not None,
       "[R2-1] coincidental 1f8b prefix loads as plain (binary-safe)")

    # ---- R2-1 (full lifecycle): from a real default-off bundle, replace the
    # committed transcript with a valid gzip member (secret inside) on a .txt
    # path + an internally consistent compression:none block + matching hash.
    # verify-lifecycle must FAIL — the hidden-gzip redaction bypass is closed e2e.
    hg = work / "hidden-gzip"
    art_hg = build_repo(hg)
    p_hg = run_producer(hg, art_hg, [])              # default-off producer
    if ck(p_hg.returncode == 0, "[R2-1] default-off base dispatch rc=0"):
        r = only_receipt(hg)
        tpath = str((r or {}).get("transcript_or_log_path", ""))
        (hg / tpath).write_bytes(gz)                 # committed bytes now a gzip member
        inv_p = hg / "review-board" / "receipts.yaml"
        inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
        inv["receipts"][0]["transcript_or_log_sha256"] = ch.sha256_prefixed(gz)
        inv["receipts"][0]["capture_hygiene"] = {"policy_version": 1, "transcript": none_block}
        inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
        pr = run_expect(vlife_cmd(hg), 1,
                        "[R2-1] hidden gzip declared none through full lifecycle -> verify FAILS",
                        FAILURES, env=env_fix)
        ck("capture-hygiene-undeclared-gzip" in (pr.stdout + pr.stderr)
           or "mode-mismatch" in (pr.stdout + pr.stderr),
           "[R2-1] failure diagnostic is undeclared-gzip / mode-mismatch")

    # ---- R2-2 (full lifecycle): a gzip-on bundle whose receipt keeps
    # capture_hygiene.stderr but drops stderr_path (and zeroes stderr_sha256)
    # must FAIL — the nested stderr block is meaningless without its path
    # (runtime preflight before the optional-path branch).
    se = work / "stderr-coupling"
    art_se = build_repo(se)
    p_se = run_producer(se, art_se, ["--gzip-threshold", "50"])
    if ck(p_se.returncode == 0, "[R2-2] gzip-on base dispatch rc=0"):
        r = only_receipt(se)
        ck(bool((r or {}).get("capture_hygiene", {}).get("stderr")),
           "[R2-2] base receipt carries a capture_hygiene.stderr block")
        run_expect(vlife_cmd(se), 0, "[R2-2] base gzip-on bundle verifies clean", FAILURES, env=env_fix)
        inv_p = se / "review-board" / "receipts.yaml"
        inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
        inv["receipts"][0].pop("stderr_path", None)
        inv["receipts"][0]["stderr_sha256"] = "0" * 64
        inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
        pr = run_expect(vlife_cmd(se), 1,
                        "[R2-2] capture_hygiene.stderr without stderr_path -> verify FAILS",
                        FAILURES, env=env_fix)
        ck("capture-hygiene-stderr-block-requires-path" in (pr.stdout + pr.stderr),
           "[R2-2] failure diagnostic is stderr-block-requires-path")

    # ---- R2-3 (full lifecycle): a DEFAULT-OFF dispatch whose stdout begins with
    # the 2-byte gzip magic but is NOT a gzip member must verify CLEAN — the
    # preliminary gate keys on suffix/declared metadata, not a 2-byte magic sniff
    # (no false capture-hygiene-missing-metadata / -undeclared-gzip).
    mg = work / "magic-default-off"
    art_mg = build_repo(mg)
    (mg / "bin" / "claude").write_text(R2_MAGIC_STUB, encoding="utf-8")
    (mg / "bin" / "claude").chmod(0o755)
    p_mg = run_producer(mg, art_mg, [])              # default-off
    if ck(p_mg.returncode == 0, "[R2-3] default-off 1f8b-prefixed dispatch rc=0"):
        r = only_receipt(mg)
        tpath = str((r or {}).get("transcript_or_log_path", ""))
        tfile = mg / tpath
        first2 = tfile.read_bytes()[:2] if tfile.is_file() else b""
        ck(first2 == b"\x1f\x8b" and "capture_hygiene" not in (r or {})
           and "transcript_or_log_sha256" not in (r or {}),
           "[R2-3] default-off wrote a 1f8b-leading plain .txt, no hygiene fields")
        pr = run_expect(vlife_cmd(mg), 0,
                        "[R2-3] 1f8b-leading default-off transcript -> verify PASSES", FAILURES, env=env_fix)
        ck("capture-hygiene-missing-metadata" not in (pr.stdout + pr.stderr)
           and "capture-hygiene-undeclared-gzip" not in (pr.stdout + pr.stderr),
           "[R2-3] no false capture-hygiene gzip diagnostic on a plain 1f8b .txt")


def main() -> int:
    workdir = Path(tempfile.mkdtemp(prefix="i129-capture-"))
    for name, fn in (("mod", section_module), ("red", section_redaction),
                     ("repair", section_repair), ("prod", section_producer),
                     ("r2", section_r2), ("mut", section_mutation)):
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
