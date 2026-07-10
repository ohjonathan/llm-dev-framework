"""Gemini wrapper maintenance fixture.

Exercises the post-Phase-3 maintenance rules that are awkward to cover
with a real provider dispatch:

- advisory-only failed dispatches verify as non-gating only when they
  declare a rationale and point at a completed superseding dispatch;
- authorized cross-family substitution is allowed only for explicit
  provider failure with preserved failed evidence and a completed
  wrapper-dispatched substitute;
- advisory entries still validate provider/provenance fields;
- role/lens mismatch is a wrapper-time error shape;
- fallback model literals are same-family only under P14;
- Gemini artifact divergence is recorded as raw-stdout canonical;
- completed Gemini results require verdict-shaped stdout;
- evidence-label prompt hygiene depends on fencing literal labels.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


def find_bundle_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "verify-family-dispatch.sh").is_file():
            return parent
    raise RuntimeError("could not locate llm-dev bundle root")


BUNDLE = find_bundle_root()
ROOT = BUNDLE.parent.parent if BUNDLE.parent.name == "frameworks" else BUNDLE
VERIFY = BUNDLE / "scripts" / "verify-family-dispatch.sh"
DISPATCH = BUNDLE / "scripts" / "dispatch-family-review.sh"
PROBE_HASH = "sha256:" + ("0" * 64)


def sha256_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def verdict(family: str, role: str, labels: list[str], body: str) -> str:
    return yaml.safe_dump(
        {
            "id": f"fixture-{family}-{role}",
            "deliverable_id": "gemini-wrapper-maintenance-fixture",
            "phase": "D.2",
            "role": role,
            "family": family,
            "evidence_labels_used": labels,
            "status": "completed",
        },
        sort_keys=False,
    ).join(("---\n", "---\n" + body))


def result_entry(
    dispatch_id: str,
    role: str,
    artifact: Path,
    prompt: Path,
    raw: Path,
    *,
    family: str = "gemini",
    status: str = "completed",
    artifact_hash: str | None = None,
    omit_wrapper_fields: bool = False,
    started_at: str = "2026-04-27T05:00:00Z",
    ended_at: str = "2026-04-27T05:00:01Z",
) -> dict:
    provider = family.split("-", 1)[0]
    entry = {
        "dispatch_id": dispatch_id,
        "family": family,
        "role": role,
        "execution_provider": provider,
        "execution_cli": provider,
        "resolved_executable": f"/opt/homebrew/bin/{provider}",
        "resolved_executable_realpath": f"/opt/homebrew/bin/{provider}",
        "cli_version": f"{provider} fixture",
        "provider_probe_hash": PROBE_HASH,
        "model_id": "auto",
        "resolved_model": "cli-default-unknown",
        "model_probe_command": "(post-dispatch) provider fixture model probe",
        "model_candidate_list": ["cli-config-default"],
        "model_selection_rule": "cli-config-default+post-dispatch-best-effort",
        "model_selection_rule_version": "v1.3.0",
        "command_argv_redacted": [provider, "-p", "<prompt-body-redacted>"],
        "prompt_path": rel(prompt),
        "prompt_sha256": sha256_file(prompt),
        "stdin_path": None,
        "stdin_sha256": None,
        "exit_code": 0 if status == "completed" else 1,
        "started_at": started_at,
        "ended_at": ended_at,
        "raw_output_path": rel(raw),
        "raw_output_hash": sha256_file(raw),
        "evidence_cap": "static-inspection",
        "evidence_labels_used": ["static-inspection"],
        "evidence_cap_violations": 0 if status == "completed" else 1,
        "artifact_path": rel(artifact),
        "artifact_sha256": artifact_hash or sha256_file(artifact),
        "status": status,
        "dispatch_method": "external-cli",
        "test_mode": False,
        "primary_model_requested": None,
        "model_used": "cli-default-unknown",
        "fallback_candidate_chain": [],
        "fallback_attempts": [
            {
                "attempt": 1,
                "mode": "primary",
                "model_requested": "",
                "exit_code": 0 if status == "completed" else 1,
                "started_at": started_at,
                "ended_at": ended_at,
                "detected_429": status != "completed",
                "stderr_tail_200": "status: 429" if status != "completed" else "",
                "stdout_substantive": True,
            }
        ],
        "fallback_reason": "none" if status == "completed" else "429_no_fallback_models",
    }
    if not omit_wrapper_fields:
        entry.update(
            {
                "wrapper_429_classification": "none"
                if status == "completed"
                else "failed-nonzero",
                "artifact_source": "raw_stdout" if provider == "gemini" else "worker_file",
                "artifact_write_conflict": status != "completed",
                "artifact_prewrite_sha256": None,
            }
        )
    return entry


def strip_inline_code(text: str) -> str:
    return re.sub(r"`[^`\n]*`", "", text)


def labels_in_body(text: str) -> set[str]:
    scan = strip_inline_code(text.lower())
    return {
        label
        for label in ("direct-run", "orchestrator-preflight", "static-inspection")
        if re.search(rf"(^|[^a-z0-9-]){re.escape(label)}([^a-z0-9-]|$)", scan)
    }


def gemini_artifact_diagnostic(raw_stdout: str, preexisting: str) -> dict:
    bt = chr(96)
    normalized = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", raw_stdout, count=1)
    normalized = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", normalized)
    return {
        "artifact_source": "raw_stdout",
        "artifact_write_conflict": normalized.encode("utf-8") != preexisting.encode("utf-8"),
        "artifact_prewrite_sha256": sha256_text(preexisting),
    }


def run_verify(intent_path: Path, result_path: Path) -> subprocess.CompletedProcess[str]:
    # F31 (v1.6.1): pin --adopter-root at ROOT (the framework checkout)
    # so this fixture's tempdir-under-framework artifacts are not
    # mis-resolved against the real adopter walk-up. Same rationale
    # for the wrapper invocations below.
    return subprocess.run(
        [
            "bash",
            str(VERIFY),
            "--require-complete",
            "--adopter-root",
            str(ROOT),
            "--intent",
            str(intent_path),
            "--result",
            str(result_path),
        ],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def retired_direct_gemini(proc: subprocess.CompletedProcess[str]) -> bool:
    output = proc.stdout + proc.stderr
    return proc.returncode == 64 and "gemini-cli-retired" in output


def build_case(
    tmp_root: Path,
    *,
    bad_advisory_metadata: bool = False,
    corrupt_advisory_artifact_hash: bool = False,
    corrupt_advisory_role: bool = False,
    corrupt_stdout_relation: bool = False,
    corrupt_artifact_role: bool = False,
    malformed_artifact_frontmatter: bool = False,
    leading_malformed_artifact_frontmatter: bool = False,
    omit_advisory_wrapper_fields: bool = False,
    legacy_timestamp_spoof: bool = False,
    corrupt_superseder_relation: bool = False,
    reuse_superseder_paths: bool = False,
    alias_superseder_paths: bool = False,
    empty_completed_stdout: bool = False,
    corrupt_fallback_provenance: bool = False,
    empty_fallback_attempts: bool = False,
    corrupt_model_used: bool = False,
    corrupt_fallback_reason: bool = False,
    unauthorized_fallback_success: bool = False,
    fallback_without_primary_failure: bool = False,
    fallback_without_429_evidence: bool = False,
    fallback_order_mismatch: bool = False,
    restricted_denied_model: bool = False,
    restricted_claude_denied_model: bool = False,
    restricted_unknown_default: bool = False,
    mistyped_restriction_family: bool = False,
    mistyped_restriction_key: bool = False,
    fallback_success_non_substantive: bool = False,
    fallback_attempt_429_without_evidence: bool = False,
    fallback_attempt_beyond_declared_chain: bool = False,
    primary_exit_mismatch: bool = False,
    missing_recovered_classification: bool = False,
    false_recovered_classification: bool = False,
    omit_fallback_provenance_fields: bool = False,
    cross_family_substitution: bool = False,
    missing_substitution_authority: bool = False,
    missing_substitution_reason: bool = False,
    missing_provider_failure_class: bool = False,
    blanket_provider_waiver: bool = False,
    substitute_not_completed: bool = False,
    missing_failed_raw_evidence: bool = False,
    substitute_same_provider: bool = False,
    substitute_orchestrator_consolidation: bool = False,
    substitute_literal_model: bool = False,
    provider_failure_class: str = "429_exhausted",
    substitution_authority: str = "docs/logs/2026-05-10_support-cross-family-provider-substitution.md",
    substitution_reason: str | None = None,
    omit_substitute_backlinks: bool = False,
    adversarial_cross_family: bool = False,
    authoring_session_family: str | None = None,
) -> tuple[Path, Path]:
    artifact_root = tmp_root / "review-board"
    prompt_bad = artifact_root / ".prompts" / "bad.md"
    raw_bad = artifact_root / ".raw" / "bad.raw.txt"
    bad_artifact = artifact_root / "bad.md"
    if reuse_superseder_paths:
        prompt_clean = prompt_bad
        raw_clean = raw_bad
        clean_artifact = bad_artifact
    elif alias_superseder_paths:
        prompt_clean = artifact_root / ".prompts" / "alias" / ".." / "bad.md"
        raw_clean = artifact_root / ".raw" / "alias" / ".." / "bad.raw.txt"
        clean_artifact = artifact_root / "alias" / ".." / "bad.md"
    else:
        prompt_clean = artifact_root / ".prompts" / "clean.md"
        raw_clean = artifact_root / ".raw" / "clean.raw.txt"
        clean_artifact = artifact_root / "clean.md"

    base_role = "adversarial" if adversarial_cross_family else "r10-attestor"
    bad_text = verdict(
        "gemini",
        base_role,
        ["static-inspection"],
        "\n# Bad advisory artifact\n\nStatic-inspection cap; direct-run not permitted.\n",
    )
    clean_role = "adversarial" if corrupt_superseder_relation else base_role
    clean_family = (
        "claude-sonnet"
        if restricted_claude_denied_model
        else "claude"
        if cross_family_substitution and not substitute_same_provider
        else "gemini"
    )
    clean_provider = clean_family.split("-", 1)[0]
    clean_artifact_role = "adversarial" if corrupt_artifact_role else clean_role
    clean_body = (
        "\n# Clean artifact\n\n"
        "## Verdict\n\n"
        "Approve\n\n"
        "## Notes\n\n"
        + (
            "The superseding review is stdout-canonical, includes a concrete verdict, "
            "and provides enough body text for the verifier to distinguish it from an "
            "empty provider transcript or a prompt echo. "
        )
        * 8
    )
    clean_text = (
        ""
        if empty_completed_stdout
        else verdict(clean_family, clean_artifact_role, ["static-inspection"], clean_body)
    )
    if malformed_artifact_frontmatter or leading_malformed_artifact_frontmatter:
        clean_text = clean_text.replace(
            "evidence_labels_used:\n- static-inspection\n",
            "evidence_labels_used: [`static-inspection`]\n",
        )
        if leading_malformed_artifact_frontmatter:
            clean_text = "\n" + clean_text

    write(prompt_bad, "bad prompt")
    write(prompt_clean, "clean prompt")
    write(raw_bad, bad_text)
    write(raw_clean, clean_text)
    write(
        bad_artifact,
        "tool-written advisory artifact that diverges from raw stdout\n"
        if corrupt_stdout_relation
        else bad_text,
    )
    write(clean_artifact, clean_text)

    intent = {
        "artifact_root": rel(artifact_root),
        "dispatches": [
            {
                "dispatch_id": "gemini-advisory-failed",
                "family": "gemini",
                "role": base_role,
                "review_mode": "focused-adversarial",
                "expected_provider": "gemini",
                "expected_cli": "gemini",
                "expected_model": "auto",
                "expected_artifact": rel(bad_artifact),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "advisory_only": True,
                "advisory_reason": "" if bad_advisory_metadata else "Phase-3 contaminated wrapper artifact retained for audit only.",
                "superseded_by_dispatch_id": "missing-clean" if bad_advisory_metadata else "gemini-clean-superseder",
                "status": "completed",
            },
            {
                "dispatch_id": "gemini-clean-superseder",
                "family": clean_family,
                "role": clean_role,
                "review_mode": "focused-adversarial",
                "expected_provider": clean_provider,
                "expected_cli": clean_provider,
                "expected_model": "opus" if substitute_literal_model else "auto",
                "expected_artifact": rel(clean_artifact),
                "evidence_cap": "static-inspection",
                "dispatch_method": "orchestrator-consolidation"
                if substitute_orchestrator_consolidation
                else "external-cli",
                "status": "completed",
            },
        ],
    }
    if cross_family_substitution:
        if authoring_session_family is not None:
            intent["authoring_session_family"] = authoring_session_family
        elif substitute_literal_model:
            intent["authoring_session_family"] = clean_family
        failed_entry = intent["dispatches"][0]
        scoped_reason = (
            substitution_reason
            if substitution_reason is not None
            else "Dispatch gemini-advisory-failed hit provider failure on 2026-05-10; single replacement authorized."
        )
        failed_entry.update(
            {
                "supersession_mode": "cross_family_substitution",
                "provider_failure_class": ""
                if missing_provider_failure_class
                else provider_failure_class,
                "substitution_authority": ""
                if missing_substitution_authority
                else "blanket-provider-waiver"
                if blanket_provider_waiver
                else substitution_authority,
                "substitution_reason": "blanket waiver for future Gemini outages"
                if blanket_provider_waiver
                else ""
                if missing_substitution_reason
                else scoped_reason,
                "substitution_scope": "blanket_provider_waiver"
                if blanket_provider_waiver
                else "single_dispatch",
            }
        )
        if not omit_substitute_backlinks:
            intent["dispatches"][1]["substituted_for_dispatch_id"] = "gemini-advisory-failed"
            intent["dispatches"][1]["failed_dispatch_ids"] = ["gemini-advisory-failed"]
    result = {
        "results": [
            result_entry(
                "gemini-advisory-failed",
                "adversarial" if corrupt_advisory_role else base_role,
                bad_artifact,
                prompt_bad,
                raw_bad,
                status="failed",
                artifact_hash="sha256:" + ("f" * 64)
                if corrupt_advisory_artifact_hash
                else None,
                omit_wrapper_fields=omit_advisory_wrapper_fields,
                started_at="2026-04-27T00:00:00Z"
                if legacy_timestamp_spoof
                else "2026-04-27T05:00:00Z",
                ended_at="2026-04-27T00:00:01Z"
                if legacy_timestamp_spoof
                else "2026-04-27T05:00:01Z",
            ),
            result_entry(
                "gemini-clean-superseder",
                clean_role,
                clean_artifact,
                prompt_clean,
                raw_clean,
                family=clean_family,
                status="failed" if substitute_not_completed else "completed",
            ),
        ]
    }
    if cross_family_substitution:
        failed_result = result["results"][0]
        primary_attempt = failed_result["fallback_attempts"][0]
        failed_result["fallback_reason"] = "429_no_fallback_models"
        failed_result["wrapper_429_classification"] = "failed-nonzero"
        primary_attempt["detected_429"] = True
        primary_attempt["stderr_tail_200"] = "RESOURCE_EXHAUSTED: 429 quota exceeded"
        primary_attempt["stdout_substantive"] = False
        if provider_failure_class == "fallback_exhausted":
            failed_entry["fallback_models"] = ["gemini-2.5-pro"]
            failed_result["fallback_candidate_chain"] = ["gemini-2.5-pro"]
            failed_result["fallback_reason"] = "429_exhausted_after_1_fallbacks"
            failed_result["wrapper_429_classification"] = "failed-fallback-exhausted"
            failed_result["fallback_attempts"].append(
                {
                    "attempt": 2,
                    "mode": "fallback",
                    "model_requested": "gemini-2.5-pro",
                    "exit_code": 1,
                    "started_at": "2026-04-27T05:00:02Z",
                    "ended_at": "2026-04-27T05:00:03Z",
                    "detected_429": False,
                    "stderr_tail_200": "provider fallback exhausted",
                    "stdout_substantive": False,
                }
            )
        elif provider_failure_class == "provider_cli_error":
            failed_result["fallback_reason"] = "none"
            failed_result["wrapper_429_classification"] = "none"
            failed_result["exit_code"] = 2
            primary_attempt["exit_code"] = 2
            primary_attempt["detected_429"] = False
            primary_attempt["stderr_tail_200"] = "provider CLI exited with an internal error"
            primary_attempt["stdout_substantive"] = False
        elif provider_failure_class == "provider_unavailable":
            failed_result["fallback_reason"] = "none"
            failed_result["wrapper_429_classification"] = "none"
            failed_result["exit_code"] = 1
            primary_attempt["exit_code"] = 1
            primary_attempt["detected_429"] = False
            primary_attempt["stderr_tail_200"] = "503 service unavailable from provider status edge"
            primary_attempt["stdout_substantive"] = False
        elif provider_failure_class == "non_verdict_stdout":
            failed_result["fallback_reason"] = "none"
            failed_result["wrapper_429_classification"] = "none"
            failed_result["exit_code"] = 0
            primary_attempt["exit_code"] = 0
            primary_attempt["detected_429"] = False
            primary_attempt["stderr_tail_200"] = ""
            primary_attempt["stdout_substantive"] = False
        elif provider_failure_class == "operator_aborted_after_provider_failure":
            failed_result["fallback_reason"] = "none"
            failed_result["wrapper_429_classification"] = "none"
            failed_result["exit_code"] = 130
            primary_attempt["exit_code"] = 130
            primary_attempt["detected_429"] = False
            primary_attempt["stderr_tail_200"] = "503 service unavailable; operator halted retry loop"
            primary_attempt["stdout_substantive"] = False
            failed_result["operator_abort_record"] = {
                "aborted_by": "fixture-operator",
                "aborted_at": "2026-04-27T05:00:30Z",
                "reason": "Dispatch gemini-advisory-failed observed provider failure before operator abort.",
            }
    if missing_failed_raw_evidence:
        result["results"][0].pop("raw_output_path", None)
        result["results"][0].pop("raw_output_hash", None)
    if substitute_orchestrator_consolidation:
        result["results"][1]["dispatch_method"] = "orchestrator-consolidation"
    if corrupt_fallback_provenance:
        result["results"][1]["fallback_candidate_chain"] = ["claude-3-opus-20240229"]
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "claude-3-opus-20240229",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": False,
                "stderr_tail_200": "",
            }
        )
        result["results"][1]["model_used"] = "claude-3-opus-20240229"
    if empty_fallback_attempts:
        result["results"][1]["fallback_attempts"] = []
    if corrupt_model_used:
        result["results"][1]["model_used"] = "gemini-2.5-pro"
    if corrupt_fallback_reason:
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
    if unauthorized_fallback_success:
        intent["dispatches"][1]["fallback_models"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "gemini-2.5-pro",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": False,
                "stderr_tail_200": "",
                "stdout_substantive": True,
            }
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-2.5-pro"
    if fallback_without_primary_failure:
        intent["dispatches"][1]["fallback_models"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = "status: 429"
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "gemini-2.5-pro",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": False,
                "stderr_tail_200": "",
                "stdout_substantive": True,
            }
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-2.5-pro"
    if fallback_without_429_evidence:
        intent["dispatches"][1]["fallback_models"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = ""
        result["results"][1]["fallback_attempts"][0]["stdout_substantive"] = False
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "gemini-2.5-pro",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": False,
                "stderr_tail_200": "",
                "stdout_substantive": True,
            }
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-2.5-pro"
    if fallback_order_mismatch:
        intent["dispatches"][1]["fallback_models"] = ["gemini-3.5-flash", "gemini-3.1-flash"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-3.5-flash", "gemini-3.1-flash"]
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = "status: 429"
        result["results"][1]["fallback_attempts"][0]["stdout_substantive"] = False
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "gemini-3.1-flash",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": False,
                "stderr_tail_200": "",
                "stdout_substantive": True,
            }
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-3.1-flash"
    if restricted_denied_model:
        intent["model_restrictions"] = {
            "Gemini": {
                "denied_models": ["gemini-2.5-flash"],
            }
        }
        intent["dispatches"][1]["fallback_models"] = ["gemini-2.5-flash"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-2.5-flash"]
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = "status: 429"
        result["results"][1]["fallback_attempts"][0]["stdout_substantive"] = False
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "gemini-2.5-flash",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": False,
                "stderr_tail_200": "",
                "stdout_substantive": True,
            }
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-2.5-flash"
    if restricted_claude_denied_model:
        intent["model_restrictions"] = {
            "claude": {
                "denied_models": ["sonnet"],
            }
        }
        # Primary-denial verifier case: mutate observed primary model
        # provenance, not fallback_chain, to prove non-Gemini policy
        # applies before any fallback path is involved.
        intent["dispatches"][1]["expected_model"] = "auto"
        result["results"][1]["model_id"] = "auto"
        result["results"][1]["resolved_model"] = "sonnet"
        result["results"][1]["primary_model_requested"] = "sonnet"
        result["results"][1]["model_used"] = "sonnet"
        result["results"][1]["fallback_attempts"][0]["model_requested"] = "sonnet"
    if restricted_unknown_default:
        intent["model_restrictions"] = {
            "gemini": {
                "denied_models": ["gemini-2.5-flash"],
            }
        }
        result["results"][1]["resolved_model"] = "cli-default-unknown"
        result["results"][1]["model_used"] = "cli-default-unknown"
    if mistyped_restriction_family:
        intent["model_restrictions"] = {
            "gemnii": {
                "denied_models": ["gemini-2.5-flash"],
            }
        }
    if mistyped_restriction_key:
        intent["model_restrictions"] = {
            "gemini": {
                "denied_model": ["gemini-2.5-flash"],
            }
        }
    if fallback_success_non_substantive:
        intent["dispatches"][1]["fallback_models"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = "status: 429"
        result["results"][1]["fallback_attempts"][0]["stdout_substantive"] = False
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "gemini-2.5-pro",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": False,
                "stderr_tail_200": "",
                "stdout_substantive": False,
            }
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-2.5-pro"
    if fallback_attempt_429_without_evidence:
        intent["dispatches"][1]["fallback_models"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = "status: 429"
        result["results"][1]["fallback_attempts"][0]["stdout_substantive"] = False
        result["results"][1]["fallback_attempts"].append(
            {
                "attempt": 2,
                "mode": "fallback",
                "model_requested": "gemini-2.5-pro",
                "exit_code": 0,
                "started_at": "2026-04-27T05:00:02Z",
                "ended_at": "2026-04-27T05:00:03Z",
                "detected_429": True,
                "stderr_tail_200": "",
                "stdout_substantive": True,
            }
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-2.5-pro"
    if fallback_attempt_beyond_declared_chain:
        intent["dispatches"][1]["fallback_models"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_candidate_chain"] = ["gemini-2.5-pro"]
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = "status: 429"
        result["results"][1]["fallback_attempts"][0]["stdout_substantive"] = False
        result["results"][1]["fallback_attempts"].extend(
            [
                {
                    "attempt": 2,
                    "mode": "fallback",
                    "model_requested": "gemini-2.5-pro",
                    "exit_code": 0,
                    "started_at": "2026-04-27T05:00:02Z",
                    "ended_at": "2026-04-27T05:00:03Z",
                    "detected_429": False,
                    "stderr_tail_200": "",
                    "stdout_substantive": True,
                },
                {
                    "attempt": 3,
                    "mode": "fallback",
                    "model_requested": "gemini-2.5-pro",
                    "exit_code": 0,
                    "started_at": "2026-04-27T05:00:04Z",
                    "ended_at": "2026-04-27T05:00:05Z",
                    "detected_429": False,
                    "stderr_tail_200": "",
                    "stdout_substantive": True,
                },
            ]
        )
        result["results"][1]["fallback_reason"] = "429_on_primary_cli-default"
        result["results"][1]["wrapper_429_classification"] = "recovered-by-wrapper-fallback"
        result["results"][1]["model_used"] = "gemini-2.5-pro"
    if primary_exit_mismatch:
        result["results"][1]["fallback_attempts"][0]["exit_code"] = 1
    if missing_recovered_classification:
        result["results"][1]["fallback_attempts"][0]["detected_429"] = True
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = "status: 429"
        result["results"][1]["wrapper_429_classification"] = "none"
    if false_recovered_classification:
        result["results"][1]["fallback_attempts"][0]["detected_429"] = False
        result["results"][1]["fallback_attempts"][0]["stderr_tail_200"] = ""
        result["results"][1]["wrapper_429_classification"] = "recovered-internal-retry"
    if omit_fallback_provenance_fields:
        for field in (
            "primary_model_requested",
            "model_used",
            "fallback_candidate_chain",
            "fallback_attempts",
            "fallback_reason",
        ):
            result["results"][1].pop(field, None)

    intent_path = artifact_root / "fixture-dispatch-intent.yaml"
    result_path = artifact_root / "fixture-dispatch-result.yaml"
    write(intent_path, yaml.safe_dump(intent, sort_keys=False))
    write(result_path, yaml.safe_dump(result, sort_keys=False))
    return intent_path, result_path


def mutated_cross_case(tmp_parent: Path, name: str, mutator, **kwargs) -> tuple[Path, Path]:
    intent_path, result_path = build_case(
        tmp_parent / name,
        cross_family_substitution=True,
        **kwargs,
    )
    intent = yaml.safe_load(intent_path.read_text(encoding="utf-8")) or {}
    result = yaml.safe_load(result_path.read_text(encoding="utf-8")) or {}
    mutator(intent, result)
    write(intent_path, yaml.safe_dump(intent, sort_keys=False))
    write(result_path, yaml.safe_dump(result, sort_keys=False))
    return intent_path, result_path


def expect_verify_failure(
    failures: list[str],
    label: str,
    completed: subprocess.CompletedProcess[str],
    expected_substring: str,
) -> None:
    output = completed.stdout + completed.stderr
    if completed.returncode == 0 or expected_substring not in output:
        failures.append(
            f"{label}: expected verifier failure containing {expected_substring!r}; "
            f"rc={completed.returncode}\nstdout={completed.stdout}\nstderr={completed.stderr}"
        )


def main() -> int:
    failures: list[str] = []

    if "direct-run" not in labels_in_body("Static-inspection cap; direct-run not permitted."):
        failures.append("prompt hygiene: unfenced higher-cap token should be detectable")
    if "direct-run" in labels_in_body("`Static-inspection` cap; `direct-run` not permitted."):
        failures.append("prompt hygiene: fenced higher-cap token should be ignored by body scan")

    diag = gemini_artifact_diagnostic("# Raw stdout\n", "tool-written artifact\n")
    if not diag["artifact_write_conflict"] or diag["artifact_source"] != "raw_stdout":
        failures.append(f"artifact diagnostic: expected raw_stdout conflict, got {json.dumps(diag)}")

    tmp_parent = Path(tempfile.mkdtemp(prefix=".gemini-wrapper-maintenance-", dir=ROOT))
    try:
        provider_root = tmp_parent / "provider"
        provider_artifact_root = provider_root / "reviews"
        provider_target = provider_root / "versions" / "1.2.3"
        write(provider_target, "#!/bin/sh\nexit 0\n")
        provider_target.chmod(0o755)
        provider_exec = provider_root / "bin" / "codex"
        provider_exec.parent.mkdir(parents=True, exist_ok=True)
        provider_exec.symlink_to(Path("..") / "versions" / "1.2.3")
        provider_prompt = provider_root / "prompt.md"
        write(provider_prompt, "fixture prompt\n")
        provider_artifact = provider_artifact_root / "provider-mismatch.md"
        provider_intent = provider_artifact_root / "provider-dispatch-intent.yaml"
        provider_result = provider_artifact_root / "provider-dispatch-result.yaml"
        write(
            provider_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(provider_artifact_root),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "provider-mismatch",
                            "family": "codex",
                            "role": "alignment",
                            "review_mode": "fixture",
                            "expected_provider": "codex",
                            "expected_cli": "codex",
                            "expected_model": "auto",
                            "expected_artifact": rel(provider_artifact),
                            "evidence_cap": "direct-run",
                            "dispatch_method": "external-cli",
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        provider_mismatch = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "codex",
                "--lens",
                "alignment",
                "--prompt-file",
                str(provider_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "provider-mismatch",
                "--artifact-path",
                rel(provider_artifact),
                "--intent-file",
                str(provider_intent),
                "--result-file",
                str(provider_result),
                "--cli-binary",
                str(provider_exec),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        provider_output = provider_mismatch.stdout + provider_mismatch.stderr
        if provider_mismatch.returncode == 0 or "executable-basename fallback is only allowed for Claude Code version-manager paths" not in provider_output:
            failures.append(
                "provider realpath check: expected provider-named symlink to version basename to fail; "
                f"rc={provider_mismatch.returncode}\nstdout={provider_mismatch.stdout}\nstderr={provider_mismatch.stderr}"
            )

        lens_root = tmp_parent / "lens"
        lens_artifact_root = lens_root / "reviews"
        fake_bin = lens_root / "bin" / "gemini"
        write(fake_bin, "#!/bin/sh\nexit 0\n")
        fake_bin.chmod(0o755)
        lens_prompt = lens_root / "prompt.md"
        write(lens_prompt, "fixture prompt\n")
        lens_artifact = lens_artifact_root / "lens-mismatch.md"
        lens_intent = lens_artifact_root / "lens-dispatch-intent.yaml"
        lens_result = lens_artifact_root / "lens-dispatch-result.yaml"
        write(
            lens_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(lens_artifact_root),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "lens-mismatch",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(lens_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        mismatch = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "r10-attestor",
                "--prompt-file",
                str(lens_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "lens-mismatch",
                "--artifact-path",
                rel(lens_artifact),
                "--intent-file",
                str(lens_intent),
                "--result-file",
                str(lens_result),
                "--cli-binary",
                str(fake_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        mismatch_output = mismatch.stdout + mismatch.stderr
        if not retired_direct_gemini(mismatch) and (
            mismatch.returncode == 0 or "intent.role='adversarial' != --lens='r10-attestor'" not in mismatch_output
        ):
            failures.append(
                "lens mismatch wrapper check: expected nonzero with mismatch diagnostic; "
                f"rc={mismatch.returncode}\nstdout={mismatch.stdout}\nstderr={mismatch.stderr}"
            )

        fallback_root = tmp_parent / "fallback-p14"
        fallback_artifact_root = fallback_root / "reviews"
        fallback_marker = fallback_root / "provider-invoked.marker"
        fallback_bin = fallback_root / "bin" / "gemini"
        write(
            fallback_bin,
            "#!/bin/sh\n"
            f"printf invoked > {shlex.quote(str(fallback_marker))}\n"
            "exit 0\n",
        )
        fallback_bin.chmod(0o755)
        fallback_prompt = fallback_root / "prompt.md"
        write(fallback_prompt, "fixture prompt\n")
        fallback_artifact = fallback_artifact_root / "fallback-p14.md"
        fallback_intent = fallback_artifact_root / "fallback-dispatch-intent.yaml"
        fallback_result = fallback_artifact_root / "fallback-dispatch-result.yaml"
        write(
            fallback_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(fallback_artifact_root),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "fallback-p14",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(fallback_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "fallback_models": ["claude-3-opus-20240229"],
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        fallback_p14 = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(fallback_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "fallback-p14",
                "--artifact-path",
                rel(fallback_artifact),
                "--intent-file",
                str(fallback_intent),
                "--result-file",
                str(fallback_result),
                "--cli-binary",
                str(fallback_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        fallback_output = fallback_p14.stdout + fallback_p14.stderr
        if not retired_direct_gemini(fallback_p14) and (
            fallback_p14.returncode != 64
            or "fallback_models[] is same-family only" not in fallback_output
            or fallback_marker.exists()
        ):
            failures.append(
                "fallback P14 wrapper check: expected cross-family fallback literal "
                "to fail before provider invocation; "
                f"rc={fallback_p14.returncode} marker={fallback_marker.exists()}\n"
                f"stdout={fallback_p14.stdout}\nstderr={fallback_p14.stderr}"
            )

        primary_restricted_root = tmp_parent / "primary-model-restrictions"
        primary_restricted_artifact_root = primary_restricted_root / "reviews"
        primary_restricted_marker = primary_restricted_root / "provider-invoked.marker"
        primary_restricted_bin = primary_restricted_root / "bin" / "gemini"
        write(
            primary_restricted_bin,
            "#!/bin/sh\n"
            f"printf invoked > {shlex.quote(str(primary_restricted_marker))}\n"
            "exit 0\n",
        )
        primary_restricted_bin.chmod(0o755)
        primary_restricted_prompt = primary_restricted_root / "prompt.md"
        write(primary_restricted_prompt, "fixture prompt\n")
        primary_restricted_artifact = primary_restricted_artifact_root / "restricted-primary.md"
        primary_restricted_intent = primary_restricted_artifact_root / "restricted-primary-dispatch-intent.yaml"
        primary_restricted_result = primary_restricted_artifact_root / "restricted-primary-dispatch-result.yaml"
        write(
            primary_restricted_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(primary_restricted_artifact_root),
                    "authoring_session_family": "gemini",
                    "model_restrictions": {
                        "Gemini": {
                            "denied_models": ["gemini-2.5-flash"],
                        }
                    },
                    "dispatches": [
                        {
                            "dispatch_id": "primary-model-restrictions",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "gemini-2.5-flash",
                            "expected_artifact": rel(primary_restricted_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "fallback_models": [],
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        primary_restricted = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(primary_restricted_prompt),
                "--model",
                "gemini-2.5-flash",
                "--orchestrator-family",
                "gemini",
                "--dispatch-id",
                "primary-model-restrictions",
                "--artifact-path",
                rel(primary_restricted_artifact),
                "--intent-file",
                str(primary_restricted_intent),
                "--result-file",
                str(primary_restricted_result),
                "--cli-binary",
                str(primary_restricted_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        primary_restricted_output = primary_restricted.stdout + primary_restricted.stderr
        if not retired_direct_gemini(primary_restricted) and (
            primary_restricted.returncode != 64
            or "denied by model_restrictions" not in primary_restricted_output
            or primary_restricted_marker.exists()
        ):
            failures.append(
                "primary model restrictions wrapper check: expected case-folded denied primary "
                "to fail before provider invocation; "
                f"rc={primary_restricted.returncode} marker={primary_restricted_marker.exists()}\n"
                f"stdout={primary_restricted.stdout}\nstderr={primary_restricted.stderr}"
            )

        claude_restricted_root = tmp_parent / "claude-primary-model-restrictions"
        claude_restricted_artifact_root = claude_restricted_root / "reviews"
        claude_restricted_marker = claude_restricted_root / "provider-invoked.marker"
        claude_restricted_bin = claude_restricted_root / "bin" / "claude"
        write(
            claude_restricted_bin,
            "#!/bin/sh\n"
            f"printf invoked > {shlex.quote(str(claude_restricted_marker))}\n"
            "exit 0\n",
        )
        claude_restricted_bin.chmod(0o755)
        claude_restricted_prompt = claude_restricted_root / "prompt.md"
        write(claude_restricted_prompt, "fixture prompt\n")
        claude_restricted_artifact = claude_restricted_artifact_root / "restricted-claude-primary.md"
        claude_restricted_intent = (
            claude_restricted_artifact_root / "restricted-claude-primary-dispatch-intent.yaml"
        )
        claude_restricted_result = (
            claude_restricted_artifact_root / "restricted-claude-primary-dispatch-result.yaml"
        )
        write(
            claude_restricted_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(claude_restricted_artifact_root),
                    "authoring_session_family": "claude",
                    "model_restrictions": {
                        "claude": {
                            "denied_models": ["sonnet"],
                        }
                    },
                    "dispatches": [
                        {
                            "dispatch_id": "claude-primary-model-restrictions",
                            "family": "claude",
                            "role": "peer",
                            "review_mode": "fixture",
                            "expected_provider": "claude",
                            "expected_cli": "claude",
                            "expected_model": "sonnet",
                            "expected_artifact": rel(claude_restricted_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "fallback_models": [],
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        claude_restricted = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "claude",
                "--lens",
                "peer",
                "--prompt-file",
                str(claude_restricted_prompt),
                "--model",
                "sonnet",
                "--orchestrator-family",
                "claude",
                "--dispatch-id",
                "claude-primary-model-restrictions",
                "--artifact-path",
                rel(claude_restricted_artifact),
                "--intent-file",
                str(claude_restricted_intent),
                "--result-file",
                str(claude_restricted_result),
                "--cli-binary",
                str(claude_restricted_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        claude_restricted_output = claude_restricted.stdout + claude_restricted.stderr
        if (
            claude_restricted.returncode != 64
            or "denied by model_restrictions" not in claude_restricted_output
            or claude_restricted_marker.exists()
        ):
            failures.append(
                "claude model restrictions wrapper check: expected denied primary "
                "to fail before provider invocation; "
                f"rc={claude_restricted.returncode} marker={claude_restricted_marker.exists()}\n"
                f"stdout={claude_restricted.stdout}\nstderr={claude_restricted.stderr}"
            )

        restricted_auto_root = tmp_parent / "auto-model-restrictions"
        restricted_auto_artifact_root = restricted_auto_root / "reviews"
        restricted_auto_marker = restricted_auto_root / "provider-invoked.marker"
        restricted_auto_bin = restricted_auto_root / "bin" / "gemini"
        write(
            restricted_auto_bin,
            "#!/bin/sh\n"
            f"printf invoked > {shlex.quote(str(restricted_auto_marker))}\n"
            "exit 0\n",
        )
        restricted_auto_bin.chmod(0o755)
        restricted_auto_prompt = restricted_auto_root / "prompt.md"
        write(restricted_auto_prompt, "fixture prompt\n")
        restricted_auto_artifact = restricted_auto_artifact_root / "restricted-auto.md"
        restricted_auto_intent = restricted_auto_artifact_root / "restricted-auto-dispatch-intent.yaml"
        restricted_auto_result = restricted_auto_artifact_root / "restricted-auto-dispatch-result.yaml"
        write(
            restricted_auto_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(restricted_auto_artifact_root),
                    "authoring_session_family": "codex",
                    "model_restrictions": {
                        "gemini": {
                            "denied_models": ["gemini-2.5-flash"],
                        }
                    },
                    "dispatches": [
                        {
                            "dispatch_id": "auto-model-restrictions",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(restricted_auto_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "fallback_models": [],
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        restricted_auto = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(restricted_auto_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "auto-model-restrictions",
                "--artifact-path",
                rel(restricted_auto_artifact),
                "--intent-file",
                str(restricted_auto_intent),
                "--result-file",
                str(restricted_auto_result),
                "--cli-binary",
                str(restricted_auto_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        restricted_auto_output = restricted_auto.stdout + restricted_auto.stderr
        if not retired_direct_gemini(restricted_auto) and (
            restricted_auto.returncode != 64
            or "require a concrete primary model" not in restricted_auto_output
            or restricted_auto_marker.exists()
        ):
            failures.append(
                "auto model restrictions wrapper check: expected restricted auto default "
                "to fail before provider invocation; "
                f"rc={restricted_auto.returncode} marker={restricted_auto_marker.exists()}\n"
                f"stdout={restricted_auto.stdout}\nstderr={restricted_auto.stderr}"
            )

        restricted_root = tmp_parent / "fallback-model-restrictions"
        restricted_artifact_root = restricted_root / "reviews"
        restricted_marker = restricted_root / "provider-invoked.marker"
        restricted_bin = restricted_root / "bin" / "gemini"
        write(
            restricted_bin,
            "#!/bin/sh\n"
            f"printf invoked > {shlex.quote(str(restricted_marker))}\n"
            "exit 0\n",
        )
        restricted_bin.chmod(0o755)
        restricted_prompt = restricted_root / "prompt.md"
        write(restricted_prompt, "fixture prompt\n")
        restricted_artifact = restricted_artifact_root / "restricted.md"
        restricted_intent = restricted_artifact_root / "restricted-dispatch-intent.yaml"
        restricted_result = restricted_artifact_root / "restricted-dispatch-result.yaml"
        write(
            restricted_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(restricted_artifact_root),
                    "authoring_session_family": "gemini",
                    "model_restrictions": {
                        "gemini": {
                            "denied_models": ["gemini-2.5-flash"],
                        }
                    },
                    "dispatches": [
                        {
                            "dispatch_id": "fallback-model-restrictions",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "gemini-3.5-flash",
                            "expected_artifact": rel(restricted_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "fallback_models": ["gemini-2.5-flash"],
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        restricted = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(restricted_prompt),
                "--model",
                "gemini-3.5-flash",
                "--orchestrator-family",
                "gemini",
                "--dispatch-id",
                "fallback-model-restrictions",
                "--artifact-path",
                rel(restricted_artifact),
                "--intent-file",
                str(restricted_intent),
                "--result-file",
                str(restricted_result),
                "--cli-binary",
                str(restricted_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        restricted_output = restricted.stdout + restricted.stderr
        if not retired_direct_gemini(restricted) and (
            restricted.returncode != 64
            or "denied by model_restrictions" not in restricted_output
            or restricted_marker.exists()
        ):
            failures.append(
                "fallback model restrictions wrapper check: expected denied fallback "
                "to fail before provider invocation; "
                f"rc={restricted.returncode} marker={restricted_marker.exists()}\n"
                f"stdout={restricted.stdout}\nstderr={restricted.stderr}"
            )

        symlink_root = tmp_parent / "artifact-root-symlink"
        symlink_target = symlink_root / "real-root"
        symlink_link = symlink_root / "linked-root"
        symlink_target.mkdir(parents=True, exist_ok=True)
        symlink_link.symlink_to(symlink_target, target_is_directory=True)
        symlink_bin = symlink_root / "bin" / "gemini"
        write(symlink_bin, "#!/bin/sh\nexit 0\n")
        symlink_bin.chmod(0o755)
        symlink_prompt = symlink_root / "prompt.md"
        write(symlink_prompt, "fixture prompt\n")
        symlink_artifact = symlink_link / "artifact.md"
        symlink_intent = symlink_link / "symlink-dispatch-intent.yaml"
        symlink_result = symlink_link / "symlink-dispatch-result.yaml"
        write(
            symlink_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(symlink_link),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "symlink-root",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(symlink_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        symlink_prewrite = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(symlink_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "symlink-root",
                "--artifact-path",
                rel(symlink_artifact),
                "--intent-file",
                str(symlink_intent),
                "--result-file",
                str(symlink_result),
                "--cli-binary",
                str(symlink_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        symlink_output = symlink_prewrite.stdout + symlink_prewrite.stderr
        if not retired_direct_gemini(symlink_prewrite) and (
            symlink_prewrite.returncode == 0
            or "artifact_root path traverses a symlink before wrapper writes" not in symlink_output
            or (symlink_target / ".prompts").exists()
            or (symlink_target / ".raw").exists()
        ):
            failures.append(
                "artifact_root symlink preflight: expected rejection before .prompts/.raw writes; "
                f"rc={symlink_prewrite.returncode} prompts={(symlink_target / '.prompts').exists()} "
                f"raw={(symlink_target / '.raw').exists()}\n"
                f"stdout={symlink_prewrite.stdout}\nstderr={symlink_prewrite.stderr}"
            )

        long_root = tmp_parent / "long-429"
        long_artifact_root = long_root / "reviews"
        long_bin = long_root / "bin" / "gemini"
        write(
            long_bin,
            "#!/bin/sh\n"
            "if [ \"$1\" = \"--version\" ]; then echo 'gemini fixture'; exit 0; fi\n"
            "python3 - <<'PY'\n"
            "print('Gemini provider error page without verdict frontmatter or heading. ' * 260)\n"
            "PY\n"
            "echo 'RESOURCE_EXHAUSTED: 429 quota exceeded' >&2\n"
            "exit 0\n",
        )
        long_bin.chmod(0o755)
        long_prompt = long_root / "prompt.md"
        write(long_prompt, "fixture prompt\n")
        long_artifact = long_artifact_root / "long-429.md"
        long_intent = long_artifact_root / "long-dispatch-intent.yaml"
        long_result = long_artifact_root / "long-dispatch-result.yaml"
        write(
            long_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(long_artifact_root),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "long-429",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(long_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        long_429 = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(long_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "long-429",
                "--artifact-path",
                rel(long_artifact),
                "--intent-file",
                str(long_intent),
                "--result-file",
                str(long_result),
                "--cli-binary",
                str(long_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        long_entry = {}
        if long_result.exists():
            loaded = yaml.safe_load(long_result.read_text(encoding="utf-8")) or {}
            long_entry = (loaded.get("results") or [{}])[0]
        if not retired_direct_gemini(long_429) and (
            long_429.returncode == 0
            or long_entry.get("wrapper_429_classification") != "failed-exit0-non-substantive"
            or long_entry.get("status") != "failed"
        ):
            failures.append(
                "long 429 stdout wrapper check: expected long non-verdict stdout to fail, "
                "not classify as recovered-internal-retry; "
                f"rc={long_429.returncode} entry={json.dumps(long_entry, sort_keys=True)}\n"
                f"stdout={long_429.stdout}\nstderr={long_429.stderr}"
            )

        empty_root = tmp_parent / "empty-gemini"
        empty_artifact_root = empty_root / "reviews"
        empty_bin = empty_root / "bin" / "gemini"
        write(
            empty_bin,
            "#!/bin/sh\n"
            "if [ \"$1\" = \"--version\" ]; then echo 'gemini fixture'; exit 0; fi\n"
            "exit 0\n",
        )
        empty_bin.chmod(0o755)
        empty_prompt = empty_root / "prompt.md"
        write(empty_prompt, "fixture prompt\n")
        empty_artifact = empty_artifact_root / "empty.md"
        empty_intent = empty_artifact_root / "empty-dispatch-intent.yaml"
        empty_result = empty_artifact_root / "empty-dispatch-result.yaml"
        write(
            empty_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(empty_artifact_root),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "empty-gemini",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(empty_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        empty_gemini = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(empty_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "empty-gemini",
                "--artifact-path",
                rel(empty_artifact),
                "--intent-file",
                str(empty_intent),
                "--result-file",
                str(empty_result),
                "--cli-binary",
                str(empty_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        empty_entry = {}
        if empty_result.exists():
            loaded = yaml.safe_load(empty_result.read_text(encoding="utf-8")) or {}
            empty_entry = (loaded.get("results") or [{}])[0]
        if not retired_direct_gemini(empty_gemini) and (
            empty_gemini.returncode == 0 or empty_entry.get("status") != "failed"
        ):
            failures.append(
                "empty Gemini stdout wrapper check: expected exit-0 empty stdout without 429 "
                "to fail as non-verdict evidence; "
                f"rc={empty_gemini.returncode} entry={json.dumps(empty_entry, sort_keys=True)}\n"
                f"stdout={empty_gemini.stdout}\nstderr={empty_gemini.stderr}"
            )

        leading_wrapper_root = tmp_parent / "leading-frontmatter-wrapper"
        leading_wrapper_artifact_root = leading_wrapper_root / "reviews"
        leading_wrapper_bin = leading_wrapper_root / "bin" / "gemini"
        write(
            leading_wrapper_bin,
            "#!/bin/sh\n"
            "if [ \"$1\" = \"--version\" ]; then echo 'gemini fixture'; exit 0; fi\n"
            "python3 - <<'PY'\n"
            "print('')\n"
            "print('---')\n"
            "print('id: fixture-leading-frontmatter')\n"
            "print('evidence_labels_used: [`static-inspection`]')\n"
            "print('status: completed')\n"
            "print('---')\n"
            "print('# Leading Frontmatter Fixture')\n"
            "print('## Verdict')\n"
            "print('Approve')\n"
            "print('## Notes')\n"
            "print('Substantive wrapper evidence text. ' * 80)\n"
            "PY\n"
            "exit 0\n",
        )
        leading_wrapper_bin.chmod(0o755)
        leading_wrapper_prompt = leading_wrapper_root / "prompt.md"
        write(leading_wrapper_prompt, "fixture prompt\n")
        leading_wrapper_artifact = leading_wrapper_artifact_root / "leading-frontmatter.md"
        leading_wrapper_intent = leading_wrapper_artifact_root / "leading-dispatch-intent.yaml"
        leading_wrapper_result = leading_wrapper_artifact_root / "leading-dispatch-result.yaml"
        write(
            leading_wrapper_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(leading_wrapper_artifact_root),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "leading-frontmatter",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(leading_wrapper_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        leading_wrapper = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(leading_wrapper_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "leading-frontmatter",
                "--artifact-path",
                rel(leading_wrapper_artifact),
                "--intent-file",
                str(leading_wrapper_intent),
                "--result-file",
                str(leading_wrapper_result),
                "--cli-binary",
                str(leading_wrapper_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        leading_wrapper_entry = {}
        if leading_wrapper_result.exists():
            loaded = yaml.safe_load(leading_wrapper_result.read_text(encoding="utf-8")) or {}
            leading_wrapper_entry = (loaded.get("results") or [{}])[0]
        leading_wrapper_output = leading_wrapper.stdout + leading_wrapper.stderr
        # v1.7.0 F35 shape predicate: the wrapper rejects malformed
        # frontmatter at the substantive-shape gate (before the
        # evidence-cap scan even runs), so the diagnostic text is now
        # "Gemini stdout was not verdict-shaped" rather than the
        # pre-v1.7.0 "malformed verdict frontmatter". Accept either —
        # the semantic intent (wrapper rejects malformed frontmatter
        # before completion) is preserved.
        if not retired_direct_gemini(leading_wrapper) and (
            leading_wrapper.returncode == 0
            or leading_wrapper_entry.get("status") != "failed"
            or not (
                "malformed verdict frontmatter" in leading_wrapper_output
                or "Gemini stdout was not verdict-shaped" in leading_wrapper_output
            )
        ):
            failures.append(
                "leading-whitespace frontmatter wrapper check: expected malformed frontmatter "
                "to fail before completed provenance (legacy or v1.7.0 F35 shape diagnostic); "
                f"rc={leading_wrapper.returncode} entry={json.dumps(leading_wrapper_entry, sort_keys=True)}\n"
                f"stdout={leading_wrapper.stdout}\nstderr={leading_wrapper.stderr}"
            )

        evidence_wrapper_root = tmp_parent / "stderr-evidence-wrapper"
        evidence_wrapper_artifact_root = evidence_wrapper_root / "reviews"
        evidence_wrapper_bin = evidence_wrapper_root / "bin" / "gemini"
        write(
            evidence_wrapper_bin,
            "#!/bin/sh\n"
            "if [ \"$1\" = \"--version\" ]; then echo 'gemini fixture'; exit 0; fi\n"
            "echo 'RESOURCE_EXHAUSTED: status 429 quota exceeded' >&2\n"
            "python3 - <<'PY' >&2\n"
            "print('trailing provider diagnostic ' * 40)\n"
            "PY\n"
            "echo 'provider capacity failure without a verdict'\n"
            "exit 0\n",
        )
        evidence_wrapper_bin.chmod(0o755)
        evidence_wrapper_prompt = evidence_wrapper_root / "prompt.md"
        write(evidence_wrapper_prompt, "fixture prompt\n")
        evidence_wrapper_artifact = evidence_wrapper_artifact_root / "stderr-evidence.md"
        evidence_wrapper_intent = evidence_wrapper_artifact_root / "stderr-dispatch-intent.yaml"
        evidence_wrapper_result = evidence_wrapper_artifact_root / "stderr-dispatch-result.yaml"
        write(
            evidence_wrapper_intent,
            yaml.safe_dump(
                {
                    "artifact_root": rel(evidence_wrapper_artifact_root),
                    "authoring_session_family": "codex",
                    "dispatches": [
                        {
                            "dispatch_id": "stderr-evidence",
                            "family": "gemini",
                            "role": "adversarial",
                            "review_mode": "fixture",
                            "expected_provider": "gemini",
                            "expected_cli": "gemini",
                            "expected_model": "auto",
                            "expected_artifact": rel(evidence_wrapper_artifact),
                            "evidence_cap": "static-inspection",
                            "dispatch_method": "external-cli",
                            "status": "pending",
                        }
                    ],
                },
                sort_keys=False,
            ),
        )
        evidence_wrapper = subprocess.run(
            [
                "bash",
                str(DISPATCH),
                "--adopter-root",
                str(ROOT),
                "--family",
                "gemini",
                "--lens",
                "adversarial",
                "--prompt-file",
                str(evidence_wrapper_prompt),
                "--model",
                "auto",
                "--dispatch-id",
                "stderr-evidence",
                "--artifact-path",
                rel(evidence_wrapper_artifact),
                "--intent-file",
                str(evidence_wrapper_intent),
                "--result-file",
                str(evidence_wrapper_result),
                "--cli-binary",
                str(evidence_wrapper_bin),
                "--test-mode",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        evidence_wrapper_entry = {}
        if evidence_wrapper_result.exists():
            loaded = yaml.safe_load(evidence_wrapper_result.read_text(encoding="utf-8")) or {}
            evidence_wrapper_entry = (loaded.get("results") or [{}])[0]
        evidence_attempts = evidence_wrapper_entry.get("fallback_attempts") or []
        evidence_excerpt = ""
        if evidence_attempts:
            evidence_excerpt = evidence_attempts[0].get("stderr_tail_200") or ""
        if not retired_direct_gemini(evidence_wrapper) and (
            evidence_wrapper.returncode == 0
            or evidence_wrapper_entry.get("wrapper_429_classification")
            != "failed-exit0-non-substantive"
            or "429" not in evidence_excerpt
        ):
            failures.append(
                "429 stderr evidence wrapper check: expected persisted attempt excerpt "
                "to preserve the 429 signal despite later stderr chatter; "
                f"rc={evidence_wrapper.returncode} excerpt={evidence_excerpt!r} "
                f"entry={json.dumps(evidence_wrapper_entry, sort_keys=True)}\n"
                f"stdout={evidence_wrapper.stdout}\nstderr={evidence_wrapper.stderr}"
            )

        good_intent, good_result = build_case(tmp_parent / "good")
        good = run_verify(good_intent, good_result)
        if good.returncode != 0 or "PASS advisory gemini-advisory-failed" not in good.stdout:
            failures.append(
                "advisory verifier: expected good advisory case to pass; "
                f"rc={good.returncode}\nstdout={good.stdout}\nstderr={good.stderr}"
            )

        cross_intent, cross_result = build_case(tmp_parent / "good-cross-family", cross_family_substitution=True)
        cross = run_verify(cross_intent, cross_result)
        if (
            cross.returncode != 0
            or "authorized cross-family substitution gemini-clean-superseder" not in cross.stdout
        ):
            failures.append(
                "cross-family substitution verifier: expected authorized provider-failure substitution to pass; "
                f"rc={cross.returncode}\nstdout={cross.stdout}\nstderr={cross.stderr}"
            )

        for failure_class in (
            "fallback_exhausted",
            "provider_cli_error",
            "provider_unavailable",
            "non_verdict_stdout",
            "operator_aborted_after_provider_failure",
        ):
            class_intent, class_result = build_case(
                tmp_parent / f"good-cross-family-{failure_class}",
                cross_family_substitution=True,
                provider_failure_class=failure_class,
            )
            class_check = run_verify(class_intent, class_result)
            if (
                class_check.returncode != 0
                or f"({failure_class};" not in class_check.stdout
            ):
                failures.append(
                    f"cross-family substitution verifier: expected {failure_class} evidence case to pass; "
                    f"rc={class_check.returncode}\nstdout={class_check.stdout}\nstderr={class_check.stderr}"
                )

        missing_authority_intent, missing_authority_result = build_case(
            tmp_parent / "bad-cross-family-missing-authority",
            cross_family_substitution=True,
            missing_substitution_authority=True,
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: missing substitution authority",
            run_verify(missing_authority_intent, missing_authority_result),
            "[CFS-16]",
        )

        missing_reason_intent, missing_reason_result = build_case(
            tmp_parent / "bad-cross-family-missing-reason",
            cross_family_substitution=True,
            missing_substitution_reason=True,
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: missing substitution reason",
            run_verify(missing_reason_intent, missing_reason_result),
            "[CFS-19]",
        )

        missing_class_intent, missing_class_result = build_case(
            tmp_parent / "bad-cross-family-missing-class",
            cross_family_substitution=True,
            missing_provider_failure_class=True,
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: missing provider failure class",
            run_verify(missing_class_intent, missing_class_result),
            "[CFS-15]",
        )

        invalid_class_intent, invalid_class_result = build_case(
            tmp_parent / "bad-cross-family-invalid-class",
            cross_family_substitution=True,
            provider_failure_class="provider_oops",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: invalid provider failure class",
            run_verify(invalid_class_intent, invalid_class_result),
            "[CFS-15]",
        )

        missing_raw_intent, missing_raw_result = build_case(
            tmp_parent / "bad-cross-family-missing-raw",
            cross_family_substitution=True,
            missing_failed_raw_evidence=True,
        )
        missing_raw = run_verify(missing_raw_intent, missing_raw_result)
        if (
            missing_raw.returncode == 0
            or "[CFS-25]" not in (missing_raw.stdout + missing_raw.stderr)
        ):
            failures.append(
                "cross-family substitution verifier: expected missing failed raw evidence to fail; "
                f"rc={missing_raw.returncode}\nstdout={missing_raw.stdout}\nstderr={missing_raw.stderr}"
            )

        incomplete_substitute_intent, incomplete_substitute_result = build_case(
            tmp_parent / "bad-cross-family-incomplete-substitute",
            cross_family_substitution=True,
            substitute_not_completed=True,
        )
        incomplete_substitute = run_verify(incomplete_substitute_intent, incomplete_substitute_result)
        if (
            incomplete_substitute.returncode == 0
            or "[CFS-35]" not in (
                incomplete_substitute.stdout + incomplete_substitute.stderr
            )
        ):
            failures.append(
                "cross-family substitution verifier: expected incomplete substitute to fail; "
                f"rc={incomplete_substitute.returncode}\nstdout={incomplete_substitute.stdout}\n"
                f"stderr={incomplete_substitute.stderr}"
            )

        same_provider_intent, same_provider_result = build_case(
            tmp_parent / "bad-cross-family-same-provider",
            cross_family_substitution=True,
            substitute_same_provider=True,
        )
        same_provider = run_verify(same_provider_intent, same_provider_result)
        if (
            same_provider.returncode == 0
            or "[CFS-02]" not in (same_provider.stdout + same_provider.stderr)
        ):
            failures.append(
                "cross-family substitution verifier: expected same-provider substitute to fail; "
                f"rc={same_provider.returncode}\nstdout={same_provider.stdout}\n"
                f"stderr={same_provider.stderr}"
            )

        blanket_intent, blanket_result = build_case(
            tmp_parent / "bad-cross-family-blanket-waiver",
            cross_family_substitution=True,
            blanket_provider_waiver=True,
        )
        blanket = run_verify(blanket_intent, blanket_result)
        if (
            blanket.returncode == 0
            or "[CFS-23]" not in (
                blanket.stdout + blanket.stderr
            )
        ):
            failures.append(
                "cross-family substitution verifier: expected blanket provider waiver to fail; "
                f"rc={blanket.returncode}\nstdout={blanket.stdout}\nstderr={blanket.stderr}"
            )

        authority_id_intent, authority_id_result = build_case(
            tmp_parent / "bad-cross-family-fake-authority",
            cross_family_substitution=True,
            substitution_authority="D-NONEXISTENT-9999",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: fake authority id",
            run_verify(authority_id_intent, authority_id_result),
            "[CFS-18]",
        )

        authority_text_intent, authority_text_result = build_case(
            tmp_parent / "bad-cross-family-plain-authority",
            cross_family_substitution=True,
            substitution_authority="approved by Jonathan",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: plain-text authority",
            run_verify(authority_text_intent, authority_text_result),
            "[CFS-18]",
        )

        authority_readme_intent, authority_readme_result = build_case(
            tmp_parent / "bad-cross-family-readme-authority",
            cross_family_substitution=True,
            substitution_authority="README.md",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: unrelated top-level authority path",
            run_verify(authority_readme_intent, authority_readme_result),
            "[CFS-18]",
        )

        authority_traversal_intent, authority_traversal_result = build_case(
            tmp_parent / "bad-cross-family-traversal-authority",
            cross_family_substitution=True,
            substitution_authority="docs/../docs/logs/2026-05-10_support-cross-family-provider-substitution.md",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: traversal authority path",
            run_verify(authority_traversal_intent, authority_traversal_result),
            "[CFS-18]",
        )

        authority_control_intent, authority_control_result = build_case(
            tmp_parent / "bad-cross-family-control-authority",
            cross_family_substitution=True,
            substitution_authority="docs/logs/2026-05-10_support-cross-family-provider-substitution.md\nforged",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: control-character authority",
            run_verify(authority_control_intent, authority_control_result),
            "[CFS-17]",
        )

        reason_unscoped_intent, reason_unscoped_result = build_case(
            tmp_parent / "bad-cross-family-unscoped-reason",
            cross_family_substitution=True,
            substitution_reason="x",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: unscoped substitution reason",
            run_verify(reason_unscoped_intent, reason_unscoped_result),
            "[CFS-21]",
        )

        reason_date_only_intent, reason_date_only_result = build_case(
            tmp_parent / "bad-cross-family-date-only-reason",
            cross_family_substitution=True,
            substitution_reason="2026-05-10 routine substitution",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: date-only substitution reason",
            run_verify(reason_date_only_intent, reason_date_only_result),
            "[CFS-21]",
        )

        reason_invalid_date_intent, reason_invalid_date_result = build_case(
            tmp_parent / "bad-cross-family-invalid-date-reason",
            cross_family_substitution=True,
            substitution_reason="2099-99-99 outage",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: invalid-date substitution reason",
            run_verify(reason_invalid_date_intent, reason_invalid_date_result),
            "[CFS-21]",
        )

        for reason_name, broad_reason in {
            "indefinite": "Dispatch gemini-advisory-failed is covered by indefinite Gemini substitution.",
            "until-further-notice": "Dispatch gemini-advisory-failed is covered until further notice.",
            "all-future": "Dispatch gemini-advisory-failed covers all future provider failures.",
            "all-dispatches": "Dispatch gemini-advisory-failed covers all dispatches in this lifecycle.",
            "evergreen": "Dispatch gemini-advisory-failed uses evergreen Gemini substitution.",
            "permanente": "Dispatch gemini-advisory-failed sustitucion permanente para todos los despachos.",
        }.items():
            broad_intent, broad_result = build_case(
                tmp_parent / f"bad-cross-family-broad-reason-{reason_name}",
                cross_family_substitution=True,
                substitution_reason=broad_reason,
            )
            expect_verify_failure(
                failures,
                f"cross-family substitution verifier: broad reason {reason_name}",
                run_verify(broad_intent, broad_result),
                "[CFS-23]",
            )

        reason_code_fence_intent, reason_code_fence_result = build_case(
            tmp_parent / "bad-cross-family-code-fence-broad-reason",
            cross_family_substitution=True,
            substitution_reason="Dispatch gemini-advisory-failed; see ```indefinite blanket waiver``` notes.",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: broad reason inside code fence",
            run_verify(reason_code_fence_intent, reason_code_fence_result),
            "[CFS-23]",
        )

        compound_intent, compound_result = build_case(
            tmp_parent / "bad-cross-family-compound-r2-bypass",
            cross_family_substitution=True,
            substitution_authority="README.md",
            substitution_reason="2099-01-01 outage; see ```indefinite blanket permanent waiver``` notes.",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: compound authority/date/fenced-waiver bypass",
            run_verify(compound_intent, compound_result),
            "[CFS-18]",
        )

        scope_blank_intent, scope_blank_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-blank-scope",
            lambda intent, result: intent["dispatches"][0].update({"substitution_scope": ""}),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: blank substitution scope",
            run_verify(scope_blank_intent, scope_blank_result),
            "[CFS-22]",
        )

        no_backlink_intent, no_backlink_result = build_case(
            tmp_parent / "bad-cross-family-no-backlink",
            cross_family_substitution=True,
            omit_substitute_backlinks=True,
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: missing substitute back-link",
            run_verify(no_backlink_intent, no_backlink_result),
            "[CFS-10]",
        )

        wrong_backlink_intent, wrong_backlink_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-wrong-backlink",
            lambda intent, result: intent["dispatches"][1].update(
                {
                    "substituted_for_dispatch_id": "wrong-failed-dispatch",
                    "failed_dispatch_ids": ["wrong-failed-dispatch"],
                }
            ),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: wrong substitute back-link",
            run_verify(wrong_backlink_intent, wrong_backlink_result),
            "[CFS-09]",
        )

        provider_unavailable_clean_intent, provider_unavailable_clean_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-provider-unavailable-clean",
            lambda intent, result: result["results"][0]["fallback_attempts"][0].update(
                {"stderr_tail_200": "plain provider failure without unavailability signal"}
            ),
            provider_failure_class="provider_unavailable",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: provider_unavailable without evidence",
            run_verify(provider_unavailable_clean_intent, provider_unavailable_clean_result),
            "[CFS-30]",
        )

        provider_unavailable_structured_intent, provider_unavailable_structured_result = mutated_cross_case(
            tmp_parent,
            "good-cross-family-provider-unavailable-structured-evidence",
            lambda intent, result: (
                result["results"][0]["fallback_attempts"][0].update(
                    {"stderr_tail_200": "provider failed without status text"}
                ),
                result["results"][0].update(
                    {
                        "provider_failure_evidence": {
                            "source": "status_page",
                            "detail": "Dispatch gemini-advisory-failed observed 503 service unavailable on provider status page.",
                            "evidence_url": "https://status.example.com/incidents/gemini-advisory-failed",
                        }
                    }
                ),
            ),
            provider_failure_class="provider_unavailable",
        )
        provider_unavailable_structured = run_verify(
            provider_unavailable_structured_intent,
            provider_unavailable_structured_result,
        )
        if provider_unavailable_structured.returncode != 0:
            failures.append(
                "cross-family substitution verifier: expected structured provider_unavailable evidence to pass; "
                f"rc={provider_unavailable_structured.returncode}\n"
                f"stdout={provider_unavailable_structured.stdout}\n"
                f"stderr={provider_unavailable_structured.stderr}"
            )

        provider_unavailable_fake_evidence_intent, provider_unavailable_fake_evidence_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-provider-unavailable-fake-evidence",
            lambda intent, result: (
                result["results"][0]["fallback_attempts"][0].update(
                    {"stderr_tail_200": "provider failed without status text"}
                ),
                result["results"][0].update(
                    {
                        "provider_failure_evidence": {
                            "source": "x",
                            "detail": "outage",
                            "evidence_url": "x",
                        }
                    }
                ),
            ),
            provider_failure_class="provider_unavailable",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: fake provider_failure_evidence",
            run_verify(provider_unavailable_fake_evidence_intent, provider_unavailable_fake_evidence_result),
            "[CFS-30]",
        )

        cli_null_intent, cli_null_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-cli-null-exit",
            lambda intent, result: result["results"][0].update({"exit_code": None}),
            provider_failure_class="provider_cli_error",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: provider_cli_error null exit_code",
            run_verify(cli_null_intent, cli_null_result),
            "[CFS-26]",
        )

        cli_string_intent, cli_string_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-cli-string-exit",
            lambda intent, result: result["results"][0].update({"exit_code": "0.0"}),
            provider_failure_class="provider_cli_error",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: provider_cli_error string exit_code",
            run_verify(cli_string_intent, cli_string_result),
            "[CFS-26]",
        )

        cli_zero_intent, cli_zero_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-cli-zero-exit",
            lambda intent, result: result["results"][0].update({"exit_code": 0}),
            provider_failure_class="provider_cli_error",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: provider_cli_error zero exit_code",
            run_verify(cli_zero_intent, cli_zero_result),
            "[CFS-29]",
        )

        non_verdict_bad_intent, non_verdict_bad_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-non-verdict-missing-evidence",
            lambda intent, result: result["results"][0].update({"exit_code": 1}),
            provider_failure_class="non_verdict_stdout",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: non_verdict_stdout without stdout evidence",
            run_verify(non_verdict_bad_intent, non_verdict_bad_result),
            "[CFS-31]",
        )

        abort_no_record_intent, abort_no_record_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-abort-no-record",
            lambda intent, result: result["results"][0].pop("operator_abort_record", None),
            provider_failure_class="operator_aborted_after_provider_failure",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: operator abort missing record",
            run_verify(abort_no_record_intent, abort_no_record_result),
            "[CFS-32]",
        )

        abort_date_only_intent, abort_date_only_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-abort-date-only",
            lambda intent, result: result["results"][0]["operator_abort_record"].update(
                {"reason": "2026-04-27 - quitting work"}
            ),
            provider_failure_class="operator_aborted_after_provider_failure",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: operator abort date-only reason",
            run_verify(abort_date_only_intent, abort_date_only_result),
            "[CFS-32]",
        )

        abort_stale_time_intent, abort_stale_time_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-abort-stale-time",
            lambda intent, result: result["results"][0]["operator_abort_record"].update(
                {"aborted_at": "2026-05-10T20:00:00Z"}
            ),
            provider_failure_class="operator_aborted_after_provider_failure",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: operator abort timestamp outside failed attempt window",
            run_verify(abort_stale_time_intent, abort_stale_time_result),
            "[CFS-32]",
        )

        orch_sub_intent, orch_sub_result = build_case(
            tmp_parent / "bad-cross-family-orchestrator-substitute",
            cross_family_substitution=True,
            substitute_orchestrator_consolidation=True,
        )
        orch_sub = run_verify(orch_sub_intent, orch_sub_result)
        if (
            orch_sub.returncode == 0
            or "[CFS-05]" not in (orch_sub.stdout + orch_sub.stderr)
        ):
            failures.append(
                "cross-family substitution verifier: expected non-wrapper substitute to fail; "
                f"rc={orch_sub.returncode}\nstdout={orch_sub.stdout}\nstderr={orch_sub.stderr}"
            )

        literal_model_intent, literal_model_result = build_case(
            tmp_parent / "bad-cross-family-literal-model",
            cross_family_substitution=True,
            substitute_literal_model=True,
        )
        literal_model = run_verify(literal_model_intent, literal_model_result)
        if (
            literal_model.returncode == 0
            or "[CFS-04]" not in (
                literal_model.stdout + literal_model.stderr
            )
        ):
            failures.append(
                "cross-family substitution verifier: expected literal-model substitute to fail; "
                f"rc={literal_model.returncode}\nstdout={literal_model.stdout}\n"
                f"stderr={literal_model.stderr}"
            )

        same_family_cross_fields_intent, same_family_cross_fields_result = build_case(
            tmp_parent / "bad-same-family-cross-fields"
        )
        same_family_intent = yaml.safe_load(same_family_cross_fields_intent.read_text(encoding="utf-8")) or {}
        same_family_intent["dispatches"][0].update(
            {
                "supersession_mode": "same_family",
                "provider_failure_class": "provider_unavailable",
                "substitution_authority": "docs/logs/2026-05-10_support-cross-family-provider-substitution.md",
                "substitution_reason": "Dispatch gemini-advisory-failed should not carry CFS fields.",
                "substitution_scope": "blanket_provider_waiver",
            }
        )
        write(same_family_cross_fields_intent, yaml.safe_dump(same_family_intent, sort_keys=False))
        expect_verify_failure(
            failures,
            "same-family advisory verifier: cross-family-only fields",
            run_verify(same_family_cross_fields_intent, same_family_cross_fields_result),
            "same_family advisory must not carry cross-family-only field",
        )

        invalid_mode_intent, invalid_mode_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-invalid-mode",
            lambda intent, result: intent["dispatches"][0].update({"supersession_mode": "not_a_mode"}),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: invalid supersession_mode",
            run_verify(invalid_mode_intent, invalid_mode_result),
            "supersession_mode='not_a_mode'",
        )

        failed_completed_intent, failed_completed_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-failed-result-completed",
            lambda intent, result: result["results"][0].update({"status": "completed"}),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: failed dispatch result must stay failed",
            run_verify(failed_completed_intent, failed_completed_result),
            "[CFS-24]",
        )

        missing_prompt_intent, missing_prompt_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-missing-prompt-evidence",
            lambda intent, result: result["results"][0].pop("prompt_path", None),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: missing prompt evidence",
            run_verify(missing_prompt_intent, missing_prompt_result),
            "[CFS-25]",
        )

        bad_fallback_reason_intent, bad_fallback_reason_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-bad-fallback-reason",
            lambda intent, result: result["results"][0].update({"fallback_reason": "429_exhausted_after_3_fallbacks"}),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: invalid 429 fallback_reason",
            run_verify(bad_fallback_reason_intent, bad_fallback_reason_result),
            "[CFS-27]",
        )

        missing_429_intent, missing_429_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-missing-429-evidence",
            lambda intent, result: result["results"][0]["fallback_attempts"][0].update(
                {"detected_429": False, "stderr_tail_200": ""}
            ),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: missing recorded 429 evidence",
            run_verify(missing_429_intent, missing_429_result),
            "[CFS-28]",
        )

        role_mismatch_intent, role_mismatch_result = build_case(
            tmp_parent / "bad-cross-family-role-mismatch",
            cross_family_substitution=True,
            corrupt_superseder_relation=True,
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: superseder role mismatch",
            run_verify(role_mismatch_intent, role_mismatch_result),
            "[CFS-01]",
        )

        failed_method_intent, failed_method_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-failed-dispatch-method",
            lambda intent, result: intent["dispatches"][0].update({"dispatch_method": "orchestrator-consolidation"}),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: failed dispatch method",
            run_verify(failed_method_intent, failed_method_result),
            "[CFS-06]",
        )

        higher_cap_intent, higher_cap_result = mutated_cross_case(
            tmp_parent,
            "bad-cross-family-substitute-higher-cap",
            lambda intent, result: intent["dispatches"][1].update({"evidence_cap": "direct-run"}),
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: substitute evidence cap exceeds failed cap",
            run_verify(higher_cap_intent, higher_cap_result),
            "[CFS-14]",
        )

        adversarial_missing_author_intent, adversarial_missing_author_result = build_case(
            tmp_parent / "bad-cross-family-adversarial-missing-author",
            cross_family_substitution=True,
            adversarial_cross_family=True,
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: adversarial missing authoring_session_family",
            run_verify(adversarial_missing_author_intent, adversarial_missing_author_result),
            "[CFS-11]",
        )

        adversarial_violation_intent, adversarial_violation_result = build_case(
            tmp_parent / "bad-cross-family-adversarial-author-provider",
            cross_family_substitution=True,
            adversarial_cross_family=True,
            authoring_session_family="claude",
        )
        expect_verify_failure(
            failures,
            "cross-family substitution verifier: adversarial provider-distinct invariant",
            run_verify(adversarial_violation_intent, adversarial_violation_result),
            "[CFS-12]",
        )

        adversarial_ok_intent, adversarial_ok_result = build_case(
            tmp_parent / "good-cross-family-adversarial-author-provider",
            cross_family_substitution=True,
            adversarial_cross_family=True,
            authoring_session_family="codex",
        )
        adversarial_ok = run_verify(adversarial_ok_intent, adversarial_ok_result)
        if adversarial_ok.returncode != 0:
            failures.append(
                "cross-family substitution verifier: expected adversarial substitute with distinct author provider to pass; "
                f"rc={adversarial_ok.returncode}\nstdout={adversarial_ok.stdout}\nstderr={adversarial_ok.stderr}"
            )

        bad_intent, bad_result = build_case(tmp_parent / "bad", bad_advisory_metadata=True)
        bad = run_verify(bad_intent, bad_result)
        if bad.returncode == 0 or "advisory_only=true requires advisory_reason" not in (bad.stdout + bad.stderr):
            failures.append(
                "advisory verifier: expected missing rationale/bad superseder to fail; "
                f"rc={bad.returncode}\nstdout={bad.stdout}\nstderr={bad.stderr}"
            )

        bad_hash_intent, bad_hash_result = build_case(
            tmp_parent / "bad-hash",
            corrupt_advisory_artifact_hash=True,
        )
        bad_hash = run_verify(bad_hash_intent, bad_hash_result)
        if bad_hash.returncode == 0 or "artifact_sha256 mismatch" not in (bad_hash.stdout + bad_hash.stderr):
            failures.append(
                "advisory verifier: expected artifact hash mismatch to remain hard-fail; "
                f"rc={bad_hash.returncode}\nstdout={bad_hash.stdout}\nstderr={bad_hash.stderr}"
            )

        bad_role_intent, bad_role_result = build_case(
            tmp_parent / "bad-role",
            corrupt_advisory_role=True,
        )
        bad_role = run_verify(bad_role_intent, bad_role_result)
        if bad_role.returncode == 0 or "result.role 'adversarial' != intent.role 'r10-attestor'" not in (
            bad_role.stdout + bad_role.stderr
        ):
            failures.append(
                "advisory verifier: expected role mismatch to remain hard-fail; "
                f"rc={bad_role.returncode}\nstdout={bad_role.stdout}\nstderr={bad_role.stderr}"
            )

        bad_artifact_role_intent, bad_artifact_role_result = build_case(
            tmp_parent / "bad-artifact-role",
            corrupt_artifact_role=True,
        )
        bad_artifact_role = run_verify(bad_artifact_role_intent, bad_artifact_role_result)
        if (
            bad_artifact_role.returncode == 0
            or "verdict frontmatter role='adversarial' != intent.role 'r10-attestor'"
            not in (bad_artifact_role.stdout + bad_artifact_role.stderr)
        ):
            failures.append(
                "advisory verifier: expected artifact frontmatter role mismatch to hard-fail; "
                f"rc={bad_artifact_role.returncode}\nstdout={bad_artifact_role.stdout}\n"
                f"stderr={bad_artifact_role.stderr}"
            )

        bad_frontmatter_intent, bad_frontmatter_result = build_case(
            tmp_parent / "bad-frontmatter",
            malformed_artifact_frontmatter=True,
        )
        bad_frontmatter = run_verify(bad_frontmatter_intent, bad_frontmatter_result)
        if (
            bad_frontmatter.returncode == 0
            or "malformed verdict frontmatter" not in (bad_frontmatter.stdout + bad_frontmatter.stderr)
        ):
            failures.append(
                "advisory verifier: expected malformed artifact frontmatter to hard-fail; "
                f"rc={bad_frontmatter.returncode}\nstdout={bad_frontmatter.stdout}\n"
                f"stderr={bad_frontmatter.stderr}"
            )

        leading_frontmatter_intent, leading_frontmatter_result = build_case(
            tmp_parent / "bad-leading-frontmatter",
            leading_malformed_artifact_frontmatter=True,
        )
        leading_frontmatter = run_verify(leading_frontmatter_intent, leading_frontmatter_result)
        if (
            leading_frontmatter.returncode == 0
            or "malformed verdict frontmatter"
            not in (leading_frontmatter.stdout + leading_frontmatter.stderr)
        ):
            failures.append(
                "advisory verifier: expected leading-whitespace malformed frontmatter to hard-fail; "
                f"rc={leading_frontmatter.returncode}\nstdout={leading_frontmatter.stdout}\n"
                f"stderr={leading_frontmatter.stderr}"
            )

        bad_superseder_intent, bad_superseder_result = build_case(
            tmp_parent / "bad-superseder-relation",
            corrupt_superseder_relation=True,
        )
        bad_superseder = run_verify(bad_superseder_intent, bad_superseder_result)
        if bad_superseder.returncode == 0 or "role='adversarial' != advisory role='r10-attestor'" not in (
            bad_superseder.stdout + bad_superseder.stderr
        ):
            failures.append(
                "advisory verifier: expected unrelated superseder role to hard-fail; "
                f"rc={bad_superseder.returncode}\nstdout={bad_superseder.stdout}\nstderr={bad_superseder.stderr}"
            )

        reused_paths_intent, reused_paths_result = build_case(
            tmp_parent / "bad-superseder-reused-paths",
            reuse_superseder_paths=True,
        )
        reused_paths = run_verify(reused_paths_intent, reused_paths_result)
        reused_output = reused_paths.stdout + reused_paths.stderr
        if reused_paths.returncode == 0 or "reuses advisory expected_artifact" not in reused_output:
            failures.append(
                "advisory verifier: expected superseder path reuse to hard-fail; "
                f"rc={reused_paths.returncode}\nstdout={reused_paths.stdout}\nstderr={reused_paths.stderr}"
            )

        alias_paths_intent, alias_paths_result = build_case(
            tmp_parent / "bad-superseder-alias-paths",
            alias_superseder_paths=True,
        )
        alias_paths = run_verify(alias_paths_intent, alias_paths_result)
        alias_output = alias_paths.stdout + alias_paths.stderr
        if alias_paths.returncode == 0 or "reuses advisory expected_artifact" not in alias_output:
            failures.append(
                "advisory verifier: expected lexical alias path reuse to hard-fail; "
                f"rc={alias_paths.returncode}\nstdout={alias_paths.stdout}\nstderr={alias_paths.stderr}"
            )

        bad_fallback_intent, bad_fallback_result = build_case(
            tmp_parent / "bad-fallback-provenance",
            corrupt_fallback_provenance=True,
        )
        bad_fallback = run_verify(bad_fallback_intent, bad_fallback_result)
        bad_fallback_output = bad_fallback.stdout + bad_fallback.stderr
        if (
            bad_fallback.returncode == 0
            or "fallback_candidate_chain" not in bad_fallback_output
            or "claude-3-opus-20240229" not in bad_fallback_output
        ):
            failures.append(
                "advisory verifier: expected cross-family fallback provenance to hard-fail; "
                f"rc={bad_fallback.returncode}\nstdout={bad_fallback.stdout}\nstderr={bad_fallback.stderr}"
            )

        empty_attempts_intent, empty_attempts_result = build_case(
            tmp_parent / "bad-empty-fallback-attempts",
            empty_fallback_attempts=True,
        )
        empty_attempts = run_verify(empty_attempts_intent, empty_attempts_result)
        if (
            empty_attempts.returncode == 0
            or "fallback_attempts must include exactly one primary attempt"
            not in (empty_attempts.stdout + empty_attempts.stderr)
        ):
            failures.append(
                "advisory verifier: expected empty fallback_attempts to hard-fail; "
                f"rc={empty_attempts.returncode}\nstdout={empty_attempts.stdout}\n"
                f"stderr={empty_attempts.stderr}"
            )

        bad_model_used_intent, bad_model_used_result = build_case(
            tmp_parent / "bad-model-used",
            corrupt_model_used=True,
        )
        bad_model_used = run_verify(bad_model_used_intent, bad_model_used_result)
        if (
            bad_model_used.returncode == 0
            or "model_used='gemini-2.5-pro' != resolved_model 'cli-default-unknown'"
            not in (bad_model_used.stdout + bad_model_used.stderr)
        ):
            failures.append(
                "advisory verifier: expected unbound model_used to hard-fail; "
                f"rc={bad_model_used.returncode}\nstdout={bad_model_used.stdout}\n"
                f"stderr={bad_model_used.stderr}"
            )

        bad_reason_intent, bad_reason_result = build_case(
            tmp_parent / "bad-fallback-reason",
            corrupt_fallback_reason=True,
        )
        bad_reason = run_verify(bad_reason_intent, bad_reason_result)
        if (
            bad_reason.returncode == 0
            or "cannot be used without fallback attempts"
            not in (bad_reason.stdout + bad_reason.stderr)
        ):
            failures.append(
                "advisory verifier: expected fallback_reason without fallback attempts to hard-fail; "
                f"rc={bad_reason.returncode}\nstdout={bad_reason.stdout}\n"
                f"stderr={bad_reason.stderr}"
            )

        bad_fallback_auth_intent, bad_fallback_auth_result = build_case(
            tmp_parent / "bad-fallback-authorization",
            unauthorized_fallback_success=True,
        )
        bad_fallback_auth = run_verify(bad_fallback_auth_intent, bad_fallback_auth_result)
        if (
            bad_fallback_auth.returncode == 0
            or "recorded fallback attempts require primary detected_429=true"
            not in (bad_fallback_auth.stdout + bad_fallback_auth.stderr)
        ):
            failures.append(
                "advisory verifier: expected fallback success without primary 429 evidence to hard-fail; "
                f"rc={bad_fallback_auth.returncode}\nstdout={bad_fallback_auth.stdout}\n"
                f"stderr={bad_fallback_auth.stderr}"
            )

        bad_fallback_trigger_intent, bad_fallback_trigger_result = build_case(
            tmp_parent / "bad-fallback-trigger",
            fallback_without_primary_failure=True,
        )
        bad_fallback_trigger = run_verify(bad_fallback_trigger_intent, bad_fallback_trigger_result)
        if (
            bad_fallback_trigger.returncode == 0
            or "recorded fallback attempts require primary failure or Gemini stdout_substantive=false evidence"
            not in (bad_fallback_trigger.stdout + bad_fallback_trigger.stderr)
        ):
            failures.append(
                "advisory verifier: expected fallback with clean primary attempt to hard-fail; "
                f"rc={bad_fallback_trigger.returncode}\nstdout={bad_fallback_trigger.stdout}\n"
                f"stderr={bad_fallback_trigger.stderr}"
            )

        bad_fallback_evidence_intent, bad_fallback_evidence_result = build_case(
            tmp_parent / "bad-fallback-429-evidence",
            fallback_without_429_evidence=True,
        )
        bad_fallback_evidence = run_verify(bad_fallback_evidence_intent, bad_fallback_evidence_result)
        if (
            bad_fallback_evidence.returncode == 0
            or "detected_429=true but stderr_tail_200 has no 429 evidence"
            not in (bad_fallback_evidence.stdout + bad_fallback_evidence.stderr)
        ):
            failures.append(
                "advisory verifier: expected fallback with no primary 429 stderr evidence to hard-fail; "
                f"rc={bad_fallback_evidence.returncode}\nstdout={bad_fallback_evidence.stdout}\n"
                f"stderr={bad_fallback_evidence.stderr}"
            )

        bad_fallback_order_intent, bad_fallback_order_result = build_case(
            tmp_parent / "bad-fallback-order",
            fallback_order_mismatch=True,
        )
        bad_fallback_order = run_verify(bad_fallback_order_intent, bad_fallback_order_result)
        if (
            bad_fallback_order.returncode == 0
            or "!= intent.fallback_models[0] 'gemini-3.5-flash'"
            not in (bad_fallback_order.stdout + bad_fallback_order.stderr)
        ):
            failures.append(
                "advisory verifier: expected fallback chain order mismatch to hard-fail; "
                f"rc={bad_fallback_order.returncode}\nstdout={bad_fallback_order.stdout}\n"
                f"stderr={bad_fallback_order.stderr}"
            )

        restricted_model_intent, restricted_model_result = build_case(
            tmp_parent / "restricted-denied-model",
            restricted_denied_model=True,
        )
        restricted_model = run_verify(restricted_model_intent, restricted_model_result)
        if (
            restricted_model.returncode == 0
            or "denied by model_restrictions"
            not in (restricted_model.stdout + restricted_model.stderr)
        ):
            failures.append(
                "advisory verifier: expected case-folded denied fallback model to hard-fail; "
                f"rc={restricted_model.returncode}\nstdout={restricted_model.stdout}\n"
                f"stderr={restricted_model.stderr}"
            )

        restricted_claude_intent, restricted_claude_result = build_case(
            tmp_parent / "restricted-claude-denied-model",
            restricted_claude_denied_model=True,
        )
        restricted_claude = run_verify(restricted_claude_intent, restricted_claude_result)
        if (
            restricted_claude.returncode == 0
            or "denied by model_restrictions"
            not in (restricted_claude.stdout + restricted_claude.stderr)
        ):
            failures.append(
                "advisory verifier: expected non-Gemini denied model to hard-fail; "
                f"rc={restricted_claude.returncode}\nstdout={restricted_claude.stdout}\n"
                f"stderr={restricted_claude.stderr}"
            )

        restricted_unknown_intent, restricted_unknown_result = build_case(
            tmp_parent / "restricted-unknown-default",
            restricted_unknown_default=True,
        )
        restricted_unknown = run_verify(restricted_unknown_intent, restricted_unknown_result)
        if (
            restricted_unknown.returncode == 0
            or "cli-default-unknown' cannot prove model_restrictions compliance"
            not in (restricted_unknown.stdout + restricted_unknown.stderr)
        ):
            failures.append(
                "advisory verifier: expected restricted cli-default-unknown to hard-fail; "
                f"rc={restricted_unknown.returncode}\nstdout={restricted_unknown.stdout}\n"
                f"stderr={restricted_unknown.stderr}"
            )

        mistyped_policy_intent, mistyped_policy_result = build_case(
            tmp_parent / "mistyped-restriction-family",
            mistyped_restriction_family=True,
        )
        mistyped_policy = run_verify(mistyped_policy_intent, mistyped_policy_result)
        if (
            mistyped_policy.returncode == 0
            or "model_restrictions contains family keys with no matching dispatch"
            not in (mistyped_policy.stdout + mistyped_policy.stderr)
        ):
            failures.append(
                "advisory verifier: expected mistyped model_restrictions family key to hard-fail; "
                f"rc={mistyped_policy.returncode}\nstdout={mistyped_policy.stdout}\n"
                f"stderr={mistyped_policy.stderr}"
            )

        mistyped_key_intent, mistyped_key_result = build_case(
            tmp_parent / "mistyped-restriction-key",
            mistyped_restriction_key=True,
        )
        mistyped_key = run_verify(mistyped_key_intent, mistyped_key_result)
        if (
            mistyped_key.returncode == 0
            or "unsupported key(s): denied_model"
            not in (mistyped_key.stdout + mistyped_key.stderr)
        ):
            failures.append(
                "advisory verifier: expected mistyped model_restrictions field to hard-fail; "
                f"rc={mistyped_key.returncode}\nstdout={mistyped_key.stdout}\n"
                f"stderr={mistyped_key.stderr}"
            )

        bad_fallback_substance_intent, bad_fallback_substance_result = build_case(
            tmp_parent / "bad-fallback-substance",
            fallback_success_non_substantive=True,
        )
        bad_fallback_substance = run_verify(bad_fallback_substance_intent, bad_fallback_substance_result)
        if (
            bad_fallback_substance.returncode == 0
            or "requires stdout_substantive=true"
            not in (bad_fallback_substance.stdout + bad_fallback_substance.stderr)
        ):
            failures.append(
                "advisory verifier: expected successful fallback with non-substantive stdout "
                "to hard-fail; "
                f"rc={bad_fallback_substance.returncode}\nstdout={bad_fallback_substance.stdout}\n"
                f"stderr={bad_fallback_substance.stderr}"
            )

        bad_fallback_attempt_evidence_intent, bad_fallback_attempt_evidence_result = build_case(
            tmp_parent / "bad-fallback-attempt-429-evidence",
            fallback_attempt_429_without_evidence=True,
        )
        bad_fallback_attempt_evidence = run_verify(
            bad_fallback_attempt_evidence_intent,
            bad_fallback_attempt_evidence_result,
        )
        if (
            bad_fallback_attempt_evidence.returncode == 0
            or "fallback attempt has detected_429=true but stderr_tail_200 has no 429 evidence"
            not in (bad_fallback_attempt_evidence.stdout + bad_fallback_attempt_evidence.stderr)
        ):
            failures.append(
                "advisory verifier: expected fallback-attempt 429 without persisted stderr evidence "
                "to hard-fail; "
                f"rc={bad_fallback_attempt_evidence.returncode}\n"
                f"stdout={bad_fallback_attempt_evidence.stdout}\n"
                f"stderr={bad_fallback_attempt_evidence.stderr}"
            )

        bad_fallback_count_intent, bad_fallback_count_result = build_case(
            tmp_parent / "bad-fallback-count",
            fallback_attempt_beyond_declared_chain=True,
        )
        bad_fallback_count = run_verify(bad_fallback_count_intent, bad_fallback_count_result)
        if (
            bad_fallback_count.returncode == 0
            or "fallback_attempts contains 2 fallback attempts but intent.fallback_models declares 1"
            not in (bad_fallback_count.stdout + bad_fallback_count.stderr)
        ):
            failures.append(
                "advisory verifier: expected fallback attempts beyond the declared chain "
                "to hard-fail; "
                f"rc={bad_fallback_count.returncode}\nstdout={bad_fallback_count.stdout}\n"
                f"stderr={bad_fallback_count.stderr}"
            )

        bad_primary_exit_intent, bad_primary_exit_result = build_case(
            tmp_parent / "bad-primary-exit",
            primary_exit_mismatch=True,
        )
        bad_primary_exit = run_verify(bad_primary_exit_intent, bad_primary_exit_result)
        if (
            bad_primary_exit.returncode == 0
            or "completed primary/no-fallback result has primary attempt exit_code=1"
            not in (bad_primary_exit.stdout + bad_primary_exit.stderr)
        ):
            failures.append(
                "advisory verifier: expected completed no-fallback result with failed primary exit "
                "to hard-fail; "
                f"rc={bad_primary_exit.returncode}\nstdout={bad_primary_exit.stdout}\n"
                f"stderr={bad_primary_exit.stderr}"
            )

        missing_class_intent, missing_class_result = build_case(
            tmp_parent / "bad-missing-recovered-classification",
            missing_recovered_classification=True,
        )
        missing_class = run_verify(missing_class_intent, missing_class_result)
        if (
            missing_class.returncode == 0
            or "must be 'recovered-internal-retry' for primary/no-fallback detected_429 result"
            not in (missing_class.stdout + missing_class.stderr)
        ):
            failures.append(
                "advisory verifier: expected detected primary 429 with classification none to hard-fail; "
                f"rc={missing_class.returncode}\nstdout={missing_class.stdout}\n"
                f"stderr={missing_class.stderr}"
            )

        false_class_intent, false_class_result = build_case(
            tmp_parent / "bad-false-recovered-classification",
            false_recovered_classification=True,
        )
        false_class = run_verify(false_class_intent, false_class_result)
        if (
            false_class.returncode == 0
            or "must be 'none' when primary detected_429=false and no fallback ran"
            not in (false_class.stdout + false_class.stderr)
        ):
            failures.append(
                "advisory verifier: expected recovered classification without primary 429 to hard-fail; "
                f"rc={false_class.returncode}\nstdout={false_class.stdout}\n"
                f"stderr={false_class.stderr}"
            )

        omitted_fallback_intent, omitted_fallback_result = build_case(
            tmp_parent / "bad-omitted-fallback-provenance",
            omit_fallback_provenance_fields=True,
        )
        omitted_fallback = run_verify(omitted_fallback_intent, omitted_fallback_result)
        omitted_fallback_output = omitted_fallback.stdout + omitted_fallback.stderr
        if (
            omitted_fallback.returncode == 0
            or "missing fallback_candidate_chain" not in omitted_fallback_output
            or "missing fallback_attempts" not in omitted_fallback_output
            or "missing fallback_reason" not in omitted_fallback_output
        ):
            failures.append(
                "advisory verifier: expected current Gemini result with omitted fallback provenance "
                "to hard-fail; "
                f"rc={omitted_fallback.returncode}\nstdout={omitted_fallback.stdout}\n"
                f"stderr={omitted_fallback.stderr}"
            )

        empty_completed_intent, empty_completed_result = build_case(
            tmp_parent / "bad-empty-completed-gemini",
            empty_completed_stdout=True,
        )
        empty_completed = run_verify(empty_completed_intent, empty_completed_result)
        empty_completed_output = empty_completed.stdout + empty_completed.stderr
        if (
            empty_completed.returncode == 0
            or "Gemini completed external-cli result raw stdout is empty or not verdict-shaped"
            not in empty_completed_output
        ):
            failures.append(
                "advisory verifier: expected empty completed Gemini stdout to hard-fail; "
                f"rc={empty_completed.returncode}\nstdout={empty_completed.stdout}\nstderr={empty_completed.stderr}"
            )

        bad_stdout_intent, bad_stdout_result = build_case(
            tmp_parent / "bad-stdout",
            corrupt_stdout_relation=True,
        )
        bad_stdout = run_verify(bad_stdout_intent, bad_stdout_result)
        if bad_stdout.returncode == 0 or "Gemini raw_stdout canonical mismatch" not in (
            bad_stdout.stdout + bad_stdout.stderr
        ):
            failures.append(
                "advisory verifier: expected Gemini artifact/raw stdout mismatch to hard-fail; "
                f"rc={bad_stdout.returncode}\nstdout={bad_stdout.stdout}\nstderr={bad_stdout.stderr}"
            )

        omitted_fields_intent, omitted_fields_result = build_case(
            tmp_parent / "bad-stdout-omitted-fields",
            corrupt_stdout_relation=True,
            omit_advisory_wrapper_fields=True,
        )
        omitted_fields = run_verify(omitted_fields_intent, omitted_fields_result)
        omitted_output = omitted_fields.stdout + omitted_fields.stderr
        if (
            omitted_fields.returncode == 0
            or "Gemini external-cli result missing 'artifact_source'" not in omitted_output
            or "Gemini raw_stdout canonical mismatch" not in omitted_output
        ):
            failures.append(
                "advisory verifier: expected current Gemini result with omitted wrapper fields "
                "and divergent artifact/raw stdout to hard-fail; "
                f"rc={omitted_fields.returncode}\nstdout={omitted_fields.stdout}\nstderr={omitted_fields.stderr}"
            )

        spoofed_legacy_intent, spoofed_legacy_result = build_case(
            tmp_parent / "bad-spoofed-legacy",
            corrupt_stdout_relation=True,
            omit_advisory_wrapper_fields=True,
            legacy_timestamp_spoof=True,
        )
        spoofed_legacy = run_verify(spoofed_legacy_intent, spoofed_legacy_result)
        spoofed_output = spoofed_legacy.stdout + spoofed_legacy.stderr
        if (
            spoofed_legacy.returncode == 0
            or "Gemini external-cli result missing 'artifact_source'" not in spoofed_output
            or "Gemini raw_stdout canonical mismatch" not in spoofed_output
        ):
            failures.append(
                "advisory verifier: expected spoofed legacy ended_at with omitted wrapper fields "
                "and divergent artifact/raw stdout to hard-fail; "
                f"rc={spoofed_legacy.returncode}\nstdout={spoofed_legacy.stdout}\nstderr={spoofed_legacy.stderr}"
            )
    finally:
        shutil.rmtree(tmp_parent, ignore_errors=True)

    if failures:
        print("Gemini wrapper maintenance fixture: FAIL", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    print("Gemini wrapper maintenance fixture: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
