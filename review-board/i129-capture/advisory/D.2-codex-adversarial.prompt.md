NON-AUTHOR adversarial reviewer (family: codex, D.2). Small focused pass: verify 5 fixes to
an opt-in capture-hygiene feature are CORRECT and NON-VACUOUS, and flag any incomplete fix
or NEW blocker. Fixes: B1 (detect truncation marker in committed bytes; fail if metadata
omitted), B2 (reconstruct marker from declared counts+original_sha256 and pin it), N1 (64
MiB hard decompress cap), N2 (reject negative counts), N3 (repair-redispatch refreshes
result-row transcript_or_log_sha256).
Output EXACTLY:
VERDICT: <Approve | Approve with nits | Request changes | Reject>
FIX_VERIFICATION: B1/B2/N1/N2/N3 -> <fixed-correctly | vacuous/incomplete | not-addressed> + why.
BLOCKERS: numbered or "none".
The fix diff (B.1 -> D.2 target) follows.
=====================================================================
```diff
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
