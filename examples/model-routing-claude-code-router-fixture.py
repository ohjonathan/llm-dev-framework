#!/usr/bin/env python3
"""Executable fixture for S5 Claude Code Router advisory metadata."""

from __future__ import annotations

import hashlib
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root, run_expect, sha256_file


ROOT = bundle_root(__file__)
MODEL = "glm-5.2"
CLAUDE_MODEL = "claude-3-5-sonnet"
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


def write_yaml(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def endpoint(label: str = "zai") -> dict:
    return {
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": "sha256:" + sha256_text(f"endpoint:{label}"),
        "endpoint_origin_label": label,
    }


def first_party_route() -> dict:
    return {
        "serving_provider": "anthropic",
        "wire_protocol": "anthropic-native",
        "evidence_trust_tier": "first-party-native",
    }


def ccr_route(*, provider: str = "zai") -> dict:
    data = {
        "serving_provider": provider,
        "wire_protocol": "anthropic-compatible",
        "router_substrate": "claude-code-router",
        "evidence_trust_tier": "self-asserted-router",
        "command_env_redacted": {
            "ANTHROPIC_BASE_URL": "<redacted:env>",
            "ANTHROPIC_AUTH_TOKEN": "<redacted:secret>",
        },
        "provider_config_redacted": {
            "router_substrate": "claude-code-router",
            "base_url_env": "ANTHROPIC_BASE_URL",
            "auth_token_env": "ANTHROPIC_AUTH_TOKEN",
            "endpoint": "<redacted>",
            "model_id": MODEL,
            "resolved_model": MODEL,
            "model_ref": f"{provider}/{MODEL}",
        },
    }
    data.update(endpoint(provider))
    return data


def verdict_text(title: str, *, family: str, leak: str = "") -> str:
    body = (
        "---\n"
        "phase: B.1\n"
        "role: peer\n"
        f"family: {family}\n"
        "deliverable_id: s5-claude-code-router\n"
        "status: completed\n"
        "evidence_labels_used:\n"
        "  - static-inspection\n"
        "---\n\n"
        f"# {title}\n\n"
        "## Verdict\n\n"
        "Approve\n\n"
        "Static fixture verdict for S5 Claude Code Router validation.\n"
    )
    if leak:
        body += "\n" + leak + "\n"
    return body


def build_case(
    root: Path,
    name: str,
    *,
    family: str = "glm",
    expected_provider: str = "glm",
    expected_cli: str = "claude",
    expected_model: str = MODEL,
    result_family: str | None = None,
    execution_provider: str | None = None,
    route: dict | None = None,
    intent_extra: dict | None = None,
    result_extra: dict | None = None,
    result_drop_keys: list[str] | None = None,
    authoring_session_family: str = "codex",
    artifact_leak: str = "",
    prompt_leak: str = "",
    raw_leak: str = "",
    stderr_leak: str = "",
) -> tuple[Path, Path]:
    case_dir = root / name
    rb = case_dir / "review-board"
    prompts = rb / ".prompts"
    raw = rb / ".raw"
    did = f"s5-{name}"
    artifact = rb / f"{did}.md"
    prompt = prompts / f"{did}.md"
    raw_output = raw / f"{did}.raw.txt"
    stderr = raw / f"{did}.stderr.txt"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"

    artifact_family = result_family or family
    artifact_text = verdict_text(
        "S5 Claude Code Router fixture verdict",
        family=artifact_family,
        leak=artifact_leak,
    )
    prompt_text = "Review the S5 Claude Code Router advisory route fixture.\n" + prompt_leak
    raw_text = artifact_text + raw_leak
    stderr_text = stderr_leak

    write_text(artifact, artifact_text)
    write_text(prompt, prompt_text)
    write_text(raw_output, raw_text)
    write_text(stderr, stderr_text)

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
        "advisory_only": True,
        "advisory_mode": "route",
        "advisory_reason": "fixture pins non-gating Claude Code Router route behavior",
        "serving_provider": "zai",
        "wire_protocol": "anthropic-compatible",
        "router_substrate": "claude-code-router",
        "evidence_trust_tier": "self-asserted-router",
        "endpoint_origin_label": "zai",
    }
    if intent_extra:
        dispatch.update(intent_extra)

    intent_doc = {
        "manifest_version": "1.13.0",
        "authoring_session_family": authoring_session_family,
        "meta_orchestrator_family": "codex",
        "deliverable_author_family": "codex",
        "artifact_root": rel(rb),
        "dispatches": [dispatch],
    }

    result_route = route if route is not None else ccr_route()
    result_entry = {
        "dispatch_id": did,
        "capture_id": f"{did}-capture",
        "round": 1,
        "family": result_family or family,
        "actual_executed_family": result_family or family,
        "role": "peer",
        "execution_provider": execution_provider or expected_provider,
        "execution_cli": expected_cli,
        "resolved_executable": "/usr/local/bin/claude",
        "resolved_executable_realpath": "/usr/local/bin/claude",
        "cli_version": "claude fixture",
        "provider_probe_hash": "sha256:" + sha256_text("claude fixture"),
        "model_id": expected_model,
        "resolved_model": expected_model,
        "model_probe_command": "(fixture) logical GLM model id through Claude Code Router",
        "model_candidate_list": [expected_model],
        "model_selection_rule": "operator-declared-advisory-router",
        "model_selection_rule_version": "v1.3.0",
        "command_argv_redacted": [
            "claude",
            "--model",
            expected_model,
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
        "artifact_source": "raw_transcript_promoted",
        "artifact_write_conflict": False,
        "artifact_prewrite_sha256": "",
        **result_route,
    }
    if result_extra:
        result_entry.update(result_extra)
    for key in result_drop_keys or []:
        result_entry.pop(key, None)

    write_yaml(intent, intent_doc)
    write_yaml(result, {"results": [result_entry]})
    return intent, result


def build_first_party_case(root: Path, name: str) -> tuple[Path, Path]:
    return build_case(
        root,
        name,
        family="claude",
        expected_provider="claude",
        expected_cli="claude",
        expected_model=CLAUDE_MODEL,
        route=first_party_route(),
        authoring_session_family="claude",
        intent_extra={
            "advisory_only": False,
            "advisory_mode": "",
            "advisory_reason": "",
            "serving_provider": "anthropic",
            "wire_protocol": "anthropic-native",
            "router_substrate": "",
            "evidence_trust_tier": "first-party-native",
        },
    )


def run_verified(
    failures: list[str],
    name: str,
    expect_rc: int,
    intent: Path,
    result: Path,
    needles: list[str] | None = None,
) -> None:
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


def main() -> int:
    print("::: model-routing-claude-code-router-fixture :::")
    failures: list[str] = []
    with tempfile.TemporaryDirectory(
        prefix=".model-routing-ccr-", dir=ROOT / "examples"
    ) as td:
        tmp_root = Path(td)

        first_party_intent, first_party_result = build_first_party_case(
            tmp_root, "first-party-claude-native"
        )
        run_verified(failures, "first-party-claude-native", 0, first_party_intent, first_party_result)

        happy_intent, happy_result = build_case(tmp_root, "happy-ccr-advisory")
        run_verified(failures, "happy-ccr-advisory", 0, happy_intent, happy_result)

        claude_resolved_intent, claude_resolved_result = build_case(
            tmp_root,
            "resolved-model-claude-launder",
            result_extra={"resolved_model": CLAUDE_MODEL},
        )
        run_verified(
            failures,
            "resolved-model-claude-launder",
            1,
            claude_resolved_intent,
            claude_resolved_result,
            ["is not in GLM lineage"],
        )

        claude_candidate_intent, claude_candidate_result = build_case(
            tmp_root,
            "candidate-list-claude-launder",
            result_extra={"model_candidate_list": [MODEL, CLAUDE_MODEL]},
        )
        run_verified(
            failures,
            "candidate-list-claude-launder",
            1,
            claude_candidate_intent,
            claude_candidate_result,
            ["is not in GLM lineage"],
        )

        nested_claude_model_intent, nested_claude_model_result = build_case(
            tmp_root,
            "provider-config-claude-launder",
            result_extra={
                "provider_config_redacted": {
                    "router_substrate": "claude-code-router",
                    "base_url_env": "ANTHROPIC_BASE_URL",
                    "auth_token_env": "ANTHROPIC_AUTH_TOKEN",
                    "endpoint": "<redacted>",
                    "model_id": CLAUDE_MODEL,
                    "resolved_model": CLAUDE_MODEL,
                    "model_ref": f"zai/{CLAUDE_MODEL}",
                }
            },
        )
        run_verified(
            failures,
            "provider-config-claude-launder",
            1,
            nested_claude_model_intent,
            nested_claude_model_result,
            ["provider_config_redacted.model_id", "is not in GLM lineage"],
        )

        invalid_family_intent, invalid_family_result = build_case(
            tmp_root,
            "invalid-family-intent",
            family="claude-code-router",
            expected_provider="claude-code-router",
            expected_model="auto",
            result_family="claude-code-router",
            execution_provider="claude-code-router",
        )
        run_verified(
            failures,
            "invalid-family-intent",
            1,
            invalid_family_intent,
            invalid_family_result,
            ["family 'claude-code-router' is not a review family"],
        )

        result_family_intent, result_family_result = build_case(
            tmp_root,
            "invalid-family-result",
            result_family="claude-code-router",
        )
        run_verified(
            failures,
            "invalid-family-result",
            1,
            result_family_intent,
            result_family_result,
            ["family 'claude-code-router' is not a review family"],
        )

        expected_provider_claude_intent, expected_provider_claude_result = build_case(
            tmp_root,
            "expected-provider-claude",
            expected_provider="claude",
        )
        run_verified(
            failures,
            "expected-provider-claude",
            1,
            expected_provider_claude_intent,
            expected_provider_claude_result,
            ["expected_provider must be the model family/provider, not claude"],
        )

        expected_provider_ccr_intent, expected_provider_ccr_result = build_case(
            tmp_root,
            "expected-provider-claude-code-router",
            expected_provider="claude-code-router",
        )
        run_verified(
            failures,
            "expected-provider-claude-code-router",
            1,
            expected_provider_ccr_intent,
            expected_provider_ccr_result,
            ["expected_provider must be the model family/provider, not claude-code-router"],
        )

        forged_trust_intent, forged_trust_result = build_case(
            tmp_root,
            "forged-first-party-native",
            result_extra={"evidence_trust_tier": "first-party-native"},
        )
        run_verified(
            failures,
            "forged-first-party-native",
            1,
            forged_trust_intent,
            forged_trust_result,
            ["first-party-native", "self-asserted-router"],
        )

        non_advisory_intent, non_advisory_result = build_case(
            tmp_root,
            "non-advisory-router",
            expected_model="auto",
            intent_extra={"advisory_only": False, "advisory_mode": ""},
        )
        run_verified(
            failures,
            "non-advisory-router",
            1,
            non_advisory_intent,
            non_advisory_result,
            ["route-trust", "not strict-P3 eligible"],
        )

        wrong_protocol_intent, wrong_protocol_result = build_case(
            tmp_root,
            "wrong-wire-protocol",
            result_extra={"wire_protocol": "openai-compatible"},
        )
        run_verified(
            failures,
            "wrong-wire-protocol",
            1,
            wrong_protocol_intent,
            wrong_protocol_result,
            ["wire_protocol=anthropic-compatible"],
        )

        missing_router_intent, missing_router_result = build_case(
            tmp_root,
            "missing-result-router-substrate",
            result_drop_keys=["router_substrate"],
        )
        run_verified(
            failures,
            "missing-result-router-substrate",
            1,
            missing_router_intent,
            missing_router_result,
            ["router_substrate=claude-code-router"],
        )

        malformed_provider_intent, malformed_provider_result = build_case(
            tmp_root,
            "malformed-serving-provider",
            route=ccr_route(provider="ZAI"),
        )
        run_verified(
            failures,
            "malformed-serving-provider",
            1,
            malformed_provider_intent,
            malformed_provider_result,
            ["serving_provider must be a lowercase metadata token"],
        )

        non_zai_provider_intent, non_zai_provider_result = build_case(
            tmp_root,
            "non-zai-serving-provider",
            route=ccr_route(provider="anthropic"),
            intent_extra={"serving_provider": "anthropic"},
        )
        run_verified(
            failures,
            "non-zai-serving-provider",
            1,
            non_zai_provider_intent,
            non_zai_provider_result,
            ["requires serving_provider=zai"],
        )

        raw_base_url_intent, raw_base_url_result = build_case(
            tmp_root,
            "raw-anthropic-base-url",
            result_extra={
                "command_env_redacted": {
                    "ANTHROPIC_BASE_URL": "https://router.internal.example/v1",
                    "ANTHROPIC_AUTH_TOKEN": "<redacted:secret>",
                }
            },
        )
        run_verified(
            failures,
            "raw-anthropic-base-url",
            1,
            raw_base_url_intent,
            raw_base_url_result,
            ["secret-redaction", "ANTHROPIC_BASE_URL"],
        )

        file_leak_intent, file_leak_result = build_case(
            tmp_root,
            "file-surface-leak",
            artifact_leak="Authorization: Bearer artifacttoken1234567890",
            prompt_leak="ANTHROPIC_BASE_URL=https://router.internal.example/v1\n",
            raw_leak="\nANTHROPIC_AUTH_TOKEN=sk-routerfixture1234567890abcdef\n",
            stderr_leak="stderr token AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY\n",
        )
        run_verified(
            failures,
            "file-surface-leak",
            1,
            file_leak_intent,
            file_leak_result,
            ["secret-redaction", "bearer", "high-entropy"],
        )

        missing_endpoint_intent, missing_endpoint_result = build_case(
            tmp_root,
            "missing-endpoint-audit",
            result_drop_keys=["endpoint_origin_redacted", "endpoint_origin_hash", "endpoint_origin_label"],
        )
        run_verified(
            failures,
            "missing-endpoint-audit",
            1,
            missing_endpoint_intent,
            missing_endpoint_result,
            ["endpoint audit metadata"],
        )

    for leftover in (ROOT / "examples").glob(".model-routing-ccr-*"):
        if leftover.is_dir():
            shutil.rmtree(leftover, ignore_errors=True)

    if failures:
        print("model-routing-claude-code-router-fixture: FAIL")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("model-routing-claude-code-router-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
