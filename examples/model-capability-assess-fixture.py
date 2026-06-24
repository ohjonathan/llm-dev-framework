#!/usr/bin/env python3
"""RPUX-2 model capability assessment fixture.

This fixture keeps the capability harness inside the route-planner trust wall:

  * OpenCode/Neuralwatt catalog reconciliation preserves framework families
    from catalog metadata and classifies stale OpenCode-only aliases.
  * Role scoring produces advisory bands but failure classes cap scores.
  * Redacted summaries do not leak Neuralwatt secrets or expose a trust-tier
    promotion surface.
  * High capability scores cannot promote a self-asserted Neuralwatt route to
    strict-P3 eligibility.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
HARNESS = ROOT / "scripts" / "model-capability-assess.py"


def load_harness():
    spec = importlib.util.spec_from_file_location("_fixture_model_capability_assess", HARNESS)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("::: model-capability-assess-fixture :::")
    failures: list[str] = []
    harness = load_harness()

    candidates = harness.reconcile_catalogs(
        harness.FIXTURE_API_CATALOG,
        harness.FIXTURE_OPENCODE_VERBOSE,
    )
    noisy_candidates = harness.reconcile_catalogs(
        harness.FIXTURE_API_CATALOG,
        '{"not": "a model"}\n' + harness.FIXTURE_OPENCODE_VERBOSE,
    )
    by_ref = {c.model_ref: c for c in candidates}
    if len(candidates) == 3:
        print("  PASS reconciles all fixture OpenCode refs")
    else:
        print(f"  FAIL expected 3 candidates, got {len(candidates)}")
        failures.append("candidate-count")
    if len(noisy_candidates) == 3:
        print("  PASS ignores stray non-model JSON in OpenCode verbose output")
    else:
        print(f"  FAIL noisy OpenCode output changed candidate count: {len(noisy_candidates)}")
        failures.append("noisy-opencode-json")

    expected_families = {
        "neuralwatt/glm-5.2": "glm",
        "neuralwatt/qwen3.5-397b-fast": "qwen",
        "neuralwatt/old-local-only": "glm",
    }
    for ref, family in expected_families.items():
        actual = by_ref.get(ref).family if by_ref.get(ref) else None
        if actual == family:
            print(f"  PASS {ref} family={family}")
        else:
            print(f"  FAIL {ref} family expected {family!r}, got {actual!r}")
            failures.append(f"family:{ref}")

    stale = by_ref.get("neuralwatt/old-local-only")
    if stale and stale.catalog_source == "opencode-only" and not stale.api_matched:
        print("  PASS stale OpenCode-only alias is classified")
    else:
        print("  FAIL stale OpenCode-only alias was not classified")
        failures.append("stale-alias")

    reviewer_good = json.dumps(
        {
            "verdict": "usable",
            "findings": [
                "blocker at scripts/example.sh:12 leaks secret evidence; reproduction confirms redaction gap"
            ],
            "citations": ["scripts/example.sh:12", "scripts/example.sh:18"],
            "steps_completed": 3,
            "risks": ["file line verdict discipline required"],
        }
    )
    scored = harness.score_output("reviewer", reviewer_good, "", 0, False, None)
    if scored["score"] >= 65 and scored["band"] in {"usable", "preferred"}:
        print(f"  PASS reviewer scoring produces advisory usable band ({scored['score']})")
    else:
        print(f"  FAIL reviewer scoring too low: {scored}")
        failures.append("score-reviewer")

    failed = harness.score_output("reviewer", reviewer_good, "not found", 1, False, "not-found-404")
    if failed["score"] < 40 and failed["band"] == "avoid":
        print("  PASS failure class caps a high-looking response")
    else:
        print(f"  FAIL failure class did not cap score: {failed}")
        failures.append("score-failure-cap")

    with tempfile.TemporaryDirectory(prefix="model-capability-fixture-") as td:
        tmp = Path(td)
        raw_root = tmp / ".llm-dev" / "capability-runs"
        report_root = tmp / "docs" / "reports" / "model-capability"
        env = dict(os.environ)
        env["NEURALWATT_API_KEY"] = "sk-test-fixture-secret-value"
        env["NEURALWATT_BASE_URL"] = "https://fixture-secret.example/v1"
        proc = subprocess.run(
            [
                sys.executable,
                str(HARNESS),
                "--mode",
                "fixture",
                "--run-id",
                "fixture-run",
                "--repo-root",
                str(ROOT),
                "--raw-root",
                str(raw_root),
                "--report-root",
                str(report_root),
                "--include-primary",
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            print("  PASS fixture CLI run completes")
        else:
            print(f"  FAIL fixture CLI run failed: {proc.stdout}{proc.stderr}")
            failures.append("cli-fixture-run")

        json_path = report_root / "fixture-run.json"
        md_path = report_root / "fixture-run.md"
        snippet_path = raw_root / "fixture-run" / "routes.recommendations.yaml"
        for label, path in (("json", json_path), ("markdown", md_path), ("route-snippet", snippet_path)):
            if path.is_file():
                print(f"  PASS wrote {label} artifact")
            else:
                print(f"  FAIL missing {label} artifact: {path}")
                failures.append(f"missing:{label}")

        if json_path.is_file() and md_path.is_file():
            summary_text = json_path.read_text(encoding="utf-8")
            markdown_text = md_path.read_text(encoding="utf-8")
            combined = summary_text + "\n" + markdown_text
            if "sk-test-fixture-secret-value" not in combined and "fixture-secret.example" not in combined:
                print("  PASS report redacts Neuralwatt secrets/endpoints")
            else:
                print("  FAIL report leaked Neuralwatt secret material")
                failures.append("redaction")
            if "evidence_trust_tier" not in combined:
                print("  PASS report exposes no trust-tier promotion field")
            else:
                print("  FAIL report contains evidence_trust_tier")
                failures.append("trust-tier-field")

            summary = json.loads(summary_text)
            if summary.get("mode") == "fixture" and summary.get("recommendations"):
                print("  PASS summary contains role recommendations")
            else:
                print("  FAIL summary missing recommendations")
                failures.append("recommendations")
            promoted_by_score = [
                row for row in summary.get("trust_wall", [])
                if row.get("strict_p3_eligible_by_score")
            ]
            if not promoted_by_score:
                print("  PASS capability score cannot promote strict-P3 eligibility")
            else:
                print(f"  FAIL capability score promoted routes: {promoted_by_score}")
                failures.append("strict-p3-score-promotion")

        if snippet_path.is_file() and "preferences:" in snippet_path.read_text(encoding="utf-8"):
            print("  PASS generated advisory routes snippet")
        else:
            print("  FAIL advisory routes snippet malformed")
            failures.append("snippet")
        if snippet_path.is_file() and json_path.is_file():
            route_id_family: dict[str, str] = {}
            for rows in summary.get("recommendations", {}).values():
                for row in rows:
                    route_key = row["route_key"]
                    route_id = harness.slugify(f"{route_key['serving_provider']}-{route_key['model_id']}")
                    route_id_family[route_id] = route_key["family"]
            snippet = yaml.safe_load(snippet_path.read_text(encoding="utf-8")) or {}
            bad_routes = []
            for entry in (snippet.get("preferences") or {}).get("role_phase_preferences") or []:
                family = entry.get("family")
                for route_id in entry.get("route_order") or []:
                    if route_id_family.get(route_id) != family:
                        bad_routes.append((family, route_id, route_id_family.get(route_id)))
            if not bad_routes:
                print("  PASS route snippet keeps route_order entries within their family")
            else:
                print(f"  FAIL route snippet mixed families: {bad_routes}")
                failures.append("snippet-family-mix")

    if failures:
        print("FAIL model-capability-assess-fixture:", ", ".join(failures))
        return 1
    print("PASS model-capability-assess-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
