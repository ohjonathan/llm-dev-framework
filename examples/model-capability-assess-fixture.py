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
import shutil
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


def run_harness(args: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HARNESS), *args],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def write_opencode_stub(path: Path, log_path: Path, response_secret: str) -> None:
    path.write_text(
        f"""#!/usr/bin/env python3
import json
import os
import sys

with open({str(log_path)!r}, "a", encoding="utf-8") as fh:
    fh.write(json.dumps({{
        "argv": sys.argv,
        "has_config": bool(os.environ.get("OPENCODE_CONFIG_CONTENT")),
        "config": os.environ.get("OPENCODE_CONFIG_CONTENT", ""),
    }}) + "\\n")
if "--dangerously-skip-permissions" in sys.argv:
    print("unexpected dangerous flag", file=sys.stderr)
    sys.exit(42)
if not os.environ.get("OPENCODE_CONFIG_CONTENT"):
    print("missing OPENCODE_CONFIG_CONTENT", file=sys.stderr)
    sys.exit(43)
answer = {{
    "verdict": "usable",
    "findings": ["blocker file line secret evidence reproduction redaction verdict {response_secret}"],
    "citations": ["fixture.py:1"],
    "steps_completed": 3,
    "risks": ["advisory only"],
}}
print(json.dumps({{"content": json.dumps(answer)}}))
""",
        encoding="utf-8",
    )
    path.chmod(0o755)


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
    mismatch_rows = harness.opencode_models_from_verbose(
        """
neuralwatt/first
neuralwatt/second
neuralwatt/third
{"id":"first","providerID":"neuralwatt","api":{"id":"first"}}
{"id":"orphan","providerID":"neuralwatt","api":{"id":"orphan"}}
"""
    )
    mismatch_refs = [row[0] for row in mismatch_rows]
    if mismatch_refs == ["neuralwatt/first", "neuralwatt/second", "neuralwatt/third"]:
        print("  PASS OpenCode parser preserves unused refs on mismatch")
    else:
        print(f"  FAIL OpenCode parser refs mismatch: {mismatch_refs}")
        failures.append("opencode-ref-mismatch")
    mismatch_warnings = [
        warning
        for _ref, obj in mismatch_rows
        for warning in (obj.get("_catalog_warnings") or [])
    ]
    if "opencode-ref-object-id-mismatch" in mismatch_warnings and "opencode-ref-without-model-object" in mismatch_warnings:
        print("  PASS OpenCode parser surfaces mismatch/unmatched warnings")
    else:
        print(f"  FAIL OpenCode parser warnings missing: {mismatch_warnings}")
        failures.append("opencode-ref-warnings")
    missing_family = harness.reconcile_catalogs(
        harness.FIXTURE_API_CATALOG,
        """
neuralwatt/glm-5.2
{"id":"glm-5.2","providerID":"neuralwatt","api":{"id":"glm-5.2"},"status":"active"}
""",
    )
    if missing_family and missing_family[0].family == "glm":
        print("  PASS API provider metadata fills missing OpenCode family")
    else:
        got = missing_family[0].family if missing_family else None
        print(f"  FAIL missing family fallback expected glm, got {got!r}")
        failures.append("family-provider-fallback")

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
    prompted_answer = harness.score_output(
        "reviewer",
        harness.prompt_for_role("reviewer") + "\n" + reviewer_good,
        "",
        0,
        False,
        None,
    )
    if prompted_answer["score"] >= 65 and prompted_answer["band"] in {"usable", "preferred"} and not prompted_answer["prompt_echo"]:
        print("  PASS prompt plus valid JSON answer is not capped as echo")
    else:
        print(f"  FAIL prompt plus valid JSON was mis-scored: {prompted_answer}")
        failures.append("score-prompt-plus-answer")

    failed = harness.score_output("reviewer", reviewer_good, "not found", 1, False, "not-found-404")
    if failed["score"] < 40 and failed["band"] == "avoid":
        print("  PASS failure class caps a high-looking response")
    else:
        print(f"  FAIL failure class did not cap score: {failed}")
        failures.append("score-failure-cap")
    echoed = harness.score_output(
        "reviewer",
        harness.prompt_for_role("reviewer"),
        "",
        0,
        False,
        None,
    )
    if echoed["band"] == "avoid" and echoed["prompt_echo"]:
        print("  PASS prompt echo is capped to avoid")
    else:
        print(f"  FAIL prompt echo was not capped: {echoed}")
        failures.append("score-prompt-echo")
    parsed_stray = harness.parse_json_answer('noise {"findings":["partial"]}\n' + reviewer_good)
    if parsed_stray and parsed_stray.get("verdict") == "usable" and parsed_stray.get("steps_completed") == 3:
        print("  PASS JSON parser selects complete answer over stray fragment")
    else:
        print(f"  FAIL JSON parser selected wrong object: {parsed_stray}")
        failures.append("json-stray-fragment")
    parsed_single_key = harness.parse_json_answer('{"findings":["partial"]}')
    if parsed_single_key is None:
        print("  PASS single-key JSON fragment is not accepted as answer")
    else:
        print(f"  FAIL single-key JSON fragment was accepted: {parsed_single_key}")
        failures.append("json-single-key")
    malformed = harness.score_output("reviewer", '{"verdict": "usable"', "", 0, False, None)
    if not malformed["json_shaped"]:
        print("  PASS malformed JSON is not accepted as shaped output")
    else:
        print(f"  FAIL malformed JSON parsed as shaped: {malformed}")
        failures.append("score-malformed-json")
    agy_answer = json.dumps(
        {
            "verdict": "usable",
            "findings": ["Seeded content mentions permission denied and HTTP 429 as review facts."],
            "citations": ["fixture.md:1"],
            "steps_completed": 3,
            "risks": ["advisory baseline comparison only"],
        }
    )
    if harness.agy_failure_from_output(agy_answer, "") is None:
        print("  PASS AGY substantive stdout is not classified as auth/rate failure")
    else:
        print("  FAIL AGY substantive stdout false-positive failure")
        failures.append("agy-stdout-false-positive")
    if harness.agy_failure_from_output("permission denied", "") == "auth-or-sandbox-or-interactive":
        print("  PASS AGY non-substantive stdout auth failure is classified")
    else:
        print("  FAIL AGY non-substantive stdout auth failure was missed")
        failures.append("agy-stdout-auth")
    if harness.agy_failure_from_output(agy_answer, "HTTP 429 rate limit exceeded") == "rate-limit-429":
        print("  PASS AGY stderr rate-limit failure is classified")
    else:
        print("  FAIL AGY stderr rate-limit failure was missed")
        failures.append("agy-stderr-rate")
    word_steps = harness.score_output(
        "advisor",
        "One: recommend advisory tradeoff cost latency.\nTwo: risk confidence next.\nThree: final.",
        "",
        0,
        False,
        None,
    )
    if word_steps["steps_completed"] == 3:
        print("  PASS word-numbered steps count toward endurance")
    else:
        print(f"  FAIL word-numbered steps not counted: {word_steps}")
        failures.append("score-word-steps")
    empty_baseline_md = harness.report_markdown(
        {
            "run_id": "empty-baseline",
            "generated_at": "2026-06-24T00:00:00Z",
            "harness_version": "fixture",
            "mode": "inventory",
            "catalog_snapshot_sha256": "sha256:test",
            "recommendations": {role: [] for role in harness.DEFAULT_ROLES},
            "baseline_comparisons": {role: [] for role in harness.DEFAULT_ROLES},
            "availability": [],
            "probes": [],
        }
    )
    if "Primary-Family Comparisons" not in empty_baseline_md:
        print("  PASS empty baseline markdown section is suppressed")
    else:
        print("  FAIL empty baseline markdown section was rendered")
        failures.append("markdown-empty-baseline")

    with tempfile.TemporaryDirectory(prefix="model-capability-fixture-") as td:
        tmp = Path(td)
        raw_root = tmp / ".llm-dev" / "capability-runs"
        report_root = tmp / "docs" / "reports" / "model-capability"
        env = dict(os.environ)
        env["NEURALWATT_API_KEY"] = "sk-test-fixture-secret-value"
        env["NEURALWATT_BASE_URL"] = "https://fixture-secret.example/v1"
        proc = run_harness(
            [
                "--mode",
                "fixture",
                "--run-id",
                "fixture-run",
                "--repo-root",
                str(ROOT),
                "--framework-root",
                str(ROOT),
                "--raw-root",
                str(raw_root),
                "--report-root",
                str(report_root),
                "--include-primary",
            ],
            env=env,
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
            if summary.get("baseline_comparisons"):
                print("  PASS primary baselines are reported as comparisons")
            else:
                print("  FAIL primary baseline comparisons missing")
                failures.append("baseline-comparisons")
            if "Primary-Family Comparisons" in markdown_text:
                print("  PASS primary baseline markdown section is rendered when populated")
            else:
                print("  FAIL primary baseline markdown section missing when populated")
                failures.append("markdown-populated-baseline")
            if summary.get("recommendation_truncation") and summary.get("baseline_truncation"):
                print("  PASS recommendation/baseline truncation metadata is present")
            else:
                print("  FAIL truncation metadata missing")
                failures.append("truncation-metadata")
            baseline_in_recommendations = [
                row
                for rows in summary.get("recommendations", {}).values()
                for row in rows
                if row.get("baseline")
                or row.get("route_key", {}).get("family") in {"claude", "gpt", "gemini"}
            ]
            if not baseline_in_recommendations:
                print("  PASS primary baselines are excluded from route recommendations")
            else:
                print(f"  FAIL baselines leaked into recommendations: {baseline_in_recommendations}")
                failures.append("baseline-recommendations")
            if all(
                "stdout_preview_redacted" not in probe.get("raw", {})
                and "stderr_preview_redacted" not in probe.get("raw", {})
                and "answer_preview" not in probe.get("score", {})
                for probe in summary.get("probes", [])
            ):
                print("  PASS tracked summary contains no model-output previews")
            else:
                print("  FAIL tracked summary contains model-output previews")
                failures.append("tracked-output-preview")
            promoted_by_score = [
                row for row in summary.get("trust_wall", [])
                if row.get("strict_p3_eligible_by_score")
            ]
            if not promoted_by_score:
                print("  PASS capability score cannot promote strict-P3 eligibility")
            else:
                print(f"  FAIL capability score promoted routes: {promoted_by_score}")
                failures.append("strict-p3-score-promotion")
            promoted_by_policy = [
                row for row in summary.get("trust_wall", [])
                if row.get("strict_p3_eligible_by_route_policy")
            ]
            if not promoted_by_policy:
                print("  PASS Neuralwatt capability routes stay strict-P3 ineligible by route policy")
            else:
                print(f"  FAIL route policy promoted routes: {promoted_by_policy}")
                failures.append("strict-p3-policy-promotion")

        if snippet_path.is_file() and "preferences:" in snippet_path.read_text(encoding="utf-8"):
            print("  PASS generated advisory routes snippet")
        else:
            print("  FAIL advisory routes snippet malformed")
            failures.append("snippet")
        if snippet_path.is_file() and json_path.is_file():
            snippet_text = snippet_path.read_text(encoding="utf-8")
            if "anthropic-auto" not in snippet_text and "openai-auto" not in snippet_text and "google-auto" not in snippet_text:
                print("  PASS primary baseline route ids are absent from route snippet")
            else:
                print("  FAIL primary baseline route ids leaked into route snippet")
                failures.append("baseline-snippet")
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

    with tempfile.TemporaryDirectory(prefix="model-capability-live-fixture-") as td:
        tmp = Path(td)
        bin_dir = tmp / "bin"
        bin_dir.mkdir()
        stub_log = tmp / "opencode-log.jsonl"
        write_opencode_stub(bin_dir / "opencode", stub_log, "leaked_db_password_qwerty99")
        api_path = tmp / "api.json"
        opencode_path = tmp / "opencode.txt"
        api_path.write_text(json.dumps(harness.FIXTURE_API_CATALOG), encoding="utf-8")
        opencode_path.write_text(harness.FIXTURE_OPENCODE_VERBOSE, encoding="utf-8")
        raw_root = tmp / "raw"
        report_root = tmp / "report"
        env = dict(os.environ)
        env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
        env["NEURALWATT_API_KEY"] = "sk-test-fixture-secret-value"
        env["NEURALWATT_BASE_URL"] = "https://fixture-secret.example/v1"
        proc = run_harness(
            [
                "--mode",
                "live",
                "--run-id",
                "live-stub",
                "--repo-root",
                str(ROOT),
                "--framework-root",
                str(ROOT),
                "--raw-root",
                str(raw_root),
                "--report-root",
                str(report_root),
                "--api-catalog-json",
                str(api_path),
                "--opencode-catalog",
                str(opencode_path),
                "--models",
                "neuralwatt/glm-5.2",
                "--roles",
                "reviewer",
                "--timeout-seconds",
                "5",
            ],
            env=env,
        )
        if proc.returncode == 0:
            print("  PASS stubbed live OpenCode run completes")
        else:
            print(f"  FAIL stubbed live OpenCode run failed: {proc.stdout}{proc.stderr}")
            failures.append("live-stub-run")
        log_rows = [
            json.loads(line)
            for line in stub_log.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ] if stub_log.exists() else []
        if log_rows and all("--dangerously-skip-permissions" not in row["argv"] for row in log_rows):
            print("  PASS live OpenCode argv uses canonical permission shape")
        else:
            print(f"  FAIL live OpenCode argv used forbidden flag: {log_rows}")
            failures.append("live-opencode-argv")
        if log_rows and all(row["has_config"] for row in log_rows) and "OPENCODE_CONFIG_CONTENT" not in proc.stdout:
            print("  PASS live OpenCode receives inline config without printing it")
        else:
            print(f"  FAIL live OpenCode config missing/leaked: {log_rows} stdout={proc.stdout!r}")
            failures.append("live-opencode-config")
        live_json = report_root / "live-stub.json"
        live_md = report_root / "live-stub.md"
        if live_json.is_file() and live_md.is_file():
            public_text = live_json.read_text(encoding="utf-8") + "\n" + live_md.read_text(encoding="utf-8")
            if "leaked_db_password_qwerty99" not in public_text:
                print("  PASS arbitrary model-output secret stays out of tracked reports")
            else:
                print("  FAIL arbitrary model-output secret leaked into tracked reports")
                failures.append("tracked-model-secret")
            live_summary = json.loads(live_json.read_text(encoding="utf-8"))
            live_statuses = [row.get("live_probe_status") for row in live_summary.get("availability", [])]
            live_problems = [problem for row in live_summary.get("availability", []) for problem in row.get("problems", [])]
            if "ok" in live_statuses and "live-probe-ok" not in live_problems:
                print("  PASS live availability success uses live_probe_status, not problems")
            else:
                print(f"  FAIL live availability status malformed: {live_statuses} problems={live_problems}")
                failures.append("live-availability-status")
            if not live_summary.get("recommendations", {}).get("advisor"):
                print("  PASS availability probe is excluded from advisor recommendations")
            else:
                print("  FAIL availability probe created advisor recommendations")
                failures.append("availability-recommendation")
        else:
            print("  FAIL live stub reports missing")
            failures.append("live-stub-reports")
        (bin_dir / "opencode").write_text(
            "#!/usr/bin/env python3\nimport sys\nprint('unknown model', file=sys.stderr)\nsys.exit(1)\n",
            encoding="utf-8",
        )
        (bin_dir / "opencode").chmod(0o755)
        fail_report_root = tmp / "fail-report"
        proc = run_harness(
            [
                "--mode",
                "live",
                "--run-id",
                "live-fail",
                "--repo-root",
                str(ROOT),
                "--framework-root",
                str(ROOT),
                "--raw-root",
                str(tmp / "fail-raw"),
                "--report-root",
                str(fail_report_root),
                "--api-catalog-json",
                str(api_path),
                "--opencode-catalog",
                str(opencode_path),
                "--models",
                "neuralwatt/glm-5.2",
                "--roles",
                "reviewer",
                "--timeout-seconds",
                "5",
            ],
            env=env,
        )
        fail_json = fail_report_root / "live-fail.json"
        if proc.returncode != 0 and fail_json.is_file():
            failed_summary = json.loads(fail_json.read_text(encoding="utf-8"))
            statuses = [row.get("status") for row in failed_summary.get("availability", [])]
            if "probe-failed" in statuses:
                print("  PASS all-failed live run exits nonzero with classified report")
            else:
                print(f"  FAIL all-failed live report missing probe-failed status: {statuses}")
                failures.append("live-fail-status")
        else:
            print(f"  FAIL all-failed live run did not fail closed with report: rc={proc.returncode}")
            failures.append("live-fail-report")

    with tempfile.TemporaryDirectory(prefix="model-capability-adopter-fixture-") as td:
        tmp = Path(td)
        adopter = tmp / "adopter"
        adopter_scripts = adopter / "scripts"
        adopter_config = adopter / ".llm-dev" / "config.yaml"
        adopter_scripts.mkdir(parents=True)
        adopter_config.parent.mkdir(parents=True)
        shutil.copy(ROOT / "scripts" / "llm-dev", adopter_scripts / "llm-dev")
        (adopter_scripts / "llm-dev").chmod(0o755)
        adopter_config.write_text(
            f"framework_path: {ROOT}\nframework_ref: fixture\n",
            encoding="utf-8",
        )
        proc = subprocess.run(
            [
                str(adopter_scripts / "llm-dev"),
                "capability",
                "assess",
                "--mode",
                "fixture",
                "--run-id",
                "adopter-wrapper",
                "--raw-root",
                str(tmp / "raw"),
                "--report-root",
                str(tmp / "report"),
            ],
            cwd=adopter,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            print("  PASS adopter wrapper resolves framework-root libraries")
        else:
            print(f"  FAIL adopter wrapper failed: {proc.stdout}{proc.stderr}")
            failures.append("adopter-wrapper")

    with tempfile.TemporaryDirectory(prefix="model-capability-negative-fixture-") as td:
        tmp = Path(td)
        proc = run_harness(
            [
                "--mode",
                "fixture",
                "--repo-root",
                str(ROOT),
                "--framework-root",
                str(ROOT),
                "--raw-root",
                str(tmp / "raw"),
                "--report-root",
                str(tmp / "report"),
                "--models",
                "neuralwatt/missing-model",
            ],
        )
        if proc.returncode != 0 and "matched no" in (proc.stdout + proc.stderr):
            print("  PASS unmatched --models selection fails closed")
        else:
            print(f"  FAIL unmatched --models did not fail closed: rc={proc.returncode} {proc.stdout}{proc.stderr}")
            failures.append("models-empty")
        bad_api_catalog = tmp / "bad-api-catalog.json"
        bad_api_catalog.write_text('{"data": [', encoding="utf-8")
        proc = run_harness(
            [
                "--mode",
                "inventory",
                "--repo-root",
                str(ROOT),
                "--framework-root",
                str(ROOT),
                "--raw-root",
                str(tmp / "raw-bad-api"),
                "--report-root",
                str(tmp / "report-bad-api"),
                "--api-catalog-json",
                str(bad_api_catalog),
            ],
        )
        combined = proc.stdout + proc.stderr
        if proc.returncode != 0 and "invalid JSON in --api-catalog-json" in combined and "Traceback" not in combined:
            print("  PASS malformed --api-catalog-json fails cleanly")
        else:
            print(f"  FAIL malformed --api-catalog-json diagnostic: rc={proc.returncode} {combined}")
            failures.append("bad-api-catalog")

    if failures:
        print("FAIL model-capability-assess-fixture:", ", ".join(failures))
        return 1
    print("PASS model-capability-assess-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
