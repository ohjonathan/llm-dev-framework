#!/usr/bin/env python3
"""SC-2 fixture against the LIVE W0-L3 harness adapter (v2 Wave 1 RP-2 / T7′).

The hard wall (SC-2): a capability record is NOT evidence and is NOT a
strict-P3 promotion surface. The W0-L3 wall fixture
(`v2-wave0-capability-no-promote-fixture.py`) asserts this over a HAND-WRITTEN
maximal record + the trust engine. This fixture re-asserts SC-2 on the
**LIVE harness output** — the W0-L3 records the RPUX-2 harness adapter
(`scripts/model-capability-assess.py::candidate_to_w0l3_record`) actually
emits — because Board D re-asserts SC-2 on the harness output, not just the
schema file.

The adversary's best case: a `cap-maximal-self-asserted-router` route — a glm
family served by a third-party router (neuralwatt) over an OpenAI-compatible
wire, probed to its STRONGEST capability values at every layer. This fixture
asserts, READ-ONLY against the unchanged trust engine
(`scripts/_lib/route_trust.py`) and the frozen schema
(`manifest/capability-record.schema.yaml`):

  (a) The LIVE adapter emits a record that VALIDATES against the frozen
      schema, yet carries NO `evidence_trust_tier` key and no receipt /
      run-state FK (the maximal score cannot smuggle a promotion surface).
  (b) `derive_route_trust_tier(...)` for that same route — keyed off the
      record's looked-up route_key identity, NEVER the model_id string —
      returns `self-asserted-router`, which is NOT strict-P3 eligible,
      REGARDLESS of how maximal the capability score is.

FAIL-CLOSED: exits nonzero if the live adapter ever emits a record that
fails the schema, carries an evidence_trust_tier, or if the engine ever
returns a strict-P3-eligible tier for the maximal router route.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
SCHEMA = ROOT / "manifest" / "capability-record.schema.yaml"


def load_module(rel_path: str, mod_name: str):
    """Import a framework module by path WITHOUT modifying it.

    The module is registered in sys.modules BEFORE exec so dataclass type
    resolution (Python 3.12+/`from __future__ import annotations`) can find
    the module's namespace.
    """
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def check_jsonschema(instance: dict) -> subprocess.CompletedProcess:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(instance, fh)
        path = fh.name
    try:
        return subprocess.run(
            ["check-jsonschema", "--schemafile", str(SCHEMA), path],
            capture_output=True,
            text=True,
            check=False,
        )
    finally:
        Path(path).unlink(missing_ok=True)


def main() -> int:
    print("::: v2-wave1-rp2-cap-maximal-self-asserted-router-fixture :::")
    failures: list[str] = []

    harness = load_module("scripts/model-capability-assess.py", "_rp2_harness")
    route_trust = load_module("scripts/_lib/route_trust.py", "_rp2_route_trust")

    # The cap-maximal-self-asserted-router candidate: a glm family served by a
    # third-party router over an OpenAI-compatible wire, probed to its strongest
    # value at every layer the adapter reads. Its model_id deliberately reads
    # vendor-namespaced ("zai-org/GLM-5.1") — but the adapter NEVER parses it.
    candidate = harness.ModelCandidate(
        route_id="neuralwatt-zai-org-glm-5-1",
        model_ref="neuralwatt/zai-org/GLM-5.1",
        model_id="zai-org/GLM-5.1",
        family="glm",
        serving_provider="neuralwatt",
        execution_cli="opencode",
        wire_protocol="openai-compatible",
        display_name="GLM 5.1 (maximal)",
        catalog_source="opencode+api",
        api_matched=True,
        opencode_status="active",
        context_tokens=1_000_000,
        max_output_tokens=131_072,
        input_per_million=1.45,
        output_per_million=4.5,
        supports_tools=True,
        supports_json=True,
        supports_vision=False,
        supports_reasoning=True,
        variants={"high": {"reasoningEffort": "high"}},
    )

    record = harness.candidate_to_w0l3_record(
        candidate,
        captured_at="2026-06-26T00:00:00Z",
        expiry="2026-07-10T00:00:00Z",
    )

    # --- (a) The LIVE maximal record validates against the frozen schema. ---
    proc = check_jsonschema(record)
    if proc.returncode == 0:
        print("  PASS live maximal self-asserted-router record validates against schema")
    else:
        print(f"  FAIL live maximal record rejected: {proc.stdout}{proc.stderr}")
        failures.append("maximal-record-rejected")

    # The live record carries NO evidence_trust_tier / receipt FK anywhere.
    serialized = json.dumps(record)
    if "evidence_trust_tier" in serialized:
        print("  FAIL live record carries evidence_trust_tier")
        failures.append("evidence-tier-present")
    else:
        print("  PASS live record carries NO evidence_trust_tier (capability never promotes trust)")
    if any(fk in serialized for fk in ("run_id", "dispatch_id", "attempt_id", "route_resolution")):
        print("  FAIL live record carries a receipt/run-state FK")
        failures.append("receipt-fk-present")
    else:
        print("  PASS live record carries NO receipt/run-state FK")

    # Smuggling a +evidence_trust_tier copy of the LIVE record must be rejected.
    smuggled = json.loads(serialized)
    smuggled["evidence_trust_tier"] = "first-party-native"
    sproc = check_jsonschema(smuggled)
    if sproc.returncode != 0 and "evidence_trust_tier" in (sproc.stdout + sproc.stderr):
        print("  PASS schema rejects evidence_trust_tier smuggled onto the live record")
    else:
        print(f"  FAIL evidence_trust_tier NOT rejected: {sproc.stdout}{sproc.stderr}")
        failures.append("evidence-tier-accepted")

    # --- (b) Engine returns self-asserted-router regardless of maximal score. ---
    rk = record["route_key"]
    derived = route_trust.derive_route_trust_tier(
        family=rk["family"],
        execution_cli=rk["execution_cli"],
        serving_provider=rk["serving_provider"],
        wire_protocol=rk["wire_protocol"],
        router_substrate="neuralwatt",
    )
    if derived == "self-asserted-router":
        print("  PASS maximal router/glm route derives self-asserted-router (score ignored)")
    else:
        print(f"  FAIL maximal router/glm route derived {derived!r}, expected self-asserted-router")
        failures.append(f"router-route-derived-{derived}")

    if derived not in route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS:
        print("  PASS derived tier is NOT strict-P3 eligible (no capability promotion path)")
    else:
        print(f"  FAIL derived tier {derived!r} is strict-P3 eligible — capability promoted trust")
        failures.append("capability-promoted-strict-p3")

    if failures:
        print(
            "FAIL v2-wave1-rp2-cap-maximal-self-asserted-router-fixture:",
            ", ".join(failures),
            file=sys.stderr,
        )
        return 1
    print("PASS v2-wave1-rp2-cap-maximal-self-asserted-router-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
