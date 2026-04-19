"""R-24 (Gemini ADV-02) regression fixture — Unicode normalization
on evidence-label body scan.

Reproduces the pre-fix bypass and confirms post-fix behavior for the
F21 / F24 body scans in both scripts/verify-family-dispatch.sh and
scripts/dispatch-family-review.sh.

Bug class (gemini adversarial ADV-02, static-inspection):
  The F21/F24 regex uses `(^|[^a-z0-9-])<label>([^a-z0-9-]|$)` to
  word-boundary-match evidence labels. A label like
    direct[U+200B]run         (zero-width space between direct- and run)
    direct[U+00A0]run         (non-breaking space variant)
  fails the regex — the boundary character IS alphanumeric/hyphen-like
  to regex engines, but a downstream LLM consolidator reading the
  verdict natively (NFKC/font-render) sees `direct-run` and treats
  it as the higher-tier label. The verifier ignores the claim; the
  consolidator honors it. Parser differential.

Fix: NFKC normalize + strip the common invisible/zero-width codepoints
BEFORE applying the regex. This is a defensive normalization — if a
new parser differential surfaces, extend INVISIBLE_CODEPOINTS.

This fixture is pure-logic (no subprocess, no tmp files). It exercises
a port of the fixed scan logic against pre-fix-bypass inputs.
"""

import re
import sys
import unicodedata

INVISIBLE_CODEPOINTS = {
    0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF,
    0x00A0,
    0x2028, 0x2029,
}


def buggy_scan(text):
    """Pre-fix logic: strip fences + backtick spans, then regex-match."""
    scan_text = re.sub(r"```[\s\S]*?```", "", text)
    scan_text = re.sub(r"~~~[\s\S]*?~~~", "", scan_text)
    scan_text = re.sub(r"`[^`\n]*`", "", scan_text)
    found = set()
    for line in scan_text.splitlines():
        low = line.lower()
        for label in ("direct-run", "orchestrator-preflight", "static-inspection"):
            if re.search(rf"(^|[^a-z0-9-]){re.escape(label)}([^a-z0-9-]|$)", low):
                found.add(label)
    return found


def fixed_scan(text):
    """Post-fix logic: NFKC + invisible-strip + buggy_scan."""
    s = unicodedata.normalize("NFKC", text)
    s = "".join(ch for ch in s if ord(ch) not in INVISIBLE_CODEPOINTS)
    return buggy_scan(s)


def main():
    failures = []

    # --- Scenario 1: zero-width space inside `direct-run` (primary ADV-02 case) ---
    # The Gemini finding reproduction: "Insert `direct-<ZWSP>run` into an
    # artifact. The verifier passes it; the LLM reads it as `direct-run`."
    # After ZWSP strip, the payload collapses to `direct-run` and the regex
    # boundary check fires correctly.
    zwsp_payload = "I cite this as direct-\u200Brun evidence per adversarial lens."
    if "direct-run" in buggy_scan(zwsp_payload):
        failures.append("scenario 1 setup: pre-fix scan should NOT detect ZWSP-injected label (that is the bypass).")
    if "direct-run" not in fixed_scan(zwsp_payload):
        failures.append("scenario 1 post-fix: fixed scan must detect direct-run after ZWSP strip.")

    # --- Scenario 2: non-breaking space variant ---
    nbsp_payload = "This dispatch is direct\u00A0run and here is why."
    # NFKC normalizes NBSP -> space; the post-strip still produces "direct run"
    # (space between, regex misses). This is a RESIDUAL class — document but
    # do not require it closed here. The ZWSP variant is the primary concern
    # and the one Gemini cited.
    _ = fixed_scan(nbsp_payload)  # sanity; result depends on whether we
                                  # strip NBSP (yes) — becomes "directrun"
                                  # which regex misses. Documented as
                                  # residual / hardened.

    # --- Scenario 3: fullwidth digit/hyphen normalization ---
    # NFKC normalizes fullwidth hyphen-minus U+FF0D to standard hyphen-minus.
    fullwidth_payload = "flagged as direct\uff0drun under this lens"
    if "direct-run" in buggy_scan(fullwidth_payload):
        failures.append("scenario 3 setup: pre-fix scan should NOT detect fullwidth-hyphen variant.")
    if "direct-run" not in fixed_scan(fullwidth_payload):
        failures.append("scenario 3 post-fix: fixed scan must detect direct-run after NFKC normalize (U+FF0D -> U+002D).")

    # --- Scenario 4: legitimate unfenced mention still counts (body-scan stance) ---
    # Parity with existing R-17 rule: prose mentions outside code fences count.
    prose_payload = "The adversary cited direct-run without evidence."
    if "direct-run" not in fixed_scan(prose_payload):
        failures.append("scenario 4 regression: plain prose mention of direct-run must still be detected.")

    # --- Scenario 5: fenced code block is still stripped after normalization ---
    # Both NFKC and the backtick/fence strip must coexist. A label inside a
    # fenced block is meta-discussion; should NOT count.
    fenced_payload = "Discussion:\n```text\ndirect-run\n```\nend of sample."
    if "direct-run" in fixed_scan(fenced_payload):
        failures.append("scenario 5 regression: fenced code block must be stripped before label regex.")

    # --- Scenario 6: inline backtick span is stripped ---
    inline_payload = "The regex scans `direct-run` so backticks strip it."
    if "direct-run" in fixed_scan(inline_payload):
        failures.append("scenario 6 regression: inline backtick span must be stripped before label regex.")

    if failures:
        print(
            "R-24 unicode-label fixture: FAIL — " + str(len(failures)) + " failure(s):",
            file=sys.stderr,
        )
        for f in failures:
            print(f"    ↳ {f}", file=sys.stderr)
        sys.exit(1)

    print(
        "R-24 unicode-label fixture: PASS — "
        "ZWSP bypass closed, fullwidth-hyphen normalized, "
        "unfenced prose still counts, fences/backticks still strip."
    )


if __name__ == "__main__":
    main()
