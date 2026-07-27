#!/usr/bin/env python3
"""Executable fixture for S6a strict-P3 route attestation."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root, reset_fixture_cb_ledger, run_expect, sha256_file


ROOT = bundle_root(__file__)
MODEL = "glm-5.2"
PROFILE_ID = "neuralwatt-opencode-glm-5-2-v1"
LIVE_PROBE_PRODUCER = "dispatch-family-review.sh"
ZERO_SHA = "sha256:" + hashlib.sha256(b"").hexdigest()


def rel(path: Path) -> str:
    return str(Path(path).resolve().relative_to(ROOT))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def result_sha(path: Path) -> str:
    return "sha256:" + sha256_file(path)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_executable(path: Path, text: str) -> None:
    write_text(path, text)
    path.chmod(0o755)


def write_yaml(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def verdict_text(title: str, *, family: str = "glm", leak: str = "") -> str:
    body = (
        "---\n"
        "phase: B.1\n"
        "role: peer\n"
        f"family: {family}\n"
        "deliverable_id: s6a-route-attestation\n"
        "status: completed\n"
        "evidence_labels_used:\n"
        "  - static-inspection\n"
        "---\n\n"
        f"# {title}\n\n"
        "## Verdict\n\n"
        "Approve\n\n"
        "Static S6a attestation fixture artifact.\n"
    )
    if leak:
        body += "\n" + leak + "\n"
    return body


def endpoint(label: str = "neuralwatt") -> dict:
    return {
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": "sha256:" + sha256_text(f"endpoint:{label}"),
        "endpoint_origin_label": label,
    }


def route_fields(*, trust: str, profile: bool = True, artifact_source: str = "worker_file") -> dict:
    data = {
        "opencode_model_ref": f"neuralwatt/{MODEL}",
        "opencode_provider_id": "neuralwatt",
        "opencode_base_url_env": "NEURALWATT_BASE_URL",
        "opencode_api_key_env": "NEURALWATT_API_KEY",
        "serving_provider": "neuralwatt",
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": trust,
        "command_env_redacted": {
            "OPENCODE_CONFIG_CONTENT": "<redacted>",
            "NEURALWATT_BASE_URL": "<redacted:env>",
            "NEURALWATT_API_KEY": "<redacted:env>",
        },
        "provider_config_redacted": {
            "provider_id": "neuralwatt",
            "model_ref": f"neuralwatt/{MODEL}",
            "npm": "@ai-sdk/openai-compatible",
            "options": {
                "baseURL": "<redacted>",
                "baseURL_env": "NEURALWATT_BASE_URL",
                "apiKey": "<redacted:env>",
                "apiKey_env": "NEURALWATT_API_KEY",
            },
        },
    }
    data.update(endpoint("neuralwatt"))
    if artifact_source != "worker_file":
        data["artifact_source"] = artifact_source
    if profile:
        data["route_attestation_profile_id"] = PROFILE_ID
    return data


def live_probe_payload(row: dict) -> dict:
    return {
        "schema_version": 1,
        "producer": LIVE_PROBE_PRODUCER,
        "status": "passed",
        "profile_id": row.get("route_attestation_profile_id", ""),
        "family": row.get("family", ""),
        "model_id": row.get("model_id", ""),
        "artifact_source": row.get("artifact_source") or "worker_file",
        "captured_at": row.get("ended_at", ""),
        "prompt_sha256": row.get("prompt_sha256", ""),
        "artifact_sha256": row.get("artifact_sha256", ""),
    }


def attach_live_probe(row: dict, sidecar: Path) -> None:
    payload = live_probe_payload(row)
    write_yaml(sidecar, payload)
    row["route_attestation_evidence"] = {
        "live_probe": {
            **payload,
            "evidence_artifact_path": rel(sidecar),
            "evidence_artifact_sha256": result_sha(sidecar),
        }
    }


def attach_inline_self_copy(row: dict) -> None:
    row["route_attestation_evidence"] = {
        "live_probe": {
            "status": "passed",
            "profile_id": row.get("route_attestation_profile_id", ""),
            "family": row.get("family", ""),
            "model_id": row.get("model_id", ""),
            "artifact_source": row.get("artifact_source") or "worker_file",
            "captured_at": row.get("ended_at", ""),
            "prompt_sha256": row.get("prompt_sha256", ""),
            "artifact_sha256": row.get("artifact_sha256", ""),
        }
    }


def build_case(
    root: Path,
    name: str,
    *,
    family: str = "glm",
    expected_provider: str = "glm",
    expected_cli: str = "opencode",
    expected_model: str = MODEL,
    trust: str = "attested-third-party",
    advisory: bool = False,
    profile: bool = True,
    artifact_source: str = "worker_file",
    result_family: str | None = None,
    execution_provider: str | None = None,
    execution_cli: str | None = None,
    mutate_intent=None,
    mutate_result=None,
    artifact_leak: str = "",
    raw_leak: str = "",
    stderr_leak: str = "",
) -> tuple[Path, Path]:
    case_dir = root / name
    rb = case_dir / "review-board"
    prompts = rb / ".prompts"
    raw = rb / ".raw"
    did = f"s6a-{name}"
    artifact = rb / f"{did}.md"
    prompt = prompts / f"{did}.md"
    raw_output = raw / f"{did}.raw.txt"
    stderr = raw / f"{did}.stderr.txt"
    sidecar = rb / ".route-attestation" / f"{did}.live-probe.yaml"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"

    artifact_family = result_family or family
    artifact_text = verdict_text("S6a attestation fixture verdict", family=artifact_family, leak=artifact_leak)
    write_text(artifact, artifact_text)
    write_text(prompt, "Review the S6a route attestation fixture.\n")
    write_text(raw_output, artifact_text + raw_leak)
    write_text(stderr, stderr_leak)

    dispatch = {
        "dispatch_id": did,
        "family": family,
        "role": "peer",
        "review_mode": "focused-adversarial",
        "expected_provider": expected_provider,
        "expected_cli": expected_cli,
        "expected_model": expected_model,
        "expected_artifact": rel(artifact),
        "evidence_cap": "static-inspection",
        "dispatch_method": "external-cli",
        "serving_provider": "neuralwatt",
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": trust,
        "opencode_provider_id": "neuralwatt",
        "opencode_model_ref": f"neuralwatt/{MODEL}",
        "opencode_base_url_env": "NEURALWATT_BASE_URL",
        "opencode_api_key_env": "NEURALWATT_API_KEY",
        "endpoint_origin_label": "neuralwatt",
    }
    if advisory:
        dispatch.update(
            {
                "advisory_only": True,
                "advisory_mode": "route",
                "advisory_reason": "fixture pins generic OpenCode route as advisory",
            }
        )
    if profile:
        dispatch["route_attestation_profile_id"] = PROFILE_ID
    if mutate_intent:
        mutate_intent(dispatch)

    result_entry = {
        "dispatch_id": did,
        "capture_id": f"{did}-capture",
        "round": 1,
        "family": result_family or family,
        "actual_executed_family": result_family or family,
        "role": "peer",
        "execution_provider": execution_provider or expected_provider,
        "execution_cli": execution_cli or expected_cli,
        "resolved_executable": "/usr/local/bin/opencode",
        "resolved_executable_realpath": "/usr/local/bin/opencode",
        "cli_version": "opencode fixture",
        "provider_probe_hash": "sha256:" + sha256_text("opencode fixture"),
        "model_id": expected_model,
        "resolved_model": expected_model,
        "model_probe_command": "(fixture) S6a named profile logical GLM model id",
        "model_candidate_list": [expected_model],
        "model_selection_rule": "named-route-attestation-profile",
        "model_selection_rule_version": "s6a-v1",
        "command_argv_redacted": [
            "opencode",
            "run",
            "--model",
            f"neuralwatt/{expected_model}",
            "--dir",
            "<repo-root>",
            "<prompt-body-redacted>",
        ],
        "prompt_path": rel(prompt),
        "prompt_sha256": result_sha(prompt),
        "stdin_path": None,
        "stdin_sha256": None,
        "exit_code": 0,
        "started_at": "2026-06-22T00:00:00Z",
        "ended_at": "2026-06-22T00:00:01Z",
        "raw_output_path": rel(raw_output),
        "raw_output_hash": result_sha(raw_output),
        "stderr_path": rel(stderr),
        "stderr_hash": result_sha(stderr),
        "artifact_path": rel(artifact),
        "artifact_sha256": result_sha(artifact),
        "evidence_cap": "static-inspection",
        "evidence_labels_used": ["static-inspection"],
        "evidence_cap_violations": 0,
        "status": "completed",
        "dispatch_method": "external-cli",
        "test_mode": True,
        **route_fields(trust=trust, profile=profile, artifact_source=artifact_source),
    }
    if advisory:
        result_entry["opencode_advisory_route"] = True
        result_entry.pop("route_attestation_profile_id", None)
    elif trust == "attested-third-party":
        attach_live_probe(result_entry, sidecar)
    if mutate_result:
        mutate_result(result_entry)

    write_yaml(
        intent,
        {
            "manifest_version": "1.13.0",
            "authoring_session_family": "codex",
            "meta_orchestrator_family": "codex",
            "deliverable_author_family": "codex",
            "artifact_root": rel(rb),
            "dispatches": [dispatch],
        },
    )
    write_yaml(result, {"results": [result_entry]})
    return intent, result


def run_verified(failures, name: str, expect_rc: int, intent: Path, result: Path, needles=None):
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
    combined = proc.stdout + proc.stderr
    for needle in needles or []:
        if needle in combined:
            print(f"  PASS {name} diagnostic contains {needle!r}")
        else:
            print(f"  FAIL {name} diagnostic missing {needle!r}")
            failures.append(f"{name}-diagnostic-{needle}")
    return proc


def load_lib(name: str):
    path = ROOT / "scripts" / "_lib" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_fixture_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def run_direct_trust_checks(failures, row: dict) -> None:
    route_trust = load_lib("route_trust")
    provider_equivalence = load_lib("provider_equivalence")
    row = dict(row)
    row["_adopter_root"] = str(ROOT)
    trust = route_trust.validate_route_trust_tier(
        family=row.get("family"),
        execution_cli=row.get("execution_cli"),
        serving_provider=row.get("serving_provider"),
        wire_protocol=row.get("wire_protocol"),
        stored_tier=row.get("evidence_trust_tier"),
        router_substrate=row.get("router_substrate"),
        route_attestation_profile_id=row.get("route_attestation_profile_id"),
        route_attestation_evidence=row.get("route_attestation_evidence"),
        record=row,
    )
    if trust["effective_tier"] == "attested-third-party" and not trust["problems"]:
        print("  PASS direct trust derivation accepts named S6a profile")
    else:
        print(f"  FAIL direct trust derivation: {trust!r}")
        failures.append("direct-trust-derivation")
    if "attested-third-party" in route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS:
        print("  PASS attested-third-party is strict-P3 eligible only after profile validation")
    else:
        failures.append("attested-third-party-eligible-set")
    invalid = dict(row)
    invalid["route_attestation_profile_id"] = "unknown-profile"
    invalid_trust = route_trust.validate_route_trust_tier(
        family=invalid.get("family"),
        execution_cli=invalid.get("execution_cli"),
        serving_provider=invalid.get("serving_provider"),
        wire_protocol=invalid.get("wire_protocol"),
        stored_tier=invalid.get("evidence_trust_tier"),
        router_substrate=invalid.get("router_substrate"),
        route_attestation_profile_id=invalid.get("route_attestation_profile_id"),
        route_attestation_evidence=invalid.get("route_attestation_evidence"),
        record=invalid,
    )
    if invalid_trust["effective_tier"] == "self-asserted-router" and invalid_trust["problems"]:
        print("  PASS failed attestation clamps effective tier to self-asserted-router")
    else:
        print(f"  FAIL failed-attestation-clamp: {invalid_trust!r}")
        failures.append("failed-attestation-clamp")
    if provider_equivalence.norm_equivalence_class(row["family"]) == "glm":
        print("  PASS strict-P3 cardinality remains GLM family-derived")
    else:
        failures.append("glm-cardinality")
    if provider_equivalence.norm_equivalence_class(row["serving_provider"]) != "glm":
        print("  PASS serving_provider does not create a GLM cardinality slot")
    else:
        failures.append("serving-provider-cardinality")


def run_wrapper_append_receipt_case(root: Path, failures) -> None:
    case_dir = root / "wrapper-append-receipt"
    shutil.copytree(ROOT / "examples" / "lifecycle-receipt-fixtures", case_dir)
    rb = case_dir / "review-board"
    bin_dir = case_dir / "bin"
    did = "s6a-wrapper-peer"
    prompt = rb / ".prompts" / f"{did}.md"
    artifact = rb / f"{did}.md"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"
    receipts = case_dir / "receipts-strict-happy.yaml"
    manifest = case_dir / "manifest-strict-happy.yaml"
    artifact_root = rel(rb)

    stub = """#!/usr/bin/env bash
set -euo pipefail
if [[ "${1:-}" == "--version" ]]; then
  echo "opencode fixture 1.0.0"
  exit 0
fi
if [[ "${1:-}" == "run" ]]; then
  echo "OpenCode live debug token ZxCvBnMqWeRtYuIoPaSdFgHjKl1234567890-_TOKEN" >&2
  cat <<'EOF'
---
phase: B.1
role: peer
family: glm
deliverable_id: lifecycle-strict-happy-fixture
status: completed
evidence_labels_used:
  - static-inspection
---

# S6a Wrapper Receipt Fixture

## Verdict

Approve

Static inspection fixture artifact from stub OpenCode.
EOF
  exit 0
fi
echo "unexpected opencode invocation: $*" >&2
exit 2
"""
    write_executable(bin_dir / "opencode", stub)
    write_text(prompt, "Produce the S6a wrapper append-receipt fixture verdict.\n")

    manifest_doc = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    for entry in manifest_doc["model_assignments"]:
        if entry.get("phase") == "B.1":
            assignments = entry["assignments"]
            assignments.pop("claude-sonnet", None)
            assignments["glm"] = "peer"
    write_yaml(manifest, manifest_doc)

    receipts_doc = yaml.safe_load(receipts.read_text(encoding="utf-8"))
    receipts_doc["receipts"] = [
        receipt
        for receipt in receipts_doc.get("receipts", [])
        if not (
            receipt.get("phase") == "B.1"
            and receipt.get("role") == "peer"
            and receipt.get("family") == "claude-sonnet"
        )
    ]
    write_yaml(receipts, receipts_doc)

    write_yaml(
        intent,
        {
            "manifest_version": "1.13.0",
            "deliverable_id": "lifecycle-strict-happy-fixture",
            "authoring_session_family": "codex",
            "meta_orchestrator_family": "codex",
            "deliverable_author_family": "codex",
            "artifact_root": artifact_root,
            "dispatches": [
                {
                    "dispatch_id": did,
                    "family": "glm",
                    "role": "peer",
                    "review_mode": "focused-adversarial",
                    "expected_provider": "glm",
                    "expected_cli": "opencode",
                    "expected_model": MODEL,
                    "expected_artifact": rel(artifact),
                    "evidence_cap": "static-inspection",
                    "dispatch_method": "external-cli",
                    "serving_provider": "neuralwatt",
                    "wire_protocol": "openai-compatible",
                    "evidence_trust_tier": "attested-third-party",
                    "opencode_provider_id": "neuralwatt",
                    "opencode_model_ref": f"neuralwatt/{MODEL}",
                    "opencode_base_url_env": "NEURALWATT_BASE_URL",
                    "opencode_api_key_env": "NEURALWATT_API_KEY",
                    "endpoint_origin_label": "neuralwatt",
                    "route_attestation_profile_id": PROFILE_ID,
                }
            ],
        },
    )

    env = dict(os.environ)
    env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
    env["NEURALWATT_BASE_URL"] = "https://fixture.neuralwatt.example/v1"
    env["NEURALWATT_API_KEY"] = "fixture-secret-not-recorded"

    run_expect(
        [
            "bash",
            str(ROOT / "scripts" / "dispatch-family-review.sh"),
            "--family",
            "glm",
            "--expected-cli",
            "opencode",
            "--lens",
            "peer",
            "--prompt-file",
            rel(prompt),
            "--model",
            MODEL,
            "--dispatch-id",
            did,
            "--artifact-path",
            rel(artifact),
            "--intent-file",
            rel(intent),
            "--result-file",
            rel(result),
            "--artifact-root",
            artifact_root,
            "--adopter-root",
            str(ROOT),
            "--append-receipt",
            str(receipts),
            "--phase",
            "B.1",
            "--template-id",
            "fixture-template",
            "--template-version",
            "1.0.0",
            # V2-I228 (#228), D.2 board correction: --phase / --append-receipt
            # make this a REVIEW dispatch, which must name the manifest
            # governing its review-cycle budget.
            "--circuit-breaker-manifest",
            str(ROOT / "examples" / "cb-gate-manifests" / "lifecycle-strict-happy-fixture.yaml"),
        ],
        0,
        "wrapper S6a dispatch appends receipt",
        failures,
        cwd=ROOT,
        env=env,
    )
    if not result.is_file():
        failures.append("wrapper-result-file-missing")
        return

    result_doc = yaml.safe_load(result.read_text(encoding="utf-8"))
    row = (result_doc.get("results") or [{}])[-1]
    live_probe = (row.get("route_attestation_evidence") or {}).get("live_probe")
    if isinstance(live_probe, dict) and live_probe.get("evidence_artifact_path"):
        print("  PASS wrapper S6a result carries sidecar evidence")
    else:
        print("  FAIL wrapper S6a result missing sidecar evidence")
        failures.append("wrapper-result-sidecar")
    stderr_path = str(row.get("stderr_path") or "")
    stderr_file = ROOT / stderr_path
    raw_stderr = ROOT / stderr_path.replace(".stderr.redacted.txt", ".stderr.txt")
    if (
        stderr_path.endswith(".stderr.redacted.txt")
        and stderr_file.is_file()
        and row.get("stderr_hash") == result_sha(stderr_file)
        and not raw_stderr.exists()
    ):
        print("  PASS wrapper S6a result carries sanitized stderr evidence")
    else:
        print("  FAIL wrapper S6a result stderr evidence is not sanitized")
        failures.append("wrapper-result-stderr-sanitized")

    receipts_doc = yaml.safe_load(receipts.read_text(encoding="utf-8"))
    glm_receipts = [
        receipt
        for receipt in receipts_doc.get("receipts", [])
        if receipt.get("phase") == "B.1"
        and receipt.get("role") == "peer"
        and receipt.get("family") == "glm"
    ]
    receipt_probe = (
        (glm_receipts[-1].get("route_attestation_evidence") or {}).get("live_probe")
        if glm_receipts
        else None
    )
    if isinstance(receipt_probe, dict) and receipt_probe.get("evidence_artifact_path"):
        print("  PASS wrapper S6a receipt carries sidecar evidence")
    else:
        print("  FAIL wrapper S6a receipt missing sidecar evidence")
        failures.append("wrapper-receipt-sidecar")
    receipt_stderr = str(glm_receipts[-1].get("stderr_path") or "") if glm_receipts else ""
    if receipt_stderr.endswith(".stderr.redacted.txt"):
        print("  PASS wrapper S6a receipt carries sanitized stderr path")
    else:
        print("  FAIL wrapper S6a receipt stderr path is not sanitized")
        failures.append("wrapper-receipt-stderr-sanitized")

    run_expect(
        [
            "bash",
            "scripts/verify-family-dispatch.sh",
            "--require-complete",
            "--intent",
            str(intent),
            "--result",
            str(result),
            "--adopter-root",
            str(ROOT),
        ],
        0,
        "wrapper S6a dispatch verifies require-complete",
        failures,
        cwd=ROOT,
    )
    run_expect(
        [
            "bash",
            "scripts/verify-lifecycle.sh",
            str(manifest),
            "--mode",
            "strict-p3",
            "--skip-dispatch-verification",
        ],
        0,
        "wrapper S6a appended receipt verifies lifecycle",
        failures,
        cwd=ROOT,
        env={**os.environ, "LLM_DEV_TEST_FIXTURE": "1"},
    )


def main() -> int:
    print("::: model-routing-strict-p3-attestation-fixture :::")
    # V2-I228 (#228) round-3: this fixture dispatches a SYNTHETIC deliverable
    # against the real adopter root, so its attempts now accrue in the canonical
    # repository-anchored spend ledger and the second run would be refused on the
    # round floor. See _fixture_lib.reset_fixture_cb_ledger.
    reset_fixture_cb_ledger(ROOT, "lifecycle-strict-happy-fixture")
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix=".s6a-attestation-", dir=ROOT / "examples") as td:
        tmp_root = Path(td)

        happy_intent, happy_result = build_case(tmp_root, "happy-attested")
        proc = run_verified(failures, "happy-attested", 0, happy_intent, happy_result)
        if "PASS complete: s6a-happy-attested" not in (proc.stdout + proc.stderr):
            print("  PASS happy-attested completed without advisory downgrade")
        happy_row = (yaml.safe_load(happy_result.read_text(encoding="utf-8")) or {})["results"][0]
        run_direct_trust_checks(failures, happy_row)
        run_wrapper_append_receipt_case(tmp_root, failures)

        cases = [
            (
                "no-profile",
                {"profile": False},
                {},
                1,
                ["expected_cli=opencode requires"],
            ),
            (
                "unknown-profile",
                {},
                {"mutate_result": lambda r: r.update({"route_attestation_profile_id": "unknown-profile"})},
                1,
                ["unknown profile"],
            ),
            (
                "wrong-family",
                {},
                {"result_family": "qwen"},
                1,
                ["family"],
            ),
            (
                "wrong-serving-provider",
                {},
                {"mutate_result": lambda r: r.update({"serving_provider": "zai"})},
                1,
                ["serving_provider"],
            ),
            (
                "wrong-execution-cli",
                {},
                {"execution_cli": "claude"},
                1,
                ["execution_cli"],
            ),
            (
                "wrong-wire-protocol",
                {},
                {"mutate_result": lambda r: r.update({"wire_protocol": "anthropic-compatible"})},
                1,
                ["wire_protocol"],
            ),
            (
                "wrong-model-id",
                {"expected_model": "glm-4.6"},
                {},
                1,
                ["glm-5.2"],
            ),
            (
                "slash-laundered-model-ref",
                {},
                {
                    "mutate_result": lambda r: (
                        r.update({"opencode_model_ref": "neuralwatt/glm-5.2/gemini"}),
                        r["provider_config_redacted"].update({"model_ref": "neuralwatt/glm-5.2/gemini"}),
                    )
                },
                1,
                ["opencode_model_ref"],
            ),
            (
                "raw-api-key-leak",
                {},
                {"mutate_result": lambda r: r["command_env_redacted"].update({"NEURALWATT_API_KEY": "sk-fixture-secret-1234567890"})},
                1,
                ["secret-redaction"],
            ),
            (
                "missing-endpoint-audit",
                {},
                {"mutate_result": lambda r: (r.pop("endpoint_origin_hash", None), r.pop("endpoint_origin_label", None))},
                1,
                ["endpoint"],
            ),
            (
                "stale-live-probe",
                {},
                {"mutate_result": lambda r: r["route_attestation_evidence"]["live_probe"].update({"captured_at": "2026-06-21T00:00:00Z"})},
                1,
                ["live_probe.captured_at"],
            ),
            (
                "inline-self-copy-no-sidecar",
                {},
                {"mutate_result": attach_inline_self_copy},
                1,
                ["evidence_artifact_path"],
            ),
            (
                "sidecar-missing",
                {},
                {"mutate_result": lambda r: (ROOT / r["route_attestation_evidence"]["live_probe"]["evidence_artifact_path"]).unlink()},
                1,
                ["sidecar is missing"],
            ),
            (
                "sidecar-sha-mismatch",
                {},
                {"mutate_result": lambda r: r["route_attestation_evidence"]["live_probe"].update({"evidence_artifact_sha256": ZERO_SHA})},
                1,
                ["sidecar sha256 mismatch"],
            ),
            (
                "sidecar-prompt-hash-mismatch",
                {},
                {"mutate_result": lambda r: r.update({"prompt_sha256": ZERO_SHA})},
                1,
                ["prompt_sha256"],
            ),
            (
                "sidecar-artifact-hash-mismatch",
                {},
                {"mutate_result": lambda r: r.update({"artifact_sha256": ZERO_SHA})},
                1,
                ["artifact_sha256"],
            ),
            (
                "wrong-producer",
                {},
                {"mutate_result": lambda r: r["route_attestation_evidence"]["live_probe"].update({"producer": "model-routing-neuralwatt-opencode-live-probe.py"})},
                1,
                ["producer"],
            ),
            (
                "missing-live-probe",
                {},
                {"mutate_result": lambda r: r.pop("route_attestation_evidence", None)},
                1,
                ["live_probe"],
            ),
            (
                "family-opencode-rejected",
                {"family": "opencode", "expected_provider": "opencode"},
                {},
                1,
                ["family 'opencode' is not a review family"],
            ),
            (
                "family-neuralwatt-rejected",
                {"family": "neuralwatt", "expected_provider": "neuralwatt"},
                {},
                1,
                ["family 'neuralwatt' is not a review family"],
            ),
            (
                "family-zai-rejected",
                {"family": "zai", "expected_provider": "zai"},
                {},
                1,
                ["expected_cli=opencode requires"],
            ),
            (
                "family-claude-code-router-rejected",
                {"family": "claude-code-router", "expected_provider": "claude-code-router"},
                {},
                1,
                ["family 'claude-code-router' is not a review family"],
            ),
            (
                "forged-first-party-native",
                {"trust": "first-party-native", "profile": False},
                {"mutate_result": lambda r: r.update({"evidence_trust_tier": "first-party-native"})},
                1,
                ["first-party-native"],
            ),
            (
                "stored-attested-mismatch",
                {},
                {"mutate_result": lambda r: r.update({"model_id": "glm-4.6"})},
                1,
                ["model_id"],
            ),
        ]
        for name, base_kwargs, extra_kwargs, expect_rc, needles in cases:
            kwargs = {**base_kwargs, **extra_kwargs}
            intent, result = build_case(tmp_root, name, **kwargs)
            run_verified(failures, name, expect_rc, intent, result, needles=needles)

        generic_intent, generic_result = build_case(
            tmp_root,
            "generic-openai-compatible-advisory",
            trust="self-asserted-router",
            advisory=True,
            profile=False,
        )
        run_verified(
            failures,
            "generic-openai-compatible-advisory",
            0,
            generic_intent,
            generic_result,
            needles=["PASS advisory route"],
        )

        ccr_intent, ccr_result = build_case(
            tmp_root,
            "claude-code-router-attested-rejected",
            expected_cli="claude",
            execution_cli="claude",
            mutate_intent=lambda d: d.update({"router_substrate": "claude-code-router"}),
            mutate_result=lambda r: r.update({"router_substrate": "claude-code-router"}),
        )
        run_verified(
            failures,
            "claude-code-router-attested-rejected",
            1,
            ccr_intent,
            ccr_result,
        )

    # V2-I228 (#228) round-3: leave no canonical spend ledger behind — this
    # deliverable is fixture scratch, and an untracked ledger in
    # .llm-dev/circuit-breaker/ would dirty the working tree. Real deliverables
    # keep theirs: it is committable durable evidence that must survive a fresh
    # clone, which is why the directory is NOT gitignored.
    reset_fixture_cb_ledger(ROOT, "lifecycle-strict-happy-fixture")
    if failures:
        print("FAIL model-routing-strict-p3-attestation-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS model-routing-strict-p3-attestation-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
