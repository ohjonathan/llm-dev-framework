#!/usr/bin/env python3
"""V2-RP-4 (Wave 2) D.2 regression pins — D2-CODEX-001 + D2-CODEX-002.

codex D.2 adversarial found two real defects in the RP-4 redaction hardening:

  D2-CODEX-001 (fail-OPEN): `_strip_zero_width` removed only the explicit
  zero-width set + Unicode `Cf`, so a NON-`Cf` default-ignorable splice inside a
  secret key name — e.g. U+034F COMBINING GRAPHEME JOINER (category `Mn`), a
  variation selector, or a Mongolian free variation selector — still rendered
  invisibly yet prevented the key from normalizing to a secret name, so
  `scan_text_for_secrets` / `scan_route_profile` MISSED the secret.

  D2-CODEX-002 (fail-CLOSED false positive): adding `#` as a leading KV boundary
  made a public URL fragment glued to a token (`https://host/docs#api_key:section`)
  parse as a `#api_key:` comment key, FALSE-flagging a credential-free public URL.

This fixture pins BOTH across BOTH scan entry points (codex's required regressions):
default-ignorable splices are now caught; URL fragments are not false-flagged; the
real no-space comment-key residual is STILL caught; benign look-alikes stay clean.

FAIL-CLOSED: exits nonzero if any planted secret escapes or any benign shape is
false-positived. No real credentials — only obvious fakes assembled from parts.
This fixture READS route_redaction and ASSERTS; it edits no engine file.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib" / "route_redaction.py"

CGJ = chr(0x034F)    # COMBINING GRAPHEME JOINER (Mn) — codex's exact repro
VS = chr(0xFE00)     # VARIATION SELECTOR-1 (Mn)
MFVS = chr(0x180B)   # MONGOLIAN FREE VARIATION SELECTOR ONE (Mn)
ZWSP = chr(0x200B)   # zero-width space (Cf) — the already-covered baseline
FAKE = "sk-" + "A1b2C3d4E5f6G7h8"   # obvious fake secret literal (assembled)


def load_rr():
    spec = importlib.util.spec_from_file_location("_fixture_route_redaction", LIB)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("::: v2-wave2-rp4-d2-splice-urlfrag-fixture :::")
    rr = load_rr()
    failures: list[str] = []

    def flagged_text(t):
        return bool(rr.scan_text_for_secrets(t, "fixture"))

    def flagged_profile(t):
        return bool(rr.scan_route_profile(t, label="fixture"))

    def expect(label, text, want_flagged, *, both=True):
        got_t = flagged_text(text)
        ok_t = got_t == want_flagged
        print(f"  {'PASS' if ok_t else 'FAIL'} scan_text_for_secrets {label}: "
              f"{'flagged' if got_t else 'clean'} (want {'flagged' if want_flagged else 'clean'})")
        if not ok_t:
            failures.append(f"text:{label}")
        if both:
            # Present the same content as a one-line route-profile value/comment.
            prof = f"routes:\n  default: {text}\n"
            got_p = flagged_profile(prof)
            ok_p = got_p == want_flagged
            print(f"  {'PASS' if ok_p else 'FAIL'} scan_route_profile {label}: "
                  f"{'flagged' if got_p else 'clean'} (want {'flagged' if want_flagged else 'clean'})")
            if not ok_p:
                failures.append(f"profile:{label}")

    # --- D2-CODEX-001: non-Cf default-ignorable splices are now CAUGHT. ---
    expect("CGJ-splice", f"#api{CGJ}key: {FAKE}", True)
    expect("variation-selector-splice", f"api{VS}key: {FAKE}", True)
    expect("mongolian-fvs-splice", f"api{MFVS}key: {FAKE}", True)
    expect("zero-width-splice (baseline)", f"api{ZWSP}key: {FAKE}", True)

    # --- D2-CODEX-002: public URL fragments are NOT false-flagged. ---
    expect("url-fragment-colon", "https://example.com/docs#api_key:section", False)
    expect("url-fragment-equals", "https://host/p#api_key=anchor", False)

    # --- D2-CODEX-RP4-001: `#api_key:` at the START of a JSON/quoted string value
    # (byte before `#` is a quote) is still caught in serialized run-state bytes. ---
    expect("json-string-comment-key", '{"reason":"#api_key: ' + FAKE + '"}', True)
    expect("quoted-value-comment-key", 'note = "#api_key: ' + FAKE + '"', True)
    expect("json-hashtag-not-secret", '{"note":"#hashtag not a secret"}', False)

    # --- the REAL residual is still caught; benign look-alikes stay clean. ---
    expect("no-space comment-key (still caught)", f"#api_key: {FAKE}", True)
    expect("spaced comment-key (still caught)", f"# api_key: {FAKE}", True)
    for benign in ("cache_key: routes/plan", "public_key: id_rsa.pub",
                   "routing_key: amq.topic", "api_key: {env:NEURALWATT_API_KEY}",
                   "api_key: <redacted:secret>"):
        expect(f"benign {benign.split(':')[0]}", benign, False)

    if failures:
        print("FAIL v2-wave2-rp4-d2-splice-urlfrag-fixture:", ", ".join(failures),
              file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp4-d2-splice-urlfrag-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
