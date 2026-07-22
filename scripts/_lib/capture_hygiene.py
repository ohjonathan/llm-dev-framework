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
    + (rb" original_bytes=(?P<orig>\d{%d}) head_bytes=(?P<head>\d{%d}) "
       rb"tail_bytes=(?P<tail>\d{%d}) omitted_bytes=\d{%d} "
       rb"original_sha256=[0-9a-f]{64}>>>\n"
       % (NUM_WIDTH, NUM_WIDTH, NUM_WIDTH, NUM_WIDTH))
)


def content_has_truncation_marker(content_bytes) -> bool:
    """True only if `content_bytes` STRUCTURALLY IS a truncated capture artifact:
    a well-formed marker sitting at its OWN declared head offset, with the total
    content length equal to head + marker + tail and the declared original larger
    than the committed content. A capture that merely QUOTES a marker elsewhere
    (e.g. a meta-capture, or a default-off capture that happens to reproduce one)
    does NOT match — so a legitimate complete capture is never false-flagged
    (D.2 finding), while a genuinely truncated artifact with dropped metadata is."""
    if not content_bytes:
        return False
    total = len(content_bytes)
    # P1-3: scan ALL matches, not just the first. A capture whose retained head
    # QUOTES an older marker produces an earlier non-structural match; the real
    # truncation marker sits later at its own head offset. Accept if ANY match
    # satisfies the structural checks.
    for m in _MARKER_RE.finditer(content_bytes):
        head = int(m.group("head"))
        tail = int(m.group("tail"))
        orig = int(m.group("orig"))
        marker_len = m.end() - m.start()
        if m.start() == head and total == head + marker_len + tail and orig > total:
            return True
    return False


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
    """Atomically write `data` to `path`. Write+flush+fsync a fresh temp in the
    same directory, then os.replace(tmp, path).

    P1-2: there is NO pre-unlink of the destination. os.replace replaces the
    destination NAME atomically and does NOT follow a destination symlink (the
    symlink itself is swapped out), so pre-unlinking is unnecessary — and, when
    path == source (truncation-only / below-threshold finalize), pre-unlinking
    would delete the ONLY copy of the original before the replacement is durably
    in place. Without it, ANY failure (mkstemp, write, or os.replace) leaves the
    original untouched and removes only our own temp. mkstemp opens with O_EXCL,
    so the temp is never a pre-existing or symlinked file (F23)."""
    path = Path(path)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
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
    # P2-2: never emit a gzip capture the verifier could not read back. The
    # bounded gunzip peaks at ABS_MAX_DECOMPRESS_BYTES, so a gzip capture whose
    # finalized (decompressed) size exceeds that ceiling would finalize but then
    # always fail read-back with decompress-overrun. Refuse it before commit and
    # tell the operator to truncate. (An uncompressed capture is read verbatim
    # with no decompression bound, so this constraint applies only to gzip.)
    if gzipped and final_uncompressed > ABS_MAX_DECOMPRESS_BYTES:
        raise CaptureHygieneError(
            f"refusing to gzip a capture whose finalized size {final_uncompressed} exceeds the "
            f"verifier decompression ceiling {ABS_MAX_DECOMPRESS_BYTES} bytes; add "
            f"--max-capture-bytes <= {ABS_MAX_DECOMPRESS_BYTES} so the committed capture stays verifiable"
        )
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
    if bound < 0:  # defensive: max_length must be >= 1 (0 = unlimited; <0 = ValueError)
        bound = 0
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


def is_complete_gzip_member(path, bound=None) -> bool:
    """True iff `path` begins with a DECODABLE gzip member — i.e. its bytes are
    really a gzip stream (complete, or a member followed by trailing bytes, or a
    member that over-expands the bound), NOT merely a coincidental 2-byte `1f 8b`
    prefix on binary content. Used to refuse a real gzip member that is declared
    / committed as non-gzip, whose DECOMPRESSED content would otherwise escape the
    logical-content redaction scan. A malformed leading stream (genuine binary
    that happens to start with the magic) returns False (binary-safe)."""
    if not is_gzip_file(path):
        return False
    if bound is None:
        bound = ABS_MAX_DECOMPRESS_BYTES
    _content, err = _bounded_gunzip(Path(path), bound)
    if err is None:
        return True
    # An over-bound or member+trailing stream is still a real gzip member whose
    # decompressed bytes would be hidden; only a malformed/truncated leading
    # stream (coincidental magic) is treated as non-gzip binary.
    return ("decompress-overrun" in err) or ("trailing-bytes" in err)


def load_committed_capture(path, *, declared_hygiene=None, max_decompressed_bytes=None):
    """Return (content_bytes, error_or_None): the LOGICAL retained content bytes
    (decompressed for gzip; the marker is part of them). Compressed reads are
    bounded (zip-bomb guard).

    P2-1: the mode is chosen by the DECLARED compression (when metadata is given)
    or the `.gz` suffix (when it is not) — NOT by 2-byte magic-sniffing. Arbitrary
    binary capture content may legitimately begin with the gzip magic (1f 8b);
    treating that as conclusive would false-reject a plain capture. Magic is used
    only as a consistency check for a gzip-declared / `.gz`-suffixed artifact."""
    p = Path(path)
    ext_is_gz = p.name.endswith(".gz")
    magic_is_gz = is_gzip_file(p)
    if declared_hygiene is not None:
        declared_gz = declared_hygiene.get("compression") == "gzip"
        if declared_gz:
            # A gzip declaration must be backed by real gzip bytes AND a .gz path.
            if not (ext_is_gz and magic_is_gz):
                return None, (
                    "capture-hygiene-mode-extension-mismatch: declared gzip but "
                    f"ext_gz={ext_is_gz} magic_gz={magic_is_gz}"
                )
            gz_mode = True
        else:
            # compression: none — the committed bytes are the logical content
            # VERBATIM. A .gz path would contradict it.
            if ext_is_gz:
                return None, "capture-hygiene-extension-mismatch: declared none but path ends .gz"
            # R2-1: but a COMPLETE gzip member declared `none` would hide its
            # decompressed content from the redaction scan (the scan would see the
            # compressed bytes as mojibake). Reject it. A coincidental 2-byte
            # `1f 8b` prefix that is NOT a valid gzip member stays allowed
            # (binary-safe).
            if is_complete_gzip_member(p):
                return None, (
                    "capture-hygiene-mode-mismatch: compression=none but the committed "
                    "bytes are a complete gzip member (its decompressed content would "
                    "escape the redaction scan; declare compression: gzip instead)"
                )
            gz_mode = False
    else:
        # No declared metadata: decompress ONLY for a `.gz`-suffixed committed
        # artifact (which must then carry real gzip bytes). A plain path is read
        # verbatim regardless of its leading bytes (legacy / default-off / binary
        # capture). A `.gz` path lacking a hygiene block is separately rejected by
        # the verifier's .gz-requires-metadata rule.
        gz_mode = ext_is_gz
        if gz_mode and not magic_is_gz:
            return None, "capture-hygiene-gzip-malformed: .gz path without gzip magic"
    if not gz_mode:
        try:
            return p.read_bytes(), None
        except OSError as exc:
            return None, f"capture-read-error: {exc}"
    bound = max_decompressed_bytes if max_decompressed_bytes is not None else ABS_MAX_DECOMPRESS_BYTES
    if declared_hygiene is not None:
        declared_final = declared_hygiene.get("final_uncompressed_bytes")
        # D.2 finding: only a NON-NEGATIVE declared size may tighten the bound. A
        # negative (malicious/garbage) declaration must NEVER drive the bound to
        # <= 0 — bound 0 makes zlib's max_length 0 (= UNLIMITED, OOM) and a
        # negative bound raises ValueError. A bad negative count is caught
        # separately by validate_capture_hygiene; here we just refuse to let it
        # weaken the memory guard.
        if isinstance(declared_final, int) and declared_final >= 0:
            bound = min(bound, declared_final)
    # Hard peak-memory ceiling: never decompress beyond the absolute backstop even
    # if a receipt declares a larger final size (defends a constrained verifier).
    bound = min(bound, ABS_MAX_DECOMPRESS_BYTES)
    if bound < 0:
        bound = 0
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
        # P2-1: do NOT reject compression=none on the 2-byte gzip magic alone — a
        # plain capture may legitimately begin with 1f 8b. BUT (R2-1) a COMPLETE
        # gzip member declared none would hide its decompressed content from the
        # scan; reject that. The committed bytes stay bound by the content hash.
        elif is_complete_gzip_member(p):
            problems.append(
                "capture-hygiene-mode-mismatch: compression=none but the committed bytes "
                "are a complete gzip member (decompressed content would escape the scan)"
            )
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
        # P2-3: for an UNtruncated capture the logical content IS the original, so
        # a declared original_sha256 must equal sha256(content). (For a truncated
        # capture the original bytes are gone; the marker reconstruction binds
        # original_sha256 instead.)
        declared_original_sha = strip_sha_prefix(sub.get("original_sha256"))
        if declared_original_sha is not None and content_bytes is not None:
            actual_original_sha = _sha256_hex(content_bytes)
            if declared_original_sha != actual_original_sha:
                problems.append(
                    "capture-hygiene-original-sha-mismatch: truncated=false declared original_sha256 "
                    f"{declared_original_sha} != sha256(content) {actual_original_sha}"
                )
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
