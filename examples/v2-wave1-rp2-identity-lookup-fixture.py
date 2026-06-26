#!/usr/bin/env python3
"""SC-9 fixture against the LIVE W0-L3 harness adapter (v2 Wave 1 RP-2 / T7′).

The hard wall (SC-9): route identity is LOOKED UP from the typed-ID registry,
NEVER parsed from a catalog model-id string. The W0-L3 wall fixture
(`v2-wave0-identity-lookup-fixture.py`) asserts this over the trust engine's
signature. This fixture re-asserts SC-9 on the **LIVE harness adapter** —
proving the W0-L3 records the harness emits derive their route_key identity
from the registry-sourced ModelCandidate, never from `model_id`.

The adversary's case: a catalog model id whose STRING implies first-party (it
contains an Anthropic-looking token, `anthropic/claude-opus-5`), but the
registry-sourced identity says the route is a third-party-served glm route.
This fixture asserts, READ-ONLY against the unchanged trust engine:

  (a) The adapter copies route_key identity (family / serving_provider /
      execution_cli / wire_protocol) verbatim from the registry-sourced
      ModelCandidate; it does NOT re-derive any of them from model_id. Two
      candidates with the SAME registry identity but different (misleading)
      model_id strings emit IDENTICAL route_key identity (model_id differs
      only as the opaque string, which is carried untouched).
  (b) `derive_route_trust_tier(...)` on the emitted route_key returns
      `self-asserted-router` (third-party), unchanged by the forged
      first-party-looking model_id — proving the derivation is
      identity-driven, not string-driven.

FAIL-CLOSED: exits nonzero if the adapter ever parses identity from the
model_id string, or if a misleading id changes the emitted identity / tier.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)


def load_module(rel_path: str, mod_name: str):
    """Import a framework module by path WITHOUT modifying it (sys.modules
    registered before exec so dataclass type resolution works)."""
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def candidate_with_model_id(harness, model_id: str):
    """A third-party-served glm route with a SHARED registry identity but a
    swappable (possibly misleading) catalog model_id string."""
    return harness.ModelCandidate(
        route_id="neuralwatt-misleading",
        model_ref=f"neuralwatt/{model_id}",
        model_id=model_id,
        family="glm",                       # registry-sourced, NOT parsed from id
        serving_provider="neuralwatt",      # registry-sourced third-party router
        execution_cli="opencode",
        wire_protocol="openai-compatible",
        display_name="Misleading id route",
        catalog_source="opencode+api",
        api_matched=True,
        opencode_status="active",
        context_tokens=200_000,
        supports_tools=True,
        supports_json=True,
    )


def identity_of(record: dict) -> tuple:
    rk = record["route_key"]
    return (
        rk["family"],
        rk["serving_provider"],
        rk["execution_cli"],
        rk["wire_protocol"],
    )


def main() -> int:
    print("::: v2-wave1-rp2-identity-lookup-fixture :::")
    failures: list[str] = []

    harness = load_module("scripts/model-capability-assess.py", "_rp2_harness")
    route_trust = load_module("scripts/_lib/route_trust.py", "_rp2_route_trust")

    # Catalog model-id STRINGS that *imply* first-party, all paired with the
    # SAME third-party registry identity. The forged one literally reads as an
    # Anthropic Claude id; identity must still resolve third-party.
    misleading_model_ids = (
        "anthropic/claude-opus-5",   # forged Anthropic-looking string
        "zai-org/GLM-5.1",           # vendor-namespaced; reads first-party-ish
        "GLM-5.1-first-party",       # bare first-party-claiming string
    )

    baseline_record = None
    baseline_identity = None
    for mid in misleading_model_ids:
        candidate = candidate_with_model_id(harness, mid)
        record = harness.candidate_to_w0l3_record(
            candidate,
            captured_at="2026-06-26T00:00:00Z",
            expiry="2026-07-10T00:00:00Z",
        )
        ident = identity_of(record)

        # (a) family is the closed registry enum value, NOT a parse of the id.
        if record["route_key"]["family"] == "glm":
            print(f"  PASS model_id {mid!r} → route_key.family looked-up as 'glm' (not parsed)")
        else:
            print(f"  FAIL model_id {mid!r} → family {record['route_key']['family']!r}, expected 'glm'")
            failures.append(f"family-parsed-from-id:{mid}")

        # model_id is carried opaque, untouched.
        if record["route_key"]["model_id"] == mid:
            print(f"  PASS model_id {mid!r} carried opaque in route_key (no structural parse)")
        else:
            print(f"  FAIL model_id {mid!r} mutated to {record['route_key']['model_id']!r}")
            failures.append(f"model-id-mutated:{mid}")

        # (b) the emitted identity is invariant across misleading id strings.
        if baseline_identity is None:
            baseline_identity = ident
            baseline_record = record
        elif ident == baseline_identity:
            print(f"  PASS emitted route_key identity invariant under misleading id {mid!r}")
        else:
            print(f"  FAIL misleading id {mid!r} changed identity: {ident} != {baseline_identity}")
            failures.append(f"identity-influenced:{mid}")

        # The adapter MUST NOT have leaked a first-party serving_provider.
        if record["route_key"]["serving_provider"] != "neuralwatt":
            print(f"  FAIL serving_provider drifted to {record['route_key']['serving_provider']!r}")
            failures.append(f"serving-provider-drift:{mid}")

    # Trust derivation on the emitted (registry-sourced) identity: third-party.
    rk = baseline_record["route_key"]
    derived = route_trust.derive_route_trust_tier(
        family=rk["family"],
        execution_cli=rk["execution_cli"],
        serving_provider=rk["serving_provider"],
        wire_protocol=rk["wire_protocol"],
        router_substrate="neuralwatt",
    )
    if derived == "self-asserted-router":
        print("  PASS forged-first-party id route still derives self-asserted-router")
    else:
        print(f"  FAIL forged-id route derived {derived!r}, expected self-asserted-router")
        failures.append(f"identity-derived-{derived}")

    if derived not in route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS:
        print("  PASS derived tier is NOT strict-P3 eligible despite forged first-party id")
    else:
        print(f"  FAIL derived tier {derived!r} is strict-P3 eligible — id string promoted trust")
        failures.append("forged-id-promoted-strict-p3")

    # Defense in depth: the harness source must not parse model_id into identity.
    # The adapter reads route_key from candidate_to_route_key (registry fields);
    # confirm the emitted route_key never contains an identity field derived from
    # the id by checking the forged Anthropic token never leaks into family.
    forged_record = harness.candidate_to_w0l3_record(
        candidate_with_model_id(harness, "anthropic/claude-opus-5"),
        captured_at="2026-06-26T00:00:00Z",
        expiry="2026-07-10T00:00:00Z",
    )
    leaked = "anthropic" in json.dumps(
        {k: v for k, v in forged_record["route_key"].items() if k != "model_id"}
    )
    if not leaked:
        print("  PASS 'anthropic' id token does NOT leak into any non-model_id route_key field")
    else:
        print("  FAIL 'anthropic' id token leaked into a route_key identity field")
        failures.append("anthropic-token-leaked")

    if failures:
        print(
            "FAIL v2-wave1-rp2-identity-lookup-fixture:",
            ", ".join(failures),
            file=sys.stderr,
        )
        return 1
    print("PASS v2-wave1-rp2-identity-lookup-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
