You are the NON-AUTHOR adversarial reviewer (family: gemini, role: alignment) for Board-C phase B.1 of a
self-authored (Claude/Anthropic) framework change. Review ADVERSARIALLY: your job is to
find blocker-grade defects, not to praise. Assume the author is fallible.

Deliverable: opt-in, DEFAULT-OFF "capture hygiene" for raw lifecycle transcript/stderr
captures. Frozen order: raw bytes -> deterministic head/tail truncation (if enabled) ->
deterministic gzip (if enabled) -> atomic commit -> SHA-256 of committed bytes ->
result/receipt append. The SHA must bind the COMMITTED bytes as stored (gzip bytes when
compressed); verification must never hash the decompressed representation.

Scrutinize especially:
1. Default-off byte-for-byte compatibility (no flags => identical bytes/paths/hashes/exit/verification).
2. Determinism of truncation (byte-exact, binary/invalid-UTF-8 safe) and gzip (no mtime/filename/host data; repeated runs byte-identical).
3. The truncation marker + byte counts (head+marker+tail == cap; omitted middle honestly recorded; can the counts/marker be forged past the verifier?).
4. Compression NOT bypassing the redaction/secret scan (bounded gunzip before scan) and the zip-bomb bound.
5. Hash binding: can tampered committed bytes, wrong extension/mode, malformed/trailing gzip, or a .gz path without metadata pass verification?
6. Atomicity / fail-closed ordering (finalization failure => no receipt, no temp artifact, original intact; validation exit 64 BEFORE any evidence creation).
7. Not overloading raw_transcript_sha256 (F36) and excluding verdict-deriving captures (F36 promotion, AGY, Gemini raw_stdout) + output_artifact_path.
8. Schema additivity (no unwarranted schema_version bump; legacy rows still validate) and sibling-writer propagation (repair-redispatch, record-fallback-receipt) not silently dropping metadata.
9. Any way the change alters historical evidence, weakens strict_p3_core, or lets truncated evidence be treated as complete.

Output EXACTLY this structure:
VERDICT: <Approve | Approve with nits | Request changes | Reject>
BLOCKERS: numbered list; each = <file:line or symbol> — <concrete failure scenario: inputs/state -> wrong outcome>. If none, write "none".
NITS: numbered list or "none".
NOTES: brief.

The full spec + implementation diff (target SHA e4c3c75e380cb2a971e5459950d7f0cfadecb5e7) follows.
=====================================================================
# i129-capture — Board-C B.1 ADVISORY adversarial review packet

Target SHA (immutable): e4c3c75e380cb2a971e5459950d7f0cfadecb5e7   Base: 6ae22f17aa1d9a4cebb860f3ee21f841ee4a2f81   PR: #248 (draft)
Deliverable: V2-I129 / issue #129 — opt-in, default-off capture hygiene.

## Spec
```markdown
---
id: i129-capture-spec
type: spec
status: active
source: claude
created: 2026-07-22
---

# i129-capture spec — opt-in capture hygiene (V2-I129 / issue #129, Move 6 slice 5 of 7)

## Problem

In evidence-heavy adopter repos, strict-P3 lifecycle captures (raw worker
transcripts + stderr) accumulate quickly (issue
[#129](https://github.com/ohjonathan/llm-dev-framework/issues/129) cites ~437
files / ~14 MB in one adopter, largest single stderr 2.2 MB). Because receipt
inventories hash-pin each artifact and `verify-lifecycle.sh` re-checks existence
+ SHA-256, adopters **cannot** compress or prune these files after the fact
without breaking mechanical re-verification of certified lifecycles. Retention
is correct; the growth rate is the problem.

## Solution (frozen scope)

Add **opt-in, default-off** capture hygiene on the canonical dispatch/capture
path so a newly produced RAW transcript / stderr capture is **finalized in its
committed form before** the dispatch result and lifecycle receipt row are
written. The recorded SHA-256 then binds the committed bytes **as stored**, and
the verifier validates them as-is.

**Frozen pipeline order (non-negotiable):**

```
raw captured bytes
  → deterministic head/tail truncation (if enabled)
  → deterministic gzip (if enabled)
  → atomic final artifact commit
  → SHA-256 of the committed bytes
  → result / receipt append
```

Orthogonal to issue #214's evidence-relocation RFC: **no** evidence is moved and
**no** retention / pruning / deletion / migration / re-hash of historical
evidence is implemented.

## CLI contract (`scripts/dispatch-family-review.sh`)

- `--max-capture-bytes <positive-int>` — enables deterministic head/tail byte
  truncation to at most `<n>` bytes (including one explicit ASCII marker).
- `--gzip-threshold <positive-int>` — enables deterministic gzip when the
  finalized (post-truncation) uncompressed size is **strictly greater** than
  `<n>`.
- Either flag alone or both together enable capture hygiene; both default unset
  (hygiene off). Repo convention: long `--kebab-case`, space-separated value.
- **Invalid / empty / duplicate / overflowing / unusably-small values fail with
  usage exit 64 BEFORE any provider execution or evidence creation.** "Unusably
  small" means a `--max-capture-bytes` below `MARKER_LEN + 2·64` bytes (the
  marker plus a meaningful head + tail), enforced by the single source of truth
  `scripts/_lib/capture_hygiene.py`.

## Truncation (bytes; binary / invalid-UTF-8 safe)

- Operates on **bytes**, never characters or lines; binary and invalid-UTF-8
  input is deterministic (pure slicing).
- If the captured bytes do not exceed the cap, they are preserved **exactly**
  (`truncated: false`); an exact-cap capture is preserved, `cap + 1` truncates.
- If they exceed the cap, retain a deterministic head + tail separated by one
  unambiguous, fixed-length ASCII marker (`<<<LLM-DEV-CAPTURE-HYGIENE-TRUNCATION-v1
  … >>>` with zero-padded byte counts + the original SHA-256), so the final
  uncompressed artifact — including the marker — is **exactly** the cap.
- The receipt/result metadata truthfully records `original_bytes`,
  `retained_bytes` (head + tail), `omitted_bytes`, `head_bytes`, `tail_bytes`,
  `final_uncompressed_bytes`, and `truncated`.

## Compression (deterministic gzip, after truncation)

- Runs only after truncation. Uses `zlib` with a fixed gzip container
  (`wbits=31` ⇒ `mtime=0`, no FNAME; the OS byte is normalized to `0xff`), so
  identical finalized input + identical policy yields byte-identical gzip output
  and SHA-256 across repeated executions on a fixed zlib build. No current
  timestamp, source filename, or host data enters the header.
- A compressed capture uses an unambiguous `.gz` committed path; the result and
  receipt point at that file. The SHA binds the **gzip bytes as stored**;
  verification never hashes the decompressed representation.
- Records `compression: gzip | none`, `committed_bytes` (stored size), and
  `final_uncompressed_bytes` (the pre-compression finalized size).

## Schema + receipt binding (additive; no schema-version bump)

`manifest/lifecycle-receipt-inventory.schema.yaml` gains, on **receipt items
only**:

- `transcript_or_log_sha256` (optional; `^(sha256:)?[0-9a-f]{64}$`, mirroring
  `stderr_sha256`) — binds the committed transcript bytes for hygienized
  captures. Distinct from `raw_transcript_sha256`, whose F36 promotion-time
  semantics are unchanged and never overloaded.
- `capture_hygiene` — a closed (`additionalProperties: false`) block
  `{policy_version, transcript, stderr}` where each stream is a closed
  `captureHygieneEntry` with the byte counts, `truncated`, `compression`,
  `committed_bytes`, `extension`, and optional `marker` / `original_sha256`.
- A `dependencies` entry `transcript_or_log_sha256 → transcript_or_log_path`
  (the reverse is deliberately NOT declared, so legacy rows carrying the path
  without a hash still validate).

No `schema_version` bump: additive optional receipt fields follow the SC-7
grandfathering precedent (route_resolution_sha256 / coverage_manifest); only new
top-level arrays bump. Legacy inventories validate and verify unchanged.

## Verifier behavior (`verify-lifecycle.sh` + `verify-family-dispatch.sh`)

Extended **additively**, gated on field presence:

- The committed artifact bytes are hashed first (`transcript_or_log_sha256` for
  hygienized transcripts; existing `stderr_sha256` for stderr) — binding the
  bytes as stored (gzip bytes when compressed).
- For gzip captures, a **bounded, zip-bomb-guarded** gunzip (`zlib`
  decompressobj with an output-overrun abort at the declared
  `final_uncompressed_bytes`) feeds only the metadata consistency checks and the
  existing redaction / secret scan. Malformed gzip, trailing bytes after the
  member, decompression beyond the declared bound, missing marker,
  marker/offset mismatch, count/flag/mode/extension inconsistency, a `.gz`
  committed path without the metadata + hash, and hash mismatch are all
  rejected.
- Compression does **not** bypass redaction, path-containment, symlink-escape,
  provenance, dispatch-bundle, or strict-P3 checks; it changes no certification
  rule, evidence tier, family/provider counting, or route trust. The success
  verdict remains `strict_p3_review_complete`, emitted only when all checks pass.
- `output_artifact_path` verdict artifacts are **not** hygiene targets, and
  verdict-DERIVING captures (F36 raw-transcript promotion, AGY transcript
  replay, Gemini `raw_stdout` byte-compare) are excluded from hygiene so their
  existing byte-equality/replay checks keep passing.

## Sibling / repair writers (audited)

- `scripts/llm-dev repair-redispatch --freeze-new-captures` — preserves the
  source capture's compression suffix (a `.gz` source stays `.gz`) and carries
  the `capture_hygiene` block + committed-transcript hash onto the repaired
  receipt/result (bytes are copied verbatim). No silent metadata drop.
- `scripts/llm-dev record-fallback-receipt` — carries the failed row's
  `capture_hygiene` + `transcript_or_log_sha256` forward when present (the
  reused capture path is preserved verbatim). Additive.
- `scripts/append-supplemental-review.sh` — **outside** the dispatch
  capture-producer path: it hash-binds the artifact it is given and
  existence-checks a (possibly `.gz`) transcript path that verify-lifecycle
  treats as opaque for `supplemental_reviews[]` rows; it produces no hygienized
  captures and emits no hygiene metadata. No change required, and no supplemental
  schema change.

## Honest limitation (must never be overstated)

Truncation is a **deliberate, recorded content reduction**. Bytes in the omitted
middle are, by construction, absent from the committed artifact and are
therefore **not** present for the redaction scan. This is recorded truthfully
via `omitted_bytes` and MUST NOT be described as complete evidence, nor treated
as raising the evidentiary value of the capture. The redaction scan still
examines the full logical retained content (head + marker + tail, gunzipped).

## Local self-review posture

Author family = Claude/Anthropic (self-authored), excluded from every countable
certifying seat. This is a full receipt/verifier **Board C** slice; **no** board
has run (external transmission is not authorized by the implementing kickoff),
so strict-P3 certification is **HELD** and none is claimed — the canonical
verifier does not emit `strict_p3_review_complete` for this deliverable's own
lifecycle. The deterministic fixture + this self-review are interim,
non-certifying evidence. See [`review-board/i129-capture/local-self-review.md`](../../review-board/i129-capture/local-self-review.md).
```

## Full implementation diff vs base (6ae22f17aa1d9a4cebb860f3ee21f841ee4a2f81)
```diff
diff --git a/examples/eh12-runner-order-fixture.sh b/examples/eh12-runner-order-fixture.sh
index be8c4f2..9b5aed3 100644
--- a/examples/eh12-runner-order-fixture.sh
+++ b/examples/eh12-runner-order-fixture.sh
@@ -44,7 +44,8 @@ fallback-enum-drift-fixture.py|EH-6
 lib-common-helpers-fixture.py|EH-7
 eh9-first-party-round-trip-fixture.py|EH-9
 i123-dispatch-telemetry-fixture.py|I123
-i124-fb-provider-fallback-state-fixture.py|I124'
+i124-fb-provider-fallback-state-fixture.py|I124
+i129-capture-fixture.py|I129'
 actual_order="$(
   awk '/^python_fixtures=\(/{f=1; next} f && /^\)/{f=0} f' "$VA" \
     | sed -e 's/^[[:space:]]*//' \
@@ -52,7 +53,7 @@ actual_order="$(
     | sed -e 's/^"//' -e 's/".*$//'
 )"
 if [[ "$actual_order" == "$expected_order" ]]; then
-  pass "migrated EH-1/2/5/6/7 + EH-9 + I123 + I124 rows retain exact declared order and labels"
+  pass "migrated EH-1/2/5/6/7 + EH-9 + I123 + I124 + I129 rows retain exact declared order and labels"
 else
   bad "array order/labels drifted; got:"$'\n'"$actual_order"
 fi
diff --git a/examples/i129-capture-fixture.py b/examples/i129-capture-fixture.py
new file mode 100644
index 0000000..a9f2cdc
--- /dev/null
+++ b/examples/i129-capture-fixture.py
@@ -0,0 +1,568 @@
+#!/usr/bin/env python3
+"""I129 (issue #129): opt-in capture-hygiene round-trip + verifier-rejection fixture.
+
+Deterministic and network-free. Drives the REAL production entry points:
+
+  * scripts/_lib/capture_hygiene.py  — finalize / load / validate (write-side
+    determinism, boundaries, counts, gzip, binary, zip-bomb, malformed);
+  * scripts/dispatch-family-review.sh — real dispatch producer path with a
+    synthetic first-party `claude` CLI, exercising default-off byte-equality,
+    the --gzip-threshold / --max-capture-bytes flags, exit-64 validation, and
+    result/receipt binding of the FINAL committed bytes;
+  * scripts/verify-lifecycle.sh — accepts a hygienized bundle and REJECTS
+    tampered committed bytes, tampered counts/flags/mode/marker/extension,
+    missing metadata, and a legacy bundle still validates unchanged;
+  * scripts/_lib/route_redaction.scan_text_for_secrets — the redaction scan
+    still examines the logical retained content (gunzipped), and the omitted
+    middle is, by design, absent.
+
+Non-vacuity: production-mutation controls copy the REAL capture_hygiene.py,
+apply a one-line mutation (asserting the anchor exists first — guards production
+drift), and prove the fixture's own PASS assertions FLIP to FAIL on the mutant
+(hashing-before-finalization, and metadata dropped from the receipt).
+
+Exit convention for scripts/verify-all.sh: 0 = pass, 2 = honest skip
+(python3/pyyaml unavailable), any other = failure.
+"""
+
+from __future__ import annotations
+
+import gzip as _gzip
+import importlib.util
+import os
+import shutil
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+try:
+    import yaml
+except ImportError:
+    print("i129-capture-fixture: SKIP (pyyaml missing)")
+    sys.exit(2)
+
+from _fixture_lib import bundle_root, run_expect, sha256_file  # noqa: E402
+
+ROOT = bundle_root(__file__)
+LIB = ROOT / "scripts" / "_lib"
+DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
+VLIFE = ROOT / "scripts" / "verify-lifecycle.sh"
+CH_SRC = LIB / "capture_hygiene.py"
+
+sys.path.insert(0, str(LIB))
+import capture_hygiene as ch  # noqa: E402
+import route_redaction  # noqa: E402
+
+scan_text_for_secrets = route_redaction.scan_text_for_secrets
+
+FAILURES: list[str] = []
+
+
+def ck(cond, label):
+    print(("  PASS " if cond else "  FAIL ") + label)
+    if not cond:
+        FAILURES.append(label)
+    return bool(cond)
+
+
+# --------------------------------------------------------------------------- #
+# run_mutant: copy the REAL production module, apply one-line mutations
+# (anchor-guarded for non-vacuity), import the mutant fresh.
+# --------------------------------------------------------------------------- #
+_MUTANT_SEQ = [0]
+
+
+def load_mutant(workdir, mutations):
+    src = CH_SRC.read_text(encoding="utf-8")
+    for old, new in mutations:
+        if old not in src:
+            raise AssertionError(f"production drift? mutation anchor absent: {old!r}")
+        src = src.replace(old, new, 1)
+    _MUTANT_SEQ[0] += 1
+    modname = f"capture_hygiene_mutant_{_MUTANT_SEQ[0]}"
+    mpath = Path(workdir) / f"{modname}.py"
+    mpath.write_text(src, encoding="utf-8")
+    spec = importlib.util.spec_from_file_location(modname, mpath)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+# --------------------------------------------------------------------------- #
+# Section A — capture_hygiene module API (write-side + read-back).
+# --------------------------------------------------------------------------- #
+def section_module(work: Path):
+    print("--- [module] capture_hygiene write-side + read-back ---")
+
+    def finalize(data, cap, thr, name):
+        p = work / name
+        p.write_bytes(data)
+        return ch.finalize_capture(str(p), max_capture_bytes=cap, gzip_threshold=thr)
+
+    ck(ch.MARKER_LEN == len(ch.build_marker(1, 2, 3, 4, "a" * 64)), "[marker] MARKER_LEN is a constant")
+
+    # C1 default-off byte-equality (module).
+    d = b"chatter line\n" * 40
+    r = finalize(d, None, None, "a1.raw.txt")
+    ck(Path(r["committed_path"]).read_bytes() == d and r["hygiene"]["truncated"] is False
+       and r["hygiene"]["compression"] == "none", "[C1] default-off preserves bytes + none/false")
+    ck(r["committed_sha256"] == ch.sha256_prefixed(d), "[C1] default-off hash binds committed bytes")
+
+    # C2 below-cap unchanged.
+    r = finalize(d, 100000, None, "a2.raw.txt")
+    ck(Path(r["committed_path"]).read_bytes() == d and not r["hygiene"]["truncated"], "[C2] below-cap unchanged")
+
+    # C3 exact-cap boundary.
+    cap = 600
+    r = finalize(b"Z" * cap, cap, None, "a3.raw.txt")
+    ck(not r["hygiene"]["truncated"] and r["hygiene"]["final_uncompressed_bytes"] == cap, "[C3] exact-cap not truncated")
+
+    # C4 cap+1 boundary.
+    big = b"A" * 400 + b"m" * 400 + b"B" * 400
+    r = finalize(big, cap, None, "a4.raw.txt")
+    h = r["hygiene"]
+    out = Path(r["committed_path"]).read_bytes()
+    ck(h["truncated"] and len(out) == cap and h["final_uncompressed_bytes"] == cap, "[C4] cap+1 truncated to exactly cap")
+
+    # C4/marker correctness + counts.
+    ck(h["retained_bytes"] == h["head_bytes"] + h["tail_bytes"]
+       and h["omitted_bytes"] == h["original_bytes"] - h["retained_bytes"]
+       and out[:h["head_bytes"]] == big[:h["head_bytes"]]
+       and out[-h["tail_bytes"]:] == big[len(big) - h["tail_bytes"]:]
+       and out[h["head_bytes"]:h["head_bytes"] + len(h["marker"].encode())] == h["marker"].encode(),
+       "[C4] head/tail/marker/counts correct")
+
+    # C5 truncation-only determinism (repeat → identical).
+    r2 = finalize(big, cap, None, "a4b.raw.txt")
+    ck(Path(r["committed_path"]).read_bytes() == Path(r2["committed_path"]).read_bytes()
+       and r["committed_sha256"] == r2["committed_sha256"], "[C5] truncation deterministic across runs")
+
+    # C6 compression-only deterministic golden hash + canonical header.
+    payload = bytes(range(256)) * 200
+    g1 = ch.gzip_bytes(payload)
+    g2 = ch.gzip_bytes(payload)
+    ck(g1 == g2, "[C6] gzip byte-identical across calls")
+    ck(g1[:4] == b"\x1f\x8b\x08\x00" and g1[4:8] == b"\x00\x00\x00\x00" and g1[9] == 0xFF and (g1[3] & 0x08) == 0,
+       "[C6] gzip header canonical (mtime=0, OS=0xff, no FNAME)")
+    ck(_gzip.decompress(g1) == payload, "[C6] gzip round-trips")
+    rc = finalize(payload, None, 100, "a6.raw.txt")
+    ck(rc["committed_path"].endswith(".gz") and rc["hygiene"]["compression"] == "gzip"
+       and not (work / "a6.raw.txt").exists(), "[C6] compression-only: .gz committed, raw superseded")
+
+    # gzip threshold is STRICT (>).
+    ck(finalize(b"y" * 100, None, 100, "a6b.raw.txt")["hygiene"]["compression"] == "none", "[C6] ==threshold not compressed")
+    ck(finalize(b"y" * 101, None, 100, "a6c.raw.txt")["hygiene"]["compression"] == "gzip", "[C6] >threshold compressed")
+
+    # C7 truncation followed by compression.
+    r = finalize(big, cap, 50, "a7.raw.txt")
+    dec = _gzip.decompress(Path(r["committed_path"]).read_bytes())
+    ck(r["hygiene"]["truncated"] and r["hygiene"]["compression"] == "gzip"
+       and len(dec) == cap and r["hygiene"]["marker"].encode() in dec, "[C7] truncation-then-compression consistent")
+
+    # C8 transcript/stderr independence: finalize each separately, differing policy.
+    rt = finalize(b"T" * 5000, None, 100, "a8.raw.txt")          # gzip
+    re_ = finalize(b"E" * 50, None, 100, "a8.stderr.txt")        # not gzip (below threshold)
+    ck(rt["hygiene"]["compression"] == "gzip" and re_["hygiene"]["compression"] == "none",
+       "[C8] transcript and stderr hygienized independently")
+
+    # C9 invalid-UTF-8 / binary determinism.
+    binv = bytes([0, 1, 2, 255, 254, 0x80, 0x81]) * 300
+    b1 = finalize(binv, 500, 50, "a9a.raw.txt")
+    b2 = finalize(binv, 500, 50, "a9b.raw.txt")
+    ck(Path(b1["committed_path"]).read_bytes() == Path(b2["committed_path"]).read_bytes()
+       and b1["committed_sha256"] == b2["committed_sha256"], "[C9] binary/invalid-UTF-8 deterministic")
+
+    # C10 (module) round-trip load + validate clean.
+    content, err = ch.load_committed_capture(r["committed_path"], declared_hygiene=r["hygiene"])
+    ck(err is None and ch.validate_capture_hygiene(r["hygiene"], r["committed_path"], content) == [],
+       "[C10] load + validate clean on a hygienized capture")
+
+    # C13 tampered counts / flags / mode / extension caught by validate.
+    def mutate(base, **kw):
+        m = dict(base)
+        m.update(kw)
+        return m
+    ck(any("count-inconsistent" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], retained_bytes=r["hygiene"]["retained_bytes"] + 1), r["committed_path"], content)),
+       "[C13] tampered retained_bytes rejected")
+    ck(any("flag-inconsistent" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], truncated=False), r["committed_path"], content)),
+       "[C13] tampered truncated flag rejected")
+    ck(any("committed-size-mismatch" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], committed_bytes=r["hygiene"]["committed_bytes"] + 1), r["committed_path"], content)),
+       "[C13] tampered committed_bytes rejected")
+    _mode_bad, _mode_err = ch.load_committed_capture(r["committed_path"], declared_hygiene=mutate(r["hygiene"], compression="none"))
+    ck(_mode_err is not None and "mode-extension-mismatch" in _mode_err, "[C13] declared compression=none on gzip bytes rejected")
+    ck(any("marker" in p or "final-size" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], marker=(r["hygiene"]["marker"] + "X")), r["committed_path"], content)),
+       "[C13] tampered marker rejected")
+
+    # C18 malformed / trailing / zip-bomb.
+    bomb = ch.gzip_bytes(b"\x00" * (40 * 1024 * 1024))
+    (work / "bomb.raw.txt.gz").write_bytes(bomb)
+    _c, _e = ch.load_committed_capture(str(work / "bomb.raw.txt.gz"),
+                                       declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": 1024})
+    ck(_c is None and "overrun" in (_e or ""), "[C18] zip-bomb aborts (decompress-overrun, no OOM)")
+    (work / "mal.raw.txt.gz").write_bytes(b"\x1f\x8b" + b"not a gzip stream")
+    _c, _e = ch.load_committed_capture(str(work / "mal.raw.txt.gz"),
+                                       declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": 1024})
+    ck(_c is None and "malformed" in (_e or ""), "[C18] malformed gzip rejected")
+    (work / "trail.raw.txt.gz").write_bytes(ch.gzip_bytes(b"hi") + b"EXTRA")
+    _c, _e = ch.load_committed_capture(str(work / "trail.raw.txt.gz"),
+                                       declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": 1024})
+    ck(_c is None and "trailing" in (_e or ""), "[C18] trailing-bytes-after-member rejected")
+
+    # C17 (module) finalization failure fails closed: no temp left, original intact.
+    ro = work / "ro"
+    ro.mkdir()
+    src = ro / "cap.raw.txt"
+    src.write_bytes(b"payload" * 1000)
+    before = src.read_bytes()
+    os.chmod(ro, 0o500)  # read+execute only: atomic write into ro must fail
+    raised = False
+    try:
+        ch.finalize_capture(str(src), max_capture_bytes=None, gzip_threshold=10)
+    except ch.CaptureHygieneError:
+        raised = True
+    except PermissionError:
+        raised = True
+    os.chmod(ro, 0o700)
+    leftover = [p.name for p in ro.iterdir() if p.name != "cap.raw.txt"]
+    ck(raised and src.read_bytes() == before and not leftover,
+       "[C17] finalize failure fails closed (original intact, no temp)")
+
+
+# --------------------------------------------------------------------------- #
+# Section D — redaction still scans logical retained content (real scanner).
+# --------------------------------------------------------------------------- #
+def section_redaction(work: Path):
+    print("--- [redaction] retained content scanned; omitted middle absent ---")
+    head_secret = "AKIAIOSFODNN7EXAMPLE"          # AWS-style key, in the retained HEAD
+    middle_secret = "ZZOMITTEDSECRETZZ0123456789"  # only in the OMITTED middle
+    # Equal-size head/tail regions of exactly S bytes each, so a cap of
+    # 2*S + MARKER_LEN retains precisely head+tail (deterministic split gives
+    # head_len == tail_len == S) and omits the entire middle — no middle bytes
+    # bleed into the retained tail.
+    S = 256
+    head = ("HEAD " + head_secret + " ").encode("ascii").ljust(S, b"H")[:S]
+    tail = b"TAIL trailing chatter region ".ljust(S, b"T")[:S]
+    middle = (middle_secret + " ").encode("ascii") * 400
+    data = head + middle + tail
+    cap = 2 * S + ch.MARKER_LEN
+    p = work / "red.raw.txt"
+    p.write_bytes(data)
+    r = ch.finalize_capture(str(p), max_capture_bytes=cap, gzip_threshold=10)  # truncate + gzip
+    text, err = ch.read_capture_for_scan(r["committed_path"], declared_hygiene=r["hygiene"])
+    ck(err is None and head_secret in text and middle_secret not in text,
+       "[C22] gunzipped retained text has head secret, omitted middle absent")
+    probs = scan_text_for_secrets(text, "i129 redaction control")
+    ck(len(probs) > 0, "[C22] real redaction scanner flags the retained secret through gunzip")
+
+
+# --------------------------------------------------------------------------- #
+# Section B/C — real dispatch producer path + verify-lifecycle round-trip.
+# --------------------------------------------------------------------------- #
+DELIVERABLE_ID = "i129cap"
+DISPATCH_ID = "i129cap-B.1-peer"
+
+CLAUDE_STUB = """#!/usr/bin/env bash
+case "${1:-}" in
+  --version) echo "claude fake 1.0"; exit 0 ;;
+  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
+esac
+# Deterministic, sizeable stdout chatter (the raw transcript) + stderr.
+i=1
+while [ "$i" -le 500 ]; do
+  printf 'LINE%04d verdict chatter payload for the raw transcript capture\\n' "$i"
+  i=$((i+1))
+done
+i=1
+while [ "$i" -le 80 ]; do
+  printf 'STDERR%04d diagnostic chatter line\\n' "$i" 1>&2
+  i=$((i+1))
+done
+cat > "$FIXTURE_ARTIFACT_ABS" <<'ART'
+---
+phase: B.1
+role: peer
+family: claude
+deliverable_id: i129cap
+status: completed
+evidence_labels_used:
+  - static-inspection
+---
+
+# I129 capture-hygiene fixture verdict
+
+## Verdict
+
+Approve
+ART
+exit 0
+"""
+
+DISPATCH_INTENT = """manifest_version: "1.13.0"
+authoring_session_family: codex
+meta_orchestrator_family: codex
+deliverable_author_family: codex
+artifact_root: review-board
+deliverable_id: i129cap
+lifecycle_receipt_inventory_path: review-board/receipts.yaml
+dispatches:
+  - dispatch_id: i129cap-B.1-peer
+    family: claude
+    role: peer
+    review_mode: phase-b-spec-review
+    expected_provider: claude
+    expected_cli: claude
+    expected_model: auto
+    expected_artifact: review-board/artifacts/i129cap-B.1-peer.md
+    prompt_path: review-board/.prompts/p.md
+    evidence_cap: static-inspection
+    dispatch_method: external-cli
+    status: pending
+"""
+
+LIFECYCLE_MANIFEST = """manifest_version: "1.8.0"
+id: i129cap
+slug: i129-capture-fixture
+summary: "I129 capture-hygiene producer round-trip; single B.1 peer receipt appended by a synthetic first-party --test-mode dispatch with capture hygiene enabled."
+owners: ["Jonathan Oh"]
+scope:
+  allowed_paths: []
+  forbidden_paths: []
+  forbidden_symbols: []
+  cardinality_assertions: []
+artifacts:
+  spec: i129-lifecycle-manifest.yaml
+lifecycle_receipt_inventory_path: review-board/receipts.yaml
+model_assignments:
+  - phase: A
+    assignments:
+      codex: spec-author
+  - phase: B.1
+    assignments:
+      claude: peer
+fallback_evidence_mode: provider_limited_fallback
+provider_limited_review_exception:
+  scope: "B.1 peer role (single first-party fixture slot)"
+  strict_p3_roles_unsatisfied: [peer]
+  fallback_roles_used: [peer]
+  evidence_type: framework_fallback_evidence
+  strict_p3_certified: false
+  authorization_ref: "synthetic fixture authorization: not real authorization"
+  caveat_text: "Strict P3 is not certified for this fixture; provider-limited fallback is warning-only."
+watch_item: "capture hygiene is opt-in and additive; it never upgrades evidence or certification."
+gate_prerequisites: []
+branch_map: { default: main }
+"""
+
+
+def build_repo(repo: Path) -> Path:
+    (repo / "review-board" / ".prompts").mkdir(parents=True, exist_ok=True)
+    (repo / "review-board" / "artifacts").mkdir(parents=True, exist_ok=True)
+    (repo / "bin").mkdir(parents=True, exist_ok=True)
+    (repo / "review-board" / ".prompts" / "p.md").write_text("Review please.\n", encoding="utf-8")
+    stub = repo / "bin" / "claude"
+    stub.write_text(CLAUDE_STUB, encoding="utf-8")
+    stub.chmod(0o755)
+    (repo / "review-board" / "i129-dispatch-intent.yaml").write_text(DISPATCH_INTENT, encoding="utf-8")
+    (repo / "i129-lifecycle-manifest.yaml").write_text(LIFECYCLE_MANIFEST, encoding="utf-8")
+    return repo / "review-board" / "artifacts" / "i129cap-B.1-peer.md"
+
+
+def run_producer(repo: Path, artifact_abs: Path, extra_flags):
+    env = {**os.environ, "FIXTURE_ARTIFACT_ABS": str(artifact_abs)}
+    cmd = [
+        "bash", str(DISPATCH),
+        "--family", "claude", "--lens", "peer", "--phase", "B.1", "--round", "1",
+        "--template-id", "04-review-lens", "--template-version", "1.0.0",
+        "--prompt-file", str(repo / "review-board" / ".prompts" / "p.md"),
+        "--model", "auto",
+        "--dispatch-id", DISPATCH_ID,
+        "--artifact-path", "review-board/artifacts/i129cap-B.1-peer.md",
+        "--intent-file", str(repo / "review-board" / "i129-dispatch-intent.yaml"),
+        "--result-file", str(repo / "review-board" / "i129-dispatch-result.yaml"),
+        "--append-receipt", str(repo / "review-board" / "receipts.yaml"),
+        "--artifact-root", "review-board", "--adopter-root", str(repo),
+        "--cli-binary", str(repo / "bin" / "claude"), "--test-mode",
+        *extra_flags,
+    ]
+    return subprocess.run(cmd, cwd=str(repo), env=env, capture_output=True, text=True, check=False)
+
+
+def vlife_cmd(repo: Path):
+    return ["bash", str(VLIFE), str(repo / "i129-lifecycle-manifest.yaml"),
+            "--mode", "provider-limited-fallback", "--skip-dispatch-verification"]
+
+
+def only_receipt(repo: Path):
+    inv = yaml.safe_load((repo / "review-board" / "receipts.yaml").read_text(encoding="utf-8")) or {}
+    receipts = inv.get("receipts") or []
+    return receipts[0] if len(receipts) == 1 else None
+
+
+def section_producer(workdir: Path):
+    print("--- [producer] real dispatch-family-review.sh + verify-lifecycle round-trip ---")
+    env_fix = {**os.environ, "LLM_DEV_TEST_FIXTURE": "1"}
+
+    # C1 default-off byte-equality (e2e): no hygiene flags → no hygiene fields,
+    # transcript is plain, hash binds the stub's stdout.
+    off = workdir / "off"
+    art_off = build_repo(off)
+    p0 = run_producer(off, art_off, [])
+    if not ck(p0.returncode == 0, "[C1] default-off dispatch rc=0"):
+        print(f"    stderr: {p0.stderr[:400]}")
+        return
+    r_off = only_receipt(off)
+    tpath_off = off / (r_off or {}).get("transcript_or_log_path", "")
+    ck(r_off is not None and "capture_hygiene" not in r_off and "transcript_or_log_sha256" not in r_off
+       and not str(r_off.get("transcript_or_log_path", "")).endswith(".gz")
+       and tpath_off.is_file(),
+       "[C1] default-off receipt has no hygiene fields, plain transcript")
+
+    # C6/C10 hygiene ON (gzip): transcript+stderr gzipped, metadata present,
+    # verify-lifecycle ACCEPTS.
+    on = workdir / "on"
+    art_on = build_repo(on)
+    p1 = run_producer(on, art_on, ["--gzip-threshold", "200"])
+    if not ck(p1.returncode == 0, "[C6/C10] hygiene(gzip) dispatch rc=0"):
+        print(f"    stderr: {p1.stderr[:400]}")
+        return
+    r_on = only_receipt(on)
+    hyg = (r_on or {}).get("capture_hygiene") or {}
+    tpath = str((r_on or {}).get("transcript_or_log_path", ""))
+    ok_shape = (
+        r_on is not None
+        and tpath.endswith(".gz")
+        and (r_on.get("transcript_or_log_sha256") or "")
+        and hyg.get("transcript", {}).get("compression") == "gzip"
+        and hyg.get("stderr", {}).get("compression") == "gzip"
+    )
+    ck(ok_shape, "[C6/C10] hygiene receipt: .gz transcript, transcript_or_log_sha256, gzip metadata")
+    # committed transcript hash matches the on-disk gzip file (binds final bytes).
+    tfile = on / tpath
+    declared = str(r_on.get("transcript_or_log_sha256", "")).removeprefix("sha256:")
+    ck(tfile.is_file() and declared == sha256_file(tfile), "[C10] transcript_or_log_sha256 binds committed .gz bytes")
+    run_expect(vlife_cmd(on), 0, "[C10] verify-lifecycle ACCEPTS the hygienized bundle", FAILURES, env=env_fix)
+
+    # C10/C12 tampered committed gzip bytes → verify-lifecycle FAILS hash-mismatch.
+    tamp = workdir / "tamper-bytes"
+    shutil.copytree(on, tamp)
+    tf = tamp / tpath
+    raw = bytearray(tf.read_bytes())
+    raw[-1] ^= 0x01
+    tf.write_bytes(bytes(raw))
+    pr = run_expect(vlife_cmd(tamp), 1, "[C12] tampered committed gzip bytes → verify FAILS", FAILURES, env=env_fix)
+    ck("hash-mismatch" in (pr.stdout + pr.stderr), "[C12] failure diagnostic is hash-mismatch")
+
+    # C13 tampered counts in the receipt hygiene block → FAILS capture-hygiene-*.
+    tc = workdir / "tamper-counts"
+    shutil.copytree(on, tc)
+    inv_p = tc / "review-board" / "receipts.yaml"
+    inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
+    inv["receipts"][0]["capture_hygiene"]["transcript"]["committed_bytes"] += 7
+    inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
+    pr = run_expect(vlife_cmd(tc), 1, "[C13] tampered committed_bytes in receipt → verify FAILS", FAILURES, env=env_fix)
+    ck("capture-hygiene" in (pr.stdout + pr.stderr), "[C13] failure diagnostic is capture-hygiene-*")
+
+    # C13 tampered extension/mode: declare compression none on the .gz row.
+    tm = workdir / "tamper-mode"
+    shutil.copytree(on, tm)
+    inv_p = tm / "review-board" / "receipts.yaml"
+    inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
+    inv["receipts"][0]["capture_hygiene"]["transcript"]["compression"] = "none"
+    inv["receipts"][0]["capture_hygiene"]["transcript"]["extension"] = ".txt"
+    inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
+    run_expect(vlife_cmd(tm), 1, "[C13] tampered compression mode/extension → verify FAILS", FAILURES, env=env_fix)
+
+    # C19 missing metadata: .gz transcript path but capture_hygiene block removed.
+    mm = workdir / "missing-meta"
+    shutil.copytree(on, mm)
+    inv_p = mm / "review-board" / "receipts.yaml"
+    inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
+    inv["receipts"][0].pop("capture_hygiene", None)
+    inv["receipts"][0].pop("transcript_or_log_sha256", None)
+    inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
+    pr = run_expect(vlife_cmd(mm), 1, "[C19] .gz path without hygiene metadata/hash → verify FAILS", FAILURES, env=env_fix)
+    ck("capture-hygiene-missing-metadata" in (pr.stdout + pr.stderr), "[C19] failure diagnostic is missing-metadata")
+
+    # C11 legacy bundle still validates unchanged (the default-off run above).
+    run_expect(vlife_cmd(off), 0, "[C11] legacy (default-off) bundle validates unchanged", FAILURES, env=env_fix)
+
+    # C3/C4 boundary + C7 through the producer (truncation + gzip together).
+    tr = workdir / "trunc"
+    art_tr = build_repo(tr)
+    ptr = run_producer(tr, art_tr, ["--max-capture-bytes", "512", "--gzip-threshold", "50"])
+    if ck(ptr.returncode == 0, "[C7] truncation+gzip dispatch rc=0"):
+        r_tr = only_receipt(tr)
+        tsub = (r_tr or {}).get("capture_hygiene", {}).get("transcript", {})
+        ck(tsub.get("truncated") is True and tsub.get("compression") == "gzip"
+           and tsub.get("final_uncompressed_bytes") == 512,
+           "[C7] producer truncated-to-cap then gzipped; verify accepts")
+        run_expect(vlife_cmd(tr), 0, "[C7] verify-lifecycle accepts truncated+gzipped bundle", FAILURES, env=env_fix)
+
+    # C16 invalid CLI value exits 64 and creates NO evidence / receipt.
+    inv_repo = workdir / "invalid-cli"
+    art_iv = build_repo(inv_repo)
+    piv = run_producer(inv_repo, art_iv, ["--max-capture-bytes", "0"])
+    raw_dir = inv_repo / "review-board" / ".raw"
+    result_f = inv_repo / "review-board" / "i129-dispatch-result.yaml"
+    receipts_f = inv_repo / "review-board" / "receipts.yaml"
+    no_evidence = not result_f.exists() and not receipts_f.exists() and (
+        not raw_dir.exists() or not any(raw_dir.iterdir())
+    )
+    ck(piv.returncode == 64 and no_evidence, "[C16] invalid --max-capture-bytes exits 64, no evidence/receipt created")
+
+
+# --------------------------------------------------------------------------- #
+# Section E — non-vacuous production mutation controls.
+# --------------------------------------------------------------------------- #
+def section_mutation(workdir: Path):
+    print("--- [mutation] non-vacuous production-mutation controls ---")
+    data = b"payload chatter " * 500
+    src = workdir / "mut.raw.txt"
+
+    # M1 hashing-before-finalization: hash the RAW bytes instead of the committed
+    # (gzipped) bytes. The fixture's own "committed_sha256 binds committed bytes"
+    # assertion must FLIP to FAIL on the mutant.
+    mut1 = load_mutant(workdir, [('"committed_sha256": sha256_prefixed(committed),',
+                                  '"committed_sha256": sha256_prefixed(data),')])
+    src.write_bytes(data)
+    r1 = mut1.finalize_capture(str(src), max_capture_bytes=None, gzip_threshold=50)
+    committed_actual = ch.sha256_prefixed(Path(r1["committed_path"]).read_bytes())
+    ck(r1["committed_sha256"] != committed_actual,
+       "[C20-M1] hashing-before-finalization mutant produces a hash NOT matching committed bytes (caught)")
+
+    # M2 metadata dropped: omit committed_bytes from the emitted hygiene block.
+    # validate_capture_hygiene (real) must now flag it — proving the fixture's
+    # clean-validate assertion is non-vacuous.
+    mut2 = load_mutant(workdir, [('        "committed_bytes": len(committed),\n', "")])
+    src2 = workdir / "mut2.raw.txt"
+    src2.write_bytes(data)
+    r2 = mut2.finalize_capture(str(src2), max_capture_bytes=None, gzip_threshold=50)
+    content2, _ = ch.load_committed_capture(r2["committed_path"], declared_hygiene=None)
+    probs = ch.validate_capture_hygiene(r2["hygiene"], r2["committed_path"], content2)
+    ck("committed_bytes" not in r2["hygiene"] and any("committed-size-mismatch" in p or "committed_bytes" in p for p in probs),
+       "[C20-M2] metadata-dropped mutant is caught by validate_capture_hygiene (non-vacuous)")
+
+
+def main() -> int:
+    workdir = Path(tempfile.mkdtemp(prefix="i129-capture-"))
+    for name, fn in (("mod", section_module), ("red", section_redaction),
+                     ("prod", section_producer), ("mut", section_mutation)):
+        sub = workdir / name
+        sub.mkdir()
+        try:
+            fn(sub)
+        except Exception as exc:  # noqa: BLE001
+            print(f"  FAIL section {name} raised: {exc!r}")
+            FAILURES.append(f"section-{name}-exc")
+    shutil.rmtree(workdir, ignore_errors=True)
+
+    if FAILURES:
+        print(f"i129-capture-fixture: FAIL ({len(FAILURES)} assertion(s): {', '.join(FAILURES)})")
+        return 1
+    print("i129-capture-fixture: PASS")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/manifest/lifecycle-receipt-inventory.schema.yaml b/manifest/lifecycle-receipt-inventory.schema.yaml
index 359682c..3d5de4f 100644
--- a/manifest/lifecycle-receipt-inventory.schema.yaml
+++ b/manifest/lifecycle-receipt-inventory.schema.yaml
@@ -228,6 +228,15 @@ properties:
         # only the co-dependence is enforced WHEN the hash is present.
         coverage_manifest_sha256:
           - coverage_manifest_path
+        # Issue #129 (opt-in capture hygiene, additive, no schema-version bump):
+        # a committed-transcript content hash is meaningless without the path it
+        # binds. Both fields stay OPTIONAL overall (SC-7 grandfathering — legacy
+        # receipts carry neither); only this co-dependence is enforced WHEN the
+        # hash is present. Mirrors the coverage_manifest_sha256 precedent above.
+        # NOTE: the reverse (path -> sha) is deliberately NOT declared, so every
+        # legacy row carrying transcript_or_log_path without a hash still validates.
+        transcript_or_log_sha256:
+          - transcript_or_log_path
       properties:
 
         run_id:
@@ -580,6 +589,98 @@ properties:
           type: string
           pattern: "^(sha256:)?[0-9a-f]{64}$"
 
+        transcript_or_log_sha256:
+          description: |
+            (Issue #129, opt-in capture hygiene — additive, no schema-version
+            bump) Optional sha256 of the COMMITTED transcript_or_log_path bytes
+            (the gzip bytes when compression: gzip). Same optional-`sha256:`-
+            prefix discipline as stderr_sha256; verify-lifecycle.sh recomputes
+            and compares it against the on-disk committed bytes. Absent on
+            legacy / default-off receipts, which validate and verify unchanged
+            and are NEVER restamped (SC-7). Distinct from raw_transcript_sha256,
+            whose F36 promotion-time semantics are unchanged.
+          type: string
+          pattern: "^(sha256:)?[0-9a-f]{64}$"
+
+        capture_hygiene:
+          description: |
+            (Issue #129, opt-in capture hygiene — additive, no schema-version
+            bump) Closed metadata block describing the deterministic head/tail
+            truncation and/or gzip applied to the committed transcript / stderr
+            captures BEFORE this row was written. OPT-IN: absent on legacy /
+            default-off receipts, which validate and verify unchanged. A
+            sub-block is present for a stream ONLY when that stream was
+            hygienized; verify-lifecycle.sh enforces that a sub-block co-exists
+            with that capture's path + content hash, that a `.gz` committed path
+            carries a gzip sub-block, and that the recorded counts / flags /
+            compression mode / marker / extension agree with the committed and
+            decompressed bytes. Never a strict-P3 cardinality axis; never
+            certification input; the omitted middle of a truncated capture is
+            honestly recorded and is not claimed as complete evidence.
+          type: object
+          additionalProperties: false
+          properties:
+            policy_version:
+              description: Capture-hygiene policy version (currently 1).
+              type: integer
+              minimum: 1
+            transcript: &capture_hygiene_entry
+              description: |
+                Per-capture hygiene metadata. All byte counts are integers >= 0.
+                marker is present only when truncated is true. compression is
+                `none` (stored verbatim) or `gzip` (committed as a `.gz`
+                artifact). extension is the committed file's suffix (e.g. `.txt`
+                or `.gz`). original_sha256 (optional) is the pre-hygiene digest.
+              type: object
+              additionalProperties: false
+              required:
+                - truncated
+                - compression
+                - original_bytes
+                - retained_bytes
+                - omitted_bytes
+                - head_bytes
+                - tail_bytes
+                - final_uncompressed_bytes
+                - committed_bytes
+                - extension
+              properties:
+                truncated:
+                  type: boolean
+                compression:
+                  type: string
+                  enum: [none, gzip]
+                original_bytes:
+                  type: integer
+                  minimum: 0
+                retained_bytes:
+                  type: integer
+                  minimum: 0
+                omitted_bytes:
+                  type: integer
+                  minimum: 0
+                head_bytes:
+                  type: integer
+                  minimum: 0
+                tail_bytes:
+                  type: integer
+                  minimum: 0
+                final_uncompressed_bytes:
+                  type: integer
+                  minimum: 0
+                committed_bytes:
+                  type: integer
+                  minimum: 0
+                extension:
+                  type: string
+                  pattern: "^\\.[A-Za-z0-9.]+$"
+                marker:
+                  type: string
+                original_sha256:
+                  type: string
+                  pattern: "^(sha256:)?[0-9a-f]{64}$"
+            stderr: *capture_hygiene_entry
+
         started_at:
           description: ISO-8601 UTC timestamp of dispatch start.
           type: string
diff --git a/scripts/_lib/capture_hygiene.py b/scripts/_lib/capture_hygiene.py
new file mode 100644
index 0000000..f888cc7
--- /dev/null
+++ b/scripts/_lib/capture_hygiene.py
@@ -0,0 +1,568 @@
+#!/usr/bin/env python3
+"""Deterministic, opt-in capture hygiene for raw lifecycle captures (Issue #129).
+
+V2-I129 (Move 6 slice 5). Finalize a newly produced RAW transcript / stderr
+capture in its committed form BEFORE the dispatch result / lifecycle receipt row
+is written, so the recorded SHA-256 binds the committed bytes AS STORED and
+verification validates them as-is. Default-off: engaged only when the dispatch
+wrapper passes an explicit byte cap and/or gzip threshold.
+
+Frozen pipeline order (non-negotiable):
+  raw captured bytes
+    -> deterministic head/tail truncation (if enabled)
+    -> deterministic gzip (if enabled)
+    -> atomic final artifact commit
+    -> SHA-256 of committed bytes
+    -> result/receipt append
+
+Single source of truth for both:
+  * the producer (scripts/dispatch-family-review.sh, `finalize`/`validate`
+    subcommands via python3), and
+  * the verifiers (scripts/verify-lifecycle.sh, scripts/verify-family-dispatch.sh)
+    via import of load_committed_capture / read_capture_for_scan /
+    validate_capture_hygiene.
+
+Determinism: truncation is pure byte slicing (binary / invalid-UTF-8 safe); gzip
+uses zlib with a fixed gzip container (wbits=31 => mtime=0, no FNAME, OS byte
+0xff), so identical finalized input + identical policy yields byte-identical
+committed bytes and SHA-256 across repeated executions on a fixed zlib build. The
+DEFLATE payload MAY differ across zlib *versions*; a cross-version golden must be
+recorded alongside its zlib version.
+
+Honesty: truncation is a deliberate, recorded content reduction. Bytes in the
+omitted middle are, by construction, absent from the committed artifact and are
+therefore NOT present for the downstream redaction scan. This is recorded
+truthfully as omitted_bytes and MUST NOT be described as complete evidence.
+
+The SHA binds the gzip bytes AS STORED. Verification never hashes the decompressed
+representation.
+"""
+
+from __future__ import annotations
+
+import argparse
+import hashlib
+import json
+import os
+import re
+import sys
+import tempfile
+import zlib
+from pathlib import Path
+
+POLICY_VERSION = 1
+SHA_PREFIX = "sha256:"
+GZIP_MAGIC = b"\x1f\x8b"
+
+# Fixed-width numeric fields make the truncation marker a COMPILE-TIME CONSTANT
+# length, so `head + marker + tail <= cap` is provable without a circular
+# length dependence. Width 20 covers any byte count < 10**20 (far beyond
+# HYGIENE_MAX_BYTES); original_sha256 is always 64 hex chars.
+MARKER_MAGIC = "LLM-DEV-CAPTURE-HYGIENE-TRUNCATION-v1"
+NUM_WIDTH = 20
+
+# Overflow ceiling for the CLI byte flags and the absolute decompression backstop.
+HYGIENE_MAX_BYTES = 2147483647  # 2 GiB - 1
+ABS_MAX_DECOMPRESS_BYTES = HYGIENE_MAX_BYTES
+
+# Minimum head/tail each side of a truncated capture, so a cap is "usable".
+MIN_SIDE_BYTES = 64
+
+
+class UsageError(Exception):
+    """A CLI/flag validation error -> exit 64 (usage)."""
+
+
+class CaptureHygieneError(Exception):
+    """A finalization error -> fail closed before any receipt is written."""
+
+
+# --------------------------------------------------------------------------- #
+# Hashing helpers (emit the `sha256:<hex>` prefixed form to match file_hash()
+# in dispatch-family-review.sh; receipt normalization strips the prefix).
+# --------------------------------------------------------------------------- #
+def _sha256_hex(data: bytes) -> str:
+    return hashlib.sha256(data).hexdigest()
+
+
+def sha256_prefixed(data: bytes) -> str:
+    return SHA_PREFIX + _sha256_hex(data)
+
+
+def strip_sha_prefix(value):
+    if isinstance(value, str) and value.startswith(SHA_PREFIX):
+        return value[len(SHA_PREFIX):]
+    return value
+
+
+# --------------------------------------------------------------------------- #
+# Marker
+# --------------------------------------------------------------------------- #
+def build_marker(head_len: int, tail_len: int, omitted: int,
+                 original_len: int, original_sha256_hex: str) -> bytes:
+    """One unambiguous, fixed-length ASCII marker separating the retained head
+    and tail. Leading/trailing newlines keep it from gluing onto payload bytes."""
+    return (
+        "\n<<<" + MARKER_MAGIC
+        + " original_bytes=" + f"{original_len:0{NUM_WIDTH}d}"
+        + " head_bytes=" + f"{head_len:0{NUM_WIDTH}d}"
+        + " tail_bytes=" + f"{tail_len:0{NUM_WIDTH}d}"
+        + " omitted_bytes=" + f"{omitted:0{NUM_WIDTH}d}"
+        + " original_sha256=" + original_sha256_hex
+        + ">>>\n"
+    ).encode("ascii")
+
+
+# Constant marker length (all numeric fields fixed width; sha is 64 hex).
+MARKER_LEN = len(build_marker(0, 0, 0, 0, "0" * 64))
+
+# Smallest cap that can hold the marker plus a meaningful head + tail.
+MIN_MAX_CAPTURE_BYTES = MARKER_LEN + 2 * MIN_SIDE_BYTES
+
+
+# --------------------------------------------------------------------------- #
+# Flag validation (exit 64) — one authoritative implementation.
+# --------------------------------------------------------------------------- #
+def validate_flag_int(raw, *, name: str, min_value: int,
+                      max_value: int = HYGIENE_MAX_BYTES):
+    """Validate one positive-integer byte flag. Returns the int, or None if the
+    flag was not supplied. Raises UsageError (=> exit 64) otherwise."""
+    if raw is None:
+        return None
+    if not isinstance(raw, str) or raw == "":
+        raise UsageError(f"{name} requires a positive integer of bytes")
+    if not re.fullmatch(r"[1-9][0-9]*", raw):
+        raise UsageError(
+            f"{name} must be a positive integer with no sign/decimal/leading zero "
+            f"(got {raw!r})"
+        )
+    val = int(raw)
+    if val > max_value:
+        raise UsageError(f"{name} exceeds the maximum of {max_value} bytes (got {val})")
+    if val < min_value:
+        raise UsageError(
+            f"{name} is below the minimum usable value of {min_value} bytes (got {val}); "
+            f"a truncation cap must hold the {MARKER_LEN}-byte marker plus "
+            f"{MIN_SIDE_BYTES} head + {MIN_SIDE_BYTES} tail bytes"
+        )
+    return val
+
+
+def resolve_policy(max_capture_bytes, gzip_threshold):
+    """Validate + resolve both flags together. Returns (cap|None, threshold|None)."""
+    cap = validate_flag_int(max_capture_bytes, name="--max-capture-bytes",
+                            min_value=MIN_MAX_CAPTURE_BYTES)
+    threshold = validate_flag_int(gzip_threshold, name="--gzip-threshold",
+                                  min_value=1)
+    return cap, threshold
+
+
+# --------------------------------------------------------------------------- #
+# Truncation (bytes; deterministic; binary / invalid-UTF-8 safe).
+# --------------------------------------------------------------------------- #
+def truncate_bytes(data: bytes, cap):
+    """Return (out_bytes, counts). If cap is None or len(data) <= cap the bytes
+    are preserved EXACTLY (truncated=False). Otherwise retain a deterministic
+    head + tail separated by one marker so len(out) == cap exactly."""
+    n = len(data)
+    if cap is None or n <= cap:
+        return data, {
+            "truncated": False,
+            "original_bytes": n,
+            "retained_bytes": n,
+            "omitted_bytes": 0,
+            "head_bytes": n,
+            "tail_bytes": 0,
+            "final_uncompressed_bytes": n,
+            "marker": None,
+        }
+    avail = cap - MARKER_LEN
+    if avail < 2 * MIN_SIDE_BYTES:
+        # Guarded upstream by validate_flag_int; defensive fail-closed here.
+        raise CaptureHygieneError(
+            f"cap {cap} too small for marker ({MARKER_LEN}) + retained regions"
+        )
+    head_len = (avail + 1) // 2  # head takes the odd byte, deterministically
+    tail_len = avail - head_len
+    head = data[:head_len]
+    tail = data[n - tail_len:] if tail_len else b""
+    omitted = n - head_len - tail_len
+    marker = build_marker(head_len, tail_len, omitted, n, _sha256_hex(data))
+    out = head + marker + tail
+    # Invariant: len(out) == head_len + MARKER_LEN + tail_len == avail + MARKER_LEN == cap
+    return out, {
+        "truncated": True,
+        "original_bytes": n,
+        "retained_bytes": head_len + tail_len,
+        "omitted_bytes": omitted,
+        "head_bytes": head_len,
+        "tail_bytes": tail_len,
+        "final_uncompressed_bytes": len(out),
+        "marker": marker.decode("ascii"),
+    }
+
+
+# --------------------------------------------------------------------------- #
+# Deterministic gzip.
+# --------------------------------------------------------------------------- #
+def gzip_bytes(data: bytes, level: int = 9) -> bytes:
+    """Deterministic gzip container: zlib wbits=31 writes mtime=0 and no FNAME.
+    zlib stamps a build-specific OS byte at header index 9; we normalize it to
+    0xff ("unknown", the gzip-module convention) so the header is fully
+    canonical and platform-independent — no current timestamp, source filename,
+    or host data. FLG is 0x00 (no FEXTRA/FNAME/FCOMMENT), so index 9 is the OS
+    byte. Identical input + level => byte-identical output on a fixed zlib build."""
+    compressor = zlib.compressobj(level, zlib.DEFLATED, 31, 8, zlib.Z_DEFAULT_STRATEGY)
+    raw = compressor.compress(data) + compressor.flush()
+    out = bytearray(raw)
+    # Header layout with FLG==0x00: [0:2]=magic [2]=CM [3]=FLG [4:8]=MTIME(0)
+    # [8]=XFL [9]=OS. Normalize the OS byte for cross-build determinism.
+    if len(out) >= 10 and out[0:2] == GZIP_MAGIC and out[3] == 0x00:
+        out[9] = 0xFF
+    return bytes(out)
+
+
+# --------------------------------------------------------------------------- #
+# Atomic commit (F22 anti-symlink + F23 O_EXCL temp + os.replace).
+# --------------------------------------------------------------------------- #
+def _atomic_write(path: Path, data: bytes) -> None:
+    path = Path(path)
+    parent = path.parent
+    # F22: never follow/overwrite a pre-existing symlink at the destination.
+    try:
+        if os.path.islink(path) or path.exists():
+            os.unlink(path)
+    except FileNotFoundError:
+        pass
+    fd, tmp = tempfile.mkstemp(dir=str(parent), prefix=path.name + ".", suffix=".tmp")
+    try:
+        with os.fdopen(fd, "wb") as handle:
+            handle.write(data)
+        os.replace(tmp, path)
+    except BaseException:
+        try:
+            os.unlink(tmp)
+        except FileNotFoundError:
+            pass
+        raise
+
+
+# --------------------------------------------------------------------------- #
+# Producer entry point.
+# --------------------------------------------------------------------------- #
+def finalize_capture(src_path, *, max_capture_bytes, gzip_threshold) -> dict:
+    """Finalize one raw capture in place per the frozen order. Returns a dict:
+        {committed_path, committed_sha256, hygiene: <persisted sub-block>}
+    On ANY failure raises CaptureHygieneError, leaving the original intact and
+    removing only its own temp (so no receipt references a partial artifact)."""
+    src = Path(src_path)
+    try:
+        data = src.read_bytes()
+    except OSError as exc:
+        raise CaptureHygieneError(f"cannot read capture {src}: {exc}") from exc
+
+    payload, counts = truncate_bytes(data, max_capture_bytes)
+    final_uncompressed = len(payload)
+
+    gzipped = gzip_threshold is not None and final_uncompressed > gzip_threshold
+    if gzipped:
+        committed = gzip_bytes(payload)
+        committed_path = src.with_name(src.name + ".gz")
+    else:
+        committed = payload
+        committed_path = src
+
+    try:
+        _atomic_write(committed_path, committed)
+        # On compression the raw uncompressed capture is superseded; remove it so
+        # raw bytes are not left beside the committed artifact.
+        if gzipped and committed_path != src:
+            try:
+                src.unlink()
+            except FileNotFoundError:
+                pass
+    except OSError as exc:
+        raise CaptureHygieneError(f"cannot commit capture {committed_path}: {exc}") from exc
+
+    hygiene = {
+        "truncated": counts["truncated"],
+        "compression": "gzip" if gzipped else "none",
+        "original_bytes": counts["original_bytes"],
+        "retained_bytes": counts["retained_bytes"],
+        "omitted_bytes": counts["omitted_bytes"],
+        "head_bytes": counts["head_bytes"],
+        "tail_bytes": counts["tail_bytes"],
+        "final_uncompressed_bytes": counts["final_uncompressed_bytes"],
+        "committed_bytes": len(committed),
+        "extension": committed_path.suffix,
+        "original_sha256": sha256_prefixed(data),
+    }
+    if counts["marker"] is not None:
+        hygiene["marker"] = counts["marker"]
+
+    return {
+        "committed_path": str(committed_path),
+        "committed_sha256": sha256_prefixed(committed),
+        "hygiene": hygiene,
+    }
+
+
+# --------------------------------------------------------------------------- #
+# Verifier helpers.
+# --------------------------------------------------------------------------- #
+def _read_head(path: Path, n: int) -> bytes:
+    try:
+        with open(path, "rb") as handle:
+            return handle.read(n)
+    except OSError:
+        return b""
+
+
+def is_gzip_file(path) -> bool:
+    return _read_head(Path(path), 2) == GZIP_MAGIC
+
+
+def _bounded_gunzip(path: Path, bound: int):
+    """Decompress a single gzip member, aborting the moment output exceeds
+    `bound` bytes (zip-bomb guard). Reject malformed streams and trailing bytes.
+    Returns (decompressed_bytes, error_or_None)."""
+    try:
+        comp = Path(path).read_bytes()
+    except OSError as exc:
+        return None, f"capture-read-error: {exc}"
+    dobj = zlib.decompressobj(16 + zlib.MAX_WBITS)
+    try:
+        out = dobj.decompress(comp, bound + 1)
+        # Unconsumed input while output was capped at bound+1 => more than bound.
+        if dobj.unconsumed_tail:
+            return None, f"capture-hygiene-decompress-overrun: exceeds {bound} bytes"
+        out += dobj.flush()
+    except zlib.error as exc:
+        return None, f"capture-hygiene-gzip-malformed: {exc}"
+    if len(out) > bound:
+        return None, f"capture-hygiene-decompress-overrun: exceeds {bound} bytes"
+    if not dobj.eof:
+        return None, "capture-hygiene-gzip-malformed: truncated stream"
+    if dobj.unused_data:
+        return None, "capture-hygiene-gzip-trailing-bytes"
+    return bytes(out), None
+
+
+def load_committed_capture(path, *, declared_hygiene=None, max_decompressed_bytes=None):
+    """Return (content_bytes, error_or_None): the LOGICAL retained content bytes
+    (decompressed for gzip; the marker is part of them). Detection requires the
+    metadata mode (when given), the `.gz` extension, and the gzip magic to AGREE;
+    disagreement is rejected, closing the silent-metadata-drop hole. Compressed
+    reads are bounded (zip-bomb guard)."""
+    p = Path(path)
+    ext_is_gz = p.name.endswith(".gz")
+    magic_is_gz = is_gzip_file(p)
+    if declared_hygiene is not None:
+        meta_is_gz = declared_hygiene.get("compression") == "gzip"
+        if not (ext_is_gz == magic_is_gz == meta_is_gz):
+            return None, (
+                "capture-hygiene-mode-extension-mismatch: "
+                f"ext_gz={ext_is_gz} magic_gz={magic_is_gz} declared_gz={meta_is_gz}"
+            )
+    else:
+        if ext_is_gz != magic_is_gz:
+            return None, (
+                "capture-hygiene-mode-extension-mismatch: "
+                f"ext_gz={ext_is_gz} magic_gz={magic_is_gz}"
+            )
+    if not magic_is_gz:
+        try:
+            return p.read_bytes(), None
+        except OSError as exc:
+            return None, f"capture-read-error: {exc}"
+    bound = max_decompressed_bytes
+    if declared_hygiene is not None:
+        declared_final = declared_hygiene.get("final_uncompressed_bytes")
+        if isinstance(declared_final, int):
+            bound = declared_final if bound is None else min(bound, declared_final)
+    if bound is None:
+        bound = ABS_MAX_DECOMPRESS_BYTES
+    return _bounded_gunzip(p, bound)
+
+
+def read_capture_for_scan(path, *, declared_hygiene=None, max_decompressed_bytes=None):
+    """Thin wrapper for the redaction scan: returns (decoded_text, error). The
+    text is the logical retained content (head + marker + tail) decoded UTF-8
+    with errors='replace', matching every existing scan site."""
+    content, err = load_committed_capture(
+        path, declared_hygiene=declared_hygiene,
+        max_decompressed_bytes=max_decompressed_bytes,
+    )
+    if err is not None:
+        return None, err
+    return content.decode("utf-8", errors="replace"), None
+
+
+def validate_capture_hygiene(sub, committed_path, content_bytes):
+    """Validate one capture sub-block against the on-disk committed file and its
+    logical content bytes. Returns a list of problem strings ([] == consistent).
+    `content_bytes` is what load_committed_capture returned (decompressed for gzip)."""
+    problems = []
+    p = Path(committed_path)
+    if not p.is_file():
+        return [f"capture-hygiene-missing-file: {committed_path}"]
+
+    committed_size = p.stat().st_size
+    declared_committed = sub.get("committed_bytes")
+    if declared_committed != committed_size:
+        problems.append(
+            f"capture-hygiene-committed-size-mismatch: declared={declared_committed} "
+            f"actual={committed_size}"
+        )
+
+    compression = sub.get("compression")
+    ext_is_gz = p.name.endswith(".gz")
+    magic_is_gz = is_gzip_file(p)
+    if compression == "gzip":
+        if not ext_is_gz:
+            problems.append("capture-hygiene-extension-mismatch: compression=gzip but path lacks .gz")
+        if not magic_is_gz:
+            problems.append("capture-hygiene-mode-mismatch: compression=gzip but bytes are not gzip")
+    elif compression == "none":
+        if ext_is_gz:
+            problems.append("capture-hygiene-extension-mismatch: compression=none but path ends .gz")
+        if magic_is_gz:
+            problems.append("capture-hygiene-mode-mismatch: compression=none but bytes are gzip")
+    else:
+        problems.append(f"capture-hygiene-bad-compression: {compression!r}")
+
+    declared_ext = sub.get("extension")
+    if declared_ext != p.suffix:
+        problems.append(
+            f"capture-hygiene-extension-mismatch: declared={declared_ext!r} actual={p.suffix!r}"
+        )
+
+    counts = {k: sub.get(k) for k in (
+        "original_bytes", "retained_bytes", "omitted_bytes",
+        "head_bytes", "tail_bytes", "final_uncompressed_bytes",
+    )}
+    if any(not isinstance(v, int) for v in counts.values()):
+        problems.append("capture-hygiene-noninteger-count")
+        return problems
+    orig = counts["original_bytes"]
+    ret = counts["retained_bytes"]
+    omit = counts["omitted_bytes"]
+    head = counts["head_bytes"]
+    tail = counts["tail_bytes"]
+    finu = counts["final_uncompressed_bytes"]
+    truncated = sub.get("truncated")
+
+    if ret != head + tail:
+        problems.append(f"capture-hygiene-count-inconsistent: retained={ret} != head+tail={head + tail}")
+    if omit != orig - ret:
+        problems.append(f"capture-hygiene-count-inconsistent: omitted={omit} != original-retained={orig - ret}")
+
+    marker = sub.get("marker")
+    if truncated is True:
+        if omit <= 0:
+            problems.append("capture-hygiene-flag-inconsistent: truncated=true but omitted_bytes<=0")
+        if not marker:
+            problems.append("capture-hygiene-marker-missing: truncated=true but no marker recorded")
+        else:
+            marker_bytes = marker.encode("utf-8", errors="surrogatepass")
+            mlen = len(marker_bytes)
+            if finu != head + mlen + tail:
+                problems.append(
+                    f"capture-hygiene-final-size-inconsistent: final_uncompressed={finu} "
+                    f"!= head+marker+tail={head + mlen + tail}"
+                )
+            # Structural: marker sits exactly at the head offset in the content.
+            if content_bytes is not None:
+                window = content_bytes[head:head + mlen]
+                if window != marker_bytes:
+                    problems.append("capture-hygiene-marker-misplaced: marker not at declared head offset")
+    elif truncated is False:
+        if omit != 0:
+            problems.append("capture-hygiene-flag-inconsistent: truncated=false but omitted_bytes>0")
+        if finu != orig:
+            problems.append(
+                f"capture-hygiene-final-size-inconsistent: truncated=false final_uncompressed={finu} "
+                f"!= original={orig}"
+            )
+        if marker:
+            problems.append("capture-hygiene-marker-unexpected: truncated=false but marker recorded")
+    else:
+        problems.append(f"capture-hygiene-flag-inconsistent: truncated={truncated!r} not boolean")
+
+    if content_bytes is not None and len(content_bytes) != finu:
+        problems.append(
+            f"capture-hygiene-final-size-inconsistent: actual content bytes={len(content_bytes)} "
+            f"!= final_uncompressed_bytes={finu}"
+        )
+    return problems
+
+
+# --------------------------------------------------------------------------- #
+# CLI
+# --------------------------------------------------------------------------- #
+def _cmd_finalize(argv) -> int:
+    parser = argparse.ArgumentParser(prog="capture_hygiene.py finalize")
+    parser.add_argument("--src", required=True)
+    parser.add_argument("--max-capture-bytes", dest="max_capture_bytes", default=None)
+    parser.add_argument("--gzip-threshold", dest="gzip_threshold", default=None)
+    args = parser.parse_args(argv)
+    try:
+        cap, threshold = resolve_policy(args.max_capture_bytes, args.gzip_threshold)
+    except UsageError as exc:
+        sys.stderr.write(f"capture-hygiene: {exc}\n")
+        return 64
+    try:
+        result = finalize_capture(args.src, max_capture_bytes=cap, gzip_threshold=threshold)
+    except CaptureHygieneError as exc:
+        sys.stderr.write(f"capture-hygiene: {exc}\n")
+        return 1
+    json.dump(result, sys.stdout, sort_keys=True)
+    sys.stdout.write("\n")
+    return 0
+
+
+def _cmd_validate(argv) -> int:
+    parser = argparse.ArgumentParser(prog="capture_hygiene.py validate")
+    parser.add_argument("--max-capture-bytes", dest="max_capture_bytes", default=None)
+    parser.add_argument("--gzip-threshold", dest="gzip_threshold", default=None)
+    args = parser.parse_args(argv)
+    try:
+        resolve_policy(args.max_capture_bytes, args.gzip_threshold)
+    except UsageError as exc:
+        sys.stderr.write(f"capture-hygiene: {exc}\n")
+        return 64
+    return 0
+
+
+def _cmd_constants(argv) -> int:
+    json.dump({
+        "policy_version": POLICY_VERSION,
+        "marker_len": MARKER_LEN,
+        "marker_magic": MARKER_MAGIC,
+        "num_width": NUM_WIDTH,
+        "min_side_bytes": MIN_SIDE_BYTES,
+        "min_max_capture_bytes": MIN_MAX_CAPTURE_BYTES,
+        "hygiene_max_bytes": HYGIENE_MAX_BYTES,
+    }, sys.stdout, sort_keys=True)
+    sys.stdout.write("\n")
+    return 0
+
+
+def main(argv=None) -> int:
+    argv = list(sys.argv[1:] if argv is None else argv)
+    if not argv:
+        sys.stderr.write("capture-hygiene: expected a subcommand (finalize|validate|constants)\n")
+        return 64
+    cmd, rest = argv[0], argv[1:]
+    if cmd == "finalize":
+        return _cmd_finalize(rest)
+    if cmd == "validate":
+        return _cmd_validate(rest)
+    if cmd == "constants":
+        return _cmd_constants(rest)
+    sys.stderr.write(f"capture-hygiene: unknown subcommand {cmd!r}\n")
+    return 64
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/scripts/dispatch-family-review.sh b/scripts/dispatch-family-review.sh
index af98fab..4693d96 100755
--- a/scripts/dispatch-family-review.sh
+++ b/scripts/dispatch-family-review.sh
@@ -52,6 +52,16 @@
 #   --round <n>                   (optional, default 1) review round
 #                                 number; uniqueness check uses
 #                                 (phase, role, family, round).
+#   --max-capture-bytes <n>       (Issue #129, optional) opt-in deterministic
+#                                 head/tail truncation of the raw transcript +
+#                                 stderr captures to at most <n> bytes (incl.
+#                                 an explicit marker). Default-off.
+#   --gzip-threshold <n>          (Issue #129, optional) opt-in deterministic
+#                                 gzip of a finalized capture larger than <n>
+#                                 bytes. May be combined with --max-capture-
+#                                 bytes; either enables capture hygiene. The
+#                                 committed bytes are hashed as stored and the
+#                                 result/receipt record additive metadata.
 #
 # Model selection (v1.3+ R-2, P14):
 #   --model auto              (default when --model is omitted) — the
@@ -225,6 +235,18 @@ timeout_seen=0
 # out-of-band, not exit-code-124 inference).
 dispatch_timed_out=0
 
+# Issue #129: opt-in capture hygiene for newly produced raw transcript/stderr
+# captures. Both empty = default-off (byte-for-byte prior behavior). A trailing/
+# empty value or a duplicate is a usage error (exit 64), mirroring --timeout
+# (B3); numeric/range/overflow/unusably-small are delegated to the single source
+# of truth in scripts/_lib/capture_hygiene.py. capture_hygiene_enabled is set by
+# the validation block once the flags are parsed.
+max_capture_bytes=""
+gzip_threshold=""
+max_capture_bytes_seen=0
+gzip_threshold_seen=0
+capture_hygiene_enabled=0
+
 # Issue #5: strict-P3 lifecycle receipt append. When --append-receipt is
 # set, the wrapper appends one receipt entry to the named inventory
 # after the dispatch-result.yaml has been written (and only on
@@ -315,6 +337,8 @@ while [[ $# -gt 0 ]]; do
     --cli-binary)          shift; cli_binary_override="${1:-}" ;;
     --timeout)             timeout_seen=1; shift; dispatch_timeout="${1:-}" ;;
     --evidence-cap)        shift; cap_override="${1:-}" ;;
+    --max-capture-bytes)   max_capture_bytes_seen=$((max_capture_bytes_seen+1)); shift; max_capture_bytes="${1:-}" ;;
+    --gzip-threshold)      gzip_threshold_seen=$((gzip_threshold_seen+1)); shift; gzip_threshold="${1:-}" ;;
     --orchestrator-family) shift; orchestrator_family="${1:-}" ;;
     --test-mode)           test_mode=1 ;;
     --append-receipt)      shift; append_receipt="${1:-}" ;;
@@ -363,6 +387,38 @@ if [[ ${#missing[@]} -gt 0 ]]; then
   exit 64
 fi
 
+# Issue #129: validate the opt-in capture-hygiene flags BEFORE any provider
+# execution or evidence-dir creation (the evidence mkdir and dispatch happen far
+# below). Empty/duplicate are caught here; numeric/range/overflow/unusably-small
+# are delegated to scripts/_lib/capture_hygiene.py (single source of truth for
+# MARKER_LEN and the minimum usable cap). All failures exit 64 (usage), so an
+# invalid value creates NO evidence and NO receipt.
+if (( max_capture_bytes_seen > 1 )); then
+  echo "dispatch-family-review: --max-capture-bytes given more than once" >&2
+  exit 64
+fi
+if (( gzip_threshold_seen > 1 )); then
+  echo "dispatch-family-review: --gzip-threshold given more than once" >&2
+  exit 64
+fi
+if (( max_capture_bytes_seen == 1 )) && [[ -z "$max_capture_bytes" ]]; then
+  echo "dispatch-family-review: --max-capture-bytes requires a positive integer of bytes" >&2
+  exit 64
+fi
+if (( gzip_threshold_seen == 1 )) && [[ -z "$gzip_threshold" ]]; then
+  echo "dispatch-family-review: --gzip-threshold requires a positive integer of bytes" >&2
+  exit 64
+fi
+if (( max_capture_bytes_seen == 1 )) || (( gzip_threshold_seen == 1 )); then
+  capture_hygiene_enabled=1
+  ch_validate_args=()
+  [[ -n "$max_capture_bytes" ]] && ch_validate_args+=(--max-capture-bytes "$max_capture_bytes")
+  [[ -n "$gzip_threshold" ]] && ch_validate_args+=(--gzip-threshold "$gzip_threshold")
+  if ! python3 "$script_dir/_lib/capture_hygiene.py" validate "${ch_validate_args[@]}"; then
+    exit 64
+  fi
+fi
+
 # Issue #5: when --append-receipt is set, the three provenance flags must
 # also be set. Strict-P3 deliverately rejects an "unknown" loophole here.
 if [[ -n "$append_receipt" ]]; then
@@ -5166,6 +5222,95 @@ if [[ "$opencode_route" == "1" ]]; then
   stderr_hash="$(file_hash "$raw_stderr")"
 fi
 
+# ---- Issue #129: opt-in capture-hygiene finalization ----------------
+#
+# Finalize the newly produced RAW transcript/stderr captures IN PLACE per the
+# frozen order (raw bytes -> deterministic head/tail truncation -> deterministic
+# gzip -> atomic commit -> sha256), so the paths/hashes recorded in the dispatch
+# result and lifecycle receipt below bind the COMMITTED bytes AS STORED. Runs
+# only when --max-capture-bytes and/or --gzip-threshold were supplied (already
+# validated to exit 64 before any evidence creation). Default-off: this block is
+# skipped and every byte, path, hash, and exit code is identical to prior
+# behavior.
+#
+# This is the single choke point: it runs downstream of every gate that consumes
+# raw bytes (F35 shape, F36/F38 promotion, evidence-cap scan, AGY binding) and
+# upstream of the result/receipt writers, so it overwrites raw_output_hash /
+# stderr_hash / *_path_rel to the finalized values and a finalization failure
+# fails closed here — before any result or receipt row references the artifact.
+#
+# Scope = the opaque stdout/stderr transcript sidecars ONLY. Verdict-DERIVING
+# captures are excluded so existing byte-equality/replay checks keep passing:
+#   * F36 raw-transcript promotion -> stdout IS the promoted artifact; leave it
+#     and its promotion-time raw_transcript_sha256 authoritative.
+#   * AGY substrate -> the transcript binding embeds the pre-hygiene stdout hash
+#     and verify-family-dispatch byte-replays the AGY transcript; skip both
+#     streams there for consistency.
+export CAPTURE_HYGIENE_TRANSCRIPT_JSON=""
+export CAPTURE_HYGIENE_STDERR_JSON=""
+export CAPTURE_HYGIENE_TRANSCRIPT_SHA256=""
+if [[ "$capture_hygiene_enabled" == "1" ]]; then
+  ch_args=()
+  [[ -n "$max_capture_bytes" ]] && ch_args+=(--max-capture-bytes "$max_capture_bytes")
+  [[ -n "$gzip_threshold" ]] && ch_args+=(--gzip-threshold "$gzip_threshold")
+
+  ch_skip_stdout=0
+  if [[ -n "$raw_transcript_sha256" \
+     || "$artifact_source" == "raw_transcript_promoted" \
+     || "$gemini_via_agy_substrate" == "1" ]]; then
+    ch_skip_stdout=1
+  fi
+  ch_skip_stderr=0
+  if [[ "$gemini_via_agy_substrate" == "1" ]]; then
+    ch_skip_stderr=1
+  fi
+
+  if [[ "$ch_skip_stdout" != "1" && -f "$raw_stdout" ]]; then
+    if ! ch_out_json="$(python3 "$script_dir/_lib/capture_hygiene.py" finalize --src "$raw_stdout" "${ch_args[@]}")"; then
+      echo "dispatch-family-review: capture-hygiene finalize failed for transcript $raw_stdout (no receipt written)" >&2
+      exit 1
+    fi
+    # Portable read-loop (macOS default bash 3.2 lacks `mapfile`). Each field
+    # is a single newline-free line: committed_path, committed_sha256, hygiene.
+    ch_out_fields=()
+    while IFS= read -r _ch_line || [[ -n "$_ch_line" ]]; do
+      ch_out_fields+=("$_ch_line")
+    done < <(printf '%s' "$ch_out_json" | python3 -c '
+import json, sys
+d = json.load(sys.stdin)
+print(d["committed_path"])
+print(d["committed_sha256"])
+print(json.dumps(d["hygiene"], separators=(",", ":")))
+')
+    raw_stdout="${ch_out_fields[0]}"
+    raw_output_path_rel="$raw_rel_dir/$(basename "$raw_stdout")"
+    raw_output_hash="${ch_out_fields[1]}"
+    CAPTURE_HYGIENE_TRANSCRIPT_SHA256="$raw_output_hash"
+    CAPTURE_HYGIENE_TRANSCRIPT_JSON="${ch_out_fields[2]}"
+  fi
+
+  if [[ "$ch_skip_stderr" != "1" && -f "$raw_stderr" ]]; then
+    if ! ch_err_json="$(python3 "$script_dir/_lib/capture_hygiene.py" finalize --src "$raw_stderr" "${ch_args[@]}")"; then
+      echo "dispatch-family-review: capture-hygiene finalize failed for stderr $raw_stderr (no receipt written)" >&2
+      exit 1
+    fi
+    ch_err_fields=()
+    while IFS= read -r _ch_line || [[ -n "$_ch_line" ]]; do
+      ch_err_fields+=("$_ch_line")
+    done < <(printf '%s' "$ch_err_json" | python3 -c '
+import json, sys
+d = json.load(sys.stdin)
+print(d["committed_path"])
+print(d["committed_sha256"])
+print(json.dumps(d["hygiene"], separators=(",", ":")))
+')
+    raw_stderr="${ch_err_fields[0]}"
+    stderr_path_rel="$raw_rel_dir/$(basename "$raw_stderr")"
+    stderr_hash="${ch_err_fields[1]}"
+    CAPTURE_HYGIENE_STDERR_JSON="${ch_err_fields[2]}"
+  fi
+fi
+
 # ---- atomic result-file append --------------------------------------
 
 lock_file="$result_file.lock"
@@ -5496,6 +5641,29 @@ if dispatch_timeout_seconds_arg:
 if route_resolution_sha256_arg:
     entry["route_resolution_sha256"] = route_resolution_sha256_arg
 
+# Issue #129 (opt-in capture hygiene) — record the finalized-capture metadata
+# and the committed-transcript hash on the dispatch-result row. Present only
+# when hygiene was applied (env set by the finalization choke point above);
+# absent otherwise so default-off result shapes stay byte-compatible.
+# raw_output_hash / stderr_hash above already bind the committed (possibly
+# gzipped) bytes; transcript_or_log_sha256 keeps the `sha256:` prefix here to
+# match the result's other hash fields.
+_ch_streams = {}
+for _ch_key, _ch_raw in (
+    ("transcript", os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_JSON", "")),
+    ("stderr", os.environ.get("CAPTURE_HYGIENE_STDERR_JSON", "")),
+):
+    if _ch_raw:
+        try:
+            _ch_streams[_ch_key] = json.loads(_ch_raw)
+        except (ValueError, TypeError):
+            pass
+if _ch_streams:
+    entry["capture_hygiene"] = {"policy_version": 1, **_ch_streams}
+_ch_transcript_sha = os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_SHA256", "")
+if _ch_transcript_sha:
+    entry["transcript_or_log_sha256"] = _ch_transcript_sha
+
 # F36 (v1.7.0) — raw-transcript promotion + Gemini stderr-429 shape-
 # gating provenance. Emitted only when the corresponding recovery
 # path fired; otherwise the keys are absent from the result entry to
@@ -6025,6 +6193,28 @@ if recovery_caveat:
 if gemini_429_caveat:
     entry["gemini_429_caveat"] = gemini_429_caveat
 
+# Issue #129 (opt-in capture hygiene) — record the finalized-capture metadata
+# and the committed-transcript hash on the receipt (env set by the dispatcher's
+# finalization choke point). Present only when hygiene was applied; absent for
+# legacy/default-off rows, which validate and verify unchanged. stderr_sha256
+# above already binds the finalized stderr bytes; transcript_or_log_sha256 binds
+# the committed transcript_or_log_path bytes (gzip bytes when compressed).
+_ch_streams = {}
+for _ch_key, _ch_raw in (
+    ("transcript", os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_JSON", "")),
+    ("stderr", os.environ.get("CAPTURE_HYGIENE_STDERR_JSON", "")),
+):
+    if _ch_raw:
+        try:
+            _ch_streams[_ch_key] = json.loads(_ch_raw)
+        except (ValueError, TypeError):
+            pass
+if _ch_streams:
+    entry["capture_hygiene"] = {"policy_version": 1, **_ch_streams}
+_ch_transcript_sha = os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_SHA256", "")
+if _ch_transcript_sha:
+    entry["transcript_or_log_sha256"] = strip_sha_prefix(_ch_transcript_sha)
+
 # S6a — attested third-party route receipts. Only emitted for the named
 # GLM/Neuralwatt/OpenCode profile; advisory OpenCode routes never append
 # strict receipts.
diff --git a/scripts/llm-dev b/scripts/llm-dev
index 05cfecd..ee5e511 100755
--- a/scripts/llm-dev
+++ b/scripts/llm-dev
@@ -1465,6 +1465,21 @@ receipt = {
 if re_adj_ref:
     receipt["fallback_disclosure"]["re_adjudication_ref"] = re_adj_ref
 
+# Issue #129: a provider-limited fallback receipt reuses the FAILED dispatch
+# row's capture paths verbatim. If those captures were hygienized (e.g. a
+# committed `.gz` transcript), carry the failed row's capture_hygiene block and
+# committed-transcript hash forward so the reused capture stays self-consistent
+# — verify-lifecycle requires a `.gz` transcript_or_log_path to have both. This
+# is additive: legacy failed rows carry neither, and nothing is fabricated.
+_ff_hygiene = failed_row.get("capture_hygiene")
+if isinstance(_ff_hygiene, dict):
+    receipt["capture_hygiene"] = _ff_hygiene
+    attempt_row["capture_hygiene"] = _ff_hygiene
+    fallback_row["capture_hygiene"] = _ff_hygiene
+_ff_transcript_sha = normalize_sha(failed_row.get("transcript_or_log_sha256"))
+if _ff_transcript_sha:
+    receipt["transcript_or_log_sha256"] = _ff_transcript_sha
+
 acquire_lock(inventory_path)
 if inventory_path.is_file():
     inventory = load_yaml(inventory_path)
@@ -1982,12 +1997,30 @@ if freeze_new_captures:
     if raw_path is None or not raw_path.is_file():
         fail(f"matched result row has no readable raw_output_path/transcript_or_log_path: {raw_ref!r}")
     declared_matches(raw_path, matching_row.get("raw_output_hash"), "raw output")
-    raw_target = raw_path.parent / f"{safe_capture}.raw.txt"
+    # Issue #129: preserve the source capture's compression suffix so a
+    # hygienized `.gz` capture is not misnamed as a plain `.raw.txt` on re-freeze
+    # (which would make the committed gzip bytes fail the verifier's mode/
+    # extension agreement check).
+    raw_suffix = ".raw.txt.gz" if str(raw_path).endswith(".gz") else ".raw.txt"
+    raw_target = raw_path.parent / f"{safe_capture}{raw_suffix}"
     raw_hash = copy_capture(raw_path, raw_target, "raw output")
     matching_row["raw_output_path"] = rel_to_repo(raw_target)
     matching_row["raw_output_hash"] = f"sha256:{raw_hash}"
     new_receipt["transcript_or_log_path"] = rel_to_repo(raw_target)
     frozen["raw"] = rel_to_repo(raw_target)
+    # Issue #129: carry the capture-hygiene metadata + committed-transcript hash
+    # onto the repaired receipt/result. copy_capture copies the bytes verbatim,
+    # so counts / committed_bytes / compression are unchanged and the recomputed
+    # raw_hash binds the same committed bytes. Required so a re-frozen `.gz`
+    # transcript still satisfies verify-lifecycle's path+hash+block co-dependence
+    # (no silent metadata drop). Additive: legacy receipts carry neither field.
+    _old_hygiene = old_receipt.get("capture_hygiene") if isinstance(old_receipt, dict) else None
+    if isinstance(_old_hygiene, dict):
+        new_receipt["capture_hygiene"] = _old_hygiene
+        matching_row["capture_hygiene"] = _old_hygiene
+    if str(raw_target).endswith(".gz") or _old_hygiene is not None \
+            or (isinstance(old_receipt, dict) and old_receipt.get("transcript_or_log_sha256")):
+        new_receipt["transcript_or_log_sha256"] = raw_hash
 
     stderr_ref = matching_row.get("stderr_path") or new_receipt.get("stderr_path")
     if stderr_ref:
@@ -1996,7 +2029,9 @@ if freeze_new_captures:
             fail(f"declared stderr capture is not readable: {stderr_ref!r}")
         declared_matches(stderr_path, matching_row.get("stderr_hash"), "stderr")
         declared_matches(stderr_path, new_receipt.get("stderr_sha256"), "receipt stderr")
-        stderr_target = stderr_path.parent / f"{safe_capture}.stderr.txt"
+        # Issue #129: preserve the source stderr capture's compression suffix.
+        stderr_suffix = ".stderr.txt.gz" if str(stderr_path).endswith(".gz") else ".stderr.txt"
+        stderr_target = stderr_path.parent / f"{safe_capture}{stderr_suffix}"
         stderr_hash = copy_capture(stderr_path, stderr_target, "stderr")
         matching_row["stderr_path"] = rel_to_repo(stderr_target)
         matching_row["stderr_hash"] = f"sha256:{stderr_hash}"
diff --git a/scripts/verify-all.sh b/scripts/verify-all.sh
index e7b759f..aac50e1 100755
--- a/scripts/verify-all.sh
+++ b/scripts/verify-all.sh
@@ -1715,6 +1715,8 @@ python_fixtures=(
   "i123-dispatch-telemetry-fixture.py|I123"
   # I124 (#124): per-seat provider/route state timeline (read-only; never evidence).
   "i124-fb-provider-fallback-state-fixture.py|I124"
+  # I129 (#129): opt-in capture hygiene (truncation/gzip) round-trip + verifier rejections.
+  "i129-capture-fixture.py|I129"
 )
 for entry in "${python_fixtures[@]}"; do
   IFS='|' read -r py_fixture py_label <<<"$entry"
diff --git a/scripts/verify-family-dispatch.sh b/scripts/verify-family-dispatch.sh
index f41e809..6507f00 100755
--- a/scripts/verify-family-dispatch.sh
+++ b/scripts/verify-family-dispatch.sh
@@ -278,6 +278,11 @@ allowed_high_entropy_tokens = allowed_high_entropy_tokens_from_manifest(manifest
 # secrets in §11 historical GLM prose/stderr. Capture-time and cache/run-state
 # scanning still call scan_text_for_secrets directly (registry not consulted).
 scan_committed_artifact = _rr.scan_committed_artifact
+# Issue #129: opt-in capture-hygiene read-back so the committed raw-sidecar
+# redaction re-scan sees the logical retained content (bounded gunzip when a
+# capture was compressed). The sha256 bind below already covers the committed
+# bytes as stored; only the scan text needs decompression.
+_ch = _load_lib_module(bundle / "scripts" / "_lib", "capture_hygiene")
 # F38: reused to assert a promoted OpenCode sibling file is verdict-shaped.
 _vs = _load_lib_module(bundle / "scripts" / "_lib", "verdict_shape")
 classify_verdict_shape = _vs.classify_verdict_shape
@@ -4910,7 +4915,19 @@ for d in dispatches:
             if actual != hash_val:
                 add_problem(f"{label}_sha256 mismatch: on-disk {actual} vs result {hash_val}")
             elif redaction_scan_in_scope:
-                text = p.read_text(encoding="utf-8", errors="replace")
+                # Issue #129: a compressed committed capture (raw_output/stderr)
+                # is bounded-gunzipped before the scan so compression never
+                # blinds the secret scan. Non-gz sidecars (prompt/stdin/plain
+                # captures) are read exactly as before. The sha256 bind above
+                # already covered the committed (gzip) bytes as stored.
+                _sidecar_bytes, _sidecar_err = _ch.load_committed_capture(
+                    p, declared_hygiene=None,
+                    max_decompressed_bytes=_ch.ABS_MAX_DECOMPRESS_BYTES,
+                )
+                if _sidecar_err is not None:
+                    add_problem(f"route-redaction: {label} capture-hygiene {_sidecar_err}")
+                    continue
+                text = _sidecar_bytes.decode("utf-8", errors="replace")
                 # G1: committed-sidecar RE-SCAN (prompt/stdin/raw_output/stderr)
                 # → scan_committed_artifact so a hash-pinned at-rest exemption can
                 # grandfather §11 historical GLM stderr/prose. Repo-relative path
diff --git a/scripts/verify-lifecycle.sh b/scripts/verify-lifecycle.sh
index 041ba63..09f1840 100755
--- a/scripts/verify-lifecycle.sh
+++ b/scripts/verify-lifecycle.sh
@@ -321,6 +321,8 @@ record_requires_file_scan = _rr.record_requires_file_scan
 compare_s2_metadata = _rr.compare_s2_metadata
 scan_text_for_secrets = _rr.scan_text_for_secrets
 allowed_high_entropy_tokens_from_manifest = _rr.allowed_high_entropy_tokens_from_manifest
+# Issue #129: opt-in capture-hygiene read-back (bounded gunzip + metadata checks).
+_ch = _load_lib_module(_lib_dir, "capture_hygiene")  # noqa: E402
 
 
 def is_hollow(value):
@@ -377,6 +379,47 @@ def file_sha256(path):
     return h.hexdigest()
 
 
+def verify_capture_hygiene_block(path, hygiene_sub, sha_present, label):
+    """Issue #129 — shared additive hygiene verification for ONE committed
+    capture (transcript or stderr). Returns (scan_text_or_None, problems).
+
+    Does NOT recompute the primary content hash — the caller owns that for its
+    named sha field (transcript_or_log_sha256 / stderr_sha256), binding the
+    committed bytes AS STORED. This helper enforces the rest:
+      * a `.gz` / gzip-magic committed path requires BOTH a content hash and a
+        capture_hygiene sub-block (closes the silent-metadata-drop hole; fails
+        closed WITHOUT decompressing an untrusted/unbounded gz);
+      * a present hygiene sub-block is internally consistent with the committed
+        and decompressed bytes (counts / flags / mode / marker / extension);
+      * bounded, safe decompression yields the logical retained text for the
+        redaction scan (the marker is part of it; the omitted middle is, by
+        design, absent and unscanned). Returns None text when the capture could
+        not be safely read, so the caller skips the scan on an already-failing
+        row. Legacy rows (no hygiene, plain file) return the plain decoded text,
+        exactly as the prior read_text path did."""
+    problems = []
+    is_gz = str(path).endswith(".gz") or _ch.is_gzip_file(path)
+    if is_gz and (not sha_present or not isinstance(hygiene_sub, dict)):
+        problems.append(
+            f"capture-hygiene-missing-metadata: {label} committed .gz capture "
+            f"requires both a content hash and a capture_hygiene sub-block"
+        )
+        return None, problems
+    declared_hyg = hygiene_sub if isinstance(hygiene_sub, dict) else None
+    content, err = _ch.load_committed_capture(
+        path, declared_hygiene=declared_hyg,
+        max_decompressed_bytes=_ch.ABS_MAX_DECOMPRESS_BYTES,
+    )
+    if err is not None:
+        problems.append(f"capture-hygiene: {label} {err}")
+        return None, problems
+    if isinstance(hygiene_sub, dict):
+        for hp in _ch.validate_capture_hygiene(hygiene_sub, path, content):
+            problems.append(f"capture-hygiene: {label} {hp}")
+    scan_text = content.decode("utf-8", errors="replace") if content is not None else None
+    return scan_text, problems
+
+
 def parse_frontmatter(path):
     text = path.read_text()
     fm = {}
@@ -2005,24 +2048,53 @@ for (phase, role, fam) in expected:
                 f"output frontmatter status={fm_status!r} (expected 'completed' or 'approved')"
             )
 
-    # Transcript / log presence (existence only — content is opaque).
+    # Transcript / log presence. Existence is always required (legacy behavior).
+    # Issue #129 (opt-in capture hygiene): a present transcript_or_log_sha256
+    # byte-binds the COMMITTED transcript bytes (gzip bytes when compressed); a
+    # capture_hygiene.transcript sub-block and any .gz committed path are
+    # validated for consistency; and the redaction scan runs on the logical
+    # retained content (bounded gunzip when compressed). Legacy rows carry
+    # neither field and behave exactly as before (existence-only + optional scan).
     transcript_value = r.get("transcript_or_log_path")
     transcript_path = resolve_relative(transcript_value, manifest_root()) if isinstance(transcript_value, str) else None
+    _cap_hygiene = r.get("capture_hygiene") if isinstance(r.get("capture_hygiene"), dict) else {}
     if transcript_path is None or not transcript_path.is_file():
         problems.append(
             f"missing-transcript: receipt {key} round={rnd} "
             f"transcript_or_log_path={transcript_value!r}"
         )
-    elif redaction_scan_in_scope:
-        text = transcript_path.read_text(encoding="utf-8", errors="replace")
-        for redaction_problem in scan_text_for_secrets(
-            text,
-            f"receipt {key} transcript",
-            allowed_high_entropy_tokens=allowed_high_entropy_tokens,
-        ):
-            problems.append(
-                f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
-            )
+    else:
+        _t_sha_raw = r.get("transcript_or_log_sha256")
+        if _t_sha_raw is not None:
+            _t_declared, _t_sha_err = validate_declared_sha(_t_sha_raw)
+            if _t_sha_err is not None:
+                problems.append(
+                    f"invalid-sha256: receipt {key} round={rnd} "
+                    f"transcript_or_log_sha256 {_t_sha_err}"
+                )
+            else:
+                _t_actual = file_sha256(transcript_path)
+                if _t_declared != _t_actual:
+                    problems.append(
+                        f"hash-mismatch: receipt {key} round={rnd} transcript "
+                        f"declared={_t_declared} actual={_t_actual}"
+                    )
+        _t_scan_text, _t_hyg_problems = verify_capture_hygiene_block(
+            transcript_path,
+            _cap_hygiene.get("transcript"),
+            _t_sha_raw is not None,
+            f"receipt {key} round={rnd} transcript",
+        )
+        problems.extend(_t_hyg_problems)
+        if redaction_scan_in_scope and _t_scan_text is not None:
+            for redaction_problem in scan_text_for_secrets(
+                _t_scan_text,
+                f"receipt {key} transcript",
+                allowed_high_entropy_tokens=allowed_high_entropy_tokens,
+            ):
+                problems.append(
+                    f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
+                )
 
     # Optional stderr capture hash. Legacy receipts do not carry this
     # field, but once present it becomes evidence and must be byte-bound.
@@ -2048,16 +2120,27 @@ for (phase, role, fam) in expected:
                         f"hash-mismatch: receipt {key} round={rnd} stderr "
                         f"declared={declared_stderr} actual={actual_stderr}"
                     )
-                elif redaction_scan_in_scope:
-                    text = stderr_path.read_text(encoding="utf-8", errors="replace")
-                    for redaction_problem in scan_text_for_secrets(
-                        text,
-                        f"receipt {key} stderr",
-                        allowed_high_entropy_tokens=allowed_high_entropy_tokens,
-                    ):
-                        problems.append(
-                            f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
-                        )
+                else:
+                    # Issue #129: validate the stderr capture_hygiene sub-block
+                    # (and .gz-requires-metadata) and scan the logical retained
+                    # content (bounded gunzip when compressed). stderr_sha256
+                    # above already byte-bound the committed bytes as stored.
+                    _e_scan_text, _e_hyg_problems = verify_capture_hygiene_block(
+                        stderr_path,
+                        _cap_hygiene.get("stderr"),
+                        True,
+                        f"receipt {key} round={rnd} stderr",
+                    )
+                    problems.extend(_e_hyg_problems)
+                    if redaction_scan_in_scope and _e_scan_text is not None:
+                        for redaction_problem in scan_text_for_secrets(
+                            _e_scan_text,
+                            f"receipt {key} stderr",
+                            allowed_high_entropy_tokens=allowed_high_entropy_tokens,
+                        ):
+                            problems.append(
+                                f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
+                            )
 
     # Dispatch bundle attestation. Dedupe by (intent, result) pair for
     # the subprocess call, but the per-receipt entry-binding below runs
diff --git a/scripts/verify-schema.sh b/scripts/verify-schema.sh
index f5a8b86..bf2a815 100755
--- a/scripts/verify-schema.sh
+++ b/scripts/verify-schema.sh
@@ -62,6 +62,54 @@ if [[ "$run_bundle_regressions" == "1" ]]; then
   check-jsonschema --schemafile "$receipt_schema" "$grandfathered_receipt"
   echo "verify-schema: OK (SC-7 grandfathered pre-L4 receipt validates unchanged)"
 
+  # Issue #129 (opt-in capture hygiene) — additive receipt fields.
+  hygiene_pass_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-pass.yaml"
+  echo "verify-schema: validating capture-hygiene positive receipt $hygiene_pass_receipt against $receipt_schema"
+  check-jsonschema --schemafile "$receipt_schema" "$hygiene_pass_receipt"
+  echo "verify-schema: OK (capture-hygiene transcript_or_log_sha256 + capture_hygiene block accepted)"
+
+  hygiene_missing_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-missing-committed-bytes.yaml"
+  echo "verify-schema: validating capture-hygiene required-field rejection for $hygiene_missing_receipt against $receipt_schema"
+  hygiene_missing_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-hygiene-missing.XXXXXX")"
+  trap 'rm -f "$hygiene_missing_output"' EXIT
+  set +e
+  check-jsonschema --schemafile "$receipt_schema" "$hygiene_missing_receipt" >"$hygiene_missing_output" 2>&1
+  hygiene_missing_status=$?
+  set -e
+  if [[ "$hygiene_missing_status" -eq 0 ]]; then
+    echo "verify-schema: FAILED — capture_hygiene entry missing committed_bytes was accepted." >&2
+    exit 1
+  fi
+  if ! grep -Fq "'committed_bytes' is a required property" "$hygiene_missing_output"; then
+    echo "verify-schema: FAILED — capture-hygiene required-field regression did not emit the expected diagnostic." >&2
+    sed 's/^/  /' "$hygiene_missing_output" >&2
+    exit 1
+  fi
+  rm -f "$hygiene_missing_output"
+  trap - EXIT
+  echo "verify-schema: OK (capture_hygiene required-field regression rejected)"
+
+  hygiene_unknown_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-unknown-key.yaml"
+  echo "verify-schema: validating capture-hygiene closed-object rejection for $hygiene_unknown_receipt against $receipt_schema"
+  hygiene_unknown_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-hygiene-unknown.XXXXXX")"
+  trap 'rm -f "$hygiene_unknown_output"' EXIT
+  set +e
+  check-jsonschema --schemafile "$receipt_schema" "$hygiene_unknown_receipt" >"$hygiene_unknown_output" 2>&1
+  hygiene_unknown_status=$?
+  set -e
+  if [[ "$hygiene_unknown_status" -eq 0 ]]; then
+    echo "verify-schema: FAILED — capture_hygiene entry with an undeclared field was accepted." >&2
+    exit 1
+  fi
+  if ! grep -Fq "Additional properties are not allowed ('bogus_undeclared_field' was unexpected)" "$hygiene_unknown_output"; then
+    echo "verify-schema: FAILED — capture-hygiene closed-object regression did not emit the expected diagnostic." >&2
+    sed 's/^/  /' "$hygiene_unknown_output" >&2
+    exit 1
+  fi
+  rm -f "$hygiene_unknown_output"
+  trap - EXIT
+  echo "verify-schema: OK (capture_hygiene closed-object regression rejected)"
+
   echo "verify-schema: validating dependency rejection for $invalid_receipt against $receipt_schema"
   dependency_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-dependency.XXXXXX")"
   trap 'rm -f "$dependency_output"' EXIT
```
