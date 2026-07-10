#!/usr/bin/env python3
"""Executable fixture for PR #80 S2 redaction and endpoint-origin audit."""

import base64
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
sys.path.insert(0, str(ROOT / "scripts" / "_lib"))
from route_redaction import (  # noqa: E402
    allowed_high_entropy_tokens_from_manifest,
    compare_s2_metadata,
    record_requires_file_scan,
    scan_text_for_secrets,
    validate_endpoint_origin,
    validate_record_redaction,
    validate_structured_redaction,
)
from verdict_shape import strip_bounded_leading_preamble  # noqa: E402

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


def first_party_route():
    return {
        "serving_provider": "anthropic",
        "wire_protocol": "anthropic-native",
        "evidence_trust_tier": "first-party-native",
    }


def redacted_endpoint(label="neuralwatt"):
    return {
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": "sha256:" + sha256_text(f"endpoint:{label}"),
        "endpoint_origin_label": label,
    }


def verdict_text(title, leak_text=""):
    body = (
        "---\n"
        "phase: B.1\n"
        "role: peer\n"
        "family: claude\n"
        "status: completed\n"
        "evidence_labels_used:\n"
        "  - static-inspection\n"
        "---\n"
        f"# {title}\n\n"
        "Static inspection fixture artifact.\n"
    )
    if leak_text:
        body += f"\n{leak_text}\n"
    return body


def build_dispatch_case(
    root,
    name,
    *,
    route=None,
    result_extra=None,
    artifact_leak="",
    prompt_leak="",
    raw_leak="",
    stderr_leak="",
):
    case_dir = root / name
    rb = case_dir / "review-board"
    prompts = rb / ".prompts"
    raw = rb / ".raw"
    did = f"s2-{name}"
    artifact = rb / f"{did}.md"
    prompt = prompts / f"{did}.md"
    raw_output = raw / f"{did}.raw.txt"
    stderr = raw / f"{did}.stderr.txt"
    intent = rb / f"{did}-dispatch-intent.yaml"
    result = rb / f"{did}-dispatch-result.yaml"

    artifact_text = verdict_text("S2 fixture verdict", artifact_leak)
    prompt_text = "Review the S2 fixture artifact.\n" + prompt_leak
    raw_text = artifact_text + raw_leak
    stderr_text = stderr_leak

    write_text(artifact, artifact_text)
    write_text(prompt, prompt_text)
    write_text(raw_output, raw_text)
    write_text(stderr, stderr_text)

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
        "stderr_hash": result_sha(stderr),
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
    if result_extra:
        result_entry.update(result_extra)

    write_yaml(intent, intent_doc)
    write_yaml(result, {"results": [result_entry]})
    return intent, result


def build_advisory_endpoint_case(root, name, *, public=False):
    route = {
        "serving_provider": "neuralwatt",
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": "self-asserted-router",
        "command_env_redacted": {"OPENAI_API_KEY": "<redacted:env>"},
    }
    if public:
        route.update(
            {
                "endpoint_origin_public": True,
                "endpoint_origin_hash": "sha256:" + sha256_text("https://api.openai.com"),
                "endpoint_origin_label": "openai",
                "endpoint_origin_public_url": "https://api.openai.com",
            }
        )
    else:
        route.update(redacted_endpoint("neuralwatt"))

    intent, result = build_dispatch_case(root, name, route=route)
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
    clean_artifact_text = verdict_text("S2 superseding verdict")
    write_text(clean_artifact, clean_artifact_text)
    write_text(clean_prompt, "Review the S2 fixture superseder.\n")
    write_text(clean_raw, clean_artifact_text)
    write_text(clean_stderr, "")

    dispatch.update(
        {
            "advisory_only": True,
            "advisory_reason": "fixture pins S2 lower-trust route redaction behavior",
            "superseded_by_dispatch_id": superseder_id,
            "supersession_mode": "same_family",
        }
    )
    superseding_dispatch = copy.deepcopy(dispatch)
    for key in ("advisory_only", "advisory_reason", "superseded_by_dispatch_id", "supersession_mode"):
        superseding_dispatch.pop(key, None)
    superseding_dispatch["dispatch_id"] = superseder_id
    superseding_dispatch["expected_artifact"] = rel(clean_artifact)
    intent_doc["dispatches"].append(superseding_dispatch)

    superseding_result = copy.deepcopy(advisory)
    for key in (
        "serving_provider",
        "wire_protocol",
        "evidence_trust_tier",
        "command_env_redacted",
        "provider_config_redacted",
        "endpoint_origin_redacted",
        "endpoint_origin_hash",
        "endpoint_origin_label",
        "endpoint_origin_public",
        "endpoint_origin_public_url",
    ):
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


def run_dispatch_case(
    tmp_root,
    failures,
    name,
    expect_rc,
    *,
    route=None,
    manifest_path=None,
    must_contain=None,
    **kwargs,
):
    intent, result = build_dispatch_case(tmp_root, name, route=route, **kwargs)
    return run_verified_case(
        failures,
        name,
        expect_rc,
        intent,
        result,
        manifest_path=manifest_path,
        must_contain=must_contain,
    )


def run_verified_case(
    failures,
    name,
    expect_rc,
    intent,
    result,
    *,
    manifest_path=None,
    must_contain=None,
):
    cmd = [
        "bash",
        "scripts/verify-family-dispatch.sh",
        "--allow-pending",
        "--intent",
        str(intent),
        "--result",
        str(result),
        "--adopter-root",
        str(ROOT),
    ]
    if manifest_path is not None:
        cmd.extend(["--manifest", str(manifest_path)])
    proc = run_expect(
        cmd,
        expect_rc,
        f"family-dispatch {name}",
        failures,
        cwd=ROOT,
    )
    combined = proc.stdout + proc.stderr
    if must_contain:
        needles = [must_contain] if isinstance(must_contain, str) else list(must_contain)
        for needle in needles:
            if needle in combined:
                print(f"  PASS {name} diagnostic contains {needle!r}")
            else:
                print(f"  FAIL {name} diagnostic missing {needle!r}")
                failures.append(f"{name}-diagnostic-{needle}")
    return proc


def expect_helper_problem(failures, name, problems, needles):
    combined = "\n".join(problems)
    if problems and all(needle in combined for needle in needles):
        print(f"  PASS helper {name}")
        return
    print(f"  FAIL helper {name}")
    print(f"    problems={problems!r}")
    print(f"    expected needles={needles!r}")
    failures.append(f"helper-{name}")


def expect_helper_clean(failures, name, problems):
    if not problems:
        print(f"  PASS helper {name}")
        return
    print(f"  FAIL helper {name}")
    print(f"    problems={problems!r}")
    failures.append(f"helper-{name}")


def main():
    print("::: model-routing-redaction-fixture :::")
    failures = []
    safe_digest = "sha256:" + ("a" * 64)
    short_entropy = "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789"
    wrapped_secret = base64.b64encode(
        hashlib.sha512(b"wrapped secret").digest()
    ).decode("ascii")
    valid_sri = base64.b64encode(
        hashlib.sha512(b"valid sri").digest()
    ).decode("ascii")
    valid_png_data_uri = (
        "data:image/png;base64,"
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/p9sAAAAASUVORK5CYII="
    )
    lifecycle_dispatch_id = "issue-187-orchestrator-role-clarification-D.2-glm-adversarial"
    expect_helper_clean(
        failures,
        "long-lifecycle-dispatch-id-pass",
        scan_text_for_secrets(lifecycle_dispatch_id, "dispatch_id"),
    )
    expect_helper_clean(
        failures,
        "long-lifecycle-artifact-text-pass",
        scan_text_for_secrets(
            "\n".join(
                [
                    "---",
                    f"id: {lifecycle_dispatch_id}",
                    "deliverable_id: issue-187-orchestrator-role-clarification",
                    "phase: D.2",
                    "family: glm",
                    "---",
                    "# Adversarial Review - issue-187-orchestrator-role-clarification / D.2 / glm",
                ]
            ),
            "artifact",
        ),
    )
    expect_helper_clean(
        failures,
        "live-probe-filename-pass",
        scan_text_for_secrets(
            "model-routing-neuralwatt-opencode-live-probe.py",
            "artifact",
        ),
    )
    expect_helper_problem(
        failures,
        "long-lifecycle-dispatch-id-still-catches-secret",
        scan_text_for_secrets(
            "issue-187-orchestrator-role-clarification-D.2-glm-AbCdEfGhIjKlMnOpQrStUvWxYz0123456789",
            "dispatch_id",
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_problem(
        failures,
        "safe-digest-does-not-hide-later-high-entropy-token",
        scan_text_for_secrets(f"{safe_digest} {short_entropy}", "helper-text"),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_problem(
        failures,
        "prefixed-query-secret-key",
        validate_structured_redaction(
            {"endpoint": "https://api.example.com/chat?google_api_key=fixture"},
            "helper-query",
        ),
        ["secret-redaction", "secret-bearing-url"],
    )
    expect_helper_problem(
        failures,
        "embedded-json-secret-key",
        validate_structured_redaction(
            {"snapshot": '{"OPENAI_API_KEY":"fixture"}'},
            "helper-json",
        ),
        ["secret-redaction", "OPENAI_API_KEY"],
    )
    expect_helper_problem(
        failures,
        "public-link-local-host-rejected",
        validate_endpoint_origin(
            {
                "endpoint_origin_public": True,
                "endpoint_origin_hash": "sha256:" + sha256_text("https://169.254.169.254"),
                "endpoint_origin_label": "metadata",
                "endpoint_origin_public_url": "https://169.254.169.254",
            },
            label="helper-public",
        ),
        ["endpoint-origin", "private host"],
    )
    expect_helper_problem(
        failures,
        "receipt-dispatch-s2-metadata-diff",
        compare_s2_metadata(
            {"command_env_redacted": {"OPENAI_API_KEY": "<redacted:env>"}},
            {"command_env_redacted": {"OPENAI_API_KEY": "<redacted:secret>"}},
            "helper-parity",
        ),
        ["secret-redaction", "differs"],
    )
    expect_helper_problem(
        failures,
        "receipt-dispatch-s2-metadata-present-only",
        compare_s2_metadata(
            {"command_env_redacted": {"OPENAI_API_KEY": "<redacted:env>"}},
            {},
            "helper-parity",
        ),
        ["secret-redaction", "present only"],
    )
    expect_helper_problem(
        failures,
        "common-secret-key-password",
        validate_structured_redaction({"PASSWORD": "Summer2024!"}, "helper-env"),
        ["secret-redaction", "PASSWORD"],
    )
    expect_helper_problem(
        failures,
        "common-secret-key-aws-access-key",
        validate_structured_redaction({"AWS_ACCESS_KEY_ID": "AKIA1234567890ABCDEF"}, "helper-env"),
        ["secret-redaction", "AWS_ACCESS_KEY_ID"],
    )
    expect_helper_problem(
        failures,
        "known-token-prefixes",
        validate_structured_redaction(
            {
                "slack": "xox" + "b-2401-1234567890123-abcdef1234567890",
                "gitlab": "gl" + "pat-abcdefghijklmnopqrstuvwxyz",
                "google": "ya" + "29.a0AfH6SMBfixturetoken",
                "stripe": "sk_" + "live_1234567890abcdefghijklmnop",
                "aws": "AK" + "IA1234567890ABCDEF",
            },
            "helper-prefixes",
        ),
        ["secret-redaction", "slack token"],
    )
    expect_helper_clean(
        failures,
        "opaque-hex-token-does-not-fail-without-secret-context",
        validate_structured_redaction(
            {"opaque": "0123456789abcdef0123456789abcdef"},
            "helper-hex",
        ),
    )
    expect_helper_problem(
        failures,
        "hex-key-context",
        validate_structured_redaction(
            {"ENCRYPTION_KEY": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"},
            "helper-hex-key",
        ),
        ["secret-redaction", "ENCRYPTION_KEY"],
    )
    expect_helper_problem(
        failures,
        "sri-prefix-does-not-hide-secret",
        scan_text_for_secrets(f"sha512-{wrapped_secret}", "helper-sri-wrapper"),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_problem(
        failures,
        "structured-sri-prefix-needs-integrity-context",
        validate_structured_redaction(
            {"data": "sha512-" + wrapped_secret},
            "helper-sri-wrapper",
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_problem(
        failures,
        "data-uri-wrapper-does-not-hide-secret",
        scan_text_for_secrets(
            "data:application/octet-stream;base64," + wrapped_secret,
            "helper-data-uri-wrapper",
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_problem(
        failures,
        "fake-image-data-uri-does-not-hide-secret",
        validate_structured_redaction(
            {"image": "data:image/png;base64," + wrapped_secret},
            "helper-data-uri-wrapper",
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_clean(
        failures,
        "valid-sri-and-image-data-uri-pass",
        scan_text_for_secrets(
            "\n".join(
                [
                    "integrity sha512-" + valid_sri,
                    "preview " + valid_png_data_uri,
                ]
            ),
            "helper-benign-media",
        ),
    )
    expect_helper_clean(
        failures,
        "benign-hex-identifiers-and-doc-link-pass",
        scan_text_for_secrets(
            "See commit 1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b, "
            "md5 d41d8cd98f00b204e9800998ecf8427e, "
            "uuid 550e8400e29b41d4a716446655440000, "
            "docs https://docs.example.com/guide",
            "helper-benign-identifiers",
        ),
    )
    expect_helper_clean(
        failures,
        "non-secret-key-token-names-pass",
        validate_structured_redaction(
            {
                "IDEMPOTENCY_KEY": "request-123",
                "PARTITION_KEY": "tenant#fixture",
                "SORT_KEY": "created#1",
                "PRIMARY_KEY": "pk-fixture",
                "CACHE_KEY": "cache-entry",
                "ROUTING_KEY": "route.fixture",
                "SHARD_KEY": "shard-1",
                "DEDUP_KEY": "dedup-1",
                "NEXT_TOKEN": "page-2",
                "PAGE_TOKEN": "page-3",
                "CONTINUATION_TOKEN": "continue",
                "CSRF_TOKEN": "csrf-placeholder",
                "XSRF_TOKEN": "xsrf-placeholder",
                "SESSION_KEY": "session-id",
                "LICENSE_KEY": "license-id",
                "OBJECT_KEY": "object/name.txt",
                "LOCALE_KEY": "en-US",
                "TRANSLATION_KEY": "home.title",
            },
            "helper-non-secret-names",
        ),
    )
    expect_helper_problem(
        failures,
        "generic-key-secret-shaped-value-still-fails",
        validate_structured_redaction(
            {
                "SESSION_KEY": "sk_" + "live_1234567890abcdefghijklmnop",
                "OBJECT_KEY": "Bearer abcdefghijklmnopqrstuvwxyz123456",
            },
            "helper-generic-key-secret-value",
        ),
        ["secret-redaction", "sk-token"],
    )
    expect_helper_problem(
        failures,
        "ambiguous-raw-hex-digest-field-fails",
        validate_structured_redaction(
            {
                "integrity": (
                    "0123456789abcdef0123456789abcdef"
                    "0123456789abcdef0123456789abcdef"
                )
            },
            "helper-hex-digest",
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_clean(
        failures,
        "known-digest-field-allows-bare-hex",
        validate_structured_redaction(
            {
                "artifact_sha256": (
                    "0123456789abcdef0123456789abcdef"
                    "0123456789abcdef0123456789abcdef"
                )
            },
            "helper-known-digest",
        ),
    )
    expect_helper_clean(
        failures,
        "explicit-sha256-digest-fields-pass",
        validate_structured_redaction(
            {
                "checksum": "sha256:" + ("a" * 64),
                "integrity": "sha256:" + ("b" * 64),
            },
            "helper-explicit-digest",
        ),
    )
    expect_helper_problem(
        failures,
        "malformed-url-is-controlled-diagnostic",
        scan_text_for_secrets("note redis://[::1 here", "helper-malformed-url"),
        ["secret-redaction", "malformed-url"],
    )
    expect_helper_problem(
        failures,
        "chunked-benign-file-token-does-not-hide-secret",
        scan_text_for_secrets(
            "review-Ab12Cd34-Ef56Gh78-Ij90Kl12",
            "helper-chunked-token",
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_problem(
        failures,
        "non-http-credential-url",
        validate_structured_redaction(
            {"dsn": "postgres://user:pass@db.internal.local/app"},
            "helper-dsn",
        ),
        ["secret-redaction", "secret-bearing-url"],
    )
    expect_helper_problem(
        failures,
        "yaml-binary-secret",
        validate_structured_redaction(
            {"blob": b"sk-live-binary-secret-value"},
            "helper-bytes",
        ),
        ["secret-redaction", "sk-token"],
    )
    expect_helper_problem(
        failures,
        "raw-endpoint-in-arbitrary-field",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "serving_note": "routed via https://tenant-acme.internal.corp:8443/v1",
            },
            "helper-record",
        ),
        ["endpoint-origin", "unredacted raw endpoint"],
    )
    expect_helper_clean(
        failures,
        "docs-link-in-arbitrary-field-pass",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "notes": "see https://docs.example.com/guide",
            },
            "helper-record",
        ),
    )
    expect_helper_clean(
        failures,
        "public-saas-links-in-arbitrary-field-pass",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "notes": " ".join(
                    [
                        "https://accounts.google.com",
                        "https://account.microsoft.com",
                        "https://customer.zendesk.com",
                        "https://workspace.slack.com",
                        "https://clientportal.example.com",
                    ]
                ),
            },
            "helper-record",
        ),
    )
    expect_helper_clean(
        failures,
        "malformed-url-in-arbitrary-field-not-endpoint-leak",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "notes": "debug fragment http://[oops",
            },
            "helper-record",
        ),
    )
    # Regression: on a scanned (attested / neuralwatt) record the benign
    # framework-generated identifier slugs dispatch_id / dispatch_batch_id must
    # NOT trip the high-entropy heuristic — they are the same identifier class
    # as capture_id / run_id. (Before the RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS
    # fix these slugs flagged "high-entropy token" only on scalar-scanned
    # attested/neuralwatt legs, blocking strict-P3 lifecycle certification.)
    expect_helper_clean(
        failures,
        "attested-route-dispatch-identifier-slugs-pass",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "dispatch_id": "company-os-phase4-s0-amendment-batch-D.2-glm-peer",
                "dispatch_batch_id": (
                    "auto-company-os-phase4-s0-amendment-batch-B.1-round-1"
                ),
            },
            "helper-record",
        ),
    )
    # Receipt supersession fields carry the same wrapper-generated run-id
    # lineage as run_id itself.  They are not raw credentials, but must remain
    # subject to ordinary secret markers even while the entropy heuristic is
    # suppressed for their deterministic identifier shape.
    expect_helper_clean(
        failures,
        "attested-route-supersession-run-lineage-pass",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "superseded_by_run_id": (
                    "issue-201-falsifier-capability-D.2-glm-peer."
                    "r1.c20260710T160542Z.71977.33482c20665a664b65a9055bb63e0c77-peer"
                ),
                "supersedes_run_ids": [
                    "issue-201-falsifier-capability-D.2-glm-peer."
                    "r2.c20260710T170506Z.29736.dde52e75b9ac0ecbcb6da949bd6fd070-peer"
                ],
            },
            "helper-record",
        ),
    )
    expect_helper_problem(
        failures,
        "attested-route-supersession-run-lineage-still-catches-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "supersedes_run_ids": ["sk-live-abcdefghijklmnopqrstuvwxyz123456"],
            },
            "helper-record",
        ),
        ["secret-redaction", "sk-token"],
    )
    known_deliverable_id = "company-os-phase4-s1-gate-clock-integrity"
    unknown_deliverable_id = "company-os-phase4-s1-gate-clock-integrity-x9"
    known_deliverable_tokens = allowed_high_entropy_tokens_from_manifest(
        {"id": known_deliverable_id}
    )
    expect_helper_clean(
        failures,
        "known-deliverable-id-text-pass",
        scan_text_for_secrets(
            "\n".join(
                [
                    "---",
                    f"deliverable_id: {known_deliverable_id}",
                    "---",
                    f"# {known_deliverable_id}",
                ]
            ),
            "helper-known-deliverable-artifact",
            allowed_high_entropy_tokens=known_deliverable_tokens,
        ),
    )
    expect_helper_clean(
        failures,
        "known-deliverable-id-record-pass",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "deliverable_id": known_deliverable_id,
            },
            "helper-record",
            allowed_high_entropy_tokens=known_deliverable_tokens,
        ),
    )
    expect_helper_problem(
        failures,
        "known-deliverable-id-still-catches-secret",
        scan_text_for_secrets(
            f"{known_deliverable_id} AbCdEfGhIjKlMnOpQrStUvWxYz0123456789",
            "helper-known-deliverable-with-secret",
            allowed_high_entropy_tokens=known_deliverable_tokens,
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_problem(
        failures,
        "unknown-deliverable-id-still-fails",
        scan_text_for_secrets(
            unknown_deliverable_id,
            "helper-unknown-deliverable-artifact",
            allowed_high_entropy_tokens=known_deliverable_tokens,
        ),
        ["secret-redaction", "high-entropy"],
    )
    opaque_manifest_id = "abcdefghijklmnopqrstuvwxyz0123456789"
    expect_helper_problem(
        failures,
        "opaque-manifest-id-not-allowlisted",
        scan_text_for_secrets(
            opaque_manifest_id,
            "helper-opaque-manifest-id",
            allowed_high_entropy_tokens=allowed_high_entropy_tokens_from_manifest(
                {"id": opaque_manifest_id}
            ),
        ),
        ["secret-redaction", "high-entropy"],
    )
    producer_fixture_artifact = (
        ROOT
        / "examples"
        / "lifecycle-receipt-fixtures"
        / "artifacts"
        / "company-os-phase4-s1-gate-clock-integrity-B.1-glm-adversarial.md"
    )
    producer_text, _ = strip_bounded_leading_preamble(
        producer_fixture_artifact.read_text(encoding="utf-8")
    )
    expect_helper_problem(
        failures,
        "producer-opencode-candidate-without-manifest-still-fails",
        scan_text_for_secrets(
            producer_text,
            "i191-b1-glm-adversarial opencode-candidate",
        ),
        ["secret-redaction", "high-entropy"],
    )
    expect_helper_clean(
        failures,
        "producer-opencode-candidate-known-deliverable-id-pass",
        scan_text_for_secrets(
            producer_text,
            "i191-b1-glm-adversarial opencode-candidate",
            allowed_high_entropy_tokens=known_deliverable_tokens,
        ),
    )
    expect_helper_problem(
        failures,
        "inline-stderr-tail-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "stderr_tail_200": "Authorization: Bearer inlinefixturetoken123456",
            },
            "helper-record",
        ),
        ["secret-redaction", "bearer", "stderr_tail_200"],
    )
    expect_helper_problem(
        failures,
        "inline-command-argv-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "command_argv_redacted": [
                    "runner",
                    "--header",
                    "Authorization: Bearer commandargvtoken123456",
                ],
            },
            "helper-record",
        ),
        ["secret-redaction", "bearer", "command_argv_redacted"],
    )
    expect_helper_problem(
        failures,
        "inline-unknown-hash-field-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "leaked_hash": "Authorization: Bearer leakedhashtoken123456",
            },
            "helper-record",
        ),
        ["secret-redaction", "bearer", "leaked_hash"],
    )
    expect_helper_problem(
        failures,
        "inline-secret-key-hash-field-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "openai_api_key_hash": "sk-" + "hashfield1234567890abcdef",
            },
            "helper-record",
        ),
        ["secret-redaction", "sk-token", "openai_api_key_hash"],
    )
    expect_helper_problem(
        failures,
        "inline-unknown-path-field-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "leaked_path": "Authorization: Bearer leakedpathtoken123456",
            },
            "helper-record",
        ),
        ["secret-redaction", "bearer", "leaked_path"],
    )
    expect_helper_problem(
        failures,
        "inline-unknown-path-field-high-entropy-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "leaked_path": "logs/AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY",
            },
            "helper-record",
        ),
        ["secret-redaction", "high-entropy", "leaked_path"],
    )
    expect_helper_clean(
        failures,
        "safe-hash-and-known-path-benign-shapes-pass",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "diagnostic_hash": "sha256:" + ("c" * 64),
                "prompt_path": "review-board/model-routing-redaction-D.5-gpt-verifier.md",
            },
            "helper-record",
        ),
    )
    expect_helper_clean(
        failures,
        "qwen-model-config-redaction-pass",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "model_id": "Qwen/Qwen3-Coder-480B-A35B-Instruct",
                "provider_config_redacted": {
                    "provider_id": "neuralwatt",
                    "model_ref": "neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct",
                    "npm": "@ai-sdk/openai-compatible",
                    "options": {
                        "baseURL": "<redacted>",
                        "baseURL_env": "NEURALWATT_BASE_URL",
                        "apiKey": "<redacted:env>",
                        "apiKey_env": "NEURALWATT_API_KEY",
                    },
                },
            },
            "helper-record",
        ),
    )
    expect_helper_problem(
        failures,
        "qwen-model-field-high-entropy-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "model_id": "qwen-Zk7Qp2Lm9Rt4Wv8Yb3Nc6Df1Gh0JxAa5Ee2Ii7Oo",
            },
            "helper-record",
        ),
        ["secret-redaction", "high-entropy", "model_id"],
    )
    expect_helper_problem(
        failures,
        "qwen-model-field-mixed-case-glued-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "model_id": "qwen3-coder-KhqXKiHyhweMiOWYIEHkffWB1I",
            },
            "helper-record",
        ),
        ["secret-redaction", "high-entropy", "model_id"],
    )
    expect_helper_problem(
        failures,
        "qwen-config-model-ref-high-entropy-secret",
        validate_record_redaction(
            {
                **redacted_endpoint("neuralwatt"),
                "provider_config_redacted": {
                    "provider_id": "neuralwatt",
                    "model_ref": "neuralwatt/qwen-Zk7Qp2Lm9Rt4Wv8Yb3Nc6Df1Gh0JxAa5Ee2Ii7Oo",
                    "npm": "@ai-sdk/openai-compatible",
                    "options": {
                        "baseURL": "<redacted>",
                        "baseURL_env": "NEURALWATT_BASE_URL",
                        "apiKey": "<redacted:env>",
                        "apiKey_env": "NEURALWATT_API_KEY",
                    },
                },
            },
            "helper-record",
        ),
        ["secret-redaction", "high-entropy", "provider_config_redacted.model_ref"],
    )
    expect_helper_clean(
        failures,
        "non-s2-inline-secret-scan-skipped",
        validate_record_redaction(
            {
                **first_party_route(),
                "stderr_tail_200": "Authorization: Bearer historicalexample123456",
            },
            "helper-record",
        ),
    )
    expect_helper_problem(
        failures,
        "public-cgnat-host-rejected",
        validate_endpoint_origin(
            {
                "endpoint_origin_public": True,
                "endpoint_origin_hash": "sha256:" + sha256_text("https://100.64.0.1"),
                "endpoint_origin_label": "shared",
                "endpoint_origin_public_url": "https://100.64.0.1",
            },
            label="helper-public-cgnat",
        ),
        ["endpoint-origin", "private host"],
    )
    expect_helper_problem(
        failures,
        "public-url-query-rejected",
        validate_endpoint_origin(
            {
                "endpoint_origin_public": True,
                "endpoint_origin_hash": "sha256:" + sha256_text("https://api.example.com?token=x"),
                "endpoint_origin_label": "example",
                "endpoint_origin_public_url": "https://api.example.com?token=x",
            },
            label="helper-public-query",
        ),
        ["endpoint-origin", "query or fragment"],
    )
    expect_helper_problem(
        failures,
        "public-url-userinfo-rejected",
        validate_endpoint_origin(
            {
                "endpoint_origin_public": True,
                "endpoint_origin_hash": "sha256:" + sha256_text("https://user:pass@api.example.com"),
                "endpoint_origin_label": "example",
                "endpoint_origin_public_url": "https://user:pass@api.example.com",
            },
            label="helper-public-userinfo",
        ),
        ["endpoint-origin", "userinfo credentials"],
    )
    expect_helper_problem(
        failures,
        "coarse-region-label-rejected",
        validate_endpoint_origin(
            {
                "endpoint_origin_public": True,
                "endpoint_origin_hash": "sha256:" + sha256_text("https://api.example.com"),
                "endpoint_origin_label": "openai-us-east-1",
                "endpoint_origin_public_url": "https://api.example.com",
            },
            label="helper-label-region",
        ),
        ["endpoint-origin", "coarse token"],
    )
    expect_helper_clean(
        failures,
        "public-host-boundary-avoids-substring-false-positive",
        validate_endpoint_origin(
            {
                "endpoint_origin_public": True,
                "endpoint_origin_hash": "sha256:" + sha256_text("https://internalize.com"),
                "endpoint_origin_label": "team10-prod",
                "endpoint_origin_public_url": "https://internalize.com",
            },
            label="helper-public-boundary",
        ),
    )
    benign_evidence = "\n".join(
        [
            "integrity sha512-" + valid_sri,
            "image " + valid_png_data_uri,
            "index 0123456789abcdef0123456789abcdef01234567..89abcdef0123456789abcdef0123456789abcdef 100644",
            "id: lifecycle-strict-happy-fixture-D.5-codex-verifier",
        ]
    )
    expect_helper_clean(
        failures,
        "benign-file-evidence-high-entropy-shapes",
        scan_text_for_secrets(benign_evidence, "helper-file-evidence"),
    )
    # U2 (#108) POSITIVE: an attested-route (GLM) verdict-shaped schema review
    # legitimately cites long repo-relative paths (incl. deeply nested adopter
    # paths and hidden .prompts dirs), 40-hex git SHAs, bare 64-hex digests, and
    # sha256:-prefixed digests. Before the fix the high-entropy text scan
    # false-flagged these as secrets, making GLM evidence unusable on any
    # schema/path/hash-heavy review. They must now scan clean.
    glm_schema_review_evidence = "\n".join(
        [
            "Reviewed docs/v2/specs/"
            "v2-wave0-schema-homes-and-fk-reconciliation-spec.md against the FK plan.",
            "Cross-checked docs/logs/"
            "2026-06-20_model-routing-redaction-gemini-substitution.md and",
            "examples/model-routing-redaction-fixtures/secret-redaction-rules.yaml.",
            "Deeply nested adopter path: adopters/acme-corp/services/billing/"
            "internal/handlers/v2/InvoiceReconciliationController.java",
            "Hidden dir path: review-board/.prompts/"
            "model-routing-redaction-D.5-gpt-verifier",
            "Pinned at commit 3107dc04a1b2c3d4e5f60718293a4b5c6d7e8f90 "
            "(merge-base 69794acc1122334455667788990011223344556677).",
            "Digest sha256:" + ("a" * 64) + " and bare 64-hex " + ("d" * 64) + ".",
        ]
    )
    expect_helper_clean(
        failures,
        "u2-108-attested-route-path-sha-evidence-scans-clean",
        scan_text_for_secrets(glm_schema_review_evidence, "helper-glm-schema-review"),
    )
    # U2 (#108) NEGATIVE: the path/SHA exemption must NOT weaken real-secret
    # detection. Genuine credentials and high-entropy secret blobs — including a
    # secret glued onto a path/hidden-dir prefix (the OpenCode long-path gotcha
    # turned adversarial) — must STILL redact (fail-closed).
    #
    # D.4 (codex blocker): a slash-containing random base64 blob must NOT be
    # laundered through the repo-relative-path exemption. Before the D.4 fix
    # _looks_like_repo_relative_path admitted such a token because each
    # slash-separated segment was shorter than the per-segment secret-run
    # threshold; the word-structure wall now rejects the random mixed-case
    # segments so the blob still redacts in bare text and under both a plain
    # (logs/) and a hidden-dir (.config/) path prefix.
    slash_laundered_blob = "wKUzUt4K8k3UOfUvK/xiJtLOPM/SWOc5USXCCRRawlIe"
    u2_secret_cases = {
        "sk-token": "OPENAI_API_KEY=sk-live-1234567890abcdefghijklmnop",
        "github-pat": "ghp_ABCDEFGHIJ1234567890abcdefghijklmnopqrst",
        "aws-access-key": "creds AKIA1234567890ABCDEF in env",
        "bare-base64-blob": "blob aGVsbG8gd29ybGQgdGhpcyBpcyBhIHNlY3JldCBibG9i==",
        "secret-glued-to-path": "logs/AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY",
        "secret-glued-deep-path": "a/b/c/AbCdEfGhIjKlMnOpQrStUvWxYz0123456789QWERTYxyz",
        "secret-glued-hidden-dir": ".config/AbCdEfGhIjKlMnOpQrStUvWxYz0123456789QWERTYz",
        "slash-laundered-blob-bare": "blob " + slash_laundered_blob,
        "slash-laundered-blob-logs-prefix": "logs/" + slash_laundered_blob,
        "slash-laundered-blob-hidden-dir": ".config/" + slash_laundered_blob,
    }
    for case_name, secret_text in u2_secret_cases.items():
        expect_helper_problem(
            failures,
            f"u2-108-secret-still-redacts-{case_name}",
            scan_text_for_secrets(secret_text, f"helper-u2-{case_name}"),
            ["secret-redaction"],
        )
    expect_helper_clean(
        failures,
        "clean-non-s2-route-does-not-require-file-scan",
        [] if not record_requires_file_scan(first_party_route(), {"effective_tier": "first-party-native", "explicit_or_route": True}) else ["unexpected-scan"],
    )
    with tempfile.TemporaryDirectory(
        prefix=".model-routing-redaction-", dir=ROOT / "examples"
    ) as td:
        tmp_root = Path(td)
        safe_route = {
            **first_party_route(),
            "command_env_redacted": {
                "OPENAI_API_KEY": "<redacted:env>",
                "ANTHROPIC_AUTH_TOKEN": "<redacted:secret>",
            },
            "provider_config_redacted": {
                "headers": {"Authorization": "<secret-redacted>"},
                "base_url": "<redacted>",
            },
        }
        run_dispatch_case(tmp_root, failures, "happy-redacted", 0, route=safe_route)

        leaked_key = {
            **first_party_route(),
            "command_env_redacted": {"OPENAI_API_KEY": "sk-test1234567890abcdef"},
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "known-env-leak",
            1,
            route=leaked_key,
            must_contain=["secret-redaction", "unredacted"],
        )

        bearer = {
            **first_party_route(),
            "provider_config_redacted": {
                "headers": {"Authorization": "Bearer abcdefghijklmnopqrstuvwxyz123456"}
            },
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "bearer-header-leak",
            1,
            route=bearer,
            must_contain=["secret-redaction", "bearer"],
        )

        high_entropy = {
            **first_party_route(),
            "provider_config_redacted": {
                "opaque": "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY"
            },
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "high-entropy-leak",
            1,
            route=high_entropy,
            must_contain=["secret-redaction", "high-entropy"],
        )

        secret_url = {
            **first_party_route(),
            "provider_config_redacted": {
                "endpoint": "https://api.example.com/v1/chat?api_key=fixture-token"
            },
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "secret-bearing-url",
            1,
            route=secret_url,
            must_contain=["secret-bearing-url", "secret-redaction"],
        )

        endpoint_intent, endpoint_result = build_advisory_endpoint_case(
            tmp_root, "endpoint-redacted-hash", public=False
        )
        run_verified_case(
            failures,
            "endpoint-redacted-hash",
            0,
            endpoint_intent,
            endpoint_result,
        )

        raw_endpoint = {
            **first_party_route(),
            "endpoint_origin": "https://tenant42.internal.example.com/openai",
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "raw-endpoint-leak",
            1,
            route=raw_endpoint,
            must_contain=["endpoint-origin", "unredacted"],
        )

        arbitrary_endpoint = {
            **first_party_route(),
            **redacted_endpoint("neuralwatt"),
            "serving_note": "routed via https://tenant-acme.internal.corp:8443/v1",
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "arbitrary-field-raw-endpoint-leak",
            1,
            route=arbitrary_endpoint,
            must_contain=["endpoint-origin", "unredacted raw endpoint"],
        )

        result_row_secret = {
            **first_party_route(),
            **redacted_endpoint("neuralwatt"),
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "result-row-scalar-leak",
            1,
            route=result_row_secret,
            result_extra={
                "stderr_tail_200": "Authorization: Bearer rowtailtoken123456"
            },
            must_contain=["secret-redaction", "bearer", "stderr_tail_200"],
        )

        run_dispatch_case(
            tmp_root,
            failures,
            "result-row-suffix-field-leak",
            1,
            route=result_row_secret,
            result_extra={
                "leaked_hash": "Authorization: Bearer rowhashtoken123456",
                "openai_api_key_hash": "sk-" + "rowhashfield1234567890abcdef",
                "leaked_path": "Authorization: Bearer rowpathtoken123456",
            },
            must_contain=[
                "secret-redaction",
                "leaked_hash",
                "openai_api_key_hash",
                "leaked_path",
                "sk-token",
            ],
        )

        run_dispatch_case(
            tmp_root,
            failures,
            "result-row-unknown-path-entropy-leak",
            1,
            route=result_row_secret,
            result_extra={
                "leaked_path": "logs/AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY",
            },
            must_contain=["secret-redaction", "high-entropy", "leaked_path"],
        )

        deliverable_manifest = tmp_root / "issue-191-manifest.yaml"
        write_yaml(
            deliverable_manifest,
            {
                "manifest_version": "1.13.0",
                "id": known_deliverable_id,
            },
        )
        deliverable_route = {
            **first_party_route(),
            **redacted_endpoint("neuralwatt"),
        }
        deliverable_leak = (
            f"deliverable_id: {known_deliverable_id}\n"
            f"artifact heading {known_deliverable_id}\n"
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "dispatch-verifier-with-manifest-deliverable-id-pass",
            0,
            route=deliverable_route,
            manifest_path=deliverable_manifest,
            result_extra={"deliverable_id": known_deliverable_id},
            artifact_leak=deliverable_leak,
            raw_leak=f"\nraw capture {known_deliverable_id}\n",
            stderr_leak=f"stderr note {known_deliverable_id}\n",
        )
        run_dispatch_case(
            tmp_root,
            failures,
            "dispatch-verifier-without-manifest-still-fails",
            1,
            route=deliverable_route,
            result_extra={"deliverable_id": known_deliverable_id},
            artifact_leak=deliverable_leak,
            must_contain=["secret-redaction", "high-entropy"],
        )

        public_intent, public_result = build_advisory_endpoint_case(
            tmp_root, "public-endpoint-optout", public=True
        )
        run_verified_case(
            failures,
            "public-endpoint-optout",
            0,
            public_intent,
            public_result,
        )

        file_scan_route = {
            **first_party_route(),
            "command_env_redacted": {"OPENAI_API_KEY": "<redacted:env>"},
        }
        run_dispatch_case(
            tmp_root,
            failures,
            "file-surface-leak",
            1,
            route=file_scan_route,
            artifact_leak="Authorization: Bearer fileartifacttoken123456",
            prompt_leak="OPENAI_API_KEY=sk-prompt1234567890abcdef\n",
            raw_leak="\nJWT eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJmaXh0dXJlIn0.signaturepart\n",
            stderr_leak="stderr token AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_QWERTY\n",
            must_contain=["secret-redaction", "bearer", "high-entropy"],
        )

        run_dispatch_case(
            tmp_root,
            failures,
            "clean-non-s2-file-scan-skipped",
            0,
            route=first_party_route(),
            artifact_leak="Authorization: Bearer historicalexample123456",
        )

        run_dispatch_case(
            tmp_root,
            failures,
            "clean-non-s2-row-scan-skipped",
            0,
            route=first_party_route(),
            result_extra={
                "stderr_tail_200": "Authorization: Bearer historicalexample123456"
            },
        )

        run_expect(
            ["python3", "examples/model-routing-contract-gates-fixture.py"],
            0,
            "S1 invariants preserved",
            failures,
            cwd=ROOT,
        )

    for leftover in (ROOT / "examples").glob(".model-routing-redaction-*"):
        if leftover.is_dir():
            shutil.rmtree(leftover, ignore_errors=True)

    if failures:
        print("model-routing-redaction-fixture: FAIL")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("model-routing-redaction-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
