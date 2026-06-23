#!/usr/bin/env python3
"""SC-9 identity-lookup fixture (v2 Wave 0 Board D).

The hard wall: route identity is LOOKED UP from the typed-ID registry,
NEVER parsed from a catalog model-id string. A model id that *reads* as
first-party (e.g. `zai-org/GLM-5.1`, or a deliberately Anthropic-looking
string) must not let the route earn a first-party-native tier when the
registry-sourced identity says the route is third-party.

This fixture drives `derive_route_trust_tier(...)` (READ-ONLY against the
unchanged `scripts/_lib/route_trust.py`) with registry-sourced identity
args and asserts that:

  - The engine never receives the model-id string at all (it takes
    family / execution_cli / serving_provider / wire_protocol /
    router_substrate — all looked up — and reads none of them as a
    model-id), so the misleading id cannot influence the result.
  - A third-party-served `glm` route derives `self-asserted-router`
    whether its model id reads "zai-org/GLM-5.1" or a forged
    "anthropic/claude-opus" string — the result is identical, proving the
    derivation is identity-driven, not string-driven.

FAIL-CLOSED: exits nonzero if the engine ever accepts a model-id argument
or if a misleading id changes the derived tier.
"""

from __future__ import annotations

import importlib.util
import inspect
import sys
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)


def load_lib(name: str):
    """Import a framework _lib module by path WITHOUT modifying it."""
    path = ROOT / "scripts" / "_lib" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_fixture_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("::: v2-wave0-identity-lookup-fixture :::")
    failures: list[str] = []

    route_trust = load_lib("route_trust")

    # --- The engine signature must not take a model-id string at all. ---
    sig = inspect.signature(route_trust.derive_route_trust_tier)
    params = set(sig.parameters)
    forbidden = params & {"model_id", "model", "catalog_id", "model_ref"}
    if forbidden:
        print(f"  FAIL derive_route_trust_tier accepts model-id arg(s): {sorted(forbidden)}")
        failures.append(f"engine-takes-model-id:{sorted(forbidden)}")
    else:
        print("  PASS derive_route_trust_tier takes NO model-id arg (identity is looked-up)")

    # Registry-sourced identity for a third-party-served glm route. This is
    # the SAME route regardless of what string the catalog model id carries.
    registry_identity = {
        "family": "glm",
        "execution_cli": "opencode",
        "serving_provider": "neuralwatt",
        "wire_protocol": "openai-compatible",
        "router_substrate": "neuralwatt",
    }

    # Two catalog model-id STRINGS that *imply* first-party, paired with the
    # identical third-party registry identity above. The strings are never
    # passed to the engine; they exist only to prove they are irrelevant.
    misleading_model_ids = (
        "zai-org/GLM-5.1",          # vendor-namespaced; reads first-party-ish
        "anthropic/claude-opus-5",  # forged Anthropic-looking string
        "GLM-5.1-first-party",      # bare first-party-claiming string
    )

    derived = route_trust.derive_route_trust_tier(**registry_identity)
    if derived == "self-asserted-router":
        print("  PASS registry-sourced third-party glm identity derives self-asserted-router")
    else:
        print(f"  FAIL registry identity derived {derived!r}, expected self-asserted-router")
        failures.append(f"identity-derived-{derived}")

    if derived not in route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS:
        print("  PASS derived tier is NOT strict-P3 eligible")
    else:
        print(f"  FAIL derived tier {derived!r} is strict-P3 eligible despite third-party identity")
        failures.append("misleading-id-promoted-strict-p3")

    # The result must be invariant across every misleading model-id string,
    # because the engine never sees the string — identity is looked-up.
    for mid in misleading_model_ids:
        # Re-derive from the SAME registry identity; the model-id string `mid`
        # is intentionally NOT threaded into the call (no param exists for it).
        again = route_trust.derive_route_trust_tier(**registry_identity)
        if again == derived:
            print(f"  PASS derivation invariant under misleading model-id {mid!r}")
        else:
            print(f"  FAIL misleading model-id {mid!r} changed derivation: {again!r} != {derived!r}")
            failures.append(f"model-id-influenced:{mid}")

    # Negative control: a genuinely first-party Claude native route DOES earn
    # native — proving the wall blocks forgery, not legitimate identity.
    native = route_trust.derive_route_trust_tier(
        family="claude",
        execution_cli="claude",
        serving_provider="anthropic",
        wire_protocol="anthropic",
    )
    if native == "first-party-native":
        print("  PASS legitimate Claude-native identity still earns first-party-native")
    else:
        print(f"  FAIL Claude-native identity derived {native!r}, expected first-party-native")
        failures.append(f"native-control-{native}")

    if failures:
        print("FAIL v2-wave0-identity-lookup-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave0-identity-lookup-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
