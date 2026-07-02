"""Cross-file drift pin for the fallback reason-code enum (EH-6).

The closed enum of AGY fallback reason codes exists in TWO places that
can drift independently — the documented PROVIDER_EQUIVALENCE failure
mode (framework.md, embedded-python ceiling):

  1. scripts/dispatch-family-review.sh — `allowed_codes_enum = {...}`
     inside the intent-policy validation heredoc (the PRODUCER).
  2. scripts/verify-family-dispatch.sh — `ALLOWED_FALLBACK_REASON_CODES
     = frozenset({...})` (the VERIFIER).

Canonical source for both: docs/specs/v1.10.0-agy-fallback-contract-spec.md §3.

This fixture extracts the literal enum members from BOTH scripts at test
time (the adopter-root-anchoring-bash-fixture precedent: test the real
text, not a copy) and FAILS when the copies diverge — converting silent
drift into a mechanical gate with zero edits to either script. A future
dedup (moving the enum to _lib) legitimately rewrites this fixture in
the same deliverable.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent

failures = []


def check(label, cond):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def extract_set(path, marker):
    """Return the set of quoted strings inside the {...} following marker."""
    text = (BUNDLE / path).read_text(encoding="utf-8")
    at = text.find(marker)
    if at < 0:
        return None
    brace = text.find("{", at)
    if brace < 0:
        return None
    depth = 0
    # Scan to end of file — a fixed window would silently truncate a
    # future enlarged enum and fail with a misleading "enum not found".
    for i in range(brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                body = text[brace + 1 : i]
                return set(re.findall(r'"([^"]+)"', body))
    return None


producer = extract_set("scripts/dispatch-family-review.sh", "allowed_codes_enum = ")
verifier = extract_set(
    "scripts/verify-family-dispatch.sh", "ALLOWED_FALLBACK_REASON_CODES = frozenset("
)

check("producer enum found in dispatch-family-review.sh", producer is not None and len(producer) > 0)
check("verifier enum found in verify-family-dispatch.sh", verifier is not None and len(verifier) > 0)
check(
    "producer and verifier fallback reason-code enums are IDENTICAL (no drift)",
    producer is not None and verifier is not None and producer == verifier,
)
if producer is not None and verifier is not None and producer != verifier:
    print(f"    producer-only: {sorted(producer - verifier)}")
    print(f"    verifier-only: {sorted(verifier - producer)}")

spec = (BUNDLE / "docs/specs/v1.10.0-agy-fallback-contract-spec.md")
if spec.is_file() and producer:
    spec_text = spec.read_text(encoding="utf-8")
    missing = sorted(c for c in producer if c not in spec_text)
    check(
        "every enum member is named in the canonical contract spec §3",
        missing == [],
    )
    if missing:
        print(f"    missing from spec: {missing}")
else:
    check("canonical contract spec exists", spec.is_file())

if failures:
    print(f"fallback-enum-drift-fixture: FAIL ({len(failures)} assertion(s) failed)")
    sys.exit(1)
print("fallback-enum-drift-fixture: PASS")
