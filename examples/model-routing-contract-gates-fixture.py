#!/usr/bin/env python3
"""Executable fixture for PR #80 S1 model-routing contract gates."""

import copy
import hashlib
import os
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root, run_expect, sha256_file


ROOT = bundle_root(__file__)
MODEL = "claude-3-5-sonnet"
ZERO_SHA = "sha256:" + hashlib.sha256(b"").hexdigest()


def rel(path):
    return str(Path(path).resolve().relative_to(ROOT))


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def result_sha(path):
    return "sha256:" + sha256_file(path)


def write_yaml(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_dispatch_case(root, name, *, route=None, model_restrictions=None):
    case_dir = root / name
    rb = case_dir / "review-board"
    prompts = rb / ".prompts"
    raw = rb / ".raw"
    did = f"s1-{name}"
    artifact = rb / f"{did}.md"
    prompt = prompts / f"{did}.md"
    raw_output = raw / f"{did}.raw.txt"
    stderr = raw / f"{did}.stderr.txt"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"

    artifact_text = (
        "---\n"
        "phase: B.1\n"
        "role: peer\n"
        "family: claude\n"
        "status: completed\n"
        "evidence_labels_used:\n"
        "  - static-inspection\n"
        "---\n"
        "# S1 fixture verdict\n\n"
        "Static inspection fixture artifact.\n"
    )
    prompt_text = "Review the S1 fixture artifact.\n"
    raw_text = artifact_text

    write_text(artifact, artifact_text)
    write_text(prompt, prompt_text)
    write_text(raw_output, raw_text)
    write_text(stderr, "")

    intent_doc = {
        "manifest_version": "1.13.0",
        "authoring_session_family": "claude",
        "meta_orchestrator_family": "codex",
        "deliverable_author_family": "codex",
        "artifact_root": rel(rb),
        "dispatches": [
            {
                "dispatch_id": did,
                "family": "claude",
                "role": "peer",
                "review_mode": "focused-adversarial",
                "expected_provider": "claude",
                "expected_cli": "claude",
                "expected_model": MODEL,
                "expected_artifact": rel(artifact),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
            }
        ],
    }
    if model_restrictions is not None:
        intent_doc["model_restrictions"] = model_restrictions

    result_entry = {
        "dispatch_id": did,
        "capture_id": f"{did}-capture",
        "round": 1,
        "family": "claude",
        "actual_executed_family": "claude",
        "role": "peer",
        "execution_provider": "claude",
        "execution_cli": "claude",
        "resolved_executable": "/usr/local/bin/claude",
        "resolved_executable_realpath": "/usr/local/bin/claude",
        "cli_version": "claude fixture",
        "provider_probe_hash": f"sha256:{sha256_text('claude fixture')}",
        "model_id": MODEL,
        "command_argv_redacted": ["claude", "--model", MODEL, "<prompt>"],
        "prompt_path": rel(prompt),
        "prompt_sha256": result_sha(prompt),
        "stdin_path": None,
        "stdin_sha256": None,
        "exit_code": 0,
        "started_at": "2026-06-20T00:00:00Z",
        "ended_at": "2026-06-20T00:00:01Z",
        "raw_output_path": rel(raw_output),
        "raw_output_hash": result_sha(raw_output),
        "stderr_path": rel(stderr),
        "stderr_hash": ZERO_SHA,
        "artifact_path": rel(artifact),
        "artifact_sha256": result_sha(artifact),
        "evidence_cap": "static-inspection",
        "evidence_labels_used": ["static-inspection"],
        "evidence_cap_violations": 0,
        "status": "completed",
        "dispatch_method": "external-cli",
        "test_mode": True,
    }
    if route:
        result_entry.update(route)

    write_yaml(intent, intent_doc)
    write_yaml(result, {"results": [result_entry]})
    return intent, result


def run_dispatch_case(tmp_root, failures, name, expect_rc, *, route=None, model_restrictions=None, must_contain=None):
    intent, result = build_dispatch_case(
        tmp_root, name, route=route, model_restrictions=model_restrictions
    )
    proc = run_expect(
        [
            "bash",
            "scripts/verify-family-dispatch.sh",
            "--allow-pending",
            "--intent",
            str(intent),
            "--result",
            str(result),
            "--adopter-root",
            str(ROOT),
        ],
        expect_rc,
        f"family-dispatch {name}",
        failures,
        cwd=ROOT,
    )
    if must_contain:
        combined = proc.stdout + proc.stderr
        if must_contain in combined:
            print(f"  PASS {name} diagnostic contains {must_contain!r}")
        else:
            print(f"  FAIL {name} diagnostic missing {must_contain!r}")
            failures.append(f"{name}-diagnostic")


def lifecycle_env():
    env = dict(os.environ)
    env["LLM_DEV_TEST_FIXTURE"] = "1"
    return env


def run_lifecycle_cases(tmp_root, failures):
    fixtures = ROOT / "examples" / "lifecycle-receipt-fixtures"
    strict_manifest = fixtures / "manifest-strict-happy.yaml"
    strict_receipts = fixtures / "receipts-strict-happy.yaml"

    run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(strict_manifest),
            "--mode",
            "strict-p3",
            "--skip-dispatch-verification",
        ],
        0,
        "lifecycle legacy-missing-fields remains strict-capable",
        failures,
        cwd=ROOT,
        env=lifecycle_env(),
    )

    forged_receipts = tmp_root / "lifecycle-forged-self-asserted.yaml"
    doc = yaml.safe_load(strict_receipts.read_text(encoding="utf-8"))
    doc = copy.deepcopy(doc)
    doc["receipts"][0].update(
        {
            "execution_cli": "claude",
            "serving_provider": "neuralwatt",
            "wire_protocol": "openai-compatible",
            "evidence_trust_tier": "self-asserted-router",
        }
    )
    write_yaml(forged_receipts, doc)
    proc = run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(strict_manifest),
            "--mode",
            "strict-p3",
            "--receipt-inventory",
            str(forged_receipts),
            "--skip-dispatch-verification",
        ],
        1,
        "lifecycle self-asserted strict rejection",
        failures,
        cwd=ROOT,
        env=lifecycle_env(),
    )
    if "not strict-P3 eligible" not in (proc.stdout + proc.stderr):
        print("  FAIL lifecycle self-asserted diagnostic missing strict-P3 eligibility text")
        failures.append("lifecycle-self-asserted-diagnostic")
    else:
        print("  PASS lifecycle self-asserted diagnostic")

    run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(fixtures / "manifest-fallback-warning-only.yaml"),
            "--mode",
            "strict-p3",
            "--allow-warn",
            "--skip-dispatch-verification",
        ],
        0,
        "lifecycle provider-limited status preserved",
        failures,
        cwd=ROOT,
        env=lifecycle_env(),
    )

    run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(ROOT / "examples" / "v1_8-fallback-fixtures" / "manifest-v18-operator-judged-clean.yaml"),
            "--mode",
            "provider-limited-fallback",
            "--skip-dispatch-verification",
        ],
        0,
        "lifecycle operator-judged status preserved",
        failures,
        cwd=ROOT,
        env=lifecycle_env(),
    )


def run_glm_alias_checks(failures):
    sys.path.insert(0, str(ROOT / "scripts" / "_lib"))
    import provider_equivalence as pe  # pylint: disable=import-error, import-outside-toplevel

    checks = [
        ("glm5.2", "glm"),
        ("glm52", "glm"),
        ("glm_5_2", "glm"),
    ]
    for family, expected in checks:
        actual = pe.norm_equivalence_class(family)
        if actual == expected:
            print(f"  PASS GLM alias {family!r} collapses to {expected!r}")
        else:
            print(f"  FAIL GLM alias {family!r}: got {actual!r}, wanted {expected!r}")
            failures.append(f"glm-alias-{family}")
    if not pe.same_provider_normalized("glm5.2", "zai"):
        print("  PASS GLM alias does not map to zai")
    else:
        print("  FAIL GLM alias incorrectly maps to zai")
        failures.append("glm-alias-zai")


def main():
    print("::: model-routing-contract-gates-fixture :::")
    failures = []
    with tempfile.TemporaryDirectory(
        prefix=".model-routing-contract-gates-", dir=ROOT / "examples"
    ) as td:
        tmp_root = Path(td)
        run_dispatch_case(
            tmp_root,
            failures,
            "legacy-missing-fields",
            0,
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "native-first-party",
            0,
            route={
                "serving_provider": "anthropic",
                "wire_protocol": "anthropic-native",
                "evidence_trust_tier": "first-party-native",
            },
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "missing-trust-tier",
            1,
            route={
                "serving_provider": "anthropic",
                "wire_protocol": "anthropic-native",
            },
            must_contain="evidence_trust_tier is required",
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "forged-first-party",
            1,
            route={
                "serving_provider": "neuralwatt",
                "wire_protocol": "openai-compatible",
                "evidence_trust_tier": "first-party-native",
            },
            must_contain="overstates verifier-derived route trust",
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "self-asserted-router",
            1,
            route={
                "serving_provider": "neuralwatt",
                "wire_protocol": "openai-compatible",
                "evidence_trust_tier": "self-asserted-router",
            },
            must_contain="not strict-P3 eligible",
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "family-model-restriction",
            0,
            route={
                "serving_provider": "anthropic",
                "wire_protocol": "anthropic-native",
                "evidence_trust_tier": "first-party-native",
            },
            model_restrictions={
                "claude": {"allowed_models": [MODEL], "denied_models": []}
            },
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "serving-provider-restriction-key",
            1,
            route={
                "serving_provider": "anthropic",
                "wire_protocol": "anthropic-native",
                "evidence_trust_tier": "first-party-native",
            },
            model_restrictions={
                "anthropic": {"allowed_models": [MODEL], "denied_models": []}
            },
            must_contain="model_restrictions contains family keys with no matching dispatch",
        )
        run_glm_alias_checks(failures)
        run_lifecycle_cases(tmp_root, failures)

    # Guard against a partially cleaned temporary directory if a platform
    # keeps handles open. This should be a no-op under TemporaryDirectory.
    for leftover in (ROOT / "examples").glob(".model-routing-contract-gates-*"):
        if leftover.is_dir():
            shutil.rmtree(leftover, ignore_errors=True)

    if failures:
        print("FAILURES:", ", ".join(failures))
        return 1
    print("model-routing-contract-gates-fixture: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
