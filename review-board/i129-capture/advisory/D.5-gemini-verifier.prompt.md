You are the NON-AUTHOR VERIFIER (family: gemini, role: D.5 verifier) for Board-C phase D.5.
This is the final verification round. You previously ran B.1 + D.2 (adversarial) and the
author fixed every finding. Your D.5 job is NARROW and decisive: VERIFY that the two D.2
fixes are correct, complete, and introduce no regression, then issue a verifier verdict.

The two D.2 fixes to verify (diff below, D.2 target -> D.5 target):
 D2-B1 (blocker): a receipt declaring final_uncompressed_bytes <= 0 must never drive the
   gunzip bound to 0 (=unlimited, OOM) or negative (ValueError). Confirm load_committed_
   capture only tightens the bound with a non-negative declared size, clamps to >=0, and
   _bounded_gunzip clamps defensively so max_length is always >=1. Confirm a bad negative
   count is still rejected elsewhere (validate_capture_hygiene).
 D2-N1 (nit): content_has_truncation_marker must be STRUCTURAL — fire only when content
   genuinely is a truncated artifact (marker at its own head offset; len==head+marker+tail;
   original>len). Confirm a merely-quoted marker in a longer complete capture is NOT flagged,
   and a genuine truncated artifact IS.

Also confirm: no default-off regression; determinism intact; the fixes don't weaken any
earlier fix or the redaction/hash/atomicity guarantees.

Output EXACTLY:
VERDICT: <Approve | Approve with nits | Request changes | Reject>
D2-B1: <verified-correct | incomplete | regressed> + one line.
D2-N1: <verified-correct | incomplete | regressed> + one line.
REGRESSION_CHECK: <none observed | describe>.
BLOCKERS: numbered or "none".
The D.2->D.5 fix diff follows.
=====================================================================
```diff
diff --git a/examples/i129-capture-fixture.py b/examples/i129-capture-fixture.py
index 622db3c..6be6e5b 100644
--- a/examples/i129-capture-fixture.py
+++ b/examples/i129-capture-fixture.py
@@ -203,6 +203,29 @@ def section_module(work: Path):
     ck(any("negative-count" in p for p in ch.validate_capture_hygiene(mutate(r["hygiene"], omitted_bytes=-1), r["committed_path"], content)),
        "[N2] negative byte count rejected")
 
+    # [D.2-B] a negative declared final_uncompressed_bytes must NOT drive an
+    # unlimited (max_length=0) or negative (ValueError) decompress — the bound
+    # guard ignores it and falls back to the absolute ceiling; no crash, no OOM.
+    neg_gz = work / "neg.raw.txt.gz"
+    neg_gz.write_bytes(ch.gzip_bytes(b"x" * 5000))
+    d2_ok = True
+    for nf in (-1, -2, -999999999999):
+        c_neg, e_neg = ch.load_committed_capture(str(neg_gz), declared_hygiene={"compression": "gzip", "final_uncompressed_bytes": nf})
+        d2_ok = d2_ok and (e_neg is None and c_neg == b"x" * 5000)
+    ck(d2_ok, "[D.2-B] negative final_uncompressed_bytes: no unlimited decompress / no ValueError crash")
+
+    # [D.2-N] a complete capture that merely QUOTES a well-formed marker is NOT
+    # flagged as truncated (no false positive), while a genuinely truncated
+    # artifact (marker at its own head offset, lengths consistent) IS detected.
+    quoted = (b"complete capture that quotes a marker: "
+              + ch.build_marker(10, 10, 5, 100, "a" * 64)
+              + b" ...and keeps going with much more real content so it is NOT structurally truncated.")
+    ck(ch.content_has_truncation_marker(quoted) is False,
+       "[D.2-N] quoted marker in a complete capture is NOT flagged (no false positive)")
+    gen = finalize(b"H" * 400 + b"m" * 400 + b"T" * 400, 600, None, "genmark.raw.txt")
+    ck(ch.content_has_truncation_marker(Path(gen["committed_path"]).read_bytes()) is True,
+       "[D.2-N] a genuine truncated artifact IS detected")
+
     # C18 malformed / trailing / zip-bomb.
     bomb = ch.gzip_bytes(b"\x00" * (40 * 1024 * 1024))
     (work / "bomb.raw.txt.gz").write_bytes(bomb)
diff --git a/scripts/_lib/capture_hygiene.py b/scripts/_lib/capture_hygiene.py
index 2d6063c..5758616 100644
--- a/scripts/_lib/capture_hygiene.py
+++ b/scripts/_lib/capture_hygiene.py
@@ -132,15 +132,35 @@ MIN_MAX_CAPTURE_BYTES = MARKER_LEN + 2 * MIN_SIDE_BYTES
 # silently treated as complete (B.1 finding).
 _MARKER_RE = re.compile(
     rb"\n<<<" + re.escape(MARKER_MAGIC.encode("ascii"))
-    + (rb" original_bytes=\d{%d} head_bytes=\d{%d} tail_bytes=\d{%d} "
-       rb"omitted_bytes=\d{%d} original_sha256=[0-9a-f]{64}>>>\n"
+    + (rb" original_bytes=(?P<orig>\d{%d}) head_bytes=(?P<head>\d{%d}) "
+       rb"tail_bytes=(?P<tail>\d{%d}) omitted_bytes=\d{%d} "
+       rb"original_sha256=[0-9a-f]{64}>>>\n"
        % (NUM_WIDTH, NUM_WIDTH, NUM_WIDTH, NUM_WIDTH))
 )
 
 
 def content_has_truncation_marker(content_bytes) -> bool:
-    """True iff the bytes contain a well-formed capture-hygiene truncation marker."""
-    return bool(content_bytes) and _MARKER_RE.search(content_bytes) is not None
+    """True only if `content_bytes` STRUCTURALLY IS a truncated capture artifact:
+    a well-formed marker sitting at its OWN declared head offset, with the total
+    content length equal to head + marker + tail and the declared original larger
+    than the committed content. A capture that merely QUOTES a marker elsewhere
+    (e.g. a meta-capture, or a default-off capture that happens to reproduce one)
+    does NOT match — so a legitimate complete capture is never false-flagged
+    (D.2 finding), while a genuinely truncated artifact with dropped metadata is."""
+    if not content_bytes:
+        return False
+    m = _MARKER_RE.search(content_bytes)
+    if m is None:
+        return False
+    head = int(m.group("head"))
+    tail = int(m.group("tail"))
+    orig = int(m.group("orig"))
+    marker_len = m.end() - m.start()
+    return (
+        m.start() == head
+        and len(content_bytes) == head + marker_len + tail
+        and orig > len(content_bytes)
+    )
 
 
 # --------------------------------------------------------------------------- #
@@ -353,6 +373,8 @@ def _bounded_gunzip(path: Path, bound: int):
         comp = Path(path).read_bytes()
     except OSError as exc:
         return None, f"capture-read-error: {exc}"
+    if bound < 0:  # defensive: max_length must be >= 1 (0 = unlimited; <0 = ValueError)
+        bound = 0
     dobj = zlib.decompressobj(16 + zlib.MAX_WBITS)
     try:
         out = dobj.decompress(comp, bound + 1)
@@ -401,11 +423,19 @@ def load_committed_capture(path, *, declared_hygiene=None, max_decompressed_byte
     bound = max_decompressed_bytes if max_decompressed_bytes is not None else ABS_MAX_DECOMPRESS_BYTES
     if declared_hygiene is not None:
         declared_final = declared_hygiene.get("final_uncompressed_bytes")
-        if isinstance(declared_final, int):
+        # D.2 finding: only a NON-NEGATIVE declared size may tighten the bound. A
+        # negative (malicious/garbage) declaration must NEVER drive the bound to
+        # <= 0 — bound 0 makes zlib's max_length 0 (= UNLIMITED, OOM) and a
+        # negative bound raises ValueError. A bad negative count is caught
+        # separately by validate_capture_hygiene; here we just refuse to let it
+        # weaken the memory guard.
+        if isinstance(declared_final, int) and declared_final >= 0:
             bound = min(bound, declared_final)
     # Hard peak-memory ceiling: never decompress beyond the absolute backstop even
     # if a receipt declares a larger final size (defends a constrained verifier).
     bound = min(bound, ABS_MAX_DECOMPRESS_BYTES)
+    if bound < 0:
+        bound = 0
     return _bounded_gunzip(p, bound)
 
 
```
