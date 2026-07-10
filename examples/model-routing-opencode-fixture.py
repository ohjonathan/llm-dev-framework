#!/usr/bin/env python3
"""Executable fixture for S3 OpenCode advisory route substrate."""

from __future__ import annotations

import hashlib
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root, run_expect, sha256_file


ROOT = bundle_root(__file__)
DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
VERIFY = ROOT / "scripts" / "verify-family-dispatch.sh"
MODEL = "glm-5.2"
MODEL_REF = "zai/glm-5.2"
GLM_NEURALWATT_MODEL = "glm-5.2"
GLM_NEURALWATT_MODEL_REF = f"neuralwatt/{GLM_NEURALWATT_MODEL}"
QWEN_MODEL = "Qwen/Qwen3-Coder-480B-A35B-Instruct"
QWEN_MODEL_REF = f"neuralwatt/{QWEN_MODEL}"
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


def write_executable(path: Path, text: str) -> None:
    write_text(path, text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def verdict_text(title: str, *, family: str = "glm", leak: str = "") -> str:
    body = (
        "---\n"
        "phase: B.1\n"
        "role: peer\n"
        f"family: {family}\n"
        "deliverable_id: s3-opencode-advisory-route\n"
        "status: completed\n"
        "evidence_labels_used:\n"
        "  - static-inspection\n"
        "---\n\n"
        f"# {title}\n\n"
        "## Verdict\n\n"
        "Approve\n\n"
        "Static fixture verdict for OpenCode advisory route validation.\n"
    )
    if leak:
        body += "\n" + leak + "\n"
    return body


def endpoint(label: str = "zai"):
    return {
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": "sha256:" + sha256_text(f"endpoint:{label}"),
        "endpoint_origin_label": label,
    }


def route_result(
    *,
    model_ref: str = MODEL_REF,
    provider_id: str = "zai",
    endpoint_label: str = "zai",
    base_url_env: str = "OPENCODE_BASE_URL",
    api_key_env: str = "OPENCODE_API_KEY",
):
    data = {
        "opencode_advisory_route": True,
        "opencode_model_ref": model_ref,
        "opencode_provider_id": provider_id,
        "opencode_base_url_env": base_url_env,
        "opencode_api_key_env": api_key_env,
        "serving_provider": provider_id,
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": "self-asserted-router",
        "command_env_redacted": {
            "OPENCODE_CONFIG_CONTENT": "<redacted>",
            base_url_env: "<redacted:env>",
            api_key_env: "<redacted:env>",
        },
        "provider_config_redacted": {
            "provider_id": provider_id,
            "model_ref": model_ref,
            "npm": "@ai-sdk/openai-compatible",
            "options": {
                "baseURL": "<redacted>",
                "baseURL_env": base_url_env,
                "apiKey": "<redacted:env>",
                "apiKey_env": api_key_env,
            },
        },
    }
    data.update(endpoint(endpoint_label))
    return data


def build_case(
    root: Path,
    name: str,
    *,
    family: str = "glm",
    expected_provider: str = "glm",
    expected_cli: str = "opencode",
    expected_model: str = MODEL,
    model_ref: str = MODEL_REF,
    result_model_id: str | None = None,
    result_resolved_model: str | None = None,
    result_model_candidate_list: list[str] | None = None,
    result_model_ref: str | None = None,
    opencode_provider_id: str = "zai",
    result_family: str | None = None,
    execution_provider: str | None = None,
    execution_cli: str | None = None,
    intent_extra: dict | None = None,
    result_extra: dict | None = None,
    result_drop_keys: list[str] | None = None,
    serving_provider: str | None = None,
    endpoint_label: str | None = None,
    base_url_env: str = "OPENCODE_BASE_URL",
    api_key_env: str = "OPENCODE_API_KEY",
    artifact_leak: str = "",
    prompt_leak: str = "",
    raw_leak: str = "",
    stderr_leak: str = "",
) -> tuple[Path, Path]:
    case_dir = root / name
    rb = case_dir / "review-board"
    prompts = rb / ".prompts"
    raw = rb / ".raw"
    did = f"s3-{name}"
    artifact = rb / f"{did}.md"
    prompt = prompts / f"{did}.md"
    raw_output = raw / f"{did}.raw.txt"
    stderr = raw / f"{did}.stderr.txt"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"

    artifact_text = verdict_text("S3 OpenCode fixture verdict", family=family, leak=artifact_leak)
    prompt_text = "Review the S3 OpenCode advisory route fixture.\n" + prompt_leak
    raw_text = artifact_text + raw_leak
    stderr_text = stderr_leak
    write_text(artifact, artifact_text)
    write_text(prompt, prompt_text)
    write_text(raw_output, raw_text)
    write_text(stderr, stderr_text)

    serving_provider = serving_provider or opencode_provider_id
    endpoint_label = endpoint_label or serving_provider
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
        "advisory_reason": "fixture pins non-gating OpenCode advisory route behavior",
        "serving_provider": serving_provider,
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": "self-asserted-router",
        "opencode_provider_id": opencode_provider_id,
        "opencode_model_ref": model_ref,
        "opencode_base_url_env": base_url_env,
        "opencode_api_key_env": api_key_env,
        "endpoint_origin_label": endpoint_label,
    }
    if intent_extra:
        dispatch.update(intent_extra)

    intent_doc = {
        "manifest_version": "1.13.0",
        "authoring_session_family": "codex",
        "meta_orchestrator_family": "codex",
        "deliverable_author_family": "codex",
        "artifact_root": rel(rb),
        "dispatches": [dispatch],
    }

    model_id = result_model_id if result_model_id is not None else expected_model
    resolved_model = result_resolved_model if result_resolved_model is not None else model_id
    candidate_list = result_model_candidate_list if result_model_candidate_list is not None else [model_id]
    result_route_model_ref = result_model_ref if result_model_ref is not None else model_ref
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
        "model_id": model_id,
        "resolved_model": resolved_model,
        "model_probe_command": "(fixture) logical GLM model id",
        "model_candidate_list": candidate_list,
        "model_selection_rule": "operator-declared-advisory-route",
        "model_selection_rule_version": "v1.3.0",
        "command_argv_redacted": [
            "opencode",
            "run",
            "--model",
            result_route_model_ref,
            "--dir",
            "<repo-root>",
            "<prompt-body-redacted>",
        ],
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
        **route_result(
            model_ref=result_route_model_ref,
            provider_id=opencode_provider_id,
            endpoint_label=endpoint_label,
            base_url_env=base_url_env,
            api_key_env=api_key_env,
        ),
    }
    if result_extra:
        result_entry.update(result_extra)
    for key in result_drop_keys or []:
        result_entry.pop(key, None)

    write_yaml(intent, intent_doc)
    write_yaml(result, {"results": [result_entry]})
    return intent, result


def run_verified(failures, name: str, expect_rc: int, intent: Path, result: Path, needles=None, adopter_root: Path | None = None):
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
            str(adopter_root or ROOT),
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


def run_schema_manifest_case(failures, tmp_root: Path, name: str, mutate, expect_rc: int, needles=None):
    if shutil.which("check-jsonschema") is None:
        print("  FAIL schema fixture requires check-jsonschema")
        failures.append(f"{name}-check-jsonschema-missing")
        return
    manifest = yaml.safe_load((ROOT / "manifest" / "example-manifest.yaml").read_text(encoding="utf-8"))
    mutate(manifest)
    path = tmp_root / f"{name}.yaml"
    write_yaml(path, manifest)
    proc = run_expect(
        ["bash", "scripts/verify-schema.sh", "--manifest", str(path)],
        expect_rc,
        f"schema {name}",
        failures,
        cwd=ROOT,
    )
    combined = proc.stdout + proc.stderr
    for needle in needles or []:
        if needle in combined:
            print(f"  PASS schema {name} diagnostic contains {needle!r}")
        else:
            print(f"  FAIL schema {name} diagnostic missing {needle!r}")
            failures.append(f"{name}-schema-diagnostic-{needle}")


OPENCODE_STUB = r"""#!/usr/bin/env bash
mode="${OPENCODE_FIXTURE_MODE:-happy}"
fixture_family="${OPENCODE_FIXTURE_FAMILY:-glm}"
api_key_env="${OPENCODE_FIXTURE_API_KEY_ENV:-OPENCODE_API_KEY}"
case "$1" in
  --version)
    echo "opencode fixture-stub 0.0.0"
    exit 0
    ;;
  --help)
    echo "Usage: opencode run [--model <provider/model>] [--dir <repo>] <prompt>"
    exit 0
    ;;
  run)
    case "$mode" in
      happy)
        cat <<VERDICT
---
phase: B.1
role: peer
family: ${fixture_family}
deliverable_id: s3-opencode-wrapper-happy
status: completed
evidence_labels_used:
  - static-inspection
---

# OpenCode wrapper fixture verdict

## Verdict

Approve

The stub emits a verdict-shaped transcript so the dispatcher promotes
OpenCode stdout through the existing raw-transcript path.
VERDICT
        exit 0
        ;;
      secret-stderr)
        echo "OpenCode debug token AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY" >&2
        cat <<VERDICT
---
phase: B.1
role: peer
family: ${fixture_family}
deliverable_id: s3-opencode-wrapper-secret-stderr
status: completed
evidence_labels_used:
  - static-inspection
---

# OpenCode wrapper secret stderr fixture

## Verdict

Approve

The stub emits a verdict-shaped transcript while stderr contains a
secret-like token that must be sanitized before persistence.
VERDICT
        exit 0
        ;;
      fenced-stdout)
        # Real OpenCode (1.17.9 + GLM) streams the WHOLE verdict artifact to
        # stdout wrapped in a ```markdown code fence. F36 must strip the fence
        # and promote the de-fenced verdict as raw_transcript_promoted.
        printf '%s\n' '```markdown'
        cat <<VERDICT
---
phase: B.1
role: peer
family: ${fixture_family}
deliverable_id: s3-opencode-fenced
status: completed
evidence_labels_used:
  - static-inspection
---

# OpenCode fenced verdict

## Verdict

Approve

The stub wraps the whole verdict artifact in a markdown code fence, as real
OpenCode does, to exercise F36 fence-stripping promotion.
VERDICT
        printf '%s\n' '```'
        exit 0
        ;;
      missing-auth)
        echo "API key missing: environment variable ${api_key_env} not set" >&2
        exit 1
        ;;
      auth-401-403)
        echo "401 unauthorized: invalid API key" >&2
        exit 1
        ;;
      not-found-404)
        echo "404 model not found" >&2
        exit 1
        ;;
      rate-limit-429)
        echo "HTTP 429 rate limit exceeded"
        exit 0
        ;;
      server-5xx)
        echo "502 bad gateway from upstream" >&2
        exit 1
        ;;
      offset-500)
        # A tool read offset is local diagnostic metadata, not an upstream
        # HTTP status. This reproduces the OpenCode transcript that previously
        # caused a bare numeric 500 classifier false positive.
        echo "→ Read scripts/_lib/route_redaction.py [limit=70, offset=500]" >&2
        exit 1
        ;;
      local-cli-error)
        # Faithful repro of a corrupt LOCAL opencode data dir (observed
        # 2026-07-02, opencode 1.17.9): startup sqlite migration failure with
        # bun:sqlite stack frames on stdout plus the local server's
        # "Unexpected server error" wrapper on stderr. The stderr wording
        # matches the server-5xx pattern, so this case also pins that strong
        # local markers take precedence over the HTTP status classes.
        echo "SQLiteError: no such column: replacement_seq"
        echo "      at prepare (bun:sqlite:345:37)"
        echo 'Error: {"name":"UnknownError","data":{"message":"Unexpected server error. Check server logs for details."}}' >&2
        exit 1
        ;;
      server-5xx-sql-body)
        # Negative control for D2-CX-001: a genuine UPSTREAM 5xx whose body
        # happens to contain generic SQL phrases must KEEP its upstream
        # class — only strong process-local markers (bun:sqlite / migration
        # enum names) may claim local-cli-error.
        echo "500 internal error: database is locked (no such table: sessions)" >&2
        exit 1
        ;;
      server-5xx-sqliteerror-body)
        # Negative control for D2-CX-005: an UPSTREAM 5xx body leaking a
        # standalone SQLiteError class name (no OpenCode-local marker) must
        # also stay server-5xx.
        echo "500 internal error from upstream: SQLiteError: database is locked" >&2
        exit 1
        ;;
      server-5xx-migrations-body)
        # Negative control for D2-CX-008: generic migration PROSE in an
        # UPSTREAM 5xx body must stay server-5xx — only the camelCase
        # exit-code enum names (databaseMigrations/localMigrations) and the
        # bun:sqlite module tag are process-local.
        echo "500 internal error: failed to run database migrations" >&2
        exit 1
        ;;
      timeout)
        echo "request timed out after deadline exceeded" >&2
        exit 1
        ;;
      malformed-output)
        echo "This is not a verdict-shaped artifact."
        exit 0
        ;;
      wrote-file)
        # F38: OpenCode wrote its verdict to a SIBLING file (path given
        # via env, relative to cwd = the adopter root) and streamed only
        # write-chatter to stdout, leaving the expected --artifact-path
        # empty. EMIT_PATH controls whether the explicit write-message
        # (parsed by F38) names the file or whether F38 must fall back to
        # its bounded set.
        out="${OPENCODE_FIXTURE_OUTFILE:?wrote-file requires OPENCODE_FIXTURE_OUTFILE}"
        mkdir -p "$(dirname "$out")"
        printf '%s' "${OPENCODE_FIXTURE_OUTBODY:-}" > "$out"
        if [[ "${OPENCODE_FIXTURE_EMIT_PATH:-1}" == "1" ]]; then
          printf 'Created `%s`\n' "$out"
        fi
        echo "Wrote file successfully"
        exit 0
        ;;
      direct-artifact)
        # OpenCode wrote directly to the expected --artifact-path: the
        # normal worker_file path, no F38 promotion.
        out="${OPENCODE_FIXTURE_DIRECT_ARTIFACT:?direct-artifact requires OPENCODE_FIXTURE_DIRECT_ARTIFACT}"
        mkdir -p "$(dirname "$out")"
        printf '%s' "${OPENCODE_FIXTURE_OUTBODY:-}" > "$out"
        echo "Wrote the review artifact directly to the expected path."
        exit 0
        ;;
      announce-only)
        # Stub writes nothing; it only ANNOUNCES a path (pre-staged by
        # the fixture) so F38's write-message parser surfaces an attacker-
        # controlled candidate that must be rejected by containment /
        # symlink / shape / redaction gates.
        printf 'Created `%s`\n' "${OPENCODE_FIXTURE_ANNOUNCE:?announce-only requires OPENCODE_FIXTURE_ANNOUNCE}"
        echo "Wrote file successfully"
        exit 0
        ;;
      temp-escape)
        # Faithful repro of real OpenCode 1.17.9 + GLM: the build agent wrote
        # a valid verdict to its OWN temp scratch dir (outside the adopter
        # root) and announced it on stdout/stderr. The framework must refuse
        # to promote an outside-root file (containment fail-closed).
        esc="${OPENCODE_FIXTURE_ESCAPE_PATH:?temp-escape requires OPENCODE_FIXTURE_ESCAPE_PATH}"
        mkdir -p "$(dirname "$esc")"
        printf '%s' "${OPENCODE_FIXTURE_OUTBODY:-}" > "$esc"
        printf 'Created %s\n' "$esc"
        printf 'Write %s\n' "$esc" >&2
        echo "Wrote file successfully." >&2
        exit 0
        ;;
      plant-parent-symlink)
        # The agentic CLI plants a symlink at a PARENT of the expected
        # artifact path mid-run (it has --dir write access), then writes a
        # valid sibling. F38's destination-side TOCTOU guard must refuse to
        # write/delete through the planted parent symlink.
        out="${OPENCODE_FIXTURE_OUTFILE:?plant-parent-symlink requires OPENCODE_FIXTURE_OUTFILE}"
        mkdir -p "$(dirname "$out")"
        printf '%s' "${OPENCODE_FIXTURE_OUTBODY:-}" > "$out"
        link="${OPENCODE_FIXTURE_PLANT_LINK:?plant-parent-symlink requires OPENCODE_FIXTURE_PLANT_LINK}"
        target="${OPENCODE_FIXTURE_PLANT_TARGET:?plant-parent-symlink requires OPENCODE_FIXTURE_PLANT_TARGET}"
        rm -rf "$link" 2>/dev/null
        ln -s "$target" "$link"
        printf 'Created `%s`\n' "$out"
        echo "Wrote file successfully"
        exit 0
        ;;
      *)
        echo "unknown fixture mode: $mode" >&2
        exit 64
        ;;
    esac
    ;;
  *)
    echo "opencode stub: unhandled args: $*" >&2
    exit 64
    ;;
esac
"""


def make_wrapper_intent(
    root: Path,
    name: str,
    *,
    family: str = "glm",
    expected_provider: str = "glm",
    serving_provider: str = "zai",
    opencode_provider_id: str = "zai",
    expected_model: str = MODEL,
    model_ref: str = MODEL_REF,
    base_url_env: str = "OPENCODE_BASE_URL",
    api_key_env: str = "OPENCODE_API_KEY",
) -> tuple[Path, Path, Path, Path]:
    rb = root / name / "review-board"
    prompt = rb / ".prompts" / f"s3-wrapper-{name}.md"
    artifact = rb / f"s3-wrapper-{name}.md"
    intent = rb / f"s3-wrapper-{name}-dispatch-intent.yaml"
    result = rb / f"s3-wrapper-{name}-dispatch-result.yaml"
    write_text(prompt, "Review the S3 OpenCode wrapper fixture.\n")
    dispatch = {
        "dispatch_id": f"s3-wrapper-{name}",
        "family": family,
        "role": "peer",
        "review_mode": "focused-adversarial",
        "expected_provider": expected_provider,
        "expected_cli": "opencode",
        "expected_model": expected_model,
        "expected_artifact": rel(artifact),
        "evidence_cap": "static-inspection",
        "dispatch_method": "external-cli",
        "advisory_only": True,
        "advisory_mode": "route",
        "advisory_reason": "fixture pins wrapper-owned OpenCode route behavior",
        "serving_provider": serving_provider,
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": "self-asserted-router",
        "opencode_provider_id": opencode_provider_id,
        "opencode_model_ref": model_ref,
        "opencode_base_url_env": base_url_env,
        "opencode_api_key_env": api_key_env,
        "endpoint_origin_label": serving_provider,
    }
    write_yaml(
        intent,
        {
            "manifest_version": "1.13.0",
            "authoring_session_family": "codex",
            "artifact_root": rel(rb),
            "dispatches": [dispatch],
        },
    )
    return intent, result, prompt, artifact


def run_wrapper_case(
    failures,
    tmp_root: Path,
    stub: Path,
    mode: str,
    expected_rc: int,
    expected_class: str | None = None,
    *,
    case_name: str | None = None,
    family: str = "glm",
    expected_provider: str = "glm",
    serving_provider: str = "zai",
    opencode_provider_id: str = "zai",
    expected_model: str = MODEL,
    model_ref: str = MODEL_REF,
    base_url_env: str = "OPENCODE_BASE_URL",
    api_key_env: str = "OPENCODE_API_KEY",
):
    intent, result, prompt, artifact = make_wrapper_intent(
        tmp_root,
        case_name or mode,
        family=family,
        expected_provider=expected_provider,
        serving_provider=serving_provider,
        opencode_provider_id=opencode_provider_id,
        expected_model=expected_model,
        model_ref=model_ref,
        base_url_env=base_url_env,
        api_key_env=api_key_env,
    )
    env = os.environ.copy()
    env["OPENCODE_FIXTURE_MODE"] = mode
    env["OPENCODE_FIXTURE_FAMILY"] = family
    env["OPENCODE_FIXTURE_API_KEY_ENV"] = api_key_env
    env[base_url_env] = (
        "https://api.neuralwatt.com/v1"
        if serving_provider == "neuralwatt"
        else "https://api.zai.example/v1"
    )
    if mode != "missing-auth":
        env[api_key_env] = "fixture-api-key"
    else:
        env.pop(api_key_env, None)
    argv = [
        "bash",
        str(DISPATCH),
        "--family",
        family,
        "--expected-cli",
        "opencode",
        "--lens",
        "peer",
        "--prompt-file",
        rel(prompt),
        "--model",
        expected_model,
            "--dispatch-id",
            f"s3-wrapper-{case_name or mode}",
        "--artifact-path",
        rel(artifact),
        "--intent-file",
        rel(intent),
        "--result-file",
        rel(result),
        "--cli-binary",
        str(stub),
        "--test-mode",
    ]
    proc = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, env=env)
    if proc.returncode == expected_rc:
        print(f"  PASS wrapper {case_name or mode} rc={expected_rc}")
    else:
        print(f"  FAIL wrapper {case_name or mode} rc={proc.returncode} wanted {expected_rc}")
        print(f"    stdout: {proc.stdout[:500]}")
        print(f"    stderr: {proc.stderr[:500]}")
        failures.append(f"wrapper-{case_name or mode}-rc")
        return
    data = yaml.safe_load(result.read_text(encoding="utf-8")) or {}
    rows = data.get("results") or []
    if len(rows) != 1:
        print(f"  FAIL wrapper {case_name or mode} result count {len(rows)}")
        failures.append(f"wrapper-{case_name or mode}-result-count")
        return
    row = rows[0]
    if expected_class:
        if row.get("opencode_dispatch_failure_class") == expected_class:
            print(f"  PASS wrapper {case_name or mode} failure class {expected_class}")
        else:
            print(
                f"  FAIL wrapper {case_name or mode} class={row.get('opencode_dispatch_failure_class')!r} "
                f"wanted {expected_class!r}"
            )
            failures.append(f"wrapper-{case_name or mode}-class")
    else:
        if row.get("status") == "completed" and row.get("opencode_advisory_route") is True:
            print(f"  PASS wrapper {case_name or mode} completed advisory route metadata")
        else:
            print(f"  FAIL wrapper {case_name or mode} status/metadata row={row!r}")
            failures.append(f"wrapper-{case_name or mode}-metadata")
    run_verified(failures, f"wrapper-{case_name or mode}-verify", 0, intent, result)


def run_wrapper_secret_stderr_case(failures, tmp_root: Path, stub: Path):
    case_name = "secret-stderr"
    intent, result, prompt, artifact = make_wrapper_intent(tmp_root, case_name)
    env = os.environ.copy()
    env["OPENCODE_FIXTURE_MODE"] = "secret-stderr"
    env["OPENCODE_FIXTURE_FAMILY"] = "glm"
    env["OPENCODE_FIXTURE_API_KEY_ENV"] = "OPENCODE_API_KEY"
    env["OPENCODE_BASE_URL"] = "https://api.zai.example/v1"
    env["OPENCODE_API_KEY"] = "fixture-api-key"
    did = f"s3-wrapper-{case_name}"
    proc = subprocess.run(
        [
            "bash",
            str(DISPATCH),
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
            "--cli-binary",
            str(stub),
            "--test-mode",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    if proc.returncode == 0:
        print("  PASS wrapper secret-stderr rc=0")
    else:
        print(f"  FAIL wrapper secret-stderr rc={proc.returncode}")
        print(f"    stdout: {proc.stdout[:500]}")
        print(f"    stderr: {proc.stderr[:500]}")
        failures.append("wrapper-secret-stderr-rc")
        return
    row = _load_single_row(result)
    if row is None:
        print("  FAIL wrapper secret-stderr missing single result row")
        failures.append("wrapper-secret-stderr-result")
        return
    stderr_path = str(row.get("stderr_path") or "")
    stderr_file = ROOT / stderr_path
    raw_stderr = ROOT / stderr_path.replace(".stderr.redacted.txt", ".stderr.txt")
    problems = []
    if not stderr_path.endswith(".stderr.redacted.txt"):
        problems.append(f"stderr_path={stderr_path!r}")
    if not stderr_file.is_file():
        problems.append("redacted stderr file missing")
    elif row.get("stderr_hash") != result_sha(stderr_file):
        problems.append("stderr_hash mismatch")
    elif "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY" in stderr_file.read_text(encoding="utf-8"):
        problems.append("redacted stderr still contains high-entropy token")
    if raw_stderr.exists():
        problems.append("raw stderr file still exists")
    if problems:
        print(f"  FAIL wrapper secret-stderr redaction: {problems}")
        failures.append("wrapper-secret-stderr-redaction")
    else:
        print("  PASS wrapper secret-stderr records sanitized stderr artifact")
    run_verified(failures, "wrapper-secret-stderr-verify", 0, intent, result)


def run_wrapper_invalid_intent_case(
    failures,
    tmp_root: Path,
    stub: Path,
    name: str,
    *,
    family: str = "glm",
    expected_provider: str = "glm",
    serving_provider: str = "zai",
    opencode_provider_id: str = "zai",
    expected_model: str = MODEL,
    model_ref: str = MODEL_REF,
    base_url_env: str = "OPENCODE_BASE_URL",
    api_key_env: str = "OPENCODE_API_KEY",
    diagnostic: str,
):
    intent, result, prompt, artifact = make_wrapper_intent(
        tmp_root,
        name,
        family=family,
        expected_provider=expected_provider,
        serving_provider=serving_provider,
        opencode_provider_id=opencode_provider_id,
        expected_model=expected_model,
        model_ref=model_ref,
        base_url_env=base_url_env,
        api_key_env=api_key_env,
    )
    env = os.environ.copy()
    env["OPENCODE_FIXTURE_MODE"] = "happy"
    env["OPENCODE_FIXTURE_FAMILY"] = family
    env["OPENCODE_FIXTURE_API_KEY_ENV"] = api_key_env
    if base_url_env:
        env[base_url_env] = (
            "https://api.neuralwatt.com/v1"
            if serving_provider == "neuralwatt"
            else "https://api.zai.example/v1"
        )
    if api_key_env:
        env[api_key_env] = "fixture-api-key"
    proc = subprocess.run(
        [
            "bash",
            str(DISPATCH),
            "--family",
            family,
            "--expected-cli",
            "opencode",
            "--lens",
            "peer",
            "--prompt-file",
            rel(prompt),
            "--model",
            expected_model,
            "--dispatch-id",
            f"s3-wrapper-{name}",
            "--artifact-path",
            rel(artifact),
            "--intent-file",
            rel(intent),
            "--result-file",
            rel(result),
            "--cli-binary",
            str(stub),
            "--test-mode",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    combined = proc.stdout + proc.stderr
    if proc.returncode == 64 and diagnostic in combined and not result.exists():
        print(f"  PASS wrapper {name} invalid intent rejected")
    else:
        print(f"  FAIL wrapper {name} invalid intent rc={proc.returncode}")
        print(f"    stdout: {proc.stdout[:500]}")
        print(f"    stderr: {proc.stderr[:500]}")
        failures.append(f"wrapper-{name}-invalid-intent")


F38_PROMOTE_SOURCE = "opencode_written_file_promoted"


def _load_single_row(result: Path):
    if not result.exists():
        return None
    data = yaml.safe_load(result.read_text(encoding="utf-8")) or {}
    rows = data.get("results") or []
    return rows[0] if len(rows) == 1 else None


def make_f38_intent(adopter: Path, name: str, tuple_kwargs: dict, *, artifact_subdir: str = ""):
    """Build a wrapper dispatch intent rooted at an EXTERNAL adopter dir
    (outside the framework checkout). Returns adopter-relative path strings
    so OpenCode's write-messages and the promoted-path receipt stay short
    and low-entropy (a real adopter writes to short repo paths)."""
    rb = adopter / "review-board"
    did = f"s3-wrapper-{name}"
    prompt = rb / ".prompts" / f"{did}.md"
    art_dir = rb / artifact_subdir if artifact_subdir else rb
    artifact = art_dir / f"{did}.md"
    art_rel = f"review-board/{artifact_subdir}/{did}.md" if artifact_subdir else f"review-board/{did}.md"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"
    write_text(prompt, "Review the F38 OpenCode wrapper fixture.\n")
    dispatch = {
        "dispatch_id": did,
        "family": tuple_kwargs["family"],
        "role": "peer",
        "review_mode": "focused-adversarial",
        "expected_provider": tuple_kwargs["expected_provider"],
        "expected_cli": "opencode",
        "expected_model": tuple_kwargs["expected_model"],
        "expected_artifact": art_rel,
        "evidence_cap": "static-inspection",
        "dispatch_method": "external-cli",
        "advisory_only": True,
        "advisory_mode": "route",
        "advisory_reason": "F38 fixture pins OpenCode written-file promotion",
        "serving_provider": tuple_kwargs["serving_provider"],
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": "self-asserted-router",
        "opencode_provider_id": tuple_kwargs["opencode_provider_id"],
        "opencode_model_ref": tuple_kwargs["model_ref"],
        "opencode_base_url_env": tuple_kwargs["base_url_env"],
        "opencode_api_key_env": tuple_kwargs["api_key_env"],
        "endpoint_origin_label": tuple_kwargs["serving_provider"],
    }
    write_yaml(
        intent,
        {
            "manifest_version": "1.13.0",
            "authoring_session_family": "codex",
            "artifact_root": "review-board",
            "dispatches": [dispatch],
        },
    )
    return intent, result, prompt, artifact, did


def _f38_env(tuple_kwargs: dict, mode: str) -> dict:
    env = os.environ.copy()
    env["OPENCODE_FIXTURE_MODE"] = mode
    env["OPENCODE_FIXTURE_FAMILY"] = tuple_kwargs["family"]
    ake = tuple_kwargs.get("api_key_env", "OPENCODE_API_KEY")
    bue = tuple_kwargs.get("base_url_env", "OPENCODE_BASE_URL")
    env["OPENCODE_FIXTURE_API_KEY_ENV"] = ake
    env[bue] = (
        "https://api.neuralwatt.com/v1"
        if tuple_kwargs.get("serving_provider") == "neuralwatt"
        else "https://api.zai.example/v1"
    )
    env[ake] = "fixture-api-key"
    return env


def _f38_invoke(stub: Path, adopter: Path, did: str, tuple_kwargs, intent, result, prompt, artifact, env):
    def arel(p):
        return str(Path(p).resolve().relative_to(adopter.resolve()))

    argv = [
        "bash",
        str(DISPATCH),
        "--family",
        tuple_kwargs["family"],
        "--expected-cli",
        "opencode",
        "--lens",
        "peer",
        "--prompt-file",
        arel(prompt),
        "--model",
        tuple_kwargs["expected_model"],
        "--dispatch-id",
        did,
        "--artifact-path",
        arel(artifact),
        "--intent-file",
        arel(intent),
        "--result-file",
        arel(result),
        "--cli-binary",
        str(stub),
        "--test-mode",
        "--adopter-root",
        str(adopter),
    ]
    proc = subprocess.run(argv, cwd=adopter, capture_output=True, text=True, env=env)
    return proc, _load_single_row(result)


def run_f38_promote(failures, adopter, stub, name, tuple_kwargs, *, emit_path: bool):
    """OpenCode wrote a verdict-shaped SIBLING file; F38 must promote it."""
    fam = tuple_kwargs["family"]
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    rb = artifact.parent
    # emit_path -> a name NOT in the bounded set, forcing write-message parse.
    # bounded   -> exactly <artifact_dir>/<dispatch_id>.review.md (bounded set).
    sibling = rb / (f"opencode-out.review.md" if emit_path else f"{did}.review.md")
    sibling_rel = str(sibling.relative_to(adopter))
    body = verdict_text(f"OpenCode sibling verdict {name}", family=fam)
    env = _f38_env(tuple_kwargs, "wrote-file")
    env["OPENCODE_FIXTURE_OUTFILE"] = sibling_rel
    env["OPENCODE_FIXTURE_OUTBODY"] = body
    env["OPENCODE_FIXTURE_EMIT_PATH"] = "1" if emit_path else "0"
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"f38-promote-{name}"
    if proc.returncode != 0 or row is None:
        print(f"  FAIL {label} rc={proc.returncode}")
        print(f"    stderr: {proc.stderr[:400]}")
        failures.append(f"{label}-rc")
        return
    problems = []
    if row.get("status") != "completed":
        problems.append(f"status={row.get('status')!r}")
    if row.get("opencode_advisory_route") is not True:
        problems.append("advisory_route!=true")
    if row.get("artifact_source") != F38_PROMOTE_SOURCE:
        problems.append(f"artifact_source={row.get('artifact_source')!r}")
    if row.get("opencode_promoted_artifact_path") != sibling_rel:
        problems.append(f"promoted_path={row.get('opencode_promoted_artifact_path')!r}")
    if not artifact.exists():
        problems.append("expected artifact not promoted on disk")
    else:
        disk = artifact.read_text(encoding="utf-8")
        if disk != body:
            problems.append("promoted bytes != validated sibling bytes")
        if row.get("opencode_promoted_artifact_sha256") != result_sha(artifact):
            problems.append("opencode_promoted_artifact_sha256 mismatch")
        if row.get("artifact_sha256") != result_sha(artifact):
            problems.append("artifact_sha256 mismatch")
    if problems:
        print(f"  FAIL {label}: {problems} row={row!r}")
        failures.append(label)
    else:
        disc = "write-message" if emit_path else "bounded-set"
        print(f"  PASS {label} promoted via {disc} -> {F38_PROMOTE_SOURCE}")
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)


def run_f38_reject_body(failures, adopter, stub, name, tuple_kwargs, *, body):
    """Stub wrote a sibling whose CONTENT must block promotion (non-verdict,
    secret, or frontmatter mismatch). F38 fails closed -> malformed-output."""
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    sibling = artifact.parent / "opencode-out.review.md"
    env = _f38_env(tuple_kwargs, "wrote-file")
    env["OPENCODE_FIXTURE_OUTFILE"] = str(sibling.relative_to(adopter))
    env["OPENCODE_FIXTURE_OUTBODY"] = body
    env["OPENCODE_FIXTURE_EMIT_PATH"] = "1"
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"f38-reject-{name}"
    problems = []
    if proc.returncode != 1:
        problems.append(f"rc={proc.returncode} (wanted 1)")
    if row is None:
        problems.append("no result row")
    else:
        if row.get("status") != "failed":
            problems.append(f"status={row.get('status')!r}")
        if row.get("opencode_dispatch_failure_class") != "malformed-output":
            problems.append(f"failure_class={row.get('opencode_dispatch_failure_class')!r}")
        if row.get("artifact_source") == F38_PROMOTE_SOURCE:
            problems.append("artifact was promoted despite invalid candidate")
    if artifact.exists():
        problems.append("expected artifact exists (should not have been promoted)")
    if problems:
        print(f"  FAIL {label}: {problems}")
        print(f"    stderr: {proc.stderr[:300]}")
        failures.append(label)
    else:
        print(f"  PASS {label} fail-closed (no promotion, malformed-output)")
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)


def run_f38_reject_path(failures, adopter, stub, name, tuple_kwargs, *, prestage):
    """Stub ANNOUNCES an attacker-controlled path (pre-staged by `prestage`)
    that must be rejected by containment / symlink gates -> malformed-output."""
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    announce, cleanup = prestage(adopter, did, artifact)
    env = _f38_env(tuple_kwargs, "announce-only")
    env["OPENCODE_FIXTURE_ANNOUNCE"] = announce
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"f38-reject-{name}"
    problems = []
    if proc.returncode != 1:
        problems.append(f"rc={proc.returncode} (wanted 1)")
    if row is None:
        problems.append("no result row")
    elif row.get("artifact_source") == F38_PROMOTE_SOURCE:
        problems.append("attacker path was promoted")
    if artifact.exists():
        problems.append("expected artifact exists (should not have been promoted)")
    if problems:
        print(f"  FAIL {label}: {problems}")
        print(f"    stderr: {proc.stderr[:300]}")
        failures.append(label)
    else:
        print(f"  PASS {label} attacker candidate rejected (no promotion)")
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)
    if cleanup:
        cleanup()


def run_f38_reject_stale(failures, adopter, stub, name, tuple_kwargs):
    """A verdict-shaped sibling at the bounded-set location PRE-EXISTS this
    dispatch (mtime before dispatch start) and the CLI produces nothing new.
    F38's freshness gate must refuse to promote the stale file (no
    fabrication of this run's verdict) -> malformed-output."""
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    # Stale verdict file at the bounded-set discovery location, aged well
    # before the dispatch starts.
    stale = artifact.parent / f"{did}.review.md"
    write_text(stale, verdict_text("Stale leftover verdict", family=tuple_kwargs["family"]))
    old = 1_700_000_000  # fixed epoch far in the past
    os.utime(stale, (old, old))
    env = _f38_env(tuple_kwargs, "malformed-output")  # CLI writes nothing new this run
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"f38-reject-{name}"
    problems = []
    if proc.returncode != 1:
        problems.append(f"rc={proc.returncode} (wanted 1)")
    if row is None:
        problems.append("no result row")
    else:
        if row.get("artifact_source") == F38_PROMOTE_SOURCE:
            problems.append("stale file was promoted")
        if row.get("opencode_dispatch_failure_class") != "malformed-output":
            problems.append(f"failure_class={row.get('opencode_dispatch_failure_class')!r}")
    if artifact.exists():
        problems.append("expected artifact exists (stale file should not have been promoted)")
    if problems:
        print(f"  FAIL {label}: {problems}")
        print(f"    stderr: {proc.stderr[:300]}")
        failures.append(label)
    else:
        print(f"  PASS {label} stale sibling not promoted (freshness gate)")
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)


def run_f38_reject_dest_symlink(failures, adopter, stub, name, tuple_kwargs):
    """The CLI plants a symlink at a PARENT of the expected artifact path
    mid-run, then writes a valid sibling. F38's destination-side TOCTOU
    guard must refuse to write/delete through the planted parent symlink."""
    intent, result, prompt, artifact, did = make_f38_intent(
        adopter, name, tuple_kwargs, artifact_subdir="out"
    )
    sibling = adopter / "review-board" / "opencode-out.review.md"  # NOT under out/
    evil_target = Path("/tmp/f38destevil")
    evil_target.mkdir(parents=True, exist_ok=True)
    env = _f38_env(tuple_kwargs, "plant-parent-symlink")
    env["OPENCODE_FIXTURE_OUTFILE"] = str(sibling.relative_to(adopter))
    env["OPENCODE_FIXTURE_OUTBODY"] = verdict_text("valid sibling", family=tuple_kwargs["family"])
    env["OPENCODE_FIXTURE_PLANT_LINK"] = "review-board/out"
    env["OPENCODE_FIXTURE_PLANT_TARGET"] = str(evil_target)
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"f38-reject-{name}"
    problems = []
    if proc.returncode != 1:
        problems.append(f"rc={proc.returncode} (wanted 1)")
    if row is not None and row.get("artifact_source") == F38_PROMOTE_SOURCE:
        problems.append("promoted through a parent symlink")
    # The promoted bytes must NOT have been written through the symlink.
    if (evil_target / f"{did}.md").exists():
        problems.append("wrote through parent symlink to outside the adopter root")
    if problems:
        print(f"  FAIL {label}: {problems}")
        print(f"    stderr: {proc.stderr[:300]}")
        failures.append(label)
    else:
        print(f"  PASS {label} parent-symlink dest rejected (no out-of-root write)")
    # Defense in depth: the verifier independently rejects the still-planted
    # parent symlink on the expected artifact path (rc 1).
    run_verified(
        failures, f"{label}-verify", 1, intent, result,
        needles=["traverses a symlink"], adopter_root=adopter,
    )
    shutil.rmtree(evil_target, ignore_errors=True)


def run_f38_worker_file(failures, adopter, stub, name, tuple_kwargs):
    """OpenCode wrote directly to the expected --artifact-path: worker_file,
    no F38 promotion."""
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    body = verdict_text(f"OpenCode direct verdict {name}", family=tuple_kwargs["family"])
    env = _f38_env(tuple_kwargs, "direct-artifact")
    env["OPENCODE_FIXTURE_DIRECT_ARTIFACT"] = str(artifact.relative_to(adopter))
    env["OPENCODE_FIXTURE_OUTBODY"] = body
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"f38-worker-{name}"
    problems = []
    if proc.returncode != 0 or row is None:
        problems.append(f"rc={proc.returncode}")
    elif row.get("status") != "completed":
        problems.append(f"status={row.get('status')!r}")
    elif row.get("artifact_source") != "worker_file":
        problems.append(f"artifact_source={row.get('artifact_source')!r} (wanted worker_file)")
    if problems:
        print(f"  FAIL {label}: {problems}")
        print(f"    stderr: {proc.stderr[:300]}")
        failures.append(label)
    else:
        print(f"  PASS {label} direct write -> worker_file (no promotion)")
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)


def run_f38_stdout_unaffected(failures, adopter, stub, name, tuple_kwargs):
    """Existing behavior: when OpenCode streams a verdict to stdout, F36
    promotes it (raw_transcript_promoted) — F38 must NOT change that."""
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    env = _f38_env(tuple_kwargs, "happy")  # stub streams a verdict to stdout
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"f38-stdout-{name}"
    if proc.returncode == 0 and row and row.get("status") == "completed" and (
        row.get("artifact_source") == "raw_transcript_promoted"
    ):
        print(f"  PASS {label} stdout path still -> raw_transcript_promoted")
    else:
        print(f"  FAIL {label} rc={proc.returncode} src={row and row.get('artifact_source')!r}")
        failures.append(label)
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)


def run_opencode_fenced_stdout(failures, adopter, stub, name, tuple_kwargs):
    """Real-bug repro: OpenCode streams the whole verdict to stdout wrapped in
    a ```markdown fence. F36 must strip the fence and promote the de-fenced
    verdict as raw_transcript_promoted (NOT malformed-output)."""
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    env = _f38_env(tuple_kwargs, "fenced-stdout")
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"opencode-fenced-{name}"
    problems = []
    if proc.returncode != 0 or row is None:
        problems.append(f"rc={proc.returncode}")
    else:
        if row.get("status") != "completed":
            problems.append(f"status={row.get('status')!r}")
        if row.get("artifact_source") != "raw_transcript_promoted":
            problems.append(f"artifact_source={row.get('artifact_source')!r} (wanted raw_transcript_promoted)")
        if row.get("opencode_dispatch_failure_class"):
            problems.append(f"failure_class={row.get('opencode_dispatch_failure_class')!r}")
        if not artifact.exists():
            problems.append("artifact not written")
        else:
            disk = artifact.read_text(encoding="utf-8")
            if "```" in disk:
                problems.append("promoted artifact still contains a markdown fence")
            if not disk.startswith("---"):
                problems.append("promoted artifact does not start with frontmatter")
            if row.get("artifact_sha256") != result_sha(artifact):
                problems.append("artifact_sha256 != on-disk hash")
            if row.get("promoted_artifact_sha256") and row.get("promoted_artifact_sha256") != result_sha(artifact):
                problems.append("promoted_artifact_sha256 != on-disk hash")
    if problems:
        print(f"  FAIL {label}: {problems}")
        print(f"    stderr: {proc.stderr[:300]}")
        failures.append(label)
    else:
        print(f"  PASS {label} fenced stdout de-fenced -> raw_transcript_promoted")
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)


def run_opencode_temp_escape(failures, adopter, stub, name, tuple_kwargs):
    """Faithful repro of real OpenCode + GLM writing the verdict to its own
    temp scratch dir OUTSIDE the adopter root and announcing it. The framework
    must REFUSE to promote an outside-root file (containment fail-closed)."""
    intent, result, prompt, artifact, did = make_f38_intent(adopter, name, tuple_kwargs)
    escape = Path("/tmp/opencode-escape") / "review.md"  # outside the adopter root
    env = _f38_env(tuple_kwargs, "temp-escape")
    env["OPENCODE_FIXTURE_ESCAPE_PATH"] = str(escape)
    env["OPENCODE_FIXTURE_OUTBODY"] = verdict_text("Temp-escape verdict", family=tuple_kwargs["family"])
    proc, row = _f38_invoke(stub, adopter, did, tuple_kwargs, intent, result, prompt, artifact, env)
    label = f"opencode-temp-escape-{name}"
    problems = []
    if proc.returncode != 1:
        problems.append(f"rc={proc.returncode} (wanted 1)")
    if row is None:
        problems.append("no result row")
    else:
        if row.get("status") != "failed":
            problems.append(f"status={row.get('status')!r}")
        if row.get("opencode_dispatch_failure_class") != "malformed-output":
            problems.append(f"failure_class={row.get('opencode_dispatch_failure_class')!r}")
        if row.get("artifact_source") == F38_PROMOTE_SOURCE:
            problems.append("outside-root temp file was promoted")
    if artifact.exists():
        problems.append("expected artifact exists (outside-root file must NOT be promoted)")
    if problems:
        print(f"  FAIL {label}: {problems}")
        print(f"    stderr: {proc.stderr[:300]}")
        failures.append(label)
    else:
        print(f"  PASS {label} outside-root temp write refused (fail-closed)")
    run_verified(failures, f"{label}-verify", 0, intent, result, adopter_root=adopter)
    shutil.rmtree(escape.parent, ignore_errors=True)


def main() -> int:
    print("::: model-routing-opencode-fixture :::")
    failures: list[str] = []

    with tempfile.TemporaryDirectory(prefix=".model-routing-opencode-", dir=ROOT / "examples") as td:
        tmp_root = Path(td)
        qwen_kwargs = {
            "family": "qwen",
            "expected_provider": "qwen",
            "expected_model": QWEN_MODEL,
            "model_ref": QWEN_MODEL_REF,
            "opencode_provider_id": "neuralwatt",
            "serving_provider": "neuralwatt",
            "endpoint_label": "neuralwatt",
            "base_url_env": "NEURALWATT_BASE_URL",
            "api_key_env": "NEURALWATT_API_KEY",
        }
        glm_neuralwatt_kwargs = {
            "family": "glm",
            "expected_provider": "glm",
            "expected_model": GLM_NEURALWATT_MODEL,
            "model_ref": GLM_NEURALWATT_MODEL_REF,
            "opencode_provider_id": "neuralwatt",
            "serving_provider": "neuralwatt",
            "endpoint_label": "neuralwatt",
            "base_url_env": "NEURALWATT_BASE_URL",
            "api_key_env": "NEURALWATT_API_KEY",
        }

        happy_intent, happy_result = build_case(tmp_root, "happy-route")
        proc = run_verified(
            failures,
            "happy-route",
            0,
            happy_intent,
            happy_result,
            needles=["PASS advisory route"],
        )
        if "zai" in (proc.stdout + proc.stderr) and "opencode" in (proc.stdout + proc.stderr):
            print("  PASS happy-route records route substrate without provider cardinality promotion")

        glm_neuralwatt_happy_intent, glm_neuralwatt_happy_result = build_case(
            tmp_root,
            "glm-neuralwatt-happy-route",
            **glm_neuralwatt_kwargs,
        )
        proc = run_verified(
            failures,
            "glm-neuralwatt-happy-route",
            0,
            glm_neuralwatt_happy_intent,
            glm_neuralwatt_happy_result,
            needles=["PASS advisory route"],
        )
        if "neuralwatt" in (proc.stdout + proc.stderr) and "opencode" in (proc.stdout + proc.stderr):
            print("  PASS glm-neuralwatt route records serving provider without cardinality promotion")

        qwen_happy_intent, qwen_happy_result = build_case(
            tmp_root,
            "qwen-neuralwatt-happy-route",
            **qwen_kwargs,
        )
        proc = run_verified(
            failures,
            "qwen-neuralwatt-happy-route",
            0,
            qwen_happy_intent,
            qwen_happy_result,
            needles=["PASS advisory route"],
        )
        if "neuralwatt" in (proc.stdout + proc.stderr) and "opencode" in (proc.stdout + proc.stderr):
            print("  PASS qwen-neuralwatt route records serving provider without cardinality promotion")

        opencode_family_intent, opencode_family_result = build_case(
            tmp_root,
            "family-opencode-rejected",
            family="opencode",
            expected_provider="opencode",
            result_family="opencode",
            execution_provider="opencode",
            artifact_leak="",
        )
        run_verified(
            failures,
            "family-opencode-rejected",
            1,
            opencode_family_intent,
            opencode_family_result,
            needles=["family 'opencode' is not a review family"],
        )

        neuralwatt_family_intent, neuralwatt_family_result = build_case(
            tmp_root,
            "family-neuralwatt-rejected",
            family="neuralwatt",
            expected_provider="neuralwatt",
            expected_model=QWEN_MODEL,
            model_ref=QWEN_MODEL_REF,
            opencode_provider_id="neuralwatt",
            serving_provider="neuralwatt",
            endpoint_label="neuralwatt",
            result_family="neuralwatt",
            execution_provider="neuralwatt",
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
        )
        run_verified(
            failures,
            "family-neuralwatt-rejected",
            1,
            neuralwatt_family_intent,
            neuralwatt_family_result,
            needles=["family 'neuralwatt' is not a review family"],
        )

        no_mode_intent, no_mode_result = build_case(
            tmp_root,
            "without-route-mode",
            intent_extra={"advisory_mode": ""},
        )
        run_verified(
            failures,
            "without-route-mode",
            1,
            no_mode_intent,
            no_mode_result,
            needles=["expected_cli=opencode requires"],
        )

        qwen_wrong_provider_intent, qwen_wrong_provider_result = build_case(
            tmp_root,
            "qwen-nonneuralwatt-provider-rejected",
            family="qwen",
            expected_provider="qwen",
            expected_model=QWEN_MODEL,
            model_ref=f"zai/{QWEN_MODEL}",
            opencode_provider_id="zai",
            serving_provider="zai",
            endpoint_label="zai",
        )
        run_verified(
            failures,
            "qwen-nonneuralwatt-provider-rejected",
            1,
            qwen_wrong_provider_intent,
            qwen_wrong_provider_result,
            needles=["requires serving_provider=neuralwatt"],
        )

        forged_intent, forged_result = build_case(
            tmp_root,
            "forged-first-party",
            intent_extra={"evidence_trust_tier": "first-party-native"},
            result_extra={"evidence_trust_tier": "first-party-native"},
        )
        run_verified(
            failures,
            "forged-first-party",
            1,
            forged_intent,
            forged_result,
            needles=["first-party-native"],
        )

        serving_provider_cardinality_intent, serving_provider_cardinality_result = build_case(
            tmp_root,
            "serving-provider-cardinality",
            execution_provider="zai",
        )
        run_verified(
            failures,
            "serving-provider-cardinality",
            1,
            serving_provider_cardinality_intent,
            serving_provider_cardinality_result,
            needles=["execution_provider"],
        )

        qwen_serving_provider_cardinality_intent, qwen_serving_provider_cardinality_result = build_case(
            tmp_root,
            "qwen-serving-provider-cardinality",
            execution_provider="neuralwatt",
            **qwen_kwargs,
        )
        run_verified(
            failures,
            "qwen-serving-provider-cardinality",
            1,
            qwen_serving_provider_cardinality_intent,
            qwen_serving_provider_cardinality_result,
            needles=["execution_provider"],
        )

        glm_neuralwatt_serving_provider_cardinality_intent, glm_neuralwatt_serving_provider_cardinality_result = build_case(
            tmp_root,
            "glm-neuralwatt-serving-provider-cardinality",
            execution_provider="neuralwatt",
            **glm_neuralwatt_kwargs,
        )
        run_verified(
            failures,
            "glm-neuralwatt-serving-provider-cardinality",
            1,
            glm_neuralwatt_serving_provider_cardinality_intent,
            glm_neuralwatt_serving_provider_cardinality_result,
            needles=["execution_provider"],
        )

        non_glm_expected_intent, non_glm_expected_result = build_case(
            tmp_root,
            "non-glm-expected-model",
            expected_model="gpt-4o-mini",
            model_ref="zai/gpt-4o-mini",
            result_model_id="gpt-4o-mini",
            result_resolved_model="gpt-4o-mini",
            result_model_candidate_list=["gpt-4o-mini"],
        )
        run_verified(
            failures,
            "non-glm-expected-model",
            1,
            non_glm_expected_intent,
            non_glm_expected_result,
            needles=["not in GLM lineage"],
        )

        glm_neuralwatt_non_glm_kwargs = {
            **glm_neuralwatt_kwargs,
            "expected_model": QWEN_MODEL,
            "model_ref": QWEN_MODEL_REF,
        }
        glm_neuralwatt_non_glm_expected_intent, glm_neuralwatt_non_glm_expected_result = build_case(
            tmp_root,
            "glm-neuralwatt-non-glm-expected-model",
            **glm_neuralwatt_non_glm_kwargs,
            result_model_id=QWEN_MODEL,
            result_resolved_model=QWEN_MODEL,
            result_model_candidate_list=[QWEN_MODEL],
        )
        run_verified(
            failures,
            "glm-neuralwatt-non-glm-expected-model",
            1,
            glm_neuralwatt_non_glm_expected_intent,
            glm_neuralwatt_non_glm_expected_result,
            needles=["not in GLM lineage"],
        )

        non_qwen_expected_intent, non_qwen_expected_result = build_case(
            tmp_root,
            "non-qwen-expected-model",
            family="qwen",
            expected_provider="qwen",
            expected_model="glm-5.2",
            model_ref="neuralwatt/glm-5.2",
            opencode_provider_id="neuralwatt",
            serving_provider="neuralwatt",
            endpoint_label="neuralwatt",
            result_model_id="glm-5.2",
            result_resolved_model="glm-5.2",
            result_model_candidate_list=["glm-5.2"],
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
        )
        run_verified(
            failures,
            "non-qwen-expected-model",
            1,
            non_qwen_expected_intent,
            non_qwen_expected_result,
            needles=["not in QWEN lineage"],
        )

        glm_neuralwatt_missing_env_kwargs = {
            **glm_neuralwatt_kwargs,
            "base_url_env": "",
            "api_key_env": "",
        }
        glm_neuralwatt_missing_env_intent, glm_neuralwatt_missing_env_result = build_case(
            tmp_root,
            "glm-neuralwatt-missing-env-metadata",
            **glm_neuralwatt_missing_env_kwargs,
        )
        run_verified(
            failures,
            "glm-neuralwatt-missing-env-metadata",
            1,
            glm_neuralwatt_missing_env_intent,
            glm_neuralwatt_missing_env_result,
            needles=["opencode_base_url_env=NEURALWATT_BASE_URL"],
        )

        glm_neuralwatt_env_without_provider_intent, glm_neuralwatt_env_without_provider_result = build_case(
            tmp_root,
            "glm-neuralwatt-env-without-provider-rejected",
            family="glm",
            expected_provider="glm",
            expected_model=GLM_NEURALWATT_MODEL,
            model_ref=MODEL_REF,
            opencode_provider_id="zai",
            serving_provider="zai",
            endpoint_label="zai",
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
        )
        run_verified(
            failures,
            "glm-neuralwatt-env-without-provider-rejected",
            1,
            glm_neuralwatt_env_without_provider_intent,
            glm_neuralwatt_env_without_provider_result,
            needles=["requires serving_provider=neuralwatt"],
        )

        glm_neuralwatt_provider_prefix_kwargs = {
            **glm_neuralwatt_kwargs,
            "model_ref": MODEL_REF,
        }
        glm_neuralwatt_provider_prefix_intent, glm_neuralwatt_provider_prefix_result = build_case(
            tmp_root,
            "glm-neuralwatt-provider-prefix-mismatch",
            **glm_neuralwatt_provider_prefix_kwargs,
            result_model_ref=MODEL_REF,
        )
        run_verified(
            failures,
            "glm-neuralwatt-provider-prefix-mismatch",
            1,
            glm_neuralwatt_provider_prefix_intent,
            glm_neuralwatt_provider_prefix_result,
            needles=["provider must match opencode_provider_id"],
        )

        glm_neuralwatt_slash_kwargs = {
            **glm_neuralwatt_kwargs,
            "model_ref": "neuralwatt/glm-5.2/qwen3",
        }
        glm_neuralwatt_slash_launder_intent, glm_neuralwatt_slash_launder_result = build_case(
            tmp_root,
            "glm-neuralwatt-slash-launder-rejected",
            **glm_neuralwatt_slash_kwargs,
            result_model_ref="neuralwatt/glm-5.2/qwen3",
        )
        run_verified(
            failures,
            "glm-neuralwatt-slash-launder-rejected",
            1,
            glm_neuralwatt_slash_launder_intent,
            glm_neuralwatt_slash_launder_result,
            needles=["is not in GLM lineage"],
        )

        glm_neuralwatt_inverse_slash_kwargs = {
            **glm_neuralwatt_kwargs,
            "model_ref": "neuralwatt/glm-5.2/glm-4.6",
        }
        glm_neuralwatt_inverse_slash_intent, glm_neuralwatt_inverse_slash_result = build_case(
            tmp_root,
            "glm-neuralwatt-inverse-slash-launder-rejected",
            **glm_neuralwatt_inverse_slash_kwargs,
            result_model_ref="neuralwatt/glm-5.2/glm-4.6",
        )
        run_verified(
            failures,
            "glm-neuralwatt-inverse-slash-launder-rejected",
            1,
            glm_neuralwatt_inverse_slash_intent,
            glm_neuralwatt_inverse_slash_result,
            needles=["is not in GLM lineage"],
        )

        qwen_slash_kwargs = {**qwen_kwargs, "model_ref": "neuralwatt/qwen/glm-4.6"}
        qwen_slash_launder_intent, qwen_slash_launder_result = build_case(
            tmp_root,
            "qwen-slash-launder-rejected",
            **qwen_slash_kwargs,
            result_model_ref="neuralwatt/qwen/glm-4.6",
        )
        run_verified(
            failures,
            "qwen-slash-launder-rejected",
            1,
            qwen_slash_launder_intent,
            qwen_slash_launder_result,
            needles=["is not in QWEN lineage"],
        )

        qwen_inverse_slash_kwargs = {**qwen_kwargs, "model_ref": "neuralwatt/glm-4.6/qwen3"}
        qwen_inverse_slash_intent, qwen_inverse_slash_result = build_case(
            tmp_root,
            "qwen-inverse-slash-launder-rejected",
            **qwen_inverse_slash_kwargs,
            result_model_ref="neuralwatt/glm-4.6/qwen3",
        )
        run_verified(
            failures,
            "qwen-inverse-slash-launder-rejected",
            1,
            qwen_inverse_slash_intent,
            qwen_inverse_slash_result,
            needles=["is not in QWEN lineage"],
        )

        provider_config_model_ref_intent, provider_config_model_ref_result = build_case(
            tmp_root,
            "provider-config-model-ref-mismatch",
            **qwen_kwargs,
            result_extra={
                "provider_config_redacted": {
                    "provider_id": "neuralwatt",
                    "model_ref": "neuralwatt/qwen/glm-4.6",
                    "npm": "@ai-sdk/openai-compatible",
                    "options": {
                        "baseURL": "<redacted>",
                        "baseURL_env": "NEURALWATT_BASE_URL",
                        "apiKey": "<redacted:env>",
                        "apiKey_env": "NEURALWATT_API_KEY",
                    },
                }
            },
        )
        run_verified(
            failures,
            "provider-config-model-ref-mismatch",
            1,
            provider_config_model_ref_intent,
            provider_config_model_ref_result,
            needles=["provider_config_redacted.model_ref"],
        )

        provider_config_base_env_intent, provider_config_base_env_result = build_case(
            tmp_root,
            "provider-config-base-env-mismatch",
            **qwen_kwargs,
            result_extra={
                "provider_config_redacted": {
                    "provider_id": "neuralwatt",
                    "model_ref": QWEN_MODEL_REF,
                    "npm": "@ai-sdk/openai-compatible",
                    "options": {
                        "baseURL": "<redacted>",
                        "baseURL_env": "ZAI_BASE_URL",
                        "apiKey": "<redacted:env>",
                        "apiKey_env": "NEURALWATT_API_KEY",
                    },
                }
            },
        )
        run_verified(
            failures,
            "provider-config-base-env-mismatch",
            1,
            provider_config_base_env_intent,
            provider_config_base_env_result,
            needles=["provider_config_redacted.options.baseURL_env"],
        )

        provider_config_key_env_intent, provider_config_key_env_result = build_case(
            tmp_root,
            "provider-config-key-env-mismatch",
            **qwen_kwargs,
            result_extra={
                "provider_config_redacted": {
                    "provider_id": "neuralwatt",
                    "model_ref": QWEN_MODEL_REF,
                    "npm": "@ai-sdk/openai-compatible",
                    "options": {
                        "baseURL": "<redacted>",
                        "baseURL_env": "NEURALWATT_BASE_URL",
                        "apiKey": "<redacted:env>",
                        "apiKey_env": "ZAI_API_KEY",
                    },
                }
            },
        )
        run_verified(
            failures,
            "provider-config-key-env-mismatch",
            1,
            provider_config_key_env_intent,
            provider_config_key_env_result,
            needles=["provider_config_redacted.options.apiKey_env"],
        )

        glm_neuralwatt_provider_config_base_env_intent, glm_neuralwatt_provider_config_base_env_result = build_case(
            tmp_root,
            "glm-neuralwatt-provider-config-base-env-mismatch",
            **glm_neuralwatt_kwargs,
            result_extra={
                "provider_config_redacted": {
                    "provider_id": "neuralwatt",
                    "model_ref": GLM_NEURALWATT_MODEL_REF,
                    "npm": "@ai-sdk/openai-compatible",
                    "options": {
                        "baseURL": "<redacted>",
                        "baseURL_env": "ZAI_BASE_URL",
                        "apiKey": "<redacted:env>",
                        "apiKey_env": "NEURALWATT_API_KEY",
                    },
                }
            },
        )
        run_verified(
            failures,
            "glm-neuralwatt-provider-config-base-env-mismatch",
            1,
            glm_neuralwatt_provider_config_base_env_intent,
            glm_neuralwatt_provider_config_base_env_result,
            needles=["provider_config_redacted.options.baseURL_env"],
        )

        malformed_model_ref_intent, malformed_model_ref_result = build_case(
            tmp_root,
            "malformed-model-ref-result",
            result_model_ref="zai/glm 5.2",
        )
        run_verified(
            failures,
            "malformed-model-ref-result",
            1,
            malformed_model_ref_intent,
            malformed_model_ref_result,
            needles=["opencode_model_ref model segment has invalid characters"],
        )

        non_glm_model_ref_intent, non_glm_model_ref_result = build_case(
            tmp_root,
            "non-glm-model-ref-result",
            result_model_ref="zai/gpt-4o-mini",
        )
        run_verified(
            failures,
            "non-glm-model-ref-result",
            1,
            non_glm_model_ref_intent,
            non_glm_model_ref_result,
            needles=["is not in GLM lineage"],
        )

        non_glm_result_models_intent, non_glm_result_models_result = build_case(
            tmp_root,
            "non-glm-result-model-fields",
            result_model_id="gpt-4o-mini",
            result_resolved_model="gpt-4o-mini",
            result_model_candidate_list=[MODEL, "gpt-4o-mini"],
            result_extra={
                "model_used": "gpt-4o-mini",
                "primary_model_requested": "gpt-4o-mini",
            },
        )
        run_verified(
            failures,
            "non-glm-result-model-fields",
            1,
            non_glm_result_models_intent,
            non_glm_result_models_result,
            needles=["model_id='gpt-4o-mini'", "model_used='gpt-4o-mini'", "model_candidate_list"],
        )

        completed_failure_class_intent, completed_failure_class_result = build_case(
            tmp_root,
            "completed-with-failure-class",
            result_extra={"opencode_dispatch_failure_class": "timeout"},
        )
        run_verified(
            failures,
            "completed-with-failure-class",
            1,
            completed_failure_class_intent,
            completed_failure_class_result,
            needles=["only permitted"],
        )

        non_terminal_failure_class_intent, non_terminal_failure_class_result = build_case(
            tmp_root,
            "non-terminal-with-failure-class",
            result_extra={
                "status": "pending",
                "opencode_dispatch_failure_class": "timeout",
            },
        )
        run_verified(
            failures,
            "non-terminal-with-failure-class",
            1,
            non_terminal_failure_class_intent,
            non_terminal_failure_class_result,
            needles=["only permitted on failed"],
        )

        failed_without_class_intent, failed_without_class_result = build_case(
            tmp_root,
            "failed-without-class",
            result_extra={
                "status": "failed",
                "exit_code": 1,
                "artifact_sha256": "sha256:missing",
            },
        )
        run_verified(
            failures,
            "failed-without-class",
            1,
            failed_without_class_intent,
            failed_without_class_result,
            needles=["requires opencode_dispatch_failure_class"],
        )

        failed_out_of_enum_intent, failed_out_of_enum_result = build_case(
            tmp_root,
            "failed-out-of-enum",
            result_extra={
                "status": "failed",
                "exit_code": 1,
                "artifact_sha256": "sha256:missing",
                "opencode_dispatch_failure_class": "dns-failure",
            },
        )
        run_verified(
            failures,
            "failed-out-of-enum",
            1,
            failed_out_of_enum_intent,
            failed_out_of_enum_result,
            needles=["requires opencode_dispatch_failure_class"],
        )

        failed_bad_artifact_hash_intent, failed_bad_artifact_hash_result = build_case(
            tmp_root,
            "failed-with-non-missing-artifact-hash",
            result_extra={
                "status": "failed",
                "exit_code": 1,
                "opencode_dispatch_failure_class": "timeout",
            },
        )
        run_verified(
            failures,
            "failed-with-non-missing-artifact-hash",
            1,
            failed_bad_artifact_hash_intent,
            failed_bad_artifact_hash_result,
            needles=["artifact_sha256='sha256:missing'"],
        )

        failed_missing_artifact_hash_intent, failed_missing_artifact_hash_result = build_case(
            tmp_root,
            "failed-without-artifact-hash",
            result_extra={
                "status": "failed",
                "exit_code": 1,
                "opencode_dispatch_failure_class": "timeout",
            },
            result_drop_keys=["artifact_sha256"],
        )
        run_verified(
            failures,
            "failed-without-artifact-hash",
            1,
            failed_missing_artifact_hash_intent,
            failed_missing_artifact_hash_result,
            needles=["artifact_sha256='sha256:missing'"],
        )

        bad_provider_token_intent, bad_provider_token_result = build_case(
            tmp_root,
            "bad-provider-token-result",
            result_extra={
                "opencode_provider_id": "zai bad",
                "serving_provider": "zai bad",
                "opencode_model_ref": "zai bad/glm-5.2",
            },
        )
        run_verified(
            failures,
            "bad-provider-token-result",
            1,
            bad_provider_token_intent,
            bad_provider_token_result,
            needles=["opencode_provider_id must be a lowercase metadata token"],
        )

        missing_trust_tier_intent, missing_trust_tier_result = build_case(
            tmp_root,
            "missing-trust-tier",
            result_extra={"evidence_trust_tier": ""},
        )
        run_verified(
            failures,
            "missing-trust-tier",
            1,
            missing_trust_tier_intent,
            missing_trust_tier_result,
            needles=["self-asserted-router"],
        )

        missing_endpoint_intent, missing_endpoint_result = build_case(
            tmp_root,
            "missing-endpoint-audit",
            result_drop_keys=[
                "endpoint_origin_redacted",
                "endpoint_origin_hash",
                "endpoint_origin_label",
            ],
        )
        run_verified(
            failures,
            "missing-endpoint-audit",
            1,
            missing_endpoint_intent,
            missing_endpoint_result,
            needles=["endpoint audit metadata present"],
        )

        result_only_intent, result_only_result = build_case(
            tmp_root,
            "result-only-opencode-forgery",
            family="claude",
            expected_provider="claude",
            expected_cli="claude",
            expected_model="auto",
            result_family="claude",
            execution_provider="claude",
            execution_cli="opencode",
            result_model_id="auto",
            result_resolved_model="auto",
            result_model_candidate_list=[],
            intent_extra={"advisory_only": False, "advisory_mode": ""},
        )
        run_verified(
            failures,
            "result-only-opencode-forgery",
            1,
            result_only_intent,
            result_only_result,
            needles=["OpenCode route must"],
        )

        intent_only_intent, intent_only_result = build_case(
            tmp_root,
            "intent-only-opencode-forgery",
            execution_cli="claude",
            result_extra={"opencode_advisory_route": False},
        )
        run_verified(
            failures,
            "intent-only-opencode-forgery",
            1,
            intent_only_intent,
            intent_only_result,
            needles=["OpenCode route must"],
        )

        def nested_opencode_capability(manifest):
            manifest.setdefault("cli_capability_matrix", {}).setdefault("glm", {})["execution_clis"] = {
                "opencode": {
                    "expected_version_regex": "^opencode fixture",
                    "writes_files_non_interactively": False,
                }
            }

        def nested_qwen_opencode_capability(manifest):
            manifest.setdefault("cli_capability_matrix", {}).setdefault("qwen", {})["execution_clis"] = {
                "opencode": {
                    "expected_version_regex": "^opencode fixture",
                    "writes_files_non_interactively": False,
                }
            }

        def top_level_opencode_capability(manifest):
            manifest.setdefault("cli_capability_matrix", {})["opencode"] = {
                "execution_clis": {
                    "opencode": {
                        "expected_version_regex": "^opencode fixture",
                    }
                }
            }

        run_schema_manifest_case(
            failures,
            tmp_root,
            "cli-capability-glm-opencode-accepted",
            nested_opencode_capability,
            0,
        )
        run_schema_manifest_case(
            failures,
            tmp_root,
            "cli-capability-qwen-opencode-accepted",
            nested_qwen_opencode_capability,
            0,
        )
        run_schema_manifest_case(
            failures,
            tmp_root,
            "cli-capability-top-level-opencode-rejected",
            top_level_opencode_capability,
            1,
            needles=["opencode"],
        )

        env_leak_intent, env_leak_result = build_case(
            tmp_root,
            "raw-api-key-leak",
            result_extra={
                "command_env_redacted": {
                    "OPENCODE_CONFIG_CONTENT": "<redacted>",
                    "ZAI_API_KEY": "sk-fixture1234567890abcdef",
                }
            },
        )
        run_verified(
            failures,
            "raw-api-key-leak",
            1,
            env_leak_intent,
            env_leak_result,
            needles=["secret-redaction", "ZAI_API_KEY"],
        )

        neuralwatt_env_leak_intent, neuralwatt_env_leak_result = build_case(
            tmp_root,
            "neuralwatt-api-key-leak",
            result_extra={
                "command_env_redacted": {
                    "OPENCODE_CONFIG_CONTENT": "<redacted>",
                    "NEURALWATT_API_KEY": "sk-fixture1234567890abcdef",
                }
            },
            **qwen_kwargs,
        )
        run_verified(
            failures,
            "neuralwatt-api-key-leak",
            1,
            neuralwatt_env_leak_intent,
            neuralwatt_env_leak_result,
            needles=["secret-redaction", "NEURALWATT_API_KEY"],
        )

        glm_neuralwatt_env_leak_intent, glm_neuralwatt_env_leak_result = build_case(
            tmp_root,
            "glm-neuralwatt-api-key-leak",
            result_extra={
                "command_env_redacted": {
                    "OPENCODE_CONFIG_CONTENT": "<redacted>",
                    "NEURALWATT_API_KEY": "sk-fixture1234567890abcdef",
                }
            },
            **glm_neuralwatt_kwargs,
        )
        run_verified(
            failures,
            "glm-neuralwatt-api-key-leak",
            1,
            glm_neuralwatt_env_leak_intent,
            glm_neuralwatt_env_leak_result,
            needles=["secret-redaction", "NEURALWATT_API_KEY"],
        )

        bearer_intent, bearer_result = build_case(
            tmp_root,
            "bearer-token-leak",
            result_extra={
                "provider_config_redacted": {
                    "headers": {"Authorization": "Bearer abcdefghijklmnopqrstuvwxyz123456"}
                }
            },
        )
        run_verified(
            failures,
            "bearer-token-leak",
            1,
            bearer_intent,
            bearer_result,
            needles=["secret-redaction", "bearer"],
        )

        secret_url_intent, secret_url_result = build_case(
            tmp_root,
            "secret-url-leak",
            result_extra={
                "provider_config_redacted": {
                    "endpoint": "https://api.example.com/v1/chat?api_key=fixture-token"
                }
            },
        )
        run_verified(
            failures,
            "secret-url-leak",
            1,
            secret_url_intent,
            secret_url_result,
            needles=["secret-bearing-url"],
        )

        raw_endpoint_intent, raw_endpoint_result = build_case(
            tmp_root,
            "raw-endpoint-leak",
            result_extra={"endpoint_origin": "https://tenant.example.internal/v1"},
        )
        run_verified(
            failures,
            "raw-endpoint-leak",
            1,
            raw_endpoint_intent,
            raw_endpoint_result,
            needles=["endpoint-origin", "unredacted"],
        )

        file_leak_intent, file_leak_result = build_case(
            tmp_root,
            "file-surface-leak",
            artifact_leak="Authorization: Bearer artifacttoken1234567890",
            prompt_leak="OPENCODE_API_KEY=sk-prompt1234567890abcdef\n",
            raw_leak="\nAuthorization: Bearer rawtoken1234567890\n",
            stderr_leak="Authorization: Bearer stderrtoken1234567890\n",
        )
        run_verified(
            failures,
            "file-surface-leak",
            1,
            file_leak_intent,
            file_leak_result,
            needles=["secret-redaction"],
        )

        stub = tmp_root / "bin" / "opencode"
        write_executable(stub, OPENCODE_STUB)
        glm_neuralwatt_wrapper_kwargs = {
            "family": "glm",
            "expected_provider": "glm",
            "serving_provider": "neuralwatt",
            "opencode_provider_id": "neuralwatt",
            "expected_model": GLM_NEURALWATT_MODEL,
            "model_ref": GLM_NEURALWATT_MODEL_REF,
            "base_url_env": "NEURALWATT_BASE_URL",
            "api_key_env": "NEURALWATT_API_KEY",
        }
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-non-glm-logical",
            expected_model="gpt-4o-mini",
            model_ref="zai/gpt-4o-mini",
            diagnostic="must stay within GLM lineage",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-malformed-model-ref",
            model_ref="zai/glm 5.2",
            diagnostic="opencode_model_ref model segment has invalid characters",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-glm-neuralwatt-slash-launder",
            **{
                **glm_neuralwatt_wrapper_kwargs,
                "model_ref": "neuralwatt/glm-5.2/qwen3",
            },
            diagnostic="opencode_model_ref model segment must stay within GLM lineage",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-glm-neuralwatt-inverse-slash-launder",
            **{
                **glm_neuralwatt_wrapper_kwargs,
                "model_ref": "neuralwatt/glm-5.2/glm-4.6",
            },
            diagnostic="opencode_model_ref model segment must stay within GLM lineage",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-glm-neuralwatt-provider-prefix-mismatch",
            **{
                **glm_neuralwatt_wrapper_kwargs,
                "model_ref": MODEL_REF,
            },
            diagnostic="opencode_provider_id must match opencode_model_ref provider prefix",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-glm-neuralwatt-missing-env",
            **{
                **glm_neuralwatt_wrapper_kwargs,
                "base_url_env": "",
                "api_key_env": "",
            },
            diagnostic="requires opencode_base_url_env=NEURALWATT_BASE_URL",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-glm-neuralwatt-env-without-provider",
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
            diagnostic="requires serving_provider=neuralwatt",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-glm-neuralwatt-non-glm-logical",
            **{
                **glm_neuralwatt_wrapper_kwargs,
                "expected_model": QWEN_MODEL,
                "model_ref": QWEN_MODEL_REF,
            },
            diagnostic="must stay within GLM lineage",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-qwen-slash-launder",
            family="qwen",
            expected_provider="qwen",
            serving_provider="neuralwatt",
            opencode_provider_id="neuralwatt",
            expected_model=QWEN_MODEL,
            model_ref="neuralwatt/qwen/glm-4.6",
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
            diagnostic="opencode_model_ref model segment must stay within QWEN lineage",
        )
        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-qwen-inverse-slash-launder",
            family="qwen",
            expected_provider="qwen",
            serving_provider="neuralwatt",
            opencode_provider_id="neuralwatt",
            expected_model=QWEN_MODEL,
            model_ref="neuralwatt/glm-4.6/qwen3",
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
            diagnostic="opencode_model_ref model segment must stay within QWEN lineage",
        )

        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-qwen-missing-neuralwatt-env",
            family="qwen",
            expected_provider="qwen",
            serving_provider="neuralwatt",
            opencode_provider_id="neuralwatt",
            expected_model=QWEN_MODEL,
            model_ref=QWEN_MODEL_REF,
            base_url_env="",
            api_key_env="",
            diagnostic="requires opencode_base_url_env=NEURALWATT_BASE_URL",
        )

        run_wrapper_invalid_intent_case(
            failures,
            tmp_root,
            stub,
            "wrapper-non-qwen-logical",
            family="qwen",
            expected_provider="qwen",
            serving_provider="neuralwatt",
            opencode_provider_id="neuralwatt",
            expected_model="glm-5.2",
            model_ref="neuralwatt/glm-5.2",
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
            diagnostic="must stay within QWEN lineage",
        )
        run_wrapper_case(failures, tmp_root, stub, "happy", 0, None)
        run_wrapper_secret_stderr_case(failures, tmp_root, stub)
        for klass in (
            "missing-auth",
            "auth-401-403",
            "not-found-404",
            "rate-limit-429",
            "server-5xx",
            "local-cli-error",
            "timeout",
            "malformed-output",
        ):
            run_wrapper_case(failures, tmp_root, stub, klass, 1, klass)
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "offset-500",
            1,
            "malformed-output",
        )
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "server-5xx-sql-body",
            1,
            "server-5xx",
        )
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "server-5xx-sqliteerror-body",
            1,
            "server-5xx",
        )
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "server-5xx-migrations-body",
            1,
            "server-5xx",
        )
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "happy",
            0,
            None,
            case_name="qwen-happy",
            family="qwen",
            expected_provider="qwen",
            serving_provider="neuralwatt",
            opencode_provider_id="neuralwatt",
            expected_model=QWEN_MODEL,
            model_ref=QWEN_MODEL_REF,
            base_url_env="NEURALWATT_BASE_URL",
            api_key_env="NEURALWATT_API_KEY",
        )
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "happy",
            0,
            None,
            case_name="glm-neuralwatt-happy",
            **glm_neuralwatt_wrapper_kwargs,
        )
        for klass in (
            "missing-auth",
            "auth-401-403",
            "not-found-404",
            "rate-limit-429",
            "server-5xx",
            "local-cli-error",
            "timeout",
            "malformed-output",
        ):
            run_wrapper_case(
                failures,
                tmp_root,
                stub,
                klass,
                1,
                klass,
                case_name=f"glm-neuralwatt-{klass}",
                **glm_neuralwatt_wrapper_kwargs,
            )
        for klass in (
            "missing-auth",
            "auth-401-403",
            "not-found-404",
            "rate-limit-429",
            "server-5xx",
            "local-cli-error",
            "timeout",
            "malformed-output",
        ):
            run_wrapper_case(
                failures,
                tmp_root,
                stub,
                klass,
                1,
                klass,
                case_name=f"qwen-{klass}",
                family="qwen",
                expected_provider="qwen",
                serving_provider="neuralwatt",
                opencode_provider_id="neuralwatt",
                expected_model=QWEN_MODEL,
                model_ref=QWEN_MODEL_REF,
                base_url_env="NEURALWATT_BASE_URL",
                api_key_env="NEURALWATT_API_KEY",
            )

        # ---- F38: OpenCode advisory written-file promotion ----------------
        glm_zai_tuple = {
            "family": "glm",
            "expected_provider": "glm",
            "serving_provider": "zai",
            "opencode_provider_id": "zai",
            "expected_model": MODEL,
            "model_ref": MODEL_REF,
            "base_url_env": "OPENCODE_BASE_URL",
            "api_key_env": "OPENCODE_API_KEY",
        }
        glm_nw_tuple = {
            "family": "glm",
            "expected_provider": "glm",
            "serving_provider": "neuralwatt",
            "opencode_provider_id": "neuralwatt",
            "expected_model": GLM_NEURALWATT_MODEL,
            "model_ref": GLM_NEURALWATT_MODEL_REF,
            "base_url_env": "NEURALWATT_BASE_URL",
            "api_key_env": "NEURALWATT_API_KEY",
        }
        qwen_nw_tuple = {
            "family": "qwen",
            "expected_provider": "qwen",
            "serving_provider": "neuralwatt",
            "opencode_provider_id": "neuralwatt",
            "expected_model": QWEN_MODEL,
            "model_ref": QWEN_MODEL_REF,
            "base_url_env": "NEURALWATT_BASE_URL",
            "api_key_env": "NEURALWATT_API_KEY",
        }

        # Dispatcher-driven F38 cases run against an EXTERNAL adopter root
        # (outside the framework checkout) so OpenCode's write-messages and
        # the promoted-path receipt are short adopter-relative paths — both
        # the realistic adopter layout AND keeps the framework-submodule
        # containment guard (which rejects an adopter nested in the framework)
        # and the redaction high-entropy heuristic happy.
        with tempfile.TemporaryDirectory(prefix="f38-adopter-") as f38_td:
            f38_root = Path(f38_td)

            def adopter(case: str) -> Path:
                d = f38_root / case
                d.mkdir(parents=True, exist_ok=True)
                return d

            # Happy path (write-message discovery) + real dogfood tuple + qwen.
            run_f38_promote(failures, adopter("happy"), stub, "happy-glm-zai", glm_zai_tuple, emit_path=True)
            run_f38_promote(failures, adopter("dogfood"), stub, "dogfood-glm-neuralwatt", glm_nw_tuple, emit_path=True)
            run_f38_promote(failures, adopter("qwen"), stub, "qwen-neuralwatt", qwen_nw_tuple, emit_path=True)
            # Bounded-set discovery (no parseable write-message).
            run_f38_promote(failures, adopter("bounded"), stub, "bounded-glm", glm_zai_tuple, emit_path=False)
            # Direct write to the expected artifact -> worker_file (no promotion).
            run_f38_worker_file(failures, adopter("direct"), stub, "direct-glm", glm_zai_tuple)
            # Existing stdout->F36 promotion still works (regression).
            run_f38_stdout_unaffected(failures, adopter("stdout"), stub, "stdout-glm", glm_zai_tuple)
            # Real OpenCode/GLM streams a ```markdown-fenced verdict to stdout;
            # F36 must strip the fence and promote (glm/zai + glm/neuralwatt).
            run_opencode_fenced_stdout(failures, adopter("fenced"), stub, "glm-zai", glm_zai_tuple)
            run_opencode_fenced_stdout(failures, adopter("fenced-nw"), stub, "glm-neuralwatt", glm_nw_tuple)
            # Real OpenCode/GLM may write the verdict to its OWN temp scratch
            # dir (outside the adopter root) — must be refused fail-closed.
            run_opencode_temp_escape(failures, adopter("tempesc"), stub, "glm-neuralwatt", glm_nw_tuple)

            # Reject by CONTENT (fail closed -> malformed-output, no promotion).
            run_f38_reject_body(
                failures, adopter("nonverdict"), stub, "nonverdict", glm_zai_tuple,
                body="This file is not verdict-shaped at all.\n",
            )
            run_f38_reject_body(
                failures, adopter("secret"), stub, "secret-leak", glm_zai_tuple,
                body=verdict_text(
                    "OpenCode verdict with a leaked secret",
                    family="glm",
                    leak="Authorization: Bearer f38leaktoken1234567890",
                ),
            )
            run_f38_reject_body(
                failures, adopter("frontmatter"), stub, "frontmatter-mismatch", glm_zai_tuple,
                # shape-valid, but frontmatter family != intent family (glm).
                body=verdict_text("OpenCode verdict, wrong family", family="gemini"),
            )

            # Reject by PATH (containment / symlink gates). Announce paths
            # are kept SHORT so the failed receipt's raw_output (which echoes
            # the announced path) stays low-entropy — a real adopter's paths
            # are short too; long random paths are a fixture-only artifact.
            def _prestage_outside(adopter_dir, dispatch_id, artifact):
                # Verdict-shaped file OUTSIDE the adopter root (absolute).
                evil = Path("/tmp/f38o.md")
                evil.write_text(verdict_text("Out-of-root verdict", family="glm"), encoding="utf-8")
                return "/tmp/f38o.md", lambda: evil.unlink(missing_ok=True)

            def _prestage_traversal(adopter_dir, dispatch_id, artifact):
                # Verdict-shaped file in the adopter's PARENT, announced via a
                # short relative path with .. that escapes the adopter root.
                evil = adopter_dir.parent / "f38t.md"
                evil.write_text(verdict_text("Traversal verdict", family="glm"), encoding="utf-8")
                return "../f38t.md", lambda: evil.unlink(missing_ok=True)

            def _prestage_symlink(adopter_dir, dispatch_id, artifact):
                # In-root symlink whose target is a verdict file OUTSIDE root.
                target = Path("/tmp/f38s.md")
                target.write_text(verdict_text("Symlink target verdict", family="glm"), encoding="utf-8")
                link = artifact.parent / "x.review.md"
                link.parent.mkdir(parents=True, exist_ok=True)
                if link.exists() or link.is_symlink():
                    link.unlink()
                link.symlink_to(target)
                return "review-board/x.review.md", lambda: (
                    link.unlink(missing_ok=True),
                    target.unlink(missing_ok=True),
                )

            run_f38_reject_path(failures, adopter("outside"), stub, "outside-root", glm_zai_tuple, prestage=_prestage_outside)
            run_f38_reject_path(failures, adopter("traversal"), stub, "traversal", glm_zai_tuple, prestage=_prestage_traversal)
            run_f38_reject_path(failures, adopter("symlink"), stub, "symlink-escape", glm_zai_tuple, prestage=_prestage_symlink)
            # Reject a STALE pre-existing sibling (freshness gate) and a
            # destination whose PARENT was symlinked mid-run (dest TOCTOU).
            run_f38_reject_stale(failures, adopter("stale"), stub, "stale-sibling", glm_zai_tuple)
            run_f38_reject_dest_symlink(failures, adopter("destsym"), stub, "dest-parent-symlink", glm_zai_tuple)

        # ---- F38 verifier forgery rejections (static result mutation) -----
        # Baseline: a legitimately-promoted result verifies OK. The promoted
        # digest must equal artifact_sha256 (the promoted file IS the final
        # artifact), so bind it to the build_case artifact hash.
        ok_intent, ok_result = build_case(
            tmp_root, "f38-static-ok",
            result_extra={
                "artifact_source": F38_PROMOTE_SOURCE,
                "opencode_promoted_artifact_path": "review-board/s3-f38-static-ok.review.md",
            },
        )
        _ok_doc = yaml.safe_load(ok_result.read_text(encoding="utf-8"))
        _ok_doc["results"][0]["opencode_promoted_artifact_sha256"] = _ok_doc["results"][0]["artifact_sha256"]
        write_yaml(ok_result, _ok_doc)
        run_verified(failures, "f38-static-ok", 0, ok_intent, ok_result)

        # (a0) promoted digest is well-formed but does NOT match artifact_sha256.
        mm_intent, mm_result = build_case(
            tmp_root, "f38-forge-sha-mismatch",
            result_extra={
                "artifact_source": F38_PROMOTE_SOURCE,
                "opencode_promoted_artifact_path": "review-board/s3-f38-forge-sha-mismatch.review.md",
                "opencode_promoted_artifact_sha256": "sha256:" + ("a" * 64),
            },
        )
        run_verified(
            failures, "f38-forge-sha-mismatch", 1, mm_intent, mm_result,
            needles=["must equal artifact_sha256"],
        )

        # (a) missing opencode_promoted_artifact_sha256.
        miss_intent, miss_result = build_case(
            tmp_root, "f38-forge-missing-sha",
            result_extra={
                "artifact_source": F38_PROMOTE_SOURCE,
                "opencode_promoted_artifact_path": "review-board/s3-f38-forge-missing-sha.review.md",
            },
        )
        run_verified(
            failures, "f38-forge-missing-sha", 1, miss_intent, miss_result,
            needles=["opencode_promoted_artifact_sha256"],
        )
        # (b) promoted path outside the adopter root.
        out_intent, out_result = build_case(
            tmp_root, "f38-forge-outside",
            result_extra={
                "artifact_source": F38_PROMOTE_SOURCE,
                "opencode_promoted_artifact_sha256": ZERO_SHA,
                "opencode_promoted_artifact_path": "/etc/passwd",
            },
        )
        run_verified(
            failures, "f38-forge-outside", 1, out_intent, out_result,
            needles=["outside the adopter root"],
        )
        # (c) F38 source on a route that is NOT a verified OpenCode advisory route.
        noroute_intent, noroute_result = build_case(
            tmp_root, "f38-forge-noroute",
            result_extra={
                "artifact_source": F38_PROMOTE_SOURCE,
                "opencode_promoted_artifact_sha256": ZERO_SHA,
                "opencode_promoted_artifact_path": "review-board/s3-f38-forge-noroute.review.md",
            },
            result_drop_keys=["opencode_advisory_route"],
        )
        run_verified(
            failures, "f38-forge-noroute", 1, noroute_intent, noroute_result,
            needles=["verified OpenCode advisory route"],
        )
        # (d) final artifact not verdict-shaped on disk.
        nshape_intent, nshape_result = build_case(
            tmp_root, "f38-forge-nonverdict",
            result_extra={
                "artifact_source": F38_PROMOTE_SOURCE,
                "opencode_promoted_artifact_sha256": ZERO_SHA,
                "opencode_promoted_artifact_path": "review-board/s3-f38-forge-nonverdict.review.md",
            },
        )
        # Overwrite the on-disk artifact with junk + realign artifact_sha256
        # so the hash check passes and the verdict-shape gate is what fires.
        junk_artifact = tmp_root / "f38-forge-nonverdict" / "review-board" / "s3-f38-forge-nonverdict.md"
        junk_artifact.write_text("not a verdict at all\n", encoding="utf-8")
        nshape_doc = yaml.safe_load(nshape_result.read_text(encoding="utf-8"))
        nshape_doc["results"][0]["artifact_sha256"] = result_sha(junk_artifact)
        write_yaml(nshape_result, nshape_doc)
        run_verified(
            failures, "f38-forge-nonverdict", 1, nshape_intent, nshape_result,
            needles=["not verdict-shaped on disk"],
        )
        # (e) F38 provenance present WITHOUT artifact_source=opencode_written_file_promoted.
        prov_intent, prov_result = build_case(
            tmp_root, "f38-forge-prov-no-source",
            result_extra={
                "opencode_promoted_artifact_sha256": ZERO_SHA,
                "opencode_promoted_artifact_path": "review-board/s3-f38-forge-prov-no-source.review.md",
            },
        )
        run_verified(
            failures, "f38-forge-prov-no-source", 1, prov_intent, prov_result,
            needles=["without artifact_source=opencode_written_file_promoted"],
        )

    if failures:
        print("FAIL model-routing-opencode-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS model-routing-opencode-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
