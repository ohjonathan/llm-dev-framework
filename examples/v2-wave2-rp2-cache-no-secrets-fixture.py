#!/usr/bin/env python3
"""No-secrets write-time firewall fixture (v2 Wave 2 / RP-2).

The durable capability cache runs every record body through the framework
secret/tier scanner (READ-ONLY scripts/_lib/route_redaction.py) BEFORE persisting
anything. This fixture asserts, against scripts/_lib/capability_cache.py, that a
body carrying any of the following is REJECTED at write (fail-closed) and leaves
NO residue in the cache:

  1. A raw secret VALUE in a free-text capability field (a token shape the
     framework scanner detects — cited by gate id, never a literal live secret).
  2. A secret-bearing ENDPOINT URL (credentials embedded in a URL).
  3. A secret-NAMED env key with an unredacted value (structured-redaction scan).
  4. An `evidence_trust_tier` key (the SC-2 tier wall), including a skeleton-
     obfuscated variant (`evidenceTrustTier`) that normalizes to the same key.

A CLEAN maximal record still writes successfully (the firewall rejects secrets,
not legitimate capability data).

FAIL-CLOSED: exits nonzero if any secret-bearing / tier-bearing body is accepted,
or if a rejected write leaves a body/index entry behind.
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib"


def load_lib(name: str):
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    path = LIB / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_fixture_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def base_record() -> dict:
    return {
        "schema_version": 1,
        "route_key": {
            "family": "glm", "serving_provider": "neuralwatt",
            "execution_cli": "opencode", "wire_protocol": "openai-compatible",
            "model_id": "zai-org/GLM-5.1",
        },
        "captured_at": "2026-06-22T00:00:00Z",
        "expiry": "2026-12-31T00:00:00Z",
        "effective_route_capabilities": {"can_run_suite": True},
    }


def main() -> int:
    print("::: v2-wave2-rp2-cache-no-secrets-fixture :::")
    failures: list[str] = []

    cc = load_lib("capability_cache")

    cache_dir = Path(tempfile.mkdtemp(prefix="v2-wave2-rp2-cache-no-secrets."))
    cache = cc.CapabilityCache(str(cache_dir))

    # A clean record writes fine (the firewall rejects secrets, not real data).
    ok_sha = cache.write(base_record())
    if ok_sha.startswith("sha256:"):
        print("  PASS clean record writes successfully")
    else:
        print(f"  FAIL clean record produced bad address {ok_sha!r}")
        failures.append("clean-write-bad-address")

    # Snapshot the cache state so we can prove a rejected write leaves NO residue.
    def cache_state():
        return sorted(p.name for p in cache_dir.iterdir()), len(cache.entries())

    baseline = cache_state()

    # A synthetic bearer-token shape the framework scanner flags. NOTE: this is a
    # deliberately structured non-secret placeholder that trips the detector's
    # bearer-token rule (gate: route_redaction bearer/high-entropy scan); it is
    # NOT a live credential.
    raw_secret_record = base_record()
    raw_secret_record["effective_route_capabilities"]["note"] = (
        "authorization: Bearer AbCdEf0123456789ghIjKlMnOpQrStUvWx"
    )

    endpoint_record = base_record()
    # A secret-bearing endpoint: credentials embedded in a URL (route_redaction
    # _url_secret_problem flags userinfo credentials).
    endpoint_record["effective_route_capabilities"]["note"] = (
        "https://user:supersecretpasswordvalue@api.internal.example/v1"
    )

    env_secret_record = base_record()
    # A secret-NAMED env assignment with an unredacted value (structured scan).
    env_secret_record["effective_route_capabilities"]["note"] = (
        "NEURALWATT_API_KEY=AbCdEf0123456789ghIjKlMnOpQrStUv"
    )

    for label, rec in (
        ("raw-bearer-secret", raw_secret_record),
        ("secret-bearing-endpoint", endpoint_record),
        ("secret-named-env-key", env_secret_record),
    ):
        try:
            cache.write(rec)
            print(f"  FAIL cache accepted a {label} record")
            failures.append(f"accepted-{label}")
        except cc.SecretInRecordError:
            print(f"  PASS cache rejects a {label} record (fail-closed)")

    # evidence_trust_tier key (SC-2 tier wall), plain + skeleton-obfuscated.
    tier_record = base_record()
    tier_record["evidence_trust_tier"] = "first-party-native"
    obf_record = base_record()
    obf_record["effective_route_capabilities"]["evidenceTrustTier"] = "first-party-native"
    for label, rec in (
        ("evidence_trust_tier", tier_record),
        ("evidenceTrustTier(obfuscated)", obf_record),
    ):
        try:
            cache.write(rec)
            print(f"  FAIL cache accepted a {label} record")
            failures.append(f"accepted-{label}")
        except cc.TierWallViolation:
            print(f"  PASS cache rejects a {label} record (SC-2 tier wall)")

    # A rejected write must leave NO residue: no new body files, no index entries.
    after = cache_state()
    if after == baseline:
        print("  PASS rejected writes left NO residue (no body/index entries)")
    else:
        print(f"  FAIL rejected write left residue: baseline={baseline} after={after}")
        failures.append("rejected-write-left-residue")

    # Cleanup.
    for child in cache_dir.iterdir():
        child.unlink()
    cache_dir.rmdir()

    if failures:
        print("FAIL v2-wave2-rp2-cache-no-secrets-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp2-cache-no-secrets-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
