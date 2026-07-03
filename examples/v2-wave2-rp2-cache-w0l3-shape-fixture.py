#!/usr/bin/env python3
"""W0-L3 closed-shape gate fixture (v2 Wave 2 / RP-2 — RP2-B1-CX-01).

codex B.1 adversarial found that the durable cache ran the SC-2 tier/secret
firewall but did NOT enforce the full frozen W0-L3 record shape at the
persistence boundary — so a body carrying a run-state-FK-shaped field
(route_resolution_sha256 / run_id / dispatch_id / attempt_id /
route_resolution_id) or any other unknown property could be durably stored,
breaching the W0-L3 §3 hard wall. This fixture pins the fix:

  (1) a valid frozen W0-L3 body writes OK;
  (2) each L1 run-state FK-shaped field at the root is REJECTED fail-closed;
  (3) an unknown property at EVERY object level (root, route_key,
      model_capabilities, effective_route_capabilities, policy_caps.clamped_by)
      is REJECTED;
  (4) a missing required root field and a bad family enum are REJECTED;
  (5) MIRROR-DRIFT GUARD: the module's stdlib allowed-property maps still equal
      the FROZEN schema's declared properties (the schema is byte-unchanged), so
      the additionalProperties:false mirror cannot silently diverge.

FAIL-CLOSED: exits nonzero if any non-W0-L3 body is accepted or the mirror drifts.
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib"
SCHEMA = ROOT / "manifest" / "capability-record.schema.yaml"


def load_lib(name: str):
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    path = LIB / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_fixture_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def valid_record() -> dict:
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
        "effective_route_capabilities": {"can_run_suite": True},
    }


def main() -> int:
    print("::: v2-wave2-rp2-cache-w0l3-shape-fixture :::")
    cc = load_lib("capability_cache")
    failures: list[str] = []

    cache_dir = Path(tempfile.mkdtemp(prefix="v2-wave2-rp2-cache-shape."))
    cache = cc.CapabilityCache(str(cache_dir))

    # (1) A valid frozen W0-L3 body writes OK.
    try:
        cache.write(valid_record())
        print("  PASS a valid W0-L3 body is accepted")
    except cc.CapabilityCacheError as e:
        print(f"  FAIL a valid W0-L3 body was rejected: {e}")
        failures.append("valid-rejected")

    def assert_rejected(mutate, label):
        rec = valid_record()
        mutate(rec)
        try:
            cache.write(rec)
            print(f"  FAIL non-W0-L3 body accepted: {label}")
            failures.append(f"accepted:{label}")
        except cc.W0L3ShapeViolation:
            print(f"  PASS rejected: {label}")
        except cc.CapabilityCacheError as e:
            # Any fail-closed rejection is acceptable, but W0L3ShapeViolation is
            # the precise class for these.
            print(f"  PASS rejected (fail-closed): {label} [{type(e).__name__}]")

    # (2) L1 run-state FK-shaped fields at the root are forbidden (W0-L3 §3).
    for fk in ("route_resolution_sha256", "run_id", "dispatch_id",
               "attempt_id", "route_resolution_id"):
        assert_rejected(
            lambda r, fk=fk: r.__setitem__(fk, "sha256:" + "0" * 64),
            f"root FK field {fk!r}")

    # (3) Unknown property at every object level.
    assert_rejected(lambda r: r.__setitem__("bogus_root", 1), "unknown root prop")
    assert_rejected(lambda r: r["route_key"].__setitem__("provider_guess", "x"),
                    "unknown route_key prop")
    assert_rejected(lambda r: r.__setitem__("model_capabilities", {"x": 1}),
                    "unknown model_capabilities prop")
    assert_rejected(
        lambda r: r["effective_route_capabilities"].__setitem__("evil", True),
        "unknown effective_route_capabilities prop")
    assert_rejected(
        lambda r: r.__setitem__("policy_caps", {"clamped_by": {
            "actor_type": "operator", "id": "x", "reason": "y", "extra": 1}}),
        "unknown policy_caps.clamped_by prop")

    # (4) Missing required root field + bad family enum.
    assert_rejected(lambda r: r.pop("expiry"), "missing required 'expiry'")
    assert_rejected(lambda r: r["route_key"].__setitem__("family", "mistral"),
                    "family not in frozen enum")

    # (5) MIRROR-DRIFT GUARD — the module maps equal the frozen schema's declared
    # properties. The schema is byte-unchanged (cardinality assertion), so any
    # divergence here is a bug in the stdlib mirror, not the contract.
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    root_props = set(schema["properties"].keys())
    if root_props == set(cc._W0L3_ROOT_PROPS):
        print("  PASS mirror root props == frozen schema root props")
    else:
        print(f"  FAIL mirror root drift: schema={sorted(root_props)} "
              f"mirror={sorted(cc._W0L3_ROOT_PROPS)}")
        failures.append("mirror-root-drift")

    # route_key is a $ref into definitions; the rest are inline objects.
    rk_props = set(schema["definitions"]["route_key"]["properties"].keys())
    if rk_props != set(cc._W0L3_OBJECT_PROPS["route_key"]):
        print(f"  FAIL mirror route_key drift: schema={sorted(rk_props)}")
        failures.append("mirror-route_key-drift")
    else:
        print("  PASS mirror route_key props == frozen schema")

    for obj in ("model_capabilities", "protocol_capabilities",
                "adapter_capabilities", "runner_capabilities",
                "sandbox_capabilities", "policy_caps",
                "effective_route_capabilities"):
        schema_props = set(schema["properties"][obj].get("properties", {}).keys())
        if schema_props != set(cc._W0L3_OBJECT_PROPS[obj]):
            print(f"  FAIL mirror {obj} drift: schema={sorted(schema_props)} "
                  f"mirror={sorted(cc._W0L3_OBJECT_PROPS[obj])}")
            failures.append(f"mirror-{obj}-drift")
    if not any(f.startswith("mirror-") and f != "mirror-root-drift"
               for f in failures):
        print("  PASS mirror nested-object props == frozen schema (all levels)")

    # Cleanup (best-effort; leave no residue).
    for child in cache_dir.iterdir():
        child.unlink()
    cache_dir.rmdir()

    if failures:
        print("FAIL v2-wave2-rp2-cache-w0l3-shape-fixture:",
              ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave2-rp2-cache-w0l3-shape-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
