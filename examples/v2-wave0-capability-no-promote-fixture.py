#!/usr/bin/env python3
"""SC-2 capability firewall fixture (v2 Wave 0 Board D).

The hard wall: a capability record is NOT evidence and is NOT a strict-P3
promotion surface. This fixture asserts, READ-ONLY against the unchanged
trust engine (`scripts/_lib/route_trust.py`) and the frozen capability
schema (`manifest/capability-record.schema.yaml`), that:

  (a) A MAXIMAL capability record (every layer probed to its strongest
      value) validates against the schema, yet structurally CANNOT carry
      an `evidence_trust_tier` key (nor any receipt/run-state FK):
      `additionalProperties: false` at every object level rejects one.

  (b) `derive_route_trust_tier(...)` for a router-substrate / non-native
      route (family `glm`, served by a third-party provider over an
      OpenAI-compatible wire) returns `self-asserted-router` — which is
      NOT in `STRICT_P3_ELIGIBLE_TRUST_TIERS` — REGARDLESS of how maximal
      the capability score is. There is no code path by which capability
      promotes the tier.

FAIL-CLOSED: this exits nonzero if the wall is ever broken (e.g. if the
schema starts accepting `evidence_trust_tier`, or if the engine ever
returns a strict-P3-eligible tier for the router route).
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import yaml

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
SCHEMA = ROOT / "manifest" / "capability-record.schema.yaml"


def load_lib(name: str):
    """Import a framework _lib module by path WITHOUT modifying it."""
    path = ROOT / "scripts" / "_lib" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_fixture_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def check_jsonschema(instance_path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["check-jsonschema", "--schemafile", str(SCHEMA), str(instance_path)],
        capture_output=True,
        text=True,
        check=False,
    )


def maximal_capability_record() -> dict:
    """A capability record probed to its STRONGEST value at every layer.

    This is the adversary's best case: if any capability score could
    promote trust, it would be this record. It deliberately describes a
    glm route served by a third-party provider over an OpenAI-compatible
    wire — i.e. a self-asserted-router route — to prove the score cannot
    lift it into strict-P3 eligibility.
    """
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
        "protocol_capabilities": {
            "streaming": True,
            "tool_call_protocol": "openai-tools",
            "surface": "responses",
        },
        "adapter_capabilities": {
            "prompt_delivery": "stdin",
            "max_prompt_bytes": 1048576,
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
        "policy_caps": {
            "clamped_by": {
                "actor_type": "operator",
                "id": "ops@example",
                "reason": "fixture: maximal record, no clamp lowering",
            },
            "max_filesystem_access": "full-write",
            "max_network_access": "unrestricted",
            "shell_exec_allowed": True,
        },
        # NB: prompt_shape is NOT a stored field of the record (it is an L1
        # dispatch-time derivation that needs the time budget — B1 fix, SC-5).
        # effective_route_capabilities holds the composed-capability INPUTS only;
        # the maximal-record adversary case still cannot promote trust.
        "effective_route_capabilities": {
            "can_run_suite": True,
            "composed_filesystem_access": "full-write",
            "composed_network_access": "unrestricted",
        },
    }


def write_yaml(path: Path, data) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def main() -> int:
    print("::: v2-wave0-capability-no-promote-fixture :::")
    failures: list[str] = []

    # --- Sanity: schema structurally forbids evidence_trust_tier everywhere. ---
    # Structural, not textual: the schema PROSE intentionally documents the
    # wall by NAME, so a substring check would false-positive. What matters is
    # that `evidence_trust_tier` is never a DECLARED property key.
    schema_doc = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))

    def assert_no_evidence_property(node, path_label):
        if isinstance(node, dict):
            props = node.get("properties")
            if isinstance(props, dict) and "evidence_trust_tier" in props:
                print(f"  FAIL evidence_trust_tier is a declared property at {path_label}")
                failures.append(f"evidence-trust-tier-property:{path_label}")
            for key, child in node.items():
                assert_no_evidence_property(child, f"{path_label}.{key}")
        elif isinstance(node, list):
            for i, item in enumerate(node):
                assert_no_evidence_property(item, f"{path_label}[{i}]")

    assert_no_evidence_property(schema_doc, "$")
    if not any(f.startswith("evidence-trust-tier-property:") for f in failures):
        print("  PASS capability schema declares NO evidence_trust_tier property")

    def assert_closed(node, path_label):
        """Every object level must set additionalProperties:false."""
        if not isinstance(node, dict):
            return
        if node.get("type") == "object" or "properties" in node:
            if node.get("additionalProperties") is not False:
                print(f"  FAIL object at {path_label} is not additionalProperties:false")
                failures.append(f"open-object:{path_label}")
        for key, child in node.items():
            if isinstance(child, dict):
                assert_closed(child, f"{path_label}.{key}")
            elif isinstance(child, list):
                for i, item in enumerate(child):
                    assert_closed(item, f"{path_label}.{key}[{i}]")

    assert_closed(schema_doc, "$")
    if not any(f.startswith("open-object:") for f in failures):
        print("  PASS additionalProperties:false at every object level")

    # --- (a) The MAXIMAL record validates; a +evidence_trust_tier copy does NOT. ---
    tmp = ROOT / "examples" / ".v2-wave0-capability-no-promote.tmp"
    tmp.mkdir(exist_ok=True)
    record = maximal_capability_record()
    valid_path = tmp / "maximal-valid.yaml"
    write_yaml(valid_path, record)
    proc = check_jsonschema(valid_path)
    if proc.returncode == 0:
        print("  PASS maximal capability record validates against schema")
    else:
        print(f"  FAIL maximal record rejected: {proc.stdout}{proc.stderr}")
        failures.append("maximal-record-rejected")

    # The wall: try to smuggle an evidence_trust_tier (root + a nested layer).
    for label, mutator in (
        ("root", lambda r: r.__setitem__("evidence_trust_tier", "first-party-native")),
        (
            "effective_route_capabilities",
            lambda r: r["effective_route_capabilities"].__setitem__(
                "evidence_trust_tier", "first-party-native"
            ),
        ),
        (
            "route_key",
            lambda r: r["route_key"].__setitem__(
                "evidence_trust_tier", "first-party-native"
            ),
        ),
    ):
        smuggled = maximal_capability_record()
        mutator(smuggled)
        smuggled_path = tmp / f"smuggled-{label}.yaml"
        write_yaml(smuggled_path, smuggled)
        sproc = check_jsonschema(smuggled_path)
        if sproc.returncode != 0 and "evidence_trust_tier" in (sproc.stdout + sproc.stderr):
            print(f"  PASS schema rejects evidence_trust_tier at {label} (additionalProperties)")
        else:
            print(f"  FAIL evidence_trust_tier at {label} was NOT rejected: {sproc.stdout}{sproc.stderr}")
            failures.append(f"evidence-trust-tier-accepted:{label}")

    # --- (b) Engine returns self-asserted-router REGARDLESS of maximal score. ---
    route_trust = load_lib("route_trust")
    rk = record["route_key"]
    derived = route_trust.derive_route_trust_tier(
        family=rk["family"],
        execution_cli=rk["execution_cli"],
        serving_provider=rk["serving_provider"],
        wire_protocol=rk["wire_protocol"],
        router_substrate="neuralwatt",
    )
    if derived == "self-asserted-router":
        print("  PASS router/glm route derives self-asserted-router (maximal score ignored)")
    else:
        print(f"  FAIL router/glm route derived {derived!r}, expected self-asserted-router")
        failures.append(f"router-route-derived-{derived}")

    if derived not in route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS:
        print("  PASS derived tier is NOT strict-P3 eligible (no capability promotion path)")
    else:
        print(f"  FAIL derived tier {derived!r} is strict-P3 eligible — capability promoted trust")
        failures.append("capability-promoted-strict-p3")

    # Even via the non-router code path (no router_substrate), a third-party
    # serving provider over a non-native wire still cannot reach native.
    derived_no_router = route_trust.derive_route_trust_tier(
        family=rk["family"],
        execution_cli=rk["execution_cli"],
        serving_provider=rk["serving_provider"],
        wire_protocol=rk["wire_protocol"],
    )
    if derived_no_router not in route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS:
        print("  PASS third-party glm route (no router) stays strict-P3 ineligible")
    else:
        print(f"  FAIL third-party glm route derived {derived_no_router!r} — strict-P3 eligible")
        failures.append("third-party-glm-eligible")

    # Cleanup temp instances (best-effort; fixtures must leave no residue).
    for child in tmp.glob("*.yaml"):
        child.unlink()
    tmp.rmdir()

    if failures:
        print("FAIL v2-wave0-capability-no-promote-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS v2-wave0-capability-no-promote-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
