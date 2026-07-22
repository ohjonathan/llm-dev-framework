You are the NON-AUTHOR adversarial reviewer (family: gemini, role: D.2 adversarial) for
Board-C phase D.2 of a self-authored (Claude/Anthropic) framework change (opt-in,
default-off "capture hygiene"). You ALREADY reviewed B.1 and returned Request changes with
2 blockers + 3 nits; the author applied fixes. Your D.2 job is TWO-fold and adversarial:
 (A) For EACH of your B.1 findings, verify the fix is CORRECT and NON-VACUOUS (not a
     cosmetic no-op; it actually blocks the failure scenario you described).
 (B) Hunt for NEW or INCOMPLETE-fix defects introduced by the fixes, and any blocker you
     missed in B.1. Especially: can the new truncation-marker detection be evaded or cause
     false positives on legitimate captures? Is the marker reconstruction (build_marker vs
     recorded marker) exact? Does the 64 MiB decompress cap ever false-reject a legit
     capture or still allow OOM? Any determinism/atomicity/default-off regressions?

Your B.1 findings (all claimed fixed on the new target):
 B1 (blocker): truncation-only (non-.gz) capture with dropped capture_hygiene block read as complete.
 B2 (blocker): marker embedded counts/sha not cross-checked against metadata (forgeable).
 N1: 2 GiB decompress backstop (OOM risk).  N2: negative counts not rejected.  N3: repair-redispatch stale transcript_or_log_sha256.

Output EXACTLY:
VERDICT: <Approve | Approve with nits | Request changes | Reject>
FIX_VERIFICATION: for each of B1,B2,N1,N2,N3 -> <fixed-correctly | vacuous/incomplete | not-addressed> + one line why.
BLOCKERS: numbered <symbol/line> — <concrete failure scenario>, or "none".
NITS: numbered or "none".

## Fix diff (B.1 target e4c3c75e380cb2a971e5459950d7f0cfadecb5e7 -> D.2 target cfe6d0dc5d6ac66c3d4344c7d5297d03ddb6b124)
```diff
diff --git a/examples/i129-capture-fixture.py b/examples/i129-capture-fixture.py
index a9f2cdc..622db3c 100644
--- a/examples/i129-capture-fixture.py
+++ b/examples/i129-capture-fixture.py
@@ -193,6 +193,15 @@ def section_module(work: Path):
     ck(_mode_err is not None and "mode-extension-mismatch" in _mode_err, "[C13] declared compression=none on gzip bytes rejected")
     ck(any("marker" in p or "final-size" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], marker=(r["hygiene"]["marker"] + "X")), r["committed_path"], content)),
        "[C13] tampered marker rejected")
+    # [B2] the marker's embedded counts + original_sha256 must be consistent with
+    # the metadata: forge original_sha256 so the reconstructed marker differs.
+    ck(any("marker-inconsistent" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], original_sha256="sha256:" + "b" * 64), r["committed_path"], content)),
+       "[B2] forged marker (reconstruction mismatch) rejected")
+    ck(any("marker-unverifiable" in p for p in ch.validate_capture_hygiene({k: v for k, v in r["hygiene"].items() if k != "original_sha256"}, r["committed_path"], content)),
+       "[B2] truncated block without original_sha256 rejected")
+    # [N2] negative byte count rejected (defense-in-depth beyond schema minimum:0).
+    ck(any("negative-count" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], omitted_bytes=-1), r["committed_path"], content)),
+       "[N2] negative byte count rejected")
 
     # C18 malformed / trailing / zip-bomb.
     bomb = ch.gzip_bytes(b"\x00" * (40 * 1024 * 1024))
@@ -499,6 +508,29 @@ def section_producer(workdir: Path):
            "[C7] producer truncated-to-cap then gzipped; verify accepts")
         run_expect(vlife_cmd(tr), 0, "[C7] verify-lifecycle accepts truncated+gzipped bundle", FAILURES, env=env_fix)
 
+    # B1 truncation-only (non-.gz) capture with the receipt's hygiene metadata
+    # dropped: the marker is still in the committed .txt, so verify MUST fail
+    # (truncated evidence never silently treated as complete).
+    tro = workdir / "trunc-only"
+    art_tro = build_repo(tro)
+    ptro = run_producer(tro, art_tro, ["--max-capture-bytes", "512"])
+    if ck(ptro.returncode == 0, "[B1] truncation-only dispatch rc=0"):
+        r_tro = only_receipt(tro)
+        tsub = (r_tro or {}).get("capture_hygiene", {}).get("transcript", {})
+        ck(tsub.get("truncated") is True and tsub.get("compression") == "none"
+           and not str((r_tro or {}).get("transcript_or_log_path", "")).endswith(".gz"),
+           "[B1] producer made a truncation-only (.txt) transcript, truncated=true")
+        run_expect(vlife_cmd(tro), 0, "[B1] verify accepts the truncation-only bundle", FAILURES, env=env_fix)
+        dropm = workdir / "trunc-only-dropped"
+        shutil.copytree(tro, dropm)
+        inv_p = dropm / "review-board" / "receipts.yaml"
+        inv = yaml.safe_load(inv_p.read_text(encoding="utf-8"))
+        inv["receipts"][0].pop("capture_hygiene", None)
+        inv["receipts"][0].pop("transcript_or_log_sha256", None)
+        inv_p.write_text(yaml.safe_dump(inv, sort_keys=False), encoding="utf-8")
+        pr = run_expect(vlife_cmd(dropm), 1, "[B1] truncation-only w/ dropped metadata -> verify FAILS", FAILURES, env=env_fix)
+        ck("capture-hygiene-undeclared-truncation" in (pr.stdout + pr.stderr), "[B1] failure diagnostic is undeclared-truncation")
+
     # C16 invalid CLI value exits 64 and creates NO evidence / receipt.
     inv_repo = workdir / "invalid-cli"
     art_iv = build_repo(inv_repo)
diff --git a/scripts/_lib/capture_hygiene.py b/scripts/_lib/capture_hygiene.py
index f888cc7..2d6063c 100644
--- a/scripts/_lib/capture_hygiene.py
+++ b/scripts/_lib/capture_hygiene.py
@@ -61,9 +61,15 @@ GZIP_MAGIC = b"\x1f\x8b"
 MARKER_MAGIC = "LLM-DEV-CAPTURE-HYGIENE-TRUNCATION-v1"
 NUM_WIDTH = 20
 
-# Overflow ceiling for the CLI byte flags and the absolute decompression backstop.
+# Overflow ceiling for the CLI byte flags.
 HYGIENE_MAX_BYTES = 2147483647  # 2 GiB - 1
-ABS_MAX_DECOMPRESS_BYTES = HYGIENE_MAX_BYTES
+# Absolute decompression backstop. This is the PEAK in-memory ceiling for a
+# bounded gunzip and is applied even when a receipt declares a larger
+# final_uncompressed_bytes, so a receipt cannot force an unbounded (OOM-scale)
+# allocation on a memory-constrained verifier host (B.1 finding). Real lifecycle
+# captures are worker transcripts (KB–low-MB); 64 MiB is generous for a retained
+# capture and rejects absurd declarations by failing closed (decompress-overrun).
+ABS_MAX_DECOMPRESS_BYTES = 64 * 1024 * 1024
 
 # Minimum head/tail each side of a truncated capture, so a cap is "usable".
 MIN_SIDE_BYTES = 64
@@ -119,6 +125,23 @@ MARKER_LEN = len(build_marker(0, 0, 0, 0, "0" * 64))
 # Smallest cap that can hold the marker plus a meaningful head + tail.
 MIN_MAX_CAPTURE_BYTES = MARKER_LEN + 2 * MIN_SIDE_BYTES
 
+# Exact well-formed-marker regex (the full fixed-width framing, not a loose magic
+# substring — a transcript that merely quotes the magic must NOT match). Used to
+# refuse a committed capture that IS truncated (a real marker is present) whose
+# receipt omits the capture_hygiene metadata, so truncated evidence can never be
+# silently treated as complete (B.1 finding).
+_MARKER_RE = re.compile(
+    rb"\n<<<" + re.escape(MARKER_MAGIC.encode("ascii"))
+    + (rb" original_bytes=\d{%d} head_bytes=\d{%d} tail_bytes=\d{%d} "
+       rb"omitted_bytes=\d{%d} original_sha256=[0-9a-f]{64}>>>\n"
+       % (NUM_WIDTH, NUM_WIDTH, NUM_WIDTH, NUM_WIDTH))
+)
+
+
+def content_has_truncation_marker(content_bytes) -> bool:
+    """True iff the bytes contain a well-formed capture-hygiene truncation marker."""
+    return bool(content_bytes) and _MARKER_RE.search(content_bytes) is not None
+
 
 # --------------------------------------------------------------------------- #
 # Flag validation (exit 64) — one authoritative implementation.
@@ -375,13 +398,14 @@ def load_committed_capture(path, *, declared_hygiene=None, max_decompressed_byte
             return p.read_bytes(), None
         except OSError as exc:
             return None, f"capture-read-error: {exc}"
-    bound = max_decompressed_bytes
+    bound = max_decompressed_bytes if max_decompressed_bytes is not None else ABS_MAX_DECOMPRESS_BYTES
     if declared_hygiene is not None:
         declared_final = declared_hygiene.get("final_uncompressed_bytes")
         if isinstance(declared_final, int):
-            bound = declared_final if bound is None else min(bound, declared_final)
-    if bound is None:
-        bound = ABS_MAX_DECOMPRESS_BYTES
+            bound = min(bound, declared_final)
+    # Hard peak-memory ceiling: never decompress beyond the absolute backstop even
+    # if a receipt declares a larger final size (defends a constrained verifier).
+    bound = min(bound, ABS_MAX_DECOMPRESS_BYTES)
     return _bounded_gunzip(p, bound)
 
 
@@ -441,9 +465,12 @@ def validate_capture_hygiene(sub, committed_path, content_bytes):
         "original_bytes", "retained_bytes", "omitted_bytes",
         "head_bytes", "tail_bytes", "final_uncompressed_bytes",
     )}
-    if any(not isinstance(v, int) for v in counts.values()):
+    if any(not isinstance(v, int) or isinstance(v, bool) for v in counts.values()):
         problems.append("capture-hygiene-noninteger-count")
         return problems
+    if any(v < 0 for v in counts.values()):
+        problems.append("capture-hygiene-negative-count")
+        return problems
     orig = counts["original_bytes"]
     ret = counts["retained_bytes"]
     omit = counts["omitted_bytes"]
@@ -466,6 +493,25 @@ def validate_capture_hygiene(sub, committed_path, content_bytes):
         else:
             marker_bytes = marker.encode("utf-8", errors="surrogatepass")
             mlen = len(marker_bytes)
+            # B.1 finding: the marker's EMBEDDED counts + original_sha256 must be
+            # consistent with the metadata block. Reconstruct the marker from the
+            # declared counts + original_sha256 and require an exact match, so the
+            # marker's forensic numbers cannot be forged to disagree with the
+            # metadata (which is itself bound to the actual bytes by the offset +
+            # final-size checks below).
+            original_sha = strip_sha_prefix(sub.get("original_sha256"))
+            if not (isinstance(original_sha, str) and re.fullmatch(r"[0-9a-f]{64}", original_sha)):
+                problems.append(
+                    "capture-hygiene-marker-unverifiable: truncated=true requires a "
+                    "64-hex original_sha256 to reconstruct and pin the marker"
+                )
+            else:
+                expected_marker = build_marker(head, tail, omit, orig, original_sha)
+                if marker_bytes != expected_marker:
+                    problems.append(
+                        "capture-hygiene-marker-inconsistent: recorded marker does not match "
+                        "the marker reconstructed from the declared counts + original_sha256"
+                    )
             if finu != head + mlen + tail:
                 problems.append(
                     f"capture-hygiene-final-size-inconsistent: final_uncompressed={finu} "
diff --git a/scripts/llm-dev b/scripts/llm-dev
index ee5e511..6b9edbe 100755
--- a/scripts/llm-dev
+++ b/scripts/llm-dev
@@ -2019,8 +2019,13 @@ if freeze_new_captures:
         new_receipt["capture_hygiene"] = _old_hygiene
         matching_row["capture_hygiene"] = _old_hygiene
     if str(raw_target).endswith(".gz") or _old_hygiene is not None \
-            or (isinstance(old_receipt, dict) and old_receipt.get("transcript_or_log_sha256")):
+            or (isinstance(old_receipt, dict) and old_receipt.get("transcript_or_log_sha256")) \
+            or matching_row.get("transcript_or_log_sha256"):
         new_receipt["transcript_or_log_sha256"] = raw_hash
+        # Refresh the result row's committed-transcript hash too (bytes were
+        # copied verbatim, so this equals the recomputed raw_hash) — never leave
+        # a stale transcript_or_log_sha256 on the re-frozen result row.
+        matching_row["transcript_or_log_sha256"] = f"sha256:{raw_hash}"
 
     stderr_ref = matching_row.get("stderr_path") or new_receipt.get("stderr_path")
     if stderr_ref:
diff --git a/scripts/verify-lifecycle.sh b/scripts/verify-lifecycle.sh
index 09f1840..a9dc6cb 100755
--- a/scripts/verify-lifecycle.sh
+++ b/scripts/verify-lifecycle.sh
@@ -413,6 +413,19 @@ def verify_capture_hygiene_block(path, hygiene_sub, sha_present, label):
     if err is not None:
         problems.append(f"capture-hygiene: {label} {err}")
         return None, problems
+    # B.1 finding: a committed capture that IS truncated (a well-formed marker is
+    # present in the logical content) but whose receipt omits the capture_hygiene
+    # metadata (or does not declare truncated=true) must FAIL — truncated evidence
+    # is never silently treated as complete. The .gz-requires-metadata rule above
+    # covers compressed captures; this covers the truncation-only (plain) case.
+    if content is not None and _ch.content_has_truncation_marker(content):
+        if not (isinstance(hygiene_sub, dict) and hygiene_sub.get("truncated") is True):
+            problems.append(
+                f"capture-hygiene-undeclared-truncation: {label} committed capture "
+                f"contains a truncation marker but the receipt does not declare "
+                f"capture_hygiene.truncated=true"
+            )
+            return None, problems
     if isinstance(hygiene_sub, dict):
         for hp in _ch.validate_capture_hygiene(hygiene_sub, path, content):
             problems.append(f"capture-hygiene: {label} {hp}")
```

## Full current scripts/_lib/capture_hygiene.py (D.2 target cfe6d0dc5d6ac66c3d4344c7d5297d03ddb6b124)
```python
#!/usr/bin/env python3
"""Deterministic, opt-in capture hygiene for raw lifecycle captures (Issue #129).

V2-I129 (Move 6 slice 5). Finalize a newly produced RAW transcript / stderr
capture in its committed form BEFORE the dispatch result / lifecycle receipt row
is written, so the recorded SHA-256 binds the committed bytes AS STORED and
verification validates them as-is. Default-off: engaged only when the dispatch
wrapper passes an explicit byte cap and/or gzip threshold.

Frozen pipeline order (non-negotiable):
  raw captured bytes
    -> deterministic head/tail truncation (if enabled)
    -> deterministic gzip (if enabled)
    -> atomic final artifact commit
    -> SHA-256 of committed bytes
    -> result/receipt append

Single source of truth for both:
  * the producer (scripts/dispatch-family-review.sh, `finalize`/`validate`
    subcommands via python3), and
  * the verifiers (scripts/verify-lifecycle.sh, scripts/verify-family-dispatch.sh)
    via import of load_committed_capture / read_capture_for_scan /
    validate_capture_hygiene.

Determinism: truncation is pure byte slicing (binary / invalid-UTF-8 safe); gzip
uses zlib with a fixed gzip container (wbits=31 => mtime=0, no FNAME, OS byte
0xff), so identical finalized input + identical policy yields byte-identical
committed bytes and SHA-256 across repeated executions on a fixed zlib build. The
DEFLATE payload MAY differ across zlib *versions*; a cross-version golden must be
recorded alongside its zlib version.

Honesty: truncation is a deliberate, recorded content reduction. Bytes in the
omitted middle are, by construction, absent from the committed artifact and are
therefore NOT present for the downstream redaction scan. This is recorded
truthfully as omitted_bytes and MUST NOT be described as complete evidence.

The SHA binds the gzip bytes AS STORED. Verification never hashes the decompressed
representation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import zlib
from pathlib import Path

POLICY_VERSION = 1
SHA_PREFIX = "sha256:"
GZIP_MAGIC = b"\x1f\x8b"

# Fixed-width numeric fields make the truncation marker a COMPILE-TIME CONSTANT
# length, so `head + marker + tail <= cap` is provable without a circular
# length dependence. Width 20 covers any byte count < 10**20 (far beyond
# HYGIENE_MAX_BYTES); original_sha256 is always 64 hex chars.
MARKER_MAGIC = "LLM-DEV-CAPTURE-HYGIENE-TRUNCATION-v1"
NUM_WIDTH = 20

# Overflow ceiling for the CLI byte flags.
HYGIENE_MAX_BYTES = 2147483647  # 2 GiB - 1
# Absolute decompression backstop. This is the PEAK in-memory ceiling for a
# bounded gunzip and is applied even when a receipt declares a larger
# final_uncompressed_bytes, so a receipt cannot force an unbounded (OOM-scale)
# allocation on a memory-constrained verifier host (B.1 finding). Real lifecycle
# captures are worker transcripts (KB–low-MB); 64 MiB is generous for a retained
# capture and rejects absurd declarations by failing closed (decompress-overrun).
ABS_MAX_DECOMPRESS_BYTES = 64 * 1024 * 1024

# Minimum head/tail each side of a truncated capture, so a cap is "usable".
MIN_SIDE_BYTES = 64


class UsageError(Exception):
    """A CLI/flag validation error -> exit 64 (usage)."""


class CaptureHygieneError(Exception):
    """A finalization error -> fail closed before any receipt is written."""


# --------------------------------------------------------------------------- #
# Hashing helpers (emit the `sha256:<hex>` prefixed form to match file_hash()
# in dispatch-family-review.sh; receipt normalization strips the prefix).
# --------------------------------------------------------------------------- #
def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_prefixed(data: bytes) -> str:
    return SHA_PREFIX + _sha256_hex(data)


def strip_sha_prefix(value):
    if isinstance(value, str) and value.startswith(SHA_PREFIX):
        return value[len(SHA_PREFIX):]
    return value


# --------------------------------------------------------------------------- #
# Marker
# --------------------------------------------------------------------------- #
def build_marker(head_len: int, tail_len: int, omitted: int,
                 original_len: int, original_sha256_hex: str) -> bytes:
    """One unambiguous, fixed-length ASCII marker separating the retained head
    and tail. Leading/trailing newlines keep it from gluing onto payload bytes."""
    return (
        "\n<<<" + MARKER_MAGIC
        + " original_bytes=" + f"{original_len:0{NUM_WIDTH}d}"
        + " head_bytes=" + f"{head_len:0{NUM_WIDTH}d}"
        + " tail_bytes=" + f"{tail_len:0{NUM_WIDTH}d}"
        + " omitted_bytes=" + f"{omitted:0{NUM_WIDTH}d}"
        + " original_sha256=" + original_sha256_hex
        + ">>>\n"
    ).encode("ascii")


# Constant marker length (all numeric fields fixed width; sha is 64 hex).
MARKER_LEN = len(build_marker(0, 0, 0, 0, "0" * 64))

# Smallest cap that can hold the marker plus a meaningful head + tail.
MIN_MAX_CAPTURE_BYTES = MARKER_LEN + 2 * MIN_SIDE_BYTES

# Exact well-formed-marker regex (the full fixed-width framing, not a loose magic
# substring — a transcript that merely quotes the magic must NOT match). Used to
# refuse a committed capture that IS truncated (a real marker is present) whose
# receipt omits the capture_hygiene metadata, so truncated evidence can never be
# silently treated as complete (B.1 finding).
_MARKER_RE = re.compile(
    rb"\n<<<" + re.escape(MARKER_MAGIC.encode("ascii"))
    + (rb" original_bytes=\d{%d} head_bytes=\d{%d} tail_bytes=\d{%d} "
       rb"omitted_bytes=\d{%d} original_sha256=[0-9a-f]{64}>>>\n"
       % (NUM_WIDTH, NUM_WIDTH, NUM_WIDTH, NUM_WIDTH))
)


def content_has_truncation_marker(content_bytes) -> bool:
    """True iff the bytes contain a well-formed capture-hygiene truncation marker."""
    return bool(content_bytes) and _MARKER_RE.search(content_bytes) is not None


# --------------------------------------------------------------------------- #
# Flag validation (exit 64) — one authoritative implementation.
# --------------------------------------------------------------------------- #
def validate_flag_int(raw, *, name: str, min_value: int,
                      max_value: int = HYGIENE_MAX_BYTES):
    """Validate one positive-integer byte flag. Returns the int, or None if the
    flag was not supplied. Raises UsageError (=> exit 64) otherwise."""
    if raw is None:
        return None
    if not isinstance(raw, str) or raw == "":
        raise UsageError(f"{name} requires a positive integer of bytes")
    if not re.fullmatch(r"[1-9][0-9]*", raw):
        raise UsageError(
            f"{name} must be a positive integer with no sign/decimal/leading zero "
            f"(got {raw!r})"
        )
    val = int(raw)
    if val > max_value:
        raise UsageError(f"{name} exceeds the maximum of {max_value} bytes (got {val})")
    if val < min_value:
        raise UsageError(
            f"{name} is below the minimum usable value of {min_value} bytes (got {val}); "
            f"a truncation cap must hold the {MARKER_LEN}-byte marker plus "
            f"{MIN_SIDE_BYTES} head + {MIN_SIDE_BYTES} tail bytes"
        )
    return val


def resolve_policy(max_capture_bytes, gzip_threshold):
    """Validate + resolve both flags together. Returns (cap|None, threshold|None)."""
    cap = validate_flag_int(max_capture_bytes, name="--max-capture-bytes",
                            min_value=MIN_MAX_CAPTURE_BYTES)
    threshold = validate_flag_int(gzip_threshold, name="--gzip-threshold",
                                  min_value=1)
    return cap, threshold


# --------------------------------------------------------------------------- #
# Truncation (bytes; deterministic; binary / invalid-UTF-8 safe).
# --------------------------------------------------------------------------- #
def truncate_bytes(data: bytes, cap):
    """Return (out_bytes, counts). If cap is None or len(data) <= cap the bytes
    are preserved EXACTLY (truncated=False). Otherwise retain a deterministic
    head + tail separated by one marker so len(out) == cap exactly."""
    n = len(data)
    if cap is None or n <= cap:
        return data, {
            "truncated": False,
            "original_bytes": n,
            "retained_bytes": n,
            "omitted_bytes": 0,
            "head_bytes": n,
            "tail_bytes": 0,
            "final_uncompressed_bytes": n,
            "marker": None,
        }
    avail = cap - MARKER_LEN
    if avail < 2 * MIN_SIDE_BYTES:
        # Guarded upstream by validate_flag_int; defensive fail-closed here.
        raise CaptureHygieneError(
            f"cap {cap} too small for marker ({MARKER_LEN}) + retained regions"
        )
    head_len = (avail + 1) // 2  # head takes the odd byte, deterministically
    tail_len = avail - head_len
    head = data[:head_len]
    tail = data[n - tail_len:] if tail_len else b""
    omitted = n - head_len - tail_len
    marker = build_marker(head_len, tail_len, omitted, n, _sha256_hex(data))
    out = head + marker + tail
    # Invariant: len(out) == head_len + MARKER_LEN + tail_len == avail + MARKER_LEN == cap
    return out, {
        "truncated": True,
        "original_bytes": n,
        "retained_bytes": head_len + tail_len,
        "omitted_bytes": omitted,
        "head_bytes": head_len,
        "tail_bytes": tail_len,
        "final_uncompressed_bytes": len(out),
        "marker": marker.decode("ascii"),
    }


# --------------------------------------------------------------------------- #
# Deterministic gzip.
# --------------------------------------------------------------------------- #
def gzip_bytes(data: bytes, level: int = 9) -> bytes:
    """Deterministic gzip container: zlib wbits=31 writes mtime=0 and no FNAME.
    zlib stamps a build-specific OS byte at header index 9; we normalize it to
    0xff ("unknown", the gzip-module convention) so the header is fully
    canonical and platform-independent — no current timestamp, source filename,
    or host data. FLG is 0x00 (no FEXTRA/FNAME/FCOMMENT), so index 9 is the OS
    byte. Identical input + level => byte-identical output on a fixed zlib build."""
    compressor = zlib.compressobj(level, zlib.DEFLATED, 31, 8, zlib.Z_DEFAULT_STRATEGY)
    raw = compressor.compress(data) + compressor.flush()
    out = bytearray(raw)
    # Header layout with FLG==0x00: [0:2]=magic [2]=CM [3]=FLG [4:8]=MTIME(0)
    # [8]=XFL [9]=OS. Normalize the OS byte for cross-build determinism.
    if len(out) >= 10 and out[0:2] == GZIP_MAGIC and out[3] == 0x00:
        out[9] = 0xFF
    return bytes(out)


# --------------------------------------------------------------------------- #
# Atomic commit (F22 anti-symlink + F23 O_EXCL temp + os.replace).
# --------------------------------------------------------------------------- #
def _atomic_write(path: Path, data: bytes) -> None:
    path = Path(path)
    parent = path.parent
    # F22: never follow/overwrite a pre-existing symlink at the destination.
    try:
        if os.path.islink(path) or path.exists():
            os.unlink(path)
    except FileNotFoundError:
        pass
    fd, tmp = tempfile.mkstemp(dir=str(parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


# --------------------------------------------------------------------------- #
# Producer entry point.
# --------------------------------------------------------------------------- #
def finalize_capture(src_path, *, max_capture_bytes, gzip_threshold) -> dict:
    """Finalize one raw capture in place per the frozen order. Returns a dict:
        {committed_path, committed_sha256, hygiene: <persisted sub-block>}
    On ANY failure raises CaptureHygieneError, leaving the original intact and
    removing only its own temp (so no receipt references a partial artifact)."""
    src = Path(src_path)
    try:
        data = src.read_bytes()
    except OSError as exc:
        raise CaptureHygieneError(f"cannot read capture {src}: {exc}") from exc

    payload, counts = truncate_bytes(data, max_capture_bytes)
    final_uncompressed = len(payload)

    gzipped = gzip_threshold is not None and final_uncompressed > gzip_threshold
    if gzipped:
        committed = gzip_bytes(payload)
        committed_path = src.with_name(src.name + ".gz")
    else:
        committed = payload
        committed_path = src

    try:
        _atomic_write(committed_path, committed)
        # On compression the raw uncompressed capture is superseded; remove it so
        # raw bytes are not left beside the committed artifact.
        if gzipped and committed_path != src:
            try:
                src.unlink()
            except FileNotFoundError:
                pass
    except OSError as exc:
        raise CaptureHygieneError(f"cannot commit capture {committed_path}: {exc}") from exc

    hygiene = {
        "truncated": counts["truncated"],
        "compression": "gzip" if gzipped else "none",
        "original_bytes": counts["original_bytes"],
        "retained_bytes": counts["retained_bytes"],
        "omitted_bytes": counts["omitted_bytes"],
        "head_bytes": counts["head_bytes"],
        "tail_bytes": counts["tail_bytes"],
        "final_uncompressed_bytes": counts["final_uncompressed_bytes"],
        "committed_bytes": len(committed),
        "extension": committed_path.suffix,
        "original_sha256": sha256_prefixed(data),
    }
    if counts["marker"] is not None:
        hygiene["marker"] = counts["marker"]

    return {
        "committed_path": str(committed_path),
        "committed_sha256": sha256_prefixed(committed),
        "hygiene": hygiene,
    }


# --------------------------------------------------------------------------- #
# Verifier helpers.
# --------------------------------------------------------------------------- #
def _read_head(path: Path, n: int) -> bytes:
    try:
        with open(path, "rb") as handle:
            return handle.read(n)
    except OSError:
        return b""


def is_gzip_file(path) -> bool:
    return _read_head(Path(path), 2) == GZIP_MAGIC


def _bounded_gunzip(path: Path, bound: int):
    """Decompress a single gzip member, aborting the moment output exceeds
    `bound` bytes (zip-bomb guard). Reject malformed streams and trailing bytes.
    Returns (decompressed_bytes, error_or_None)."""
    try:
        comp = Path(path).read_bytes()
    except OSError as exc:
        return None, f"capture-read-error: {exc}"
    dobj = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        out = dobj.decompress(comp, bound + 1)
        # Unconsumed input while output was capped at bound+1 => more than bound.
        if dobj.unconsumed_tail:
            return None, f"capture-hygiene-decompress-overrun: exceeds {bound} bytes"
        out += dobj.flush()
    except zlib.error as exc:
        return None, f"capture-hygiene-gzip-malformed: {exc}"
    if len(out) > bound:
        return None, f"capture-hygiene-decompress-overrun: exceeds {bound} bytes"
    if not dobj.eof:
        return None, "capture-hygiene-gzip-malformed: truncated stream"
    if dobj.unused_data:
        return None, "capture-hygiene-gzip-trailing-bytes"
    return bytes(out), None


def load_committed_capture(path, *, declared_hygiene=None, max_decompressed_bytes=None):
    """Return (content_bytes, error_or_None): the LOGICAL retained content bytes
    (decompressed for gzip; the marker is part of them). Detection requires the
    metadata mode (when given), the `.gz` extension, and the gzip magic to AGREE;
    disagreement is rejected, closing the silent-metadata-drop hole. Compressed
    reads are bounded (zip-bomb guard)."""
    p = Path(path)
    ext_is_gz = p.name.endswith(".gz")
    magic_is_gz = is_gzip_file(p)
    if declared_hygiene is not None:
        meta_is_gz = declared_hygiene.get("compression") == "gzip"
        if not (ext_is_gz == magic_is_gz == meta_is_gz):
            return None, (
                "capture-hygiene-mode-extension-mismatch: "
                f"ext_gz={ext_is_gz} magic_gz={magic_is_gz} declared_gz={meta_is_gz}"
            )
    else:
        if ext_is_gz != magic_is_gz:
            return None, (
                "capture-hygiene-mode-extension-mismatch: "
                f"ext_gz={ext_is_gz} magic_gz={magic_is_gz}"
            )
    if not magic_is_gz:
        try:
            return p.read_bytes(), None
        except OSError as exc:
            return None, f"capture-read-error: {exc}"
    bound = max_decompressed_bytes if max_decompressed_bytes is not None else ABS_MAX_DECOMPRESS_BYTES
    if declared_hygiene is not None:
        declared_final = declared_hygiene.get("final_uncompressed_bytes")
        if isinstance(declared_final, int):
            bound = min(bound, declared_final)
    # Hard peak-memory ceiling: never decompress beyond the absolute backstop even
    # if a receipt declares a larger final size (defends a constrained verifier).
    bound = min(bound, ABS_MAX_DECOMPRESS_BYTES)
    return _bounded_gunzip(p, bound)


def read_capture_for_scan(path, *, declared_hygiene=None, max_decompressed_bytes=None):
    """Thin wrapper for the redaction scan: returns (decoded_text, error). The
    text is the logical retained content (head + marker + tail) decoded UTF-8
    with errors='replace', matching every existing scan site."""
    content, err = load_committed_capture(
        path, declared_hygiene=declared_hygiene,
        max_decompressed_bytes=max_decompressed_bytes,
    )
    if err is not None:
        return None, err
    return content.decode("utf-8", errors="replace"), None


def validate_capture_hygiene(sub, committed_path, content_bytes):
    """Validate one capture sub-block against the on-disk committed file and its
    logical content bytes. Returns a list of problem strings ([] == consistent).
    `content_bytes` is what load_committed_capture returned (decompressed for gzip)."""
    problems = []
    p = Path(committed_path)
    if not p.is_file():
        return [f"capture-hygiene-missing-file: {committed_path}"]

    committed_size = p.stat().st_size
    declared_committed = sub.get("committed_bytes")
    if declared_committed != committed_size:
        problems.append(
            f"capture-hygiene-committed-size-mismatch: declared={declared_committed} "
            f"actual={committed_size}"
        )

    compression = sub.get("compression")
    ext_is_gz = p.name.endswith(".gz")
    magic_is_gz = is_gzip_file(p)
    if compression == "gzip":
        if not ext_is_gz:
            problems.append("capture-hygiene-extension-mismatch: compression=gzip but path lacks .gz")
        if not magic_is_gz:
            problems.append("capture-hygiene-mode-mismatch: compression=gzip but bytes are not gzip")
    elif compression == "none":
        if ext_is_gz:
            problems.append("capture-hygiene-extension-mismatch: compression=none but path ends .gz")
        if magic_is_gz:
            problems.append("capture-hygiene-mode-mismatch: compression=none but bytes are gzip")
    else:
        problems.append(f"capture-hygiene-bad-compression: {compression!r}")

    declared_ext = sub.get("extension")
    if declared_ext != p.suffix:
        problems.append(
            f"capture-hygiene-extension-mismatch: declared={declared_ext!r} actual={p.suffix!r}"
        )

    counts = {k: sub.get(k) for k in (
        "original_bytes", "retained_bytes", "omitted_bytes",
        "head_bytes", "tail_bytes", "final_uncompressed_bytes",
    )}
    if any(not isinstance(v, int) or isinstance(v, bool) for v in counts.values()):
        problems.append("capture-hygiene-noninteger-count")
        return problems
    if any(v < 0 for v in counts.values()):
        problems.append("capture-hygiene-negative-count")
        return problems
    orig = counts["original_bytes"]
    ret = counts["retained_bytes"]
    omit = counts["omitted_bytes"]
    head = counts["head_bytes"]
    tail = counts["tail_bytes"]
    finu = counts["final_uncompressed_bytes"]
    truncated = sub.get("truncated")

    if ret != head + tail:
        problems.append(f"capture-hygiene-count-inconsistent: retained={ret} != head+tail={head + tail}")
    if omit != orig - ret:
        problems.append(f"capture-hygiene-count-inconsistent: omitted={omit} != original-retained={orig - ret}")

    marker = sub.get("marker")
    if truncated is True:
        if omit <= 0:
            problems.append("capture-hygiene-flag-inconsistent: truncated=true but omitted_bytes<=0")
        if not marker:
            problems.append("capture-hygiene-marker-missing: truncated=true but no marker recorded")
        else:
            marker_bytes = marker.encode("utf-8", errors="surrogatepass")
            mlen = len(marker_bytes)
            # B.1 finding: the marker's EMBEDDED counts + original_sha256 must be
            # consistent with the metadata block. Reconstruct the marker from the
            # declared counts + original_sha256 and require an exact match, so the
            # marker's forensic numbers cannot be forged to disagree with the
            # metadata (which is itself bound to the actual bytes by the offset +
            # final-size checks below).
            original_sha = strip_sha_prefix(sub.get("original_sha256"))
            if not (isinstance(original_sha, str) and re.fullmatch(r"[0-9a-f]{64}", original_sha)):
                problems.append(
                    "capture-hygiene-marker-unverifiable: truncated=true requires a "
                    "64-hex original_sha256 to reconstruct and pin the marker"
                )
            else:
                expected_marker = build_marker(head, tail, omit, orig, original_sha)
                if marker_bytes != expected_marker:
                    problems.append(
                        "capture-hygiene-marker-inconsistent: recorded marker does not match "
                        "the marker reconstructed from the declared counts + original_sha256"
                    )
            if finu != head + mlen + tail:
                problems.append(
                    f"capture-hygiene-final-size-inconsistent: final_uncompressed={finu} "
                    f"!= head+marker+tail={head + mlen + tail}"
                )
            # Structural: marker sits exactly at the head offset in the content.
            if content_bytes is not None:
                window = content_bytes[head:head + mlen]
                if window != marker_bytes:
                    problems.append("capture-hygiene-marker-misplaced: marker not at declared head offset")
    elif truncated is False:
        if omit != 0:
            problems.append("capture-hygiene-flag-inconsistent: truncated=false but omitted_bytes>0")
        if finu != orig:
            problems.append(
                f"capture-hygiene-final-size-inconsistent: truncated=false final_uncompressed={finu} "
                f"!= original={orig}"
            )
        if marker:
            problems.append("capture-hygiene-marker-unexpected: truncated=false but marker recorded")
    else:
        problems.append(f"capture-hygiene-flag-inconsistent: truncated={truncated!r} not boolean")

    if content_bytes is not None and len(content_bytes) != finu:
        problems.append(
            f"capture-hygiene-final-size-inconsistent: actual content bytes={len(content_bytes)} "
            f"!= final_uncompressed_bytes={finu}"
        )
    return problems


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _cmd_finalize(argv) -> int:
    parser = argparse.ArgumentParser(prog="capture_hygiene.py finalize")
    parser.add_argument("--src", required=True)
    parser.add_argument("--max-capture-bytes", dest="max_capture_bytes", default=None)
    parser.add_argument("--gzip-threshold", dest="gzip_threshold", default=None)
    args = parser.parse_args(argv)
    try:
        cap, threshold = resolve_policy(args.max_capture_bytes, args.gzip_threshold)
    except UsageError as exc:
        sys.stderr.write(f"capture-hygiene: {exc}\n")
        return 64
    try:
        result = finalize_capture(args.src, max_capture_bytes=cap, gzip_threshold=threshold)
    except CaptureHygieneError as exc:
        sys.stderr.write(f"capture-hygiene: {exc}\n")
        return 1
    json.dump(result, sys.stdout, sort_keys=True)
    sys.stdout.write("\n")
    return 0


def _cmd_validate(argv) -> int:
    parser = argparse.ArgumentParser(prog="capture_hygiene.py validate")
    parser.add_argument("--max-capture-bytes", dest="max_capture_bytes", default=None)
    parser.add_argument("--gzip-threshold", dest="gzip_threshold", default=None)
    args = parser.parse_args(argv)
    try:
        resolve_policy(args.max_capture_bytes, args.gzip_threshold)
    except UsageError as exc:
        sys.stderr.write(f"capture-hygiene: {exc}\n")
        return 64
    return 0


def _cmd_constants(argv) -> int:
    json.dump({
        "policy_version": POLICY_VERSION,
        "marker_len": MARKER_LEN,
        "marker_magic": MARKER_MAGIC,
        "num_width": NUM_WIDTH,
        "min_side_bytes": MIN_SIDE_BYTES,
        "min_max_capture_bytes": MIN_MAX_CAPTURE_BYTES,
        "hygiene_max_bytes": HYGIENE_MAX_BYTES,
    }, sys.stdout, sort_keys=True)
    sys.stdout.write("\n")
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        sys.stderr.write("capture-hygiene: expected a subcommand (finalize|validate|constants)\n")
        return 64
    cmd, rest = argv[0], argv[1:]
    if cmd == "finalize":
        return _cmd_finalize(rest)
    if cmd == "validate":
        return _cmd_validate(rest)
    if cmd == "constants":
        return _cmd_constants(rest)
    sys.stderr.write(f"capture-hygiene: unknown subcommand {cmd!r}\n")
    return 64


if __name__ == "__main__":
    sys.exit(main())
```
