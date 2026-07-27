#!/usr/bin/env python3
"""Executable fixture for S3 OpenCode advisory route substrate."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

from _fixture_lib import bundle_root, reset_fixture_cb_ledger, run_expect, sha256_file


ROOT = bundle_root(__file__)
DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
VERIFY = ROOT / "scripts" / "verify-family-dispatch.sh"
# V2-I228 (#228), D.2 board correction: a review dispatch MUST name the
# manifest governing its review-cycle budget.
CB_GATE_MANIFEST = ROOT / "examples" / "cb-gate-manifests" / "i205-sboxfs-fixture.yaml"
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

# i205: the child records what the wrapper actually handed it. The log captures
# XDG_DATA_HOME on EVERY invocation (the --version probe and each attempt) so
# the fixture can prove one capture owns one root, reused across them; the env
# dump captures argv + the full child environment RAW (outside the runtime
# root, so it is never sanitized) so the fixture can prove no capture/spool
# pathname is supplied and only XDG_DATA_HOME/XDG_STATE_HOME are rebound.
if [[ -n "${OPENCODE_FIXTURE_XDG_LOG:-}" ]]; then
  printf '%s\n' "${XDG_DATA_HOME:-<unset>}" >> "$OPENCODE_FIXTURE_XDG_LOG"
fi
if [[ -n "${OPENCODE_FIXTURE_ENV_DUMP:-}" && "$1" != "--version" ]]; then
  { printf 'ARGV:%s\n' "$*"; env; } > "$OPENCODE_FIXTURE_ENV_DUMP"
fi

# This capture's two admissible literals, and a foreign one.
sbox_log="${XDG_DATA_HOME:-/nonexistent}/opencode/log/opencode.log"
sbox_resolved_dir="$(cd "${XDG_DATA_HOME:-/}" 2>/dev/null && pwd -P || printf '/nonexistent')"
sbox_resolved_log="${sbox_resolved_dir}/opencode/log/opencode.log"
sbox_escaped_log="$(printf '%s' "$sbox_resolved_log" | sed 's#/#\\/#g')"
sbox_foreign_log="/tmp/llm-dev-opencode-capture-foreign/data/opencode/log/opencode.log"

case "$1" in
  --version)
    if [[ "${OPENCODE_FIXTURE_PROBE_LEAK:-0}" == "1" ]]; then
      # The --version probe output is INSIDE the sanitizer boundary: the
      # generated root must never reach cli_version or provider_probe_hash.
      echo "opencode fixture-stub 0.0.0 (data=${XDG_DATA_HOME:-<unset>})"
    else
      echo "opencode fixture-stub 0.0.0"
    fi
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
      sandbox-filesystem-denied)
        # The OBSERVED capture-bound signature: OpenCode denied opening its OWN
        # log inside this capture's generated XDG_DATA_HOME, before any upstream
        # request existed.
        echo "Unknown: FileSystem.open (${sbox_log})" >&2
        exit 1
        ;;
      sandbox-fs-collision)
        # The local denial COLLIDES with an upstream-looking server-error
        # envelope on the same stderr. The capture-bound local class must win.
        echo 'Error: {"name":"UnknownError","data":{"message":"Unexpected server error. Check server logs for details."}}' >&2
        echo "Unknown: FileSystem.open (${sbox_log})" >&2
        exit 1
        ;;
      sandbox-fs-permdenied)
        # errno label + trailing errno phrase, naming the RESOLVED literal.
        # "permission denied" would otherwise classify auth-401-403.
        echo "EACCES: FileSystem.open (${sbox_resolved_log}) permission denied" >&2
        exit 1
        ;;
      sandbox-fs-json-escaped)
        # JSON-escaped path spelling. Pre-match normalization is limited to
        # stripping \r and normalizing \/ to /.
        echo "Error: FileSystem.open (${sbox_escaped_log})" >&2
        exit 1
        ;;
      sandbox-fs-sqlite-collision)
        # Strong Bun/SQLite migration root cause AND a perfect capture-bound
        # denial. The strong local marker outranks the sandbox signature.
        echo "SQLiteError: no such column: replacement_seq"
        echo "      at prepare (bun:sqlite:345:37)"
        echo "Unknown: FileSystem.open (${sbox_log})" >&2
        exit 1
        ;;
      sandbox-fs-other-file)
        echo "Unknown: FileSystem.open (${XDG_DATA_HOME}/opencode/log/other.log)" >&2
        exit 1
        ;;
      sandbox-fs-bare-open)
        echo "Unknown: FileSystem.open" >&2
        exit 1
        ;;
      sandbox-fs-notopencode)
        echo "Unknown: FileSystem.open (${XDG_DATA_HOME}/notopencode/log/opencode.log)" >&2
        exit 1
        ;;
      sandbox-fs-log-bak)
        echo "Unknown: FileSystem.open (${sbox_log}.bak)" >&2
        exit 1
        ;;
      sandbox-fs-cross-line)
        echo "Unknown: FileSystem.open" >&2
        echo "(${sbox_log})" >&2
        exit 1
        ;;
      sandbox-fs-stdout-prose)
        # A grammatically perfect denial on STDOUT is not the child stderr
        # signature and must not claim the class.
        echo "Unknown: FileSystem.open (${sbox_log})"
        exit 1
        ;;
      sandbox-fs-upstream-envelope)
        # An HTTP/JSON envelope on the SAME stderr line is not a whole-line
        # local diagnostic.
        echo "{\"error\":{\"message\":\"Unknown: FileSystem.open (${sbox_log})\"}}" >&2
        exit 1
        ;;
      sandbox-fs-plain-prose)
        echo "the sandbox denied FileSystem.open for the log path" >&2
        exit 1
        ;;
      sandbox-fs-foreign-root)
        # A grammatically perfect denial naming a FOREIGN root: not one of this
        # capture's two admissible literals.
        echo "Unknown: FileSystem.open (${sbox_foreign_log})" >&2
        exit 1
        ;;
      sandbox-fs-prose-trailer)
        # R2 admits ONLY an optional trailing errno phrase. Arbitrary prose after
        # the closing paren is not a structurally local diagnostic.
        echo "Unknown: FileSystem.open (${sbox_log}) but the model finished writing the review" >&2
        exit 1
        ;;
      sandbox-fs-envelope-suffix)
        # A same-line UPSTREAM envelope after the closing paren must keep its
        # upstream class (server-5xx), never the local sandbox class.
        echo "Unknown: FileSystem.open (${sbox_log}) HTTP 503 service unavailable" >&2
        exit 1
        ;;
      sandbox-fs-fallback-chain)
        # Attempt 1 (primary): a genuine provider-capacity failure that opens the
        # fallback chain. Attempt 2 (fallback): exits 0 with verdict-shaped stdout
        # AND a capture-bound local denial on stderr — it must NOT be accepted,
        # and attempt 3 must never run.
        chain_n=1
        if [[ -n "${OPENCODE_FIXTURE_COUNTER:-}" ]]; then
          printf 'run\n' >> "$OPENCODE_FIXTURE_COUNTER"
          chain_n="$(grep -c . "$OPENCODE_FIXTURE_COUNTER" | tr -d ' ')"
        fi
        case "$chain_n" in
          1)
            echo "HTTP 429 rate limit exceeded" >&2
            exit 1
            ;;
          2)
            echo "Unknown: FileSystem.open (${sbox_log})" >&2
            cat <<VERDICT
---
phase: B.1
role: peer
family: ${fixture_family}
deliverable_id: i205-fallback-chain
status: completed
evidence_labels_used:
  - static-inspection
---

# OpenCode fallback verdict

## Verdict

Approve

A fallback attempt that binds a local class must never be accepted as success.
VERDICT
            exit 0
            ;;
          *)
            echo "FIXTURE-VIOLATION: fallback attempt ${chain_n} ran after a bound local class" >&2
            exit 1
            ;;
        esac
        ;;
      sandbox-fs-429-suppressed)
        # A capacity signal AND a bound local class: the local class suppresses
        # the wrapper fallback chain even though fallback_models are declared.
        echo "HTTP 429 rate limit exceeded"
        echo "Unknown: FileSystem.open (${sbox_log})" >&2
        exit 1
        ;;
      root-bearing-verdict)
        # F36 promotes raw stdout. Here stdout is verdict-shaped AND carries the
        # generated root, so the SANITIZED snapshot is what gets promoted: the
        # persisted bytes and hashes intentionally differ from the raw ones
        # (rev11.5.1 R4.8).
        cat <<VERDICT
---
phase: B.1
role: peer
family: ${fixture_family}
deliverable_id: i205-root-bearing
status: completed
evidence_labels_used:
  - static-inspection
---

# OpenCode root-bearing verdict

## Verdict

Approve

The capture wrote its log under ${sbox_log} during this run.
VERDICT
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


# ---------------------------------------------------------------------------
# Issue #205 — wrapper-owned XDG runtime root, capture supervisor, capture-bound
# local failure classes, sanitizer boundary, and best-effort cleanup.
# ---------------------------------------------------------------------------

I205_SPEC = ROOT / "docs" / "specs" / "i205-sboxfs-spec.md"
I205_MARKER = "<redacted:runtime-root>"

CAPTURE_CHILD = r'''
import json, os, subprocess, sys

dump = os.environ["CAPTURE_DUMP"]
fds = []
for name in os.listdir("/dev/fd"):
    try:
        fd = int(name)
        st = os.fstat(fd)
    except (ValueError, OSError):
        continue
    fds.append([fd, st.st_dev, st.st_ino])
payload = {
    "argv": sys.argv,
    "env": dict(os.environ),
    "fds": fds,
    "pid": os.getpid(),
    "pgid": os.getpgid(0),
    "sid": os.getsid(0),
}
mode = os.environ.get("CAPTURE_CHILD_MODE", "plain")
if mode == "escape-pipe":
    # An escaped descendant that RETAINS a capture pipe: it inherits stdout/
    # stderr, detaches, and outlives the direct child, so pipe EOF never
    # arrives and `capture-stable` is never reached.
    child = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(30)"],
        start_new_session=True,
    )
    payload["escaped_pid"] = child.pid
with open(dump, "w", encoding="utf-8") as handle:
    json.dump(payload, handle)
print("capture-child-stdout")
print("capture-child-stderr", file=sys.stderr)
'''

SIGNAL_CHILD = r'''
import os, signal, sys, time

signal.signal(signal.SIGTERM, signal.SIG_IGN)
with open(os.environ["CAPTURE_PIDFILE"], "w", encoding="utf-8") as handle:
    handle.write(str(os.getpid()))
sys.stdout.flush()
time.sleep(60)
'''


def check(failures, prefix, label, ok, detail=""):
    """Emit one enumerated i205 contract assertion.

    The PASS prefixes are the manifest's counted cardinalities; a failing check
    must never emit the PASS token, so the failure line uses a bracketed form.
    """
    if ok:
        print(f"  PASS {prefix}: {label}")
    else:
        print(f"  FAIL [{prefix}] {label} {detail}")
        failures.append(f"{prefix}-{len(failures)}")


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def _i205_intent(
    root: Path,
    name: str,
    *,
    attested: bool,
    fallback_models=None,
) -> tuple[Path, Path, Path, Path, str]:
    rb = root / name / "review-board"
    did = f"i205-{name}"
    prompt = rb / ".prompts" / f"{did}.md"
    artifact = rb / f"{did}.md"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"
    write_text(prompt, "Review the i205 OpenCode capture fixture.\n")
    dispatch = {
        "dispatch_id": did,
        "family": "glm",
        "role": "peer",
        "review_mode": "focused-adversarial",
        "expected_provider": "glm",
        "expected_cli": "opencode",
        "expected_model": GLM_NEURALWATT_MODEL,
        "expected_artifact": rel(artifact),
        "evidence_cap": "static-inspection",
        "dispatch_method": "external-cli",
        "serving_provider": "neuralwatt",
        "wire_protocol": "openai-compatible",
        "opencode_provider_id": "neuralwatt",
        "opencode_model_ref": GLM_NEURALWATT_MODEL_REF,
        "opencode_base_url_env": "NEURALWATT_BASE_URL",
        "opencode_api_key_env": "NEURALWATT_API_KEY",
        "endpoint_origin_label": "neuralwatt",
        "fallback_models": list(fallback_models or []),
    }
    if attested:
        dispatch.update(
            {
                "evidence_trust_tier": "attested-third-party",
                "route_attestation_profile_id": "neuralwatt-opencode-glm-5-2-v1",
            }
        )
    else:
        dispatch.update(
            {
                "advisory_only": True,
                "advisory_mode": "route",
                "advisory_reason": "i205 capture fixture",
                "evidence_trust_tier": "self-asserted-router",
            }
        )
    write_yaml(
        intent,
        {
            "manifest_version": "2.1.0",
            "authoring_session_family": "claude",
            "meta_orchestrator_family": "codex",
            "deliverable_author_family": "claude",
            "deliverable_id": "i205-sboxfs-fixture",
            "artifact_root": rel(rb),
            "dispatches": [dispatch],
        },
    )
    return intent, result, prompt, artifact, did


def _i205_dispatch(
    tmp_root: Path,
    stub: Path,
    name: str,
    mode: str,
    *,
    attested: bool = False,
    fallback_models=None,
    extra_env=None,
    receipt: Path | None = None,
):
    intent, result, prompt, artifact, did = _i205_intent(
        tmp_root, name, attested=attested, fallback_models=fallback_models
    )
    env = os.environ.copy()
    env["OPENCODE_FIXTURE_MODE"] = mode
    env["OPENCODE_FIXTURE_FAMILY"] = "glm"
    env["OPENCODE_FIXTURE_API_KEY_ENV"] = "NEURALWATT_API_KEY"
    env["NEURALWATT_BASE_URL"] = "https://api.neuralwatt.example/v1"
    env["NEURALWATT_API_KEY"] = "fixture-api-key"
    env.update(extra_env or {})
    argv = [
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
        GLM_NEURALWATT_MODEL,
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
    ]
    if receipt is not None:
        argv += [
            "--append-receipt",
            rel_or_abs(receipt),
            "--phase",
            "B.1",
            "--template-id",
            "03-review-board-peer",
            "--template-version",
            "1.0.0",
            # V2-I228 (#228), D.2 board correction: declaring --phase /
            # --append-receipt makes this a REVIEW dispatch, and a review
            # dispatch must name the manifest governing its review-cycle
            # budget. Post-board P1-A: that manifest must be IDENTITY-BOUND to
            # this dispatch's deliverable_id, hence the per-deliverable file
            # under examples/cb-gate-manifests/.
            "--circuit-breaker-manifest",
            str(CB_GATE_MANIFEST),
        ]
    proc = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, env=env)
    row = None
    if result.exists():
        rows = (yaml.safe_load(result.read_text(encoding="utf-8")) or {}).get("results") or []
        row = rows[0] if rows else None
    return proc, row, intent, result, artifact


def rel_or_abs(path: Path) -> str:
    try:
        return rel(path)
    except ValueError:
        return str(path)


def run_i205_signature_grammar_checks(failures) -> None:
    """R2 line grammar — focused, UNCOUNTED helper coverage.

    These assertions do not touch the pinned ledgers (`PASS wrapper …`,
    `PASS xdg-isolation:`, `PASS supervisor:`, `PASS local-class:`,
    `PASS historical-compat:`); they pin the whole-line grammar directly against
    the helper so the trailer vocabulary cannot drift back to an OS-dependent or
    prose-admitting form.
    """
    sys.path.insert(0, str(ROOT / "scripts" / "_lib"))
    import opencode_capture as oc

    root = oc.create_runtime_root()
    log = f"{root.data_home}/opencode/log/opencode.log"
    resolved = f"{root.data_home_realpath}/opencode/log/opencode.log"

    # The trailer vocabulary is a FIXED, PORTABLE five-phrase set — never the
    # host's errno.errorcode / os.strerror table.
    accepted = {
        "colon-separated trailer with no space": f"Error: FileSystem.open ({log}):read-only file system",
        "no label and no trailer": f"FileSystem.open ({log})",
        "unknown label": f"Unknown: FileSystem.open ({log})",
        "errno label": f"EACCES: FileSystem.open ({resolved})",
        "trailer permission denied": f"Error: FileSystem.open ({log}) permission denied",
        "trailer operation not permitted": f"Error: FileSystem.open ({log}) operation not permitted",
        "trailer read-only file system (case-insensitive)": f"Fatal: FileSystem.open ({log}) Read-Only File System",
        "trailer access denied (colon-separated)": f"Error: FileSystem.open ({log}): Access Denied",
        "trailer no such file or directory": f"EPERM: FileSystem.open ({log}) no such file or directory",
        "JSON-escaped path": "Error: FileSystem.open (" + resolved.replace("/", "\\/") + ")",
    }
    rejected = {
        "a phrase concatenated to the closing paren (no separator)": f"Error: FileSystem.open ({log})permission denied",
        "network/provider errno phrase (connection refused)": f"Unknown: FileSystem.open ({log}) connection refused",
        "bare errno NAME after the closing paren": f"Error: FileSystem.open ({log}) EACCES",
        "a valid phrase followed by extra words": f"Error: FileSystem.open ({log}) permission denied by the upstream provider",
        "arbitrary trailing prose": f"Unknown: FileSystem.open ({log}) but the model finished the review",
        "same-line HTTP 503 upstream suffix": f"Unknown: FileSystem.open ({log}) HTTP 503 service unavailable",
        "label not colon-delimited": f"Unknown FileSystem.open ({log})",
        "label concatenated to FileSystem.open": f"ErrorFileSystem.open ({log})",
        "same-line JSON upstream envelope": '{"error":{"message":"Unknown: FileSystem.open (%s)"}}' % log,
    }

    for label, line in accepted.items():
        check(
            failures,
            "r2-grammar",
            f"accepted — {label}",
            oc.matches_sandbox_signature(line, root)
            and oc.local_failure_class("", line, root) == "sandbox-filesystem-denied",
        )
    for label, line in rejected.items():
        check(
            failures,
            "r2-grammar",
            f"rejected, generic classification retained — {label}",
            not oc.matches_sandbox_signature(line, root)
            and oc.local_failure_class("", line, root) == "",
        )
    check(
        failures,
        "r2-grammar",
        "the trailer vocabulary is the fixed portable five-phrase set, not the host errno/strerror table",
        oc._TRAILER_PHRASES
        == (
            "permission denied",
            "operation not permitted",
            "read-only file system",
            "access denied",
            "no such file or directory",
        ),
    )
    check(
        failures,
        "r2-grammar",
        "strong Bun/SQLite markers still outrank a grammatically perfect denial",
        oc.local_failure_class(
            "at prepare (bun:sqlite:345:37)",
            f"Unknown: FileSystem.open ({log})",
            root,
        )
        == "local-cli-error",
    )
    oc.cleanup_runtime_root(root.root, root.dev, root.ino)


def run_i205_capture_checks(failures, tmp_root: Path, stub: Path) -> None:
    """The issue #205 contract, exercised against the real helper and wrapper."""
    sys.path.insert(0, str(ROOT / "scripts" / "_lib"))
    import opencode_capture as oc

    spec_text = I205_SPEC.read_text(encoding="utf-8") if I205_SPEC.is_file() else ""
    work = tmp_root / "i205"
    work.mkdir(parents=True, exist_ok=True)

    # --- A. one supervised capture, driven through the module API -----------
    root_a = oc.create_runtime_root()
    root_b = oc.create_runtime_root()
    child_py = work / "capture_child.py"
    write_text(child_py, CAPTURE_CHILD)
    dump_a = work / "dump-a.json"
    out_a = work / "a.stdout.txt"
    err_a = work / "a.stderr.txt"
    result_a = oc.run_supervised(
        [sys.executable, str(child_py), "--child-arg"],
        root=root_a,
        nonce="fixture-nonce-a",
        cwd=str(work),
        env_overrides={"CAPTURE_DUMP": str(dump_a)},
        stdout_dest=str(out_a),
        stderr_dest=str(err_a),
        timeout=60,
        kill_grace=2,
    )
    dump = yaml.safe_load(dump_a.read_text(encoding="utf-8")) if dump_a.exists() else {}
    child_env = dump.get("env") or {}
    child_fds = dump.get("fds") or []
    spool_ids = {tuple(x) for x in result_a.spool_ids}
    child_fd_ids = {(row[1], row[2]) for row in child_fds}

    # --- B. escaped descendant retaining a capture pipe: fail closed --------
    root_c = oc.create_runtime_root()
    dump_c = work / "dump-c.json"
    out_c = work / "c.stdout.txt"
    err_c = work / "c.stderr.txt"
    result_c = oc.run_supervised(
        [sys.executable, str(child_py)],
        root=root_c,
        nonce="fixture-nonce-c",
        cwd=str(work),
        env_overrides={"CAPTURE_DUMP": str(dump_c), "CAPTURE_CHILD_MODE": "escape-pipe"},
        stdout_dest=str(out_c),
        stderr_dest=str(err_c),
        timeout=3,
        kill_grace=1,
    )
    escaped_pid = 0
    if dump_c.exists():
        escaped_pid = int((yaml.safe_load(dump_c.read_text(encoding="utf-8")) or {}).get("escaped_pid") or 0)
    if escaped_pid:
        try:
            os.kill(escaped_pid, signal.SIGKILL)
        except OSError:
            pass

    # --- C. caught signal: latched, forwarded, bounded KILL, no persistence --
    root_d = oc.create_runtime_root()
    signal_py = work / "signal_child.py"
    write_text(signal_py, SIGNAL_CHILD)
    pidfile = work / "signal-child.pid"
    out_d = work / "d.stdout.txt"
    err_d = work / "d.stderr.txt"
    helper = subprocess.Popen(
        [
            sys.executable,
            str(ROOT / "scripts" / "_lib" / "opencode_capture.py"),
            "run",
            "--root",
            root_d.root,
            "--nonce",
            "fixture-nonce-d",
            "--cwd",
            str(work),
            "--env",
            f"CAPTURE_PIDFILE={pidfile}",
            "--stdout-dest",
            str(out_d),
            "--stderr-dest",
            str(err_d),
            "--timeout",
            "30",
            "--kill-grace",
            "1",
            "--",
            sys.executable,
            str(signal_py),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    deadline = time.time() + 15
    while not pidfile.exists() and time.time() < deadline:
        time.sleep(0.05)
    signal_child_pid = int(pidfile.read_text(encoding="utf-8")) if pidfile.exists() else 0
    helper.send_signal(signal.SIGTERM)
    try:
        helper.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        helper.kill()
        helper.communicate()
    signal_rc = helper.returncode
    child_gone = True
    if signal_child_pid:
        deadline = time.time() + 10
        while _pid_alive(signal_child_pid) and time.time() < deadline:
            time.sleep(0.05)
        child_gone = not _pid_alive(signal_child_pid)

    # --- D. the wrapper: attested route, root-bearing stdout, leaking probe --
    receipt = tmp_root / "i205-receipts.yaml"
    xdg_log = work / "xdg-attested.log"
    env_dump = work / "child-env.txt"
    proc_d, row_d, intent_d, result_d, artifact_d = _i205_dispatch(
        tmp_root,
        stub,
        "attested-root-bearing",
        "root-bearing-verdict",
        attested=True,
        extra_env={
            "OPENCODE_FIXTURE_XDG_LOG": str(xdg_log),
            "OPENCODE_FIXTURE_ENV_DUMP": str(env_dump),
            "OPENCODE_FIXTURE_PROBE_LEAK": "1",
        },
        receipt=receipt,
    )
    xdg_lines = [
        line.strip()
        for line in (xdg_log.read_text(encoding="utf-8").splitlines() if xdg_log.exists() else [])
        if line.strip()
    ]
    child_env_dump = env_dump.read_text(encoding="utf-8") if env_dump.exists() else ""
    receipt_doc = yaml.safe_load(receipt.read_text(encoding="utf-8")) if receipt.exists() else {}
    receipt_rows = (receipt_doc or {}).get("receipts") or []
    receipt_row = receipt_rows[-1] if receipt_rows else {}
    result_text_d = result_d.read_text(encoding="utf-8") if result_d.exists() else ""
    receipt_text_d = receipt.read_text(encoding="utf-8") if receipt.exists() else ""
    artifact_text_d = artifact_d.read_text(encoding="utf-8") if artifact_d.exists() else ""
    capture_root_spellings = []
    if xdg_lines:
        data_home = xdg_lines[0]
        capture_root = str(Path(data_home).parent)
        sentinel = Path(capture_root).name
        capture_root_spellings = [capture_root, os.path.realpath(capture_root), sentinel]
    raw_stdout_path = ROOT / (row_d or {}).get("raw_output_path", "nonexistent")
    raw_stdout_text = raw_stdout_path.read_text(encoding="utf-8") if raw_stdout_path.is_file() else ""
    stderr_path = ROOT / (row_d or {}).get("stderr_path", "nonexistent")
    stderr_text = stderr_path.read_text(encoding="utf-8") if stderr_path.is_file() else ""
    sidecar_text = ""
    live_probe = ((row_d or {}).get("route_attestation_evidence") or {}).get("live_probe") or {}
    if live_probe.get("evidence_artifact_path"):
        sidecar = ROOT / live_probe["evidence_artifact_path"]
        if sidecar.is_file():
            sidecar_text = sidecar.read_text(encoding="utf-8")
    persisted_surfaces = "\n".join(
        [result_text_d, receipt_text_d, artifact_text_d, raw_stdout_text, stderr_text, sidecar_text]
    )

    # --- E. a second capture: distinct root -------------------------------
    xdg_log2 = work / "xdg-second.log"
    proc_e, row_e, _intent_e, _result_e, _artifact_e = _i205_dispatch(
        tmp_root,
        stub,
        "second-capture",
        "happy",
        extra_env={"OPENCODE_FIXTURE_XDG_LOG": str(xdg_log2)},
    )
    xdg_lines2 = [
        line.strip()
        for line in (xdg_log2.read_text(encoding="utf-8").splitlines() if xdg_log2.exists() else [])
        if line.strip()
    ]

    # --- F. verifier: both-or-neither XDG markers --------------------------
    def verify_marker_variant(label: str, mutate, expect_rc: int) -> bool:
        variant = tmp_root / "marker-variants" / label
        variant.mkdir(parents=True, exist_ok=True)
        intent_copy = variant / intent_d.name
        result_copy = variant / result_d.name
        shutil.copy2(intent_d, intent_copy)
        doc = yaml.safe_load(result_d.read_text(encoding="utf-8")) or {}
        mutate(doc["results"][0])
        write_yaml(result_copy, doc)
        proc = subprocess.run(
            [
                "bash",
                str(VERIFY),
                "--allow-pending",
                "--intent",
                str(intent_copy),
                "--result",
                str(result_copy),
                "--adopter-root",
                str(ROOT),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        return proc.returncode == expect_rc

    def drop_state(row):
        row["command_env_redacted"].pop("XDG_STATE_HOME", None)

    def wrong_value(row):
        row["command_env_redacted"]["XDG_STATE_HOME"] = "/var/tmp/leaked"

    def drop_both(row):
        row["command_env_redacted"].pop("XDG_DATA_HOME", None)
        row["command_env_redacted"].pop("XDG_STATE_HOME", None)

    partial_fails = verify_marker_variant("partial", drop_state, 1)
    wrong_fails = verify_marker_variant("wrong-value", wrong_value, 1)
    both_passes = verify_marker_variant("both", lambda row: None, 0)
    neither_passes = verify_marker_variant("historical-neither", drop_both, 0)

    # The SAME rule must reach the APPENDED RECEIPT. The verifier reads the
    # manifest-declared lifecycle_receipt_inventory_path, so the existing strict
    # call path (which always passes --manifest) covers receipt rows too.
    def verify_receipt_variant(label: str, mutate, expect_rc: int) -> bool:
        variant = tmp_root / "receipt-variants" / label
        variant.mkdir(parents=True, exist_ok=True)
        inventory = variant / "lifecycle-receipts.yaml"
        doc = yaml.safe_load(receipt.read_text(encoding="utf-8")) or {}
        mutate((doc.get("receipts") or [{}])[-1])
        write_yaml(inventory, doc)
        manifest = variant / "manifest.yaml"
        write_yaml(manifest, {"lifecycle_receipt_inventory_path": rel(inventory)})
        proc = subprocess.run(
            [
                "bash",
                str(VERIFY),
                "--allow-pending",
                "--intent",
                str(intent_d),
                "--result",
                str(result_d),
                "--adopter-root",
                str(ROOT),
                "--manifest",
                str(manifest),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        return proc.returncode == expect_rc

    receipt_partial_fails = verify_receipt_variant("partial", drop_state, 1)
    receipt_wrong_fails = verify_receipt_variant("wrong-value", wrong_value, 1)
    receipt_both_passes = verify_receipt_variant("both", lambda row: None, 0)
    receipt_neither_passes = verify_receipt_variant("historical-neither", drop_both, 0)

    # FAIL CLOSED: once a manifest DECLARES lifecycle_receipt_inventory_path, an
    # unresolvable, unreadable, malformed-root, or malformed-receipts inventory
    # must be a VIOLATION — never a silent skip that retires the enforcement.
    def verify_inventory_defect(label: str, write_inventory) -> bool:
        variant = tmp_root / "receipt-inventory-defects" / label
        variant.mkdir(parents=True, exist_ok=True)
        inventory = variant / "lifecycle-receipts.yaml"
        write_inventory(inventory)
        manifest = variant / "manifest.yaml"
        write_yaml(manifest, {"lifecycle_receipt_inventory_path": rel(inventory)})
        proc = subprocess.run(
            [
                "bash",
                str(VERIFY),
                "--allow-pending",
                "--intent",
                str(intent_d),
                "--result",
                str(result_d),
                "--adopter-root",
                str(ROOT),
                "--manifest",
                str(manifest),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        return proc.returncode == 1 and "FAIL receipts" in proc.stdout

    def _no_file(path: Path) -> None:
        if path.exists():
            path.unlink()

    def _invalid_yaml(path: Path) -> None:
        write_text(path, "receipts: [\n  - run_id: broken\n:::not yaml:::\n")

    def _malformed_root(path: Path) -> None:
        write_text(path, "- just\n- a\n- list\n")

    def _malformed_receipts(path: Path) -> None:
        write_yaml(path, {"schema_version": 1, "receipts": "not-a-list"})

    inventory_missing_fails = verify_inventory_defect("missing", _no_file)
    inventory_unreadable_fails = verify_inventory_defect("invalid-yaml", _invalid_yaml)
    inventory_bad_root_fails = verify_inventory_defect("malformed-root", _malformed_root)
    inventory_bad_receipts_fails = verify_inventory_defect("malformed-receipts", _malformed_receipts)

    # --- G. cleanup: identity-checked, fd-rooted, no-follow, best-effort ----
    clean_root = oc.create_runtime_root()
    os.makedirs(os.path.join(clean_root.data_home, "opencode", "log"), exist_ok=True)
    write_text(Path(clean_root.data_home) / "opencode" / "log" / "opencode.log", "log\n")
    cleanup_removed = oc.cleanup_runtime_root(clean_root.root, clean_root.dev, clean_root.ino)
    cleanup_gone = not os.path.exists(clean_root.root)

    ambiguous = oc.create_runtime_root()
    cleanup_ambiguous = oc.cleanup_runtime_root(ambiguous.root, ambiguous.dev, ambiguous.ino + 1)
    ambiguous_residue = os.path.isdir(ambiguous.root)

    repop = oc.create_runtime_root()
    cleanup_repop = oc.cleanup_runtime_root(
        repop.root,
        repop.dev,
        repop.ino,
        after_purge_hook=lambda root: Path(root, "repopulated.txt").write_text("x", encoding="utf-8"),
    )
    repop_residue = os.path.isdir(repop.root)

    nonempty = oc.create_runtime_root()
    locked = Path(nonempty.data_home) / "locked"
    locked.mkdir()
    (locked / "keep.txt").write_text("x", encoding="utf-8")
    os.chmod(locked, 0o500)
    cleanup_nonempty = oc.cleanup_runtime_root(nonempty.root, nonempty.dev, nonempty.ino)
    nonempty_residue = os.path.isdir(nonempty.root)
    os.chmod(locked, 0o700)

    # --- H. sanitizer: every spelling, fail-closed sentinel -----------------
    leaky = "\n".join(
        [
            f"lexical {root_a.root}/opencode/log/opencode.log",
            f"realpath {root_a.root_realpath}/opencode",
            "json " + root_a.root.replace("/", "\\/"),
            f"uri file://{root_a.root}",
            f"sentinel {root_a.sentinel}",
        ]
    )
    sanitized = oc.sanitize_text(leaky, root_a)
    sanitizer_clean = (
        root_a.sentinel not in sanitized
        and root_a.root not in sanitized
        and root_a.root_realpath not in sanitized
        and sanitized.count(I205_MARKER) >= 5
    )

    for leftover in (root_a, root_b, root_c, root_d, ambiguous, repop, nonempty):
        oc.cleanup_runtime_root(leftover.root, leftover.dev, leftover.ino)

    temp_parent = os.path.dirname(root_a.root)

    # ---- UNCOUNTED: declared-inventory fail-closed coverage ---------------
    for defect_label, defect_ok in (
        ("a declared inventory path that resolves to no existing file", inventory_missing_fails),
        ("a declared inventory that cannot be read or parsed as YAML", inventory_unreadable_fails),
        ("a declared inventory whose root is not a mapping", inventory_bad_root_fails),
        ("a declared inventory without a receipts list", inventory_bad_receipts_fails),
    ):
        check(
            failures,
            "receipt-inventory",
            f"the verifier FAILS CLOSED on {defect_label}",
            defect_ok,
        )

    # ================= PASS xdg-isolation: 17 ==============================
    check(
        failures,
        "xdg-isolation",
        "runtime root is mkdtemp under a validated absolute temp parent, mode 0700, identity recorded",
        os.path.isabs(temp_parent)
        and root_a.mode == 0o700
        and root_a.dev
        and root_a.ino
        and root_a.root != root_b.root,
    )
    parent_env = os.environ
    rebound_ok = (
        child_env.get("XDG_DATA_HOME") == root_a.data_home
        and child_env.get("XDG_STATE_HOME") == root_a.state_home
        and child_env.get("HOME") == parent_env.get("HOME")
        and child_env.get("XDG_CONFIG_HOME") == parent_env.get("XDG_CONFIG_HOME")
        and child_env.get("XDG_CACHE_HOME") == parent_env.get("XDG_CACHE_HOME")
    )
    check(
        failures,
        "xdg-isolation",
        "the ONLY child-environment rebinding is XDG_DATA_HOME and XDG_STATE_HOME; HOME/XDG_CONFIG_HOME/XDG_CACHE_HOME are untouched",
        rebound_ok,
    )
    one_root_reused = (
        len(xdg_lines) == 2
        and xdg_lines[0] == xdg_lines[1]
        and len(xdg_lines2) >= 2
        and xdg_lines2[0] != xdg_lines[0]
    )
    check(
        failures,
        "xdg-isolation",
        "one capture owns one root, reused across its --version probe and its attempt; two captures get distinct roots",
        one_root_reused,
        f"{xdg_lines} vs {xdg_lines2}",
    )
    no_capture_pathname = bool(child_env_dump) and (
        "/spool" not in child_env_dump
        and ".raw.txt" not in child_env_dump
        and ".stderr.txt" not in child_env_dump
        and all(str(p) not in child_env_dump for p in (out_a, err_a))
    )
    check(
        failures,
        "xdg-isolation",
        "no capture pathname is supplied to the child, and no spool pathname appears in argv or the environment",
        no_capture_pathname,
    )
    check(
        failures,
        "xdg-isolation",
        "spool descriptors are unlinked before child spawn (st_nlink == 0 at spawn)",
        result_a.spool_nlink_at_spawn == [0, 0],
        str(result_a.spool_nlink_at_spawn),
    )
    check(
        failures,
        "xdg-isolation",
        "spool fds are mode 0600, carry FD_CLOEXEC, and are non-inheritable",
        result_a.spool_modes == [0o600, 0o600]
        and result_a.spool_cloexec == [True, True]
        and result_a.spool_inheritable == [False, False],
    )
    stdin_unchanged = child_fds and all(row[0] in (0, 1, 2) for row in child_fds)
    check(
        failures,
        "xdg-isolation",
        "no spool descriptor is inherited: among capture-storage descriptors only the stdout/stderr pipe write ends are passed, and existing stdin handling is unchanged",
        bool(stdin_unchanged) and not (spool_ids & child_fd_ids),
        str(child_fds),
    )
    check(
        failures,
        "xdg-isolation",
        "the exec'd child scans its descriptors and no fd matches the spool by (st_dev, st_ino)",
        bool(child_fd_ids) and not (spool_ids & child_fd_ids),
    )
    reopen_fails = True
    for path in result_a.spool_creation_paths:
        if os.path.lexists(path):
            reopen_fails = False
        else:
            try:
                open(path, "rb").close()
                reopen_fails = False
            except OSError:
                pass
    check(
        failures,
        "xdg-isolation",
        "the spool creation pathname is absent before spawn and reopening it fails",
        result_a.spool_creation_path_absent and reopen_fails,
    )
    check(
        failures,
        "xdg-isolation",
        "spool fds are closed promptly after their final processing read (hygiene only; not claimed to defeat ptrace or a prior hostile duplicate)",
        result_a.spool_closed_after_final_read,
    )
    # Markdown emphasis and hard wraps are normalized away before matching the
    # contract's own sentences.
    spec_norm = re.sub(r"\s+", " ", spec_text.replace("*", "").replace("`", ""))
    residual_recorded = (
        "No active claim of same-UID FD isolation exists" in spec_norm
        and "not a portable same-UID isolation mechanism" in spec_norm
        and "pidfd_getfd" in spec_norm
        and "defense in depth, not a security boundary" in spec_norm
        and "capture-stable does not attest spool integrity against them" in spec_norm
    )
    check(
        failures,
        "xdg-isolation",
        "the contract claims NO same-UID FD isolation and records the cross-process-FD and supervisor-tampering residuals",
        residual_recorded,
    )
    check(
        failures,
        "xdg-isolation",
        "behavior is not gated on /proc denial: the probe is diagnostic only and either outcome is acceptable",
        result_a.proc_fd_policy in ("unprobed", "readable", "denied") and result_a.capture_stable,
    )
    only_enum_persists = (
        bool(capture_root_spellings)
        and all(spelling not in persisted_surfaces for spelling in capture_root_spellings)
        and I205_MARKER in raw_stdout_text
        and (row_d or {}).get("raw_output_hash") == result_sha(raw_stdout_path)
    )
    check(
        failures,
        "xdg-isolation",
        "capture-derived surfaces and their hashes derive from the sanitized post-capture snapshot, the spool is not reread, and only the closed-enum decision may cross from the raw bytes (R4.7)",
        only_enum_persists,
    )
    probe_sanitized = (
        I205_MARKER in str((row_d or {}).get("cli_version") or "")
        and (row_d or {}).get("provider_probe_hash")
        == "sha256:" + sha256_text(str((row_d or {}).get("cli_version") or ""))
        and all(sp not in sidecar_text for sp in capture_root_spellings)
        and sanitizer_clean
    )
    check(
        failures,
        "xdg-isolation",
        "the sanitizer boundary covers the --version probe output, the supervisor diagnostics, captures, sidecars, and route-attestation evidence, with a fail-closed sentinel assertion",
        probe_sanitized,
        str((row_d or {}).get("cli_version")),
    )
    markers = {"XDG_DATA_HOME": "<redacted>", "XDG_STATE_HOME": "<redacted>"}
    result_markers = {
        k: (row_d or {}).get("command_env_redacted", {}).get(k) for k in markers
    }
    receipt_markers = {
        k: (receipt_row or {}).get("command_env_redacted", {}).get(k) for k in markers
    }
    bindings_bind_final_bytes = (
        (row_d or {}).get("artifact_sha256") == result_sha(artifact_d)
        and (row_d or {}).get("promoted_artifact_sha256") == result_sha(artifact_d)
        and (receipt_row or {}).get("output_artifact_sha256")
        == result_sha(artifact_d).replace("sha256:", "")
        and live_probe.get("artifact_sha256") == result_sha(artifact_d)
    )
    check(
        failures,
        "xdg-isolation",
        "every capture-derived hash is computed over sanitized bytes, the exact artifact bindings bind the FINAL ACCEPTED on-disk bytes, and the producer emits BOTH exact markers on the result AND the appended receipt",
        result_markers == markers and receipt_markers == markers and bindings_bind_final_bytes,
        f"{result_markers} {receipt_markers}",
    )
    check(
        failures,
        "xdg-isolation",
        "the verifier enforces pair atomicity and exact values on RESULT rows AND on APPENDED RECEIPT rows when either key is present, while a historical row with neither key stays compatible and no discriminator is added",
        partial_fails
        and wrong_fails
        and both_passes
        and neither_passes
        and receipt_partial_fails
        and receipt_wrong_fails
        and receipt_both_passes
        and receipt_neither_passes,
        f"result(partial={partial_fails} wrong={wrong_fails} both={both_passes} neither={neither_passes}) "
        f"receipt(partial={receipt_partial_fails} wrong={receipt_wrong_fails} "
        f"both={receipt_both_passes} neither={receipt_neither_passes})",
    )
    check(
        failures,
        "xdg-isolation",
        "cleanup is identity-checked, fd-rooted, no-follow, and best-effort: it removes a clean root but ABORTS and leaves residue on ambiguity, repopulation, or a non-empty directory",
        cleanup_removed == "removed"
        and cleanup_gone
        and cleanup_ambiguous == "aborted-identity-ambiguous"
        and ambiguous_residue
        and cleanup_repop == "aborted-repopulated"
        and repop_residue
        and cleanup_nonempty == "aborted-non-empty"
        and nonempty_residue,
        f"{cleanup_removed} {cleanup_ambiguous} {cleanup_repop} {cleanup_nonempty}",
    )

    # ================= PASS supervisor: 10 =================================
    fresh_group = (
        dump.get("pid")
        and dump.get("pid") == dump.get("pgid") == dump.get("sid")
        and dump.get("pgid") != os.getpgid(0)
        and result_a.child_pgid == dump.get("pgid")
    )
    check(
        failures,
        "supervisor",
        "each --version probe and each existing primary/fallback attempt is supervised in a fresh process group/session",
        bool(fresh_group),
    )
    dispatch_src = DISPATCH.read_text(encoding="utf-8")
    backgrounded = (
        'python3 "${supervisor_args[@]}" -- "$@" >"$status_file" &' in dispatch_src
        and 'wait "$opencode_supervisor_pid"' in dispatch_src
    )
    check(
        failures,
        "supervisor",
        "the Bash-visible supervisor is backgrounded with an interruptible wait (a foreground child would defer Bash traps)",
        backgrounded,
    )
    traps_installed = (
        "trap 'opencode_forward_signal HUP' HUP" in dispatch_src
        and "trap 'opencode_forward_signal INT' INT" in dispatch_src
        and "trap 'opencode_forward_signal TERM' TERM" in dispatch_src
    )
    check(
        failures,
        "supervisor",
        "the first catchable HUP/INT/TERM is latched and forwarded; TERM, then a bounded KILL, is sent to the child process group",
        traps_installed and signal_rc == 70 and child_gone,
        f"rc={signal_rc} child_gone={child_gone}",
    )
    check(
        failures,
        "supervisor",
        "managed-group-drained is defined as the original process group returning ESRCH",
        result_a.managed_group_drained and oc._group_drained(result_a.child_pgid),
    )
    conjunction = all(
        oc.capture_stable_from(*bits) == all(bits)
        for bits in (
            (True, True, True, True),
            (False, True, True, True),
            (True, False, True, True),
            (True, True, False, True),
            (True, True, True, False),
        )
    )
    check(
        failures,
        "supervisor",
        "capture-stable requires ALL FOUR: pipe EOF, direct-child reap, matched nonce acknowledgement, and ESRCH on the original process group",
        conjunction
        and result_a.capture_stable
        and result_a.pipes_eof
        and result_a.child_reaped
        and result_a.nonce_matched,
    )
    check(
        failures,
        "supervisor",
        "neither state proves tree-wide descendant termination — the contract says so rather than claiming otherwise",
        "neither proves tree-wide descendant termination" in spec_text.lower()
        or "**neither proves tree-wide descendant termination**" in spec_text,
    )
    escaped_fails_closed = (
        not result_c.capture_stable
        and not result_c.pipes_eof
        and not result_c.persisted
        and result_c.local_failure_class == ""
        and not out_c.exists()
        and not err_c.exists()
    )
    check(
        failures,
        "supervisor",
        "an escaped descendant retaining a capture pipe prevents EOF, so capture-stable is never reached and the wrapper fails closed (no classification, no sanitization, no persistence)",
        escaped_fails_closed,
        f"stable={result_c.capture_stable} eof={result_c.pipes_eof} persisted={result_c.persisted}",
    )
    check(
        failures,
        "supervisor",
        "a detached descendant that closes the capture pipes but retains an XDG path is recorded as an explicit residual risk, not a solved condition",
        "detached descendant that closes the capture pipes but retains an XDG path" in spec_text,
    )
    temporal = (
        not out_d.exists()
        and not err_d.exists()
        and "no rollback is promised" in spec_text
        and "sanitized prefix may remain" in spec_text
        and "supervisor-issued `SIGKILL` to the child process group" in spec_text
    )
    check(
        failures,
        "supervisor",
        "temporal semantics hold: a caught signal or a failure to reach capture-stable before the first persistence write yields NO capture-derived persistence; a wrapper SIGKILL after persistence begins promises no rollback and may leave a sanitized prefix; a supervisor SIGKILL to the child group is distinct",
        temporal,
    )
    lock_unchanged = 'lock_file="$result_file.lock"' in dispatch_src
    check(
        failures,
        "supervisor",
        "residue is best-effort (created 0700, mode and name not guaranteed afterwards) and no result/artifact transaction semantics change",
        lock_unchanged
        and "best-effort residue may remain" in spec_text
        and ambiguous_residue
        and repop_residue,
    )


def run_i205_local_class_checks(failures, tmp_root: Path, stub: Path) -> None:
    """`PASS local-class:` — per-attempt precedence, binding, and suppression."""
    sys.path.insert(0, str(ROOT / "scripts" / "_lib"))
    import opencode_capture as oc

    root = oc.create_runtime_root()
    log = f"{root.data_home}/opencode/log/opencode.log"
    denial = f"Unknown: FileSystem.open ({log})"
    sqlite = "SQLiteError: no such column: x\n    at prepare (bun:sqlite:345:37)"

    sqlite_first = oc.local_failure_class(sqlite, denial, root) == "local-cli-error"
    sandbox_bound = oc.local_failure_class("", denial, root) == "sandbox-filesystem-denied"
    no_local = oc.local_failure_class("", "502 bad gateway from upstream", root) == ""

    # A root-bearing raw snapshot: the class is chosen from the RAW bytes, but
    # only the closed enum value survives — the sanitized snapshot is what any
    # downstream CONTENT use sees.
    sanitized_stderr = oc.sanitize_text(denial, root)
    sanitize_before_use = (
        root.root not in sanitized_stderr
        and root.sentinel not in sanitized_stderr
        and I205_MARKER in sanitized_stderr
    )

    # The wrapper: 429 + a bound local class must NOT trigger the fallback chain
    # even though the intent declares fallback_models.
    xdg_log = tmp_root / "i205" / "xdg-local-class.log"
    xdg_log.parent.mkdir(parents=True, exist_ok=True)
    proc, row, intent, result, _artifact = _i205_dispatch(
        tmp_root,
        stub,
        "local-class-suppression",
        "sandbox-fs-429-suppressed",
        fallback_models=["glm-4.7", "glm-4.6"],
        extra_env={"OPENCODE_FIXTURE_XDG_LOG": str(xdg_log)},
    )
    attempts = (row or {}).get("fallback_attempts") or []
    # Fallback is suppressed even though the intent declared fallback_models AND
    # the primary detected a 429: only the primary attempt ran. The recorded
    # fallback_reason stays inside the frozen closed set the verifier already
    # accepts (this slice adds no fallback-reason code); the honest substrate
    # signal is the bound local failure class.
    suppressed = (
        proc.returncode == 1
        and (row or {}).get("opencode_dispatch_failure_class") == "sandbox-filesystem-denied"
        and len(attempts) == 1
        and attempts[0].get("mode") == "primary"
        and (row or {}).get("fallback_candidate_chain") == ["glm-4.7", "glm-4.6"]
        and (row or {}).get("fallback_reason") == "429_no_fallback_models"
    )
    result_text = result.read_text(encoding="utf-8") if result.exists() else ""
    stderr_capture = ROOT / (row or {}).get("stderr_path", "nonexistent")
    stderr_capture_text = (
        stderr_capture.read_text(encoding="utf-8") if stderr_capture.is_file() else ""
    )
    # Only the CLOSED-enum value crosses from the raw decision: the generated
    # root — in any spelling — must not reach the result, the stderr tail, or
    # any capture-derived hash, and the persisted capture hash must be the hash
    # of the SANITIZED bytes on disk.
    dispatch_xdg = [
        line.strip()
        for line in (xdg_log.read_text(encoding="utf-8").splitlines() if xdg_log.exists() else [])
        if line.strip()
    ]
    spellings = []
    if dispatch_xdg:
        dispatch_root = str(Path(dispatch_xdg[0]).parent)
        spellings = [dispatch_root, os.path.realpath(dispatch_root), Path(dispatch_root).name]
    only_enum_crosses = (
        bool(spellings)
        and all(sp not in result_text for sp in spellings)
        and all(sp not in stderr_capture_text for sp in spellings)
        and I205_MARKER in stderr_capture_text
        and (row or {}).get("stderr_hash") == result_sha(stderr_capture)
    )
    oc.cleanup_runtime_root(root.root, root.dev, root.ino)

    # PER-ATTEMPT suppression: the primary opens the fallback chain on a genuine
    # 429; fallback attempt 1 binds a local class while exiting 0 with
    # verdict-shaped stdout. It must NOT be accepted as success, and fallback
    # attempt 2 must never run.
    counter = tmp_root / "i205" / "fallback-chain.count"
    counter.parent.mkdir(parents=True, exist_ok=True)
    chain_proc, chain_row, chain_intent, chain_result, chain_artifact = _i205_dispatch(
        tmp_root,
        stub,
        "local-class-fallback-chain",
        "sandbox-fs-fallback-chain",
        fallback_models=["glm-4.7", "glm-4.6"],
        extra_env={"OPENCODE_FIXTURE_COUNTER": str(counter)},
    )
    chain_attempts = (chain_row or {}).get("fallback_attempts") or []
    chain_invocations = len(
        [line for line in counter.read_text(encoding="utf-8").splitlines() if line.strip()]
    ) if counter.exists() else 0
    fallback_attempt_suppressed = (
        chain_proc.returncode == 1
        and chain_invocations == 2  # primary + ONE fallback; attempt 3 never ran
        and len(chain_attempts) == 2
        and chain_attempts[1].get("mode") == "fallback"
        and (chain_row or {}).get("status") == "failed"
        and not chain_artifact.exists()
        and (chain_row or {}).get("opencode_dispatch_failure_class")
        == "sandbox-filesystem-denied"
        and (chain_row or {}).get("fallback_reason") == "429_exhausted_after_1_fallbacks"
        and (chain_row or {}).get("wrapper_429_classification") == "failed-fallback-exhausted"
    )

    check(
        failures,
        "local-class",
        "per attempt, before M5, the raw Bun/SQLite pass runs FIRST and outranks a co-occurring capture-bound signature",
        sqlite_first,
    )
    check(
        failures,
        "local-class",
        "then the raw capture-bound stderr signature matching this capture's exact generated XDG_DATA_HOME/opencode/log/opencode.log spelling binds sandbox-filesystem-denied",
        sandbox_bound,
    )
    check(
        failures,
        "local-class",
        "the CLOSED-enum value is bound and ONLY that fixed enum value persists — no raw capture byte, generated-root spelling, path, excerpt, diagnostic, or pre-sanitization hash reaches a persisted surface (R4.7)",
        suppressed and only_enum_crosses,
    )
    check(
        failures,
        "local-class",
        "the streams are sanitized before generic classification and before every downstream CONTENT use",
        sanitize_before_use,
    )
    check(
        failures,
        "local-class",
        "the unchanged generic classes run only afterwards, and only if no local class matched",
        no_local,
    )
    check(
        failures,
        "local-class",
        "either local class suppresses wrapper fallback PER ATTEMPT — a bound class on the primary opens no chain, and a class bound on a fallback attempt can never be accepted as success and stops every later fallback; otherwise existing fallback behavior is unchanged",
        suppressed and fallback_attempt_suppressed,
        f"primary(attempts={len(attempts)} reason={(row or {}).get('fallback_reason')!r}) "
        f"chain(invocations={chain_invocations} attempts={len(chain_attempts)} "
        f"class={(chain_row or {}).get('opencode_dispatch_failure_class')!r} "
        f"status={(chain_row or {}).get('status')!r})",
    )
    run_verified(failures, "i205-local-class-suppression-verify", 0, intent, result)
    run_verified(failures, "i205-local-class-fallback-chain-verify", 0, chain_intent, chain_result)


def run_i205_historical_compat_checks(failures, tmp_root: Path, stub: Path) -> None:
    """`PASS historical-compat:` — what this slice does NOT change."""
    dispatch_src = DISPATCH.read_text(encoding="utf-8")
    verify_src = VERIFY.read_text(encoding="utf-8")

    argv_unchanged = (
        '"$resolved_realpath" run \\\n            --model "$opencode_model_ref" \\\n            --dir "$repo_root" \\\n            "$prompt_body"'
        in dispatch_src
        and "--pure" not in dispatch_src
        and "OPENCODE_DISABLE_PROJECT_CONFIG" not in dispatch_src
        and 'OPENCODE_CONFIG_CONTENT=$opencode_config_content' in dispatch_src
    )
    check(
        failures,
        "historical-compat",
        "the existing OpenCode argv, inline config discovery, prompt, and model fallback are unchanged — no --pure, no --agent, no preflights, no permission policy, no OPENCODE_DISABLE_PROJECT_CONFIG, no tool/MCP/skill checks",
        argv_unchanged,
    )

    # F36 consumes the SANITIZED stdout snapshot: for a ROOT-BEARING capture its
    # promoted bytes and hashes INTENTIONALLY differ from the raw ones (R4.8).
    proc, row, intent, result, artifact = _i205_dispatch(
        tmp_root, stub, "f36-sanitized-snapshot", "root-bearing-verdict"
    )
    artifact_text = artifact.read_text(encoding="utf-8") if artifact.exists() else ""
    raw_path = ROOT / (row or {}).get("raw_output_path", "nonexistent")
    raw_text = raw_path.read_text(encoding="utf-8") if raw_path.is_file() else ""
    f36_ok = (
        proc.returncode == 0
        and (row or {}).get("artifact_source") == "raw_transcript_promoted"
        and I205_MARKER in artifact_text
        and "opencode/log/opencode.log" in artifact_text  # the algorithm still promotes the body
        and (row or {}).get("raw_transcript_sha256") == "sha256:" + sha256_text(raw_text)
        and (row or {}).get("promoted_artifact_sha256") == result_sha(artifact)
        and (row or {}).get("artifact_sha256") == result_sha(artifact)
        and I205_MARKER in raw_text
    )
    check(
        failures,
        "historical-compat",
        "worker_file and F38 promotion semantics are unchanged, and F36's ALGORITHM is unchanged while it consumes the SANITIZED snapshot — for a root-bearing capture its persisted bytes and hashes INTENTIONALLY differ from the raw ones (R4.8), and there is no artifact_source predicate and no F38 key rejection",
        f36_ok,
        f"source={(row or {}).get('artifact_source')!r}",
    )

    declared_additions_only = (
        '"sandbox-filesystem-denied",' in verify_src
        and "OPENCODE_XDG_MARKER_KEYS" in verify_src
        and "route_attestation.py" not in verify_src.split("OPENCODE_XDG_MARKER_KEYS")[1][:2000]
    )
    check(
        failures,
        "historical-compat",
        "artifact/result/receipt locks, schemas, and route attestation are unchanged, and verifier behavior is unchanged for all unrelated/historical behavior — the only declared additions are the new enum member and the both-or-neither XDG marker validation",
        declared_additions_only and 'lock_file="$result_file.lock"' in dispatch_src,
    )

    # A historical row carrying NEITHER XDG key is byte-for-byte unchanged in
    # verifier behavior.
    historical_intent, historical_result = build_case(tmp_root, "i205-historical-neither")
    before = historical_result.read_bytes()
    run_verified(failures, "i205-historical-neither", 0, historical_intent, historical_result)
    unchanged = historical_result.read_bytes() == before
    row_doc = yaml.safe_load(historical_result.read_text(encoding="utf-8")) or {}
    historical_row = (row_doc.get("results") or [{}])[0]
    env_keys = set((historical_row.get("command_env_redacted") or {}))
    check(
        failures,
        "historical-compat",
        "historical rows with NEITHER XDG key remain byte-for-byte unchanged in verifier behavior",
        unchanged and not ({"XDG_DATA_HOME", "XDG_STATE_HOME"} & env_keys),
    )


def main() -> int:
    print("::: model-routing-opencode-fixture :::")
    # V2-I228 (#228) round-3: this fixture dispatches a SYNTHETIC deliverable
    # against the real adopter root, so its attempts now accrue in the canonical
    # repository-anchored spend ledger and the second run would be refused on the
    # round floor. See _fixture_lib.reset_fixture_cb_ledger.
    reset_fixture_cb_ledger(ROOT, "i205-sboxfs-fixture")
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
        # ---- issue #205: the capture-bound sandbox-filesystem-denied class ---
        # The observed signature plus three further positives resolve to the new
        # class; a strong Bun/SQLite collision stays local-cli-error; and NINE
        # near misses keep their existing class.
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "sandbox-filesystem-denied",
            1,
            "sandbox-filesystem-denied",
        )
        for sandbox_positive in (
            "sandbox-fs-collision",
            "sandbox-fs-permdenied",
            "sandbox-fs-json-escaped",
        ):
            run_wrapper_case(
                failures,
                tmp_root,
                stub,
                sandbox_positive,
                1,
                "sandbox-filesystem-denied",
            )
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "sandbox-fs-sqlite-collision",
            1,
            "local-cli-error",
        )
        for near_miss in (
            "sandbox-fs-other-file",
            "sandbox-fs-bare-open",
            "sandbox-fs-notopencode",
            "sandbox-fs-log-bak",
            "sandbox-fs-cross-line",
            "sandbox-fs-stdout-prose",
            "sandbox-fs-upstream-envelope",
            "sandbox-fs-plain-prose",
            "sandbox-fs-foreign-root",
        ):
            run_wrapper_case(
                failures,
                tmp_root,
                stub,
                near_miss,
                1,
                "malformed-output",
            )
        # Direct negative coverage for the R2 trailer grammar: only an errno
        # phrase may follow the closing paren. Arbitrary prose keeps
        # malformed-output, and a same-line UPSTREAM envelope after the paren
        # keeps its upstream class. These names sit outside the pinned
        # near-miss/positive alternations, so the counted ledgers are unchanged.
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "sandbox-fs-prose-trailer",
            1,
            "malformed-output",
        )
        run_wrapper_case(
            failures,
            tmp_root,
            stub,
            "sandbox-fs-envelope-suffix",
            1,
            "server-5xx",
        )
        run_i205_signature_grammar_checks(failures)
        run_i205_capture_checks(failures, tmp_root, stub)
        run_i205_local_class_checks(failures, tmp_root, stub)
        run_i205_historical_compat_checks(failures, tmp_root, stub)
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

    # V2-I228 (#228) round-3: leave no canonical spend ledger behind — this
    # deliverable is fixture scratch, and an untracked ledger in
    # .llm-dev/circuit-breaker/ would dirty the working tree. Real deliverables
    # keep theirs: it is committable durable evidence that must survive a fresh
    # clone, which is why the directory is NOT gitignored.
    reset_fixture_cb_ledger(ROOT, "i205-sboxfs-fixture")
    if failures:
        print("FAIL model-routing-opencode-fixture:", ", ".join(failures), file=sys.stderr)
        return 1
    print("PASS model-routing-opencode-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
