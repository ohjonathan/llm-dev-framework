#!/usr/bin/env python3
"""Executable fixture for V2-RP-4 route-PROFILE secret hygiene.

Exercises ``scan_route_profile`` (scripts/_lib/route_redaction.py) and the
``verify-route-profile-hygiene.sh`` entrypoint against the route-profile hygiene
fixtures. Asserts:

  * raw secrets / secret-bearing endpoint URLs fail-closed (hygiene FAIL),
  * env-refs / public URLs / long nested paths pass clean (no false positive),
  * inline unit cases for the env-ref forms and the profile secret-key rule,
  * NO #108 regression: the existing redaction fixture still passes.

PROFILE-ONLY: this fixture covers route-profile text. It does not touch
capability-cache or run-state hygiene (RP-2 + C1, Wave 2).
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from _fixture_lib import bundle_root, run_expect


ROOT = bundle_root(__file__)
VERIFY = ROOT / "scripts" / "verify-route-profile-hygiene.sh"
FIXTURES = ROOT / "examples" / "route-profile-hygiene-fixtures"
LIB = ROOT / "scripts" / "_lib" / "route_redaction.py"


def _load_route_redaction():
    spec = importlib.util.spec_from_file_location("_rp4_route_redaction", LIB)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


rr = _load_route_redaction()


# (fixture filename, expected_flagged, required diagnostic substrings)
NEGATIVE_CASES = (
    ("fail-raw-api-key.yaml", ("sk-token",)),
    ("fail-bearer-header.yaml", ("bearer token",)),
    ("fail-api-key-literal.yaml", ("secret-bearing key 'api_key'", "raw literal value")),
    # codex Board-D regression: quoted secret-key names must fail-closed exactly
    # like the bare form (`"api_key": v`, `'bearer': v`, comment-smuggled quoted).
    ("fail-quoted-secret-key.yaml", ("secret-bearing key 'api_key'", "raw literal value")),
    # codex Board-D round-2 regression (CLASS fix): hyphenated / dotted secret-key
    # aliases (`api-key:`, `"auth-token":`, `'bearer-token':`, `api.key:`, and the
    # comment-smuggled `# api-key:`) must fail-closed exactly like the bare form.
    # The key-token domain now matches `_is_profile_secret_key`'s normalization
    # domain, so every separator variant folds to the same secret name.
    (
        "fail-hyphenated-secret-key.yaml",
        ("secret-bearing key 'api-key'", "secret-bearing key 'api.key'", "raw literal value"),
    ),
    # codex Board-D round-3 regression (CLASS fix): LINE-SHADOWING — a secret-bearing
    # key hiding behind a non-secret pair on the same line (inline comment,
    # comment-only line, flow mapping) must fail-closed. The scan now evaluates EVERY
    # `key:value` pair on the line, not just the first.
    (
        "fail-line-shadowed-secret.yaml",
        ("secret-bearing key 'api_key'", "raw literal value"),
    ),
    ("fail-secret-endpoint-url.yaml", ("secret-bearing-url",)),
    ("fail-userinfo-endpoint-url.yaml", ("secret-bearing-url",)),
    ("fail-comment-smuggled-secret.yaml", ("github token",)),
)

POSITIVE_CASES = (
    "pass-env-refs-and-public-url.yaml",
    "pass-long-nested-path.yaml",
    # D.4 r2 class-fix false-positive guard: hyphenated/dotted secret keys with
    # credential REFS, and hyphenated/dotted NON-secret look-alike keys, are clean.
    "pass-hyphenated-keys-clean.yaml",
    # D.4 r3 scan-all false-positive guard: inline comments on non-secret keys and
    # flow mappings (non-secret, or secret-key-with-env-ref) stay clean even though
    # the scan now re-parses every pair on the line.
    "pass-flow-and-comment-clean.yaml",
)


def check_scanner(failures):
    print("route_redaction.scan_route_profile (unit):")
    # env-ref forms allowed after a secret-bearing key
    allowed = [
        "  api_key: {env:NEURALWATT_API_KEY}",
        "  apiKey: $ENV{NEURALWATT_API_KEY}",
        "  api_key: ${NEURALWATT_API_KEY}",
        "  api_key: <redacted:secret>",
        # quoted secret-key NAMES with credential refs must still pass clean
        '  "api_key": {env:NEURALWATT_API_KEY}',
        "  'apiKey': $ENV{NEURALWATT_API_KEY}",
        '  "api_key": <redacted:secret>',
        # CLASS fix (D.4 r2): hyphenated / dotted secret-key aliases with
        # credential refs must pass clean exactly like the underscore form.
        "  api-key: {env:NEURALWATT_API_KEY}",
        "  api.key: ${NEURALWATT_API_KEY}",
        '  "auth-token": <redacted:secret>',
        "  'bearer-token': {env:NEURALWATT_API_KEY}",
        # quoted non-secret look-alike keys must not false-positive
        '  "public_key": somepublicvalue',
        "  'cache_key': somevalue",
        # hyphenated / dotted NON-secret look-alikes must not false-positive
        "  public-key: somepublicvalue",
        "  routing-key: glm-queue",
        "  cache.key: dedup-2026-06-26",
        "  public_url: https://api.anthropic.com/v1",
        "  model_id: moonshotai/kimi-k2-instruct",
        "  ref: vault://kv/data/neuralwatt#api_key",
        # D.4 r3 scan-all false-positive guard: the wider per-line scan must not
        # over-flag a non-secret key with an ordinary inline comment, a flow mapping
        # of non-secret keys, or a flow mapping whose secret key carries an env-ref.
        "  description: route profile for glm   # rotated 2026-06-26",
        "  non_secret_metadata: { public_key: somepublicvalue, routing_key: glm-queue }",
        '  credential_refs: { api_key: "{env:NEURALWATT_API_KEY}" }',
    ]
    for text in allowed:
        probs = rr.scan_route_profile(text, label="unit-allow")
        if probs:
            print(f"  FAIL allow {text!r} -> unexpectedly flagged: {probs}")
            failures.append(f"unit-allow:{text!r}")
        else:
            print(f"  PASS allow {text.strip()}")

    # raw literals / secret shapes must be flagged
    flagged = [
        ("  api_key: abcd1234efgh5678", "secret-bearing key 'api_key'"),
        ("  password: hunter2-not-a-ref", "secret-bearing key 'password'"),
        ("  token: rawtokenvalue123", "secret-bearing key 'token'"),
        ("  secret_store: sk-live-1234567890abcdef", "sk-token"),
        ("  url: https://user:pass@host/v1", "secret-bearing-url"),
        # codex Board-D regression: QUOTED secret-key names carrying raw literals
        # must fail-closed exactly like the bare form.
        ('  "api_key": abcd1234efgh5678', "secret-bearing key 'api_key'"),
        ("  'api_key': abcd1234efgh5678", "secret-bearing key 'api_key'"),
        ("  \"password\"=hunter2-not-a-ref", "secret-bearing key 'password'"),
        # comment-smuggled quoted secret key
        ('# "api_key": abcd1234efgh5678', "secret-bearing key 'api_key'"),
        # codex Board-D ROUND-2 regression (CLASS fix): hyphenated / dotted
        # secret-key aliases carrying raw literals must fail-closed exactly like
        # the underscore form. The full key token is captured (never truncated at
        # the `-`/`.`), so it normalizes to the secret name and is flagged.
        ("  api-key: abcd1234efgh5678", "secret-bearing key 'api-key'"),
        ('  "api-key": abcd1234efgh5678', "secret-bearing key 'api-key'"),
        ("  'api-key': abcd1234efgh5678", "secret-bearing key 'api-key'"),
        ("  api.key: abcd1234efgh5678", "secret-bearing key 'api.key'"),
        ("  auth-token: rawauthtoken12345", "secret-bearing key 'auth-token'"),
        # comment-smuggled hyphenated secret key
        ("# api-key: abcd1234efgh5678", "secret-bearing key 'api-key'"),
        # codex Board-D ROUND-3 regression (CLASS fix): LINE-SHADOWING — a
        # secret-bearing key hidden behind a non-secret pair on the same line must
        # fail-closed. The scan now evaluates EVERY `key:value` pair on the line, so
        # the first non-secret key's value no longer shadows a later `api_key:`
        # literal in an inline comment, a comment-only line, or a flow mapping.
        ("description: clean # api_key: abcd1234efgh5678", "secret-bearing key 'api_key'"),
        ("# operator note: api_key: abcd1234efgh5678", "secret-bearing key 'api_key'"),
        ("credential_refs: { api_key: abcd1234efgh5678 }", "secret-bearing key 'api_key'"),
    ]
    for text, needle in flagged:
        probs = rr.scan_route_profile(text, label="unit-flag")
        joined = " | ".join(probs)
        if probs and needle in joined:
            print(f"  PASS flag  {text.strip()}")
        else:
            print(f"  FAIL flag  {text!r} -> {probs} (wanted {needle!r})")
            failures.append(f"unit-flag:{text!r}")

    # mode must never silently downgrade
    probs = rr.scan_route_profile("  api_key: rawliteralvalue", label="unit", mode="lenient")
    if probs:
        print("  PASS unknown-mode falls through to strict")
    else:
        print("  FAIL unknown-mode downgraded hygiene")
        failures.append("unit-mode-downgrade")


def check_fixtures(failures):
    print("scan_route_profile over fixtures:")
    for name, needles in NEGATIVE_CASES:
        text = (FIXTURES / name).read_text(encoding="utf-8")
        probs = rr.scan_route_profile(text, label=name)
        joined = " | ".join(probs)
        ok = bool(probs) and all(n in joined for n in needles)
        if ok:
            print(f"  PASS (flagged) {name}")
        else:
            print(f"  FAIL {name} -> {probs} (wanted all of {needles})")
            failures.append(f"scan:{name}")
    for name in POSITIVE_CASES:
        text = (FIXTURES / name).read_text(encoding="utf-8")
        probs = rr.scan_route_profile(text, label=name)
        if not probs:
            print(f"  PASS (clean)   {name}")
        else:
            print(f"  FAIL {name} -> unexpectedly flagged: {probs}")
            failures.append(f"scan:{name}")


def check_verifier(failures):
    print("verify-route-profile-hygiene.sh (exit codes):")
    for name, _ in NEGATIVE_CASES:
        run_expect(
            ["bash", str(VERIFY), str(FIXTURES / name)],
            1,
            f"reject {name}",
            failures,
        )
    for name in POSITIVE_CASES:
        run_expect(
            ["bash", str(VERIFY), str(FIXTURES / name)],
            0,
            f"accept {name}",
            failures,
        )


def check_no_108_regression(failures):
    print("no-#108-regression (existing redaction fixture):")
    redaction_fixture = ROOT / "examples" / "model-routing-redaction-fixture.py"
    run_expect(
        [sys.executable, str(redaction_fixture)],
        0,
        "model-routing-redaction-fixture.py (#108 wall intact)",
        failures,
    )


def main():
    failures: list[str] = []
    check_scanner(failures)
    check_fixtures(failures)
    check_verifier(failures)
    check_no_108_regression(failures)
    if failures:
        print(f"\nroute-profile-hygiene-fixture: FAILED ({len(failures)})")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nroute-profile-hygiene-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
