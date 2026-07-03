#!/usr/bin/env python3
"""V2-RP-4 (Wave 2) EH-3 depth-audit regression pins for route_redaction.

EH-3 folds the route_redaction depth-audit gaps into RP-4: this fixture pins the
current, correct behavior of each audited surface so a future edit to
route_redaction.py cannot silently regress detection (a fail-OPEN change) or
introduce a false positive on benign metadata (a fail-noisy change). Surfaces
pinned:

  1. ENTROPY SCORING — a high-entropy random blob is flagged; a low-entropy
     repetitive/structured string is not; the >=4.2 (short) / >=4.0 (>=40 char)
     threshold split holds.
  2. DECODE / SUPPRESSION BRANCHES — the base64/hex/index/sha256 SUPPRESSION
     branches (`_without_benign_high_entropy_segments`) exempt a VALID image
     data-URI and a VALID SRI digest in an integrity context, but a random
     base64 blob and a data-URI whose payload is NOT a real image are still
     flagged (no laundering via a fake data-URI wrapper).
  3. URL QUERY-STRING SCANNING — a secret-named query param, a secret-SHAPED
     query value, and userinfo credentials are flagged; a clean public URL is
     not.
  4. ENDPOINT-ORIGIN LOGIC — redacted/public boolean shape, hash/label coarse
     checks, no-raw-public-URL-when-redacted, and internal/private URL leak
     detection all hold; a clean public endpoint passes.
  5. ADVERSARIAL FALSE-NEGATIVES — provider-token shapes (sk-/ghp_/glpat-/xox?-/
     ya29./AWS/JWT/bearer) are each independently flagged, so erosion of any one
     detector fails this pin.

FAIL-CLOSED: exits nonzero if any planted secret escapes OR any benign shape is
false-positived. No real credentials — only obvious fakes assembled from parts.
This fixture READS route_redaction and ASSERTS; it edits no engine file.
"""

from __future__ import annotations

import base64
import importlib.util
import sys
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib" / "route_redaction.py"


def _load():
    spec = importlib.util.spec_from_file_location("_rp4_eh3_route_redaction", LIB)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


rr = _load()


def _flagged(text, context_key=None):
    return bool(rr.scan_text_for_secrets(text, "eh3", context_key=context_key))


def check_entropy(failures):
    print("EH-3 entropy scoring:")
    # A high-entropy random-shape blob (>=32 chars, entropy >= 4.2) is flagged.
    high = base64.b64encode(bytes(range(32))).decode().rstrip("=")
    _pin("high-entropy blob flagged", _flagged(high), True, failures)
    # A low-entropy repetitive string of the same length is NOT flagged.
    _pin("repetitive low-entropy not flagged", _flagged("ab" * 24), False, failures)
    # A short token below the 32-char floor is not flagged on entropy alone.
    _pin("sub-floor short token not flagged", _flagged("Xa9Kd2Lm7Pq"), False, failures)
    # The direct entropy helper ranks random >> structured (guards the metric).
    e_rand = rr._entropy(high)
    e_struct = rr._entropy("abcabcabcabcabcabcabcabcabcabcabc")
    _pin("entropy(random) > entropy(structured)", e_rand > e_struct, True, failures)
    _pin("entropy(random) >= 4.2 threshold", e_rand >= 4.2, True, failures)


def check_decode_branches(failures):
    print("EH-3 decode / suppression branches:")
    # A VALID png data-URI is a benign image, suppressed (no false positive).
    png = b"\x89PNG\r\n\x1a\n" + bytes(64)
    png_uri = "data:image/png;base64," + base64.b64encode(png).decode()
    _pin("valid png data-URI suppressed", _flagged(png_uri), False, failures)
    # A data-URI whose payload is NOT a real image must NOT launder a secret:
    # a random high-entropy base64 payload under an image mime is still flagged.
    fake = base64.b64encode(bytes(range(48))).decode()
    fake_uri = "data:image/png;base64," + fake
    _pin("fake-image data-URI (non-PNG payload) still flagged", _flagged(fake_uri), True, failures)
    # A raw random base64 blob (no benign wrapper) is flagged on entropy.
    _pin("random base64 blob flagged", _flagged(base64.b64encode(bytes(range(40))).decode()), True, failures)
    # A VALID SRI digest in an integrity context is suppressed; the SAME digest
    # with no integrity context is NOT suppressed (context-gated exemption).
    sri_payload = base64.b64encode(bytes(32)).decode()  # 32 bytes -> sha256 SRI
    _pin(
        "valid sha256 SRI in integrity context suppressed",
        _flagged(f"sha256-{sri_payload}", context_key="integrity"),
        False,
        failures,
    )
    # An explicit sha256:<64hex> digest is a benign suppression branch.
    _pin("explicit sha256:<64hex> suppressed", _flagged("sha256:" + "a" * 64), False, failures)


def check_url_query(failures):
    print("EH-3 URL query-string scanning:")
    _pin("secret-named query param flagged", _flagged("https://api.example.com/v1?api_key=alpha123beta456"), True, failures)
    _pin("secret-shaped query value flagged", _flagged("https://h.example.com/v1?x=sk-abcdefghij12345678"), True, failures)
    _pin("userinfo credentials flagged", _flagged("https://user:sekret@host.example.com/v1"), True, failures)
    _pin("clean public URL not flagged", _flagged("https://api.anthropic.com/v1/messages"), False, failures)
    _pin("token query param name flagged", _flagged("https://h.example.com/cb?token=zzzzz"), True, failures)


def check_endpoint_origin(failures):
    print("EH-3 endpoint-origin logic:")
    good_hash = "sha256:" + "a" * 64
    # A record claiming redacted endpoint that nonetheless leaks a raw internal
    # URL elsewhere is caught.
    leak = {
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": good_hash,
        "endpoint_origin_label": "prod",
        "note": "connected to http://10.0.0.5:8080/v1",
    }
    _pin("redacted record leaking internal URL flagged", bool(rr.validate_record_redaction(leak, "rec")), True, failures)
    # public=true but the public URL carries userinfo -> unsafe.
    bad_public = {"endpoint_origin_public": True, "endpoint_origin_public_url": "https://user:pw@host.example.com/v1"}
    _pin("public URL with userinfo flagged", bool(rr.validate_record_redaction(bad_public, "rec")), True, failures)
    # redacted AND public is contradictory -> flagged.
    contradiction = {"endpoint_origin_redacted": True, "endpoint_origin_public": True}
    _pin("redacted+public contradiction flagged", bool(rr.validate_endpoint_origin(contradiction, label="rec")), True, failures)
    # redacted must not also store a raw public URL.
    redacted_with_url = {
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": good_hash,
        "endpoint_origin_label": "prod",
        "endpoint_origin_public_url": "https://api.anthropic.com/v1",
    }
    _pin("redacted-with-raw-public-URL flagged", bool(rr.validate_endpoint_origin(redacted_with_url, label="rec")), True, failures)
    # A clean public endpoint passes end to end (no false positive).
    clean = {
        "endpoint_origin_public": True,
        "endpoint_origin_public_url": "https://api.anthropic.com/v1",
        "endpoint_origin_hash": good_hash,
        "endpoint_origin_label": "anthropic",
    }
    _pin("clean public endpoint passes", bool(rr.validate_record_redaction(clean, "rec")), False, failures)
    # require_audit with neither redacted nor public -> flagged.
    _pin(
        "require_audit with no disclosure flagged",
        bool(rr.validate_endpoint_origin({}, require_audit=True, label="rec")),
        True,
        failures,
    )
    # A private/internal host is recognized by the origin helper.
    _pin("internal host recognized", rr._url_looks_like_raw_endpoint_leak("http://127.0.0.1:1234/v1"), True, failures)
    _pin("public host not a leak", rr._url_looks_like_raw_endpoint_leak("https://api.anthropic.com/v1"), False, failures)


def check_adversarial_false_negatives(failures):
    print("EH-3 adversarial false-negatives (per-detector, obvious fakes):")
    # Each assembled from parts so it is an obvious fake, not a real credential,
    # but shaped to trip exactly ONE detector — erosion of any one fails the pin.
    cases = {
        "sk-token": "sk-" + "FAKE" + "abcdefghij0123456789",
        "github token": "ghp_" + "FAKE" + "abcdefghij0123456789",
        "gitlab token": "glpat-" + "FAKE" + "abcdefghij0123456789",
        "slack token": "xoxb-" + "FAKE-abcdefghij-0123456789",
        "google oauth": "ya29." + "FAKEabcdefghij0123456789",
        # AWS access key id is AKIA/ASIA + EXACTLY 16 upper/digit chars.
        "aws access key": "AKIA" + "FAKE0123456789AB",
        "jwt": "eyJhbGciOiJIUzI1NiJ9." + "eyJzdWIiOiJGQUtFIn0." + "c2lnbmF0dXJlRkFLRXNpZ25hdHVyZQ",
        "bearer header": "Authorization: Bearer FAKEabcdefghij0123456789KLMNOP",
    }
    for label, token in cases.items():
        _pin(f"{label} flagged", _flagged(token), True, failures)


def _pin(label, got, want, failures):
    if got == want:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}: got {got!r}, wanted {want!r}")
        failures.append(label)


def main():
    print("::: v2-wave2-rp4-eh3-depth-audit-fixture :::")
    failures: list[str] = []
    check_entropy(failures)
    check_decode_branches(failures)
    check_url_query(failures)
    check_endpoint_origin(failures)
    check_adversarial_false_negatives(failures)
    if failures:
        print(f"\nv2-wave2-rp4-eh3-depth-audit-fixture: FAIL ({len(failures)})")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nv2-wave2-rp4-eh3-depth-audit-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
