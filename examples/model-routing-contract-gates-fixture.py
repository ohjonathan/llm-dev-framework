#!/usr/bin/env python3
"""Executable fixture for PR #82 S1 model-routing contract gates."""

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


def redacted_endpoint(label="third-party"):
    return {
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": "sha256:" + sha256_text(f"endpoint:{label}"),
        "endpoint_origin_label": label,
    }


def write_yaml(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def copy_lifecycle_fixture(tmp_root, name):
    case_dir = tmp_root / name
    shutil.copytree(ROOT / "examples" / "lifecycle-receipt-fixtures", case_dir)
    return case_dir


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


def build_advisory_attested_case(root, name):
    advisory_route = {
        "serving_provider": "anthropic",
        "wire_protocol": "anthropic-native",
        "evidence_trust_tier": "attested-third-party",
        **redacted_endpoint("anthropic"),
    }
    intent, result = build_dispatch_case(root, name, route=advisory_route)
    intent_doc = yaml.safe_load(intent.read_text(encoding="utf-8"))
    result_doc = yaml.safe_load(result.read_text(encoding="utf-8"))
    dispatch = intent_doc["dispatches"][0]
    advisory = result_doc["results"][0]
    did = dispatch["dispatch_id"]
    superseder_id = f"{did}-superseder"

    case_dir = root / name
    rb = case_dir / "review-board"
    clean_artifact = rb / f"{superseder_id}.md"
    clean_prompt = rb / ".prompts" / f"{superseder_id}.md"
    clean_raw = rb / ".raw" / f"{superseder_id}.raw.txt"
    clean_stderr = rb / ".raw" / f"{superseder_id}.stderr.txt"
    clean_artifact_text = (
        "---\n"
        "phase: B.1\n"
        "role: peer\n"
        "family: claude\n"
        "status: completed\n"
        "evidence_labels_used:\n"
        "  - static-inspection\n"
        "---\n"
        "# S1 fixture superseding verdict\n\n"
        "Static inspection fixture superseder.\n"
    )
    write_text(clean_artifact, clean_artifact_text)
    write_text(clean_prompt, "Review the S1 fixture superseder.\n")
    write_text(clean_raw, clean_artifact_text)
    write_text(clean_stderr, "")

    dispatch.update(
        {
            "advisory_only": True,
            "advisory_reason": "fixture pins non-gating routed evidence behavior",
            "superseded_by_dispatch_id": superseder_id,
            "supersession_mode": "same_family",
        }
    )
    superseding_dispatch = copy.deepcopy(dispatch)
    superseding_dispatch.pop("advisory_only", None)
    superseding_dispatch.pop("advisory_reason", None)
    superseding_dispatch.pop("superseded_by_dispatch_id", None)
    superseding_dispatch.pop("supersession_mode", None)
    superseding_dispatch["dispatch_id"] = superseder_id
    superseding_dispatch["expected_artifact"] = rel(clean_artifact)
    intent_doc["dispatches"].append(superseding_dispatch)

    superseding_result = copy.deepcopy(advisory)
    for key in ("serving_provider", "wire_protocol", "evidence_trust_tier"):
        superseding_result.pop(key, None)
    superseding_result.update(
        {
            "dispatch_id": superseder_id,
            "capture_id": f"{superseder_id}-capture",
            "prompt_path": rel(clean_prompt),
            "prompt_sha256": result_sha(clean_prompt),
            "raw_output_path": rel(clean_raw),
            "raw_output_hash": result_sha(clean_raw),
            "stderr_path": rel(clean_stderr),
            "stderr_hash": ZERO_SHA,
            "artifact_path": rel(clean_artifact),
            "artifact_sha256": result_sha(clean_artifact),
        }
    )
    result_doc["results"].append(superseding_result)

    write_yaml(intent, intent_doc)
    write_yaml(result, result_doc)
    return intent, result


def run_advisory_attested_case(tmp_root, failures):
    intent, result = build_advisory_attested_case(
        tmp_root, "advisory-attested-third-party"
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
        0,
        "family-dispatch advisory attested-third-party remains non-gating",
        failures,
        cwd=ROOT,
    )
    combined = proc.stdout + proc.stderr
    if "PASS advisory" not in combined or "no S1 attestation mechanism" not in combined:
        print("  FAIL advisory attested-third-party diagnostic missing advisory route note")
        failures.append("advisory-attested-third-party-diagnostic")
    else:
        print("  PASS advisory attested-third-party diagnostic")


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
            **redacted_endpoint("neuralwatt"),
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

    attested_receipts = tmp_root / "lifecycle-attested-third-party.yaml"
    doc = yaml.safe_load(strict_receipts.read_text(encoding="utf-8"))
    doc = copy.deepcopy(doc)
    doc["receipts"][0].update(
        {
            "execution_cli": "claude",
            "serving_provider": "anthropic",
            "wire_protocol": "anthropic-native",
            "evidence_trust_tier": "attested-third-party",
            **redacted_endpoint("anthropic"),
        }
    )
    write_yaml(attested_receipts, doc)
    proc = run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(strict_manifest),
            "--mode",
            "strict-p3",
            "--receipt-inventory",
            str(attested_receipts),
            "--skip-dispatch-verification",
        ],
        1,
        "lifecycle attested-third-party strict rejection",
        failures,
        cwd=ROOT,
        env=lifecycle_env(),
    )
    if "no S1 attestation mechanism" not in (proc.stdout + proc.stderr):
        print("  FAIL lifecycle attested-third-party diagnostic missing S1 attestation text")
        failures.append("lifecycle-attested-third-party-diagnostic")
    else:
        print("  PASS lifecycle attested-third-party diagnostic")

    stub_case = copy_lifecycle_fixture(tmp_root, "lifecycle-non-strict-stub-dispatch")
    stub_manifest = stub_case / "manifest-non-strict-stub-dispatch.yaml"
    stub_receipts = stub_case / "receipts-non-strict-stub-dispatch.yaml"
    stub_result = stub_case / "fixture-dispatch-result.yaml"
    blockage = stub_case / "blockage-evidence" / "codex-exec-blocked.txt"
    write_text(blockage, "codex blocked for non-strict route trust fixture.\n")

    manifest_doc = yaml.safe_load(
        (stub_case / "manifest-strict-happy.yaml").read_text(encoding="utf-8")
    )
    manifest_doc["lifecycle_receipt_inventory_path"] = stub_receipts.name
    manifest_doc["p3_exception"] = {
        "name": "provider-limited-review-exception",
        "certification": "warning-only",
        "authorization_ref": "synthetic S1 fixture authorization",
        "strict_p3_gap": "D.5 codex verifier is represented by a mechanical stub.",
        "caveat_text": (
            "Strict P3 is not certified for this fixture; the warning-only "
            "provider-limited-review-exception cannot be marketed as strict closure."
        ),
    }
    manifest_doc["harness_blocked_families"] = [
        {
            "family": "codex",
            "provider": "openai",
            "affected_phases": ["D.5"],
            "affected_role": "verifier",
            "blockage_category": "harness_blocked",
            "blockage_evidence_path": rel(blockage),
            "blockage_evidence_sha256": sha256_file(blockage),
            "first_observed": "2026-06-20T00:00:00Z",
            "retry_policy": "fixture-only",
            "fallback_route": "mechanical stub fixture",
            "re_adjudication_owner": "Jonathan Oh",
        }
    ]
    write_yaml(stub_manifest, manifest_doc)

    stub_doc = yaml.safe_load(
        (stub_case / "receipts-strict-happy.yaml").read_text(encoding="utf-8")
    )
    stub_doc = copy.deepcopy(stub_doc)
    stub_doc["schema_version"] = 2
    for receipt in stub_doc["receipts"]:
        if receipt.get("run_id") != "lifecycle-strict-happy-fixture-D.5-codex-verifier":
            continue
        receipt["strict_p3_candidate"] = False
        receipt["provider_limited_fallback"] = False
        receipt["mechanical_stub"] = True
        receipt["fallback_disclosure"] = {
            "blocked_family_ref": "codex",
            "blocked_evidence_path": rel(blockage),
            "blocked_evidence_sha256": sha256_file(blockage),
            "fallback_route": "mechanical stub fixture; warning-only",
        }
        receipt.update(
            {
                "serving_provider": "neuralwatt",
                "wire_protocol": "openai-compatible",
                "evidence_trust_tier": "self-asserted-router",
                **redacted_endpoint("neuralwatt"),
            }
        )
        break
    write_yaml(stub_receipts, stub_doc)

    result_doc = yaml.safe_load(stub_result.read_text(encoding="utf-8"))
    for entry in result_doc["results"]:
        if entry.get("dispatch_id") != "lifecycle-strict-happy-fixture-D.5-codex-verifier":
            continue
        entry.update(
            {
                "serving_provider": "neuralwatt",
                "wire_protocol": "openai-compatible",
                "evidence_trust_tier": "self-asserted-router",
                **redacted_endpoint("neuralwatt"),
            }
        )
        break
    write_yaml(stub_result, result_doc)

    run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(stub_manifest),
            "--mode",
            "strict-p3",
            "--allow-warn",
            "--skip-dispatch-verification",
        ],
        0,
        "lifecycle non-strict dispatch route metadata does not sink run",
        failures,
        cwd=ROOT,
        env=lifecycle_env(),
    )

    malformed_manifest = stub_case / "manifest-non-strict-malformed-attestation.yaml"
    malformed_receipts = stub_case / "receipts-non-strict-malformed-attestation.yaml"
    malformed_manifest_doc = copy.deepcopy(manifest_doc)
    malformed_manifest_doc["lifecycle_receipt_inventory_path"] = malformed_receipts.name
    malformed_doc = copy.deepcopy(stub_doc)
    for receipt in malformed_doc["receipts"]:
        if receipt.get("run_id") != "lifecycle-strict-happy-fixture-D.5-codex-verifier":
            continue
        receipt.update(
            {
                "evidence_trust_tier": "attested-third-party",
                "route_attestation_profile_id": "unknown-profile",
            }
        )
        break
    write_yaml(malformed_manifest, malformed_manifest_doc)
    write_yaml(malformed_receipts, malformed_doc)
    proc = run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(malformed_manifest),
            "--mode",
            "strict-p3",
            "--allow-warn",
            "--skip-dispatch-verification",
        ],
        1,
        "lifecycle non-strict malformed S6a attestation fails",
        failures,
        cwd=ROOT,
        env=lifecycle_env(),
    )
    if "unknown profile" not in (proc.stdout + proc.stderr):
        print("  FAIL lifecycle malformed S6a diagnostic missing unknown profile")
        failures.append("lifecycle-malformed-s6a-diagnostic")
    else:
        print("  PASS lifecycle malformed S6a diagnostic")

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
                **redacted_endpoint("neuralwatt"),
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
                **redacted_endpoint("neuralwatt"),
            },
            must_contain="not strict-P3 eligible",
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "attested-third-party",
            1,
            route={
                "serving_provider": "anthropic",
                "wire_protocol": "anthropic-native",
                "evidence_trust_tier": "attested-third-party",
                **redacted_endpoint("anthropic"),
            },
            must_contain="no S1 attestation mechanism",
        )
        run_advisory_attested_case(tmp_root, failures)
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
