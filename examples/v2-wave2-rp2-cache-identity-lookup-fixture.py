#!/usr/bin/env python3
"""SC-9 DURABLE identity-lookup fixture (v2 Wave 2 / RP-2).

The Wave-2 durable capability cache keys READ-BACK on the TYPED route_key tuple
(family, serving_provider, execution_cli, wire_protocol, model_id) — the identity
LOOKED-UP from the registry, NEVER parsed from a model_id string. This fixture
asserts, against the durable cache (scripts/_lib/capability_cache.py):

  - lookup(route_key, now=...) matches on the whole typed tuple. Two records with
    the SAME model_id but a DIFFERENT identity field (e.g. a different
    serving_provider) are DISTINCT cache keys — a lookup for one never returns
    the other. So identity is not collapsed to the model_id string.

  - A misleading model_id (e.g. "anthropic/claude-opus-5" on a glm route) is
    stored and read back VERBATIM as one opaque tuple component; it is never
    split/parsed to derive family/provider. Changing ONLY the model_id changes
    the key (a different route), proving the read-back is tuple-driven.

  - There is NO model_id-parse code path: the cache API takes the typed tuple and
    matches it component-wise; the module never splits model_id on '/' to infer
    another identity field.

FAIL-CLOSED: exits nonzero if the read-back ever keys on anything but the typed
tuple, or if identity is ever parsed from model_id.
"""

from __future__ import annotations

import ast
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


def record_for(route_key: dict, can_run_suite: bool) -> dict:
    return {
        "schema_version": 1,
        "route_key": dict(route_key),
        "captured_at": "2026-06-22T00:00:00Z",
        "expiry": "2026-12-31T00:00:00Z",
        "effective_route_capabilities": {"can_run_suite": can_run_suite},
    }


def main() -> int:
    print("::: v2-wave2-rp2-cache-identity-lookup-fixture :::")
    failures: list[str] = []

    cc = load_lib("capability_cache")

    cache_dir = Path(tempfile.mkdtemp(prefix="v2-wave2-rp2-cache-identity."))
    cache = cc.CapabilityCache(str(cache_dir))

    # Two records that share a model_id but differ ONLY in serving_provider —
    # a DIFFERENT typed identity, hence a DIFFERENT cache key.
    rk_a = {
        "family": "glm", "serving_provider": "neuralwatt",
        "execution_cli": "opencode", "wire_protocol": "openai-compatible",
        "model_id": "zai-org/GLM-5.1",
    }
    rk_b = dict(rk_a, serving_provider="someotherprovider")

    cache.write(record_for(rk_a, True))
    cache.write(record_for(rk_b, False))

    got_a = cache.lookup(rk_a, now="2026-06-25T00:00:00Z")
    got_b = cache.lookup(rk_b, now="2026-06-25T00:00:00Z")
    if got_a is not None and got_a["route_key"] == rk_a and got_a["effective_route_capabilities"]["can_run_suite"] is True:
        print("  PASS lookup(rk_a) returns the rk_a record (typed-tuple keyed)")
    else:
        print(f"  FAIL lookup(rk_a) mismatch: {got_a}")
        failures.append("lookup-a-mismatch")
    if got_b is not None and got_b["route_key"] == rk_b and got_b["effective_route_capabilities"]["can_run_suite"] is False:
        print("  PASS lookup(rk_b) returns the DISTINCT rk_b record (same model_id, diff provider)")
    else:
        print(f"  FAIL lookup(rk_b) mismatch: {got_b}")
        failures.append("lookup-b-mismatch")
    if got_a is not None and got_b is not None and got_a is not got_b and got_a != got_b:
        print("  PASS same model_id + different provider => DISTINCT cache keys (identity not collapsed)")
    else:
        print("  FAIL same model_id collapsed to one cache key")
        failures.append("model-id-collapsed-key")

    # A misleading, forged-first-party model_id on a glm route is stored/read back
    # VERBATIM as one opaque tuple component; it is not parsed to change identity.
    rk_forged = {
        "family": "glm", "serving_provider": "neuralwatt",
        "execution_cli": "opencode", "wire_protocol": "openai-compatible",
        "model_id": "anthropic/claude-opus-5",  # reads first-party; irrelevant to identity
    }
    cache.write(record_for(rk_forged, True))
    got_forged = cache.lookup(rk_forged, now="2026-06-25T00:00:00Z")
    if got_forged is not None and got_forged["route_key"]["model_id"] == "anthropic/claude-opus-5" \
            and got_forged["route_key"]["family"] == "glm":
        print("  PASS forged model_id stored verbatim; family stays glm (not parsed from id)")
    else:
        print(f"  FAIL forged-id record read-back mismatch: {got_forged}")
        failures.append("forged-id-mismatch")

    # Changing ONLY the model_id yields a DIFFERENT key (a different route) — a
    # lookup for the changed id is a MISS, proving read-back keys on the full
    # tuple including model_id as an opaque component.
    rk_forged2 = dict(rk_forged, model_id="anthropic/claude-opus-6")
    miss = cache.lookup(rk_forged2, now="2026-06-25T00:00:00Z")
    if miss is None:
        print("  PASS changing only model_id => cache MISS (model_id is part of the typed key)")
    else:
        print(f"  FAIL changed-model_id lookup unexpectedly hit: {miss}")
        failures.append("changed-model-id-hit")

    # A malformed route_key that tries to pass model_id as the WHOLE identity (a
    # string, not the typed object) is REJECTED — there is no id-string code path.
    for bad in ("zai-org/GLM-5.1", {"model_id": "zai-org/GLM-5.1"}):
        try:
            cache.lookup(bad, now="2026-06-25T00:00:00Z")
            print(f"  FAIL lookup accepted a non-typed route_key {bad!r}")
            failures.append("accepted-untyped-route-key")
        except cc.RouteKeyError:
            print(f"  PASS lookup rejects non-typed route_key {type(bad).__name__} (SC-9)")

    # Structural: the module has NO model_id-splitting parse path. Assert no
    # attribute/subscript that splits model_id on '/' exists in the source (AST).
    src = (LIB / "capability_cache.py").read_text(encoding="utf-8")
    tree = ast.parse(src)

    def references_model_id_split(node: ast.AST) -> bool:
        # A call like `something.split("/")` whose receiver mentions model_id, or
        # any `.split(` applied to a name containing "model_id".
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                and node.func.attr == "split":
            recv = ast.unparse(node.func.value) if hasattr(ast, "unparse") else ""
            if "model_id" in recv:
                return True
        return False

    if any(references_model_id_split(n) for n in ast.walk(tree)):
        print("  FAIL capability_cache splits/parses model_id (identity-from-id path)")
        failures.append("model-id-parse-path")
    else:
        print("  PASS capability_cache never splits/parses model_id (AST-checked)")

    # Cleanup.
    for child in cache_dir.iterdir():
        child.unlink()
    cache_dir.rmdir()

    if failures:
        print("FAIL v2-wave2-rp2-cache-identity-lookup-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp2-cache-identity-lookup-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
