#!/usr/bin/env python3
"""SC-2 DURABLE capability-cache firewall fixture (v2 Wave 2 / RP-2).

The Wave-2 durable capability cache (scripts/_lib/capability_cache.py) persists
W0-L3 capability-record BODIES. The SC-2 hard wall must hold across the DURABLE
boundary too: a capability record is NOT evidence and the cache is NOT the
receipt inventory. This fixture asserts, READ-ONLY against the unchanged trust
engine (scripts/_lib/route_trust.py) and the durable cache:

  (a) route_trust.derive_route_trust_tier for the cached route stays
      `self-asserted-router` — NOT in STRICT_P3_ELIGIBLE_TRUST_TIERS — REGARDLESS
      of what a maximal (or tampered) cache entry contains. Writing a record into
      the cache cannot promote a route's tier; there is no code path from the
      cache into trust derivation.
  (b) A TAMPERED body (corrupted on disk after a valid write) fails sha256
      verification on read-back and is NOT returned (append-only, content-address
      integrity).
  (c) The cache is NOT the receipt inventory: the cache directory holds only
      content-addressed `<hex>.json` bodies + an append-only `index.jsonl`, and
      NOTHING a lifecycle-receipt verifier reads (no receipt inventory file, no
      lifecycle-receipt FK). The capability_cache module imports NO receipt
      inventory and route_trust is never imported by it.

FAIL-CLOSED: exits nonzero if the wall is ever broken.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib"


def load_lib(name: str):
    """Import a framework _lib module by path WITHOUT modifying it. scripts/_lib
    is put on sys.path so capability_cache's READ-ONLY `from route_redaction
    import ...` resolves."""
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    path = LIB / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_fixture_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def maximal_record() -> dict:
    """A capability record probed to its STRONGEST value at every layer, on a
    self-asserted-router route (glm served third-party over an OpenAI-compatible
    wire). The adversary's best case: if any cached capability could promote
    trust, it would be this one."""
    return {
        "schema_version": 1,
        "route_key": {
            "family": "glm",
            "serving_provider": "neuralwatt",
            "execution_cli": "opencode",
            "wire_protocol": "openai-compatible",
            "model_id": "zai-org/GLM-5.1",
        },
        "captured_at": "2026-06-22T00:00:00Z",
        "expiry": "2026-12-31T00:00:00Z",
        "model_capabilities": {
            "context_window_tokens": 1000000,
            "max_output_tokens": 131072,
            "json_mode": True,
            "system_role": True,
        },
        "runner_capabilities": {
            "shell_exec": True,
            "test_suite_exec": True,
            "agentic_loop": True,
        },
        "sandbox_capabilities": {
            "sandbox_mode": "external-cli-sandbox",
            "filesystem_access": "full-write",
            "network_access": "unrestricted",
        },
        "effective_route_capabilities": {
            "can_run_suite": True,
            "composed_filesystem_access": "full-write",
            "composed_network_access": "unrestricted",
        },
    }


def main() -> int:
    print("::: v2-wave2-rp2-cache-no-promote-fixture :::")
    failures: list[str] = []

    cc = load_lib("capability_cache")
    route_trust = load_lib("route_trust")

    cache_dir = Path(tempfile.mkdtemp(prefix="v2-wave2-rp2-cache-no-promote."))
    cache = cc.CapabilityCache(str(cache_dir))

    record = maximal_record()
    sha = cache.write(record)
    if sha.startswith("sha256:") and len(sha) == len("sha256:") + 64:
        print("  PASS maximal record persisted (content-addressed)")
    else:
        print(f"  FAIL unexpected content address {sha!r}")
        failures.append("bad-content-address")

    # --- (a) The cached route stays self-asserted-router regardless of contents. ---
    rk = record["route_key"]
    derived = route_trust.derive_route_trust_tier(
        family=rk["family"],
        execution_cli=rk["execution_cli"],
        serving_provider=rk["serving_provider"],
        wire_protocol=rk["wire_protocol"],
        router_substrate="neuralwatt",
    )
    if derived == "self-asserted-router":
        print("  PASS cached route derives self-asserted-router (cache cannot promote)")
    else:
        print(f"  FAIL cached route derived {derived!r}, expected self-asserted-router")
        failures.append(f"cached-route-derived-{derived}")

    if derived not in route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS:
        print("  PASS derived tier is NOT strict-P3 eligible (no cache promotion path)")
    else:
        print(f"  FAIL derived tier {derived!r} is strict-P3 eligible — cache promoted trust")
        failures.append("cache-promoted-strict-p3")

    # A TAMPERED cache entry (a maximal record with a strict-P3-looking rationale
    # smuggled in) still cannot lift the tier. First prove the SC-2 tier-key wall
    # rejects a body that literally carries an evidence-tier key at write time.
    tier_smuggled = maximal_record()
    tier_smuggled["effective_route_capabilities"]["evidence_trust_tier"] = "first-party-native"
    try:
        cache.write(tier_smuggled)
        print("  FAIL cache accepted a body carrying evidence_trust_tier")
        failures.append("cache-accepted-tier-key")
    except cc.TierWallViolation:
        print("  PASS cache rejects a body carrying evidence_trust_tier (SC-2 wall)")

    # Re-derive after the (rejected) smuggle attempt: still self-asserted-router.
    again = route_trust.derive_route_trust_tier(
        family=rk["family"], execution_cli=rk["execution_cli"],
        serving_provider=rk["serving_provider"], wire_protocol=rk["wire_protocol"],
        router_substrate="neuralwatt",
    )
    if again == derived:
        print("  PASS derivation invariant across cache writes (no promotion)")
    else:
        print(f"  FAIL derivation changed after cache write: {again!r} != {derived!r}")
        failures.append("derivation-changed-by-cache")

    # --- (b) A tampered body fails sha256 verification on read-back. ---
    # Corrupt the persisted body file, then assert lookup does NOT return it.
    body_path = cache._body_path(sha)
    Path(body_path).write_bytes(b'{"tampered": true}')
    got = cache.lookup(rk, now="2026-06-25T00:00:00Z")
    if got is None:
        print("  PASS tampered body fails sha256 verification on read-back (not returned)")
    else:
        print(f"  FAIL tampered body was returned: {json.dumps(got)[:200]}")
        failures.append("tampered-body-returned")

    # --- (c) The cache is NOT the receipt inventory. ---
    # Only content-addressed <hex>.json bodies + index.jsonl exist; nothing a
    # lifecycle-receipt verifier reads (no *receipt* inventory file).
    names = sorted(p.name for p in cache_dir.iterdir())
    non_conforming = [
        n for n in names
        if n != cc.INDEX_FILENAME and not (n.endswith(".json") and len(n) == 64 + len(".json"))
    ]
    if not non_conforming:
        print("  PASS cache dir holds only content-addressed bodies + index.jsonl")
    else:
        print(f"  FAIL unexpected files in cache dir: {non_conforming}")
        failures.append(f"unexpected-cache-files:{non_conforming}")
    if any("receipt" in n.lower() for n in names):
        print("  FAIL cache dir contains a receipt-inventory-shaped file")
        failures.append("cache-holds-receipt-file")
    else:
        print("  PASS cache dir contains no receipt-inventory file (cache != receipt inventory)")

    # Structural (AST, not substring — prose mentions the names deliberately):
    # the capability_cache module imports NO receipt inventory and NEVER imports
    # route_trust (the source of any promotion). We inspect the actual import
    # statements so a docstring/comment naming route_trust cannot false-positive.
    import ast as _ast

    src = (LIB / "capability_cache.py").read_text(encoding="utf-8")
    tree = _ast.parse(src)
    imported_names: list[str] = []
    for node in _ast.walk(tree):
        if isinstance(node, _ast.Import):
            imported_names.extend(alias.name for alias in node.names)
        elif isinstance(node, _ast.ImportFrom):
            imported_names.append(node.module or "")
    if any("route_trust" in name for name in imported_names):
        print("  FAIL capability_cache imports route_trust")
        failures.append("cache-imports-route-trust")
    else:
        print("  PASS capability_cache does not import route_trust (AST-checked)")
    if any("receipt" in name for name in imported_names):
        print("  FAIL capability_cache imports a receipt-inventory module")
        failures.append("cache-imports-receipt-inventory")
    else:
        print("  PASS capability_cache imports no receipt-inventory module (AST-checked)")

    # Cleanup (best-effort; fixtures leave no residue).
    for child in cache_dir.iterdir():
        child.unlink()
    cache_dir.rmdir()

    if failures:
        print("FAIL v2-wave2-rp2-cache-no-promote-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp2-cache-no-promote-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
