#!/usr/bin/env python3
"""Fixture for audit-only failed dispatch rows in the default sweep.

Some historical review boards preserve failed provider/tool attempts as audit
evidence. The default repo sweep may tolerate only the exact dispatch IDs the
intent marks as audit-only, and only in allow-pending mode. Strict completion
verification must still fail.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)


def write_bundle(tmp: Path, *, listed: bool) -> tuple[Path, Path]:
    intent = tmp / "intent.yaml"
    result = tmp / "result.yaml"
    audit_list = (
        "  audit_only_failed_dispatches:\n"
        "  - audit-failed-D.2-gemini-alignment\n"
        if listed
        else ""
    )
    intent.write_text(
        "manifest_version: \"2.0.0\"\n"
        "authoring_session_family: codex\n"
        "review_board_classification:\n"
        "  strict_p3_certified: false\n"
        "  merge_authority: recommendation_only\n"
        f"{audit_list}"
        "dispatches:\n"
        "- dispatch_id: audit-failed-D.2-gemini-alignment\n"
        "  family: gemini\n"
        "  role: alignment\n"
        "  expected_provider: gemini\n"
        "  expected_cli: agy\n"
        "  expected_model: auto\n"
        "  expected_artifact: review-board/audit-failed-D.2-gemini-alignment.md\n"
        "  prompt_path: review-board/.prompts/audit-failed-D.2-gemini-alignment.prompt.md\n"
        "  evidence_cap: static-inspection\n"
        "  dispatch_method: external-cli\n"
        "  status: pending\n",
        encoding="utf-8",
    )
    result.write_text(
        "results:\n"
        "- dispatch_id: audit-failed-D.2-gemini-alignment\n"
        "  family: gemini\n"
        "  actual_executed_family: gemini\n"
        "  role: alignment\n"
        "  execution_provider: gemini\n"
        "  execution_cli: agy\n"
        "  status: failed\n"
        "  exit_code: 1\n"
        "  prompt_path: review-board/.prompts/audit-failed-D.2-gemini-alignment.prompt.md\n"
        "  prompt_sha256: sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n"
        "  raw_output_path: review-board/.raw/audit-failed-D.2-gemini-alignment.raw.txt\n"
        "  raw_output_hash: sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\n"
        "  artifact_path: review-board/audit-failed-D.2-gemini-alignment.md\n"
        "  artifact_sha256: sha256:missing\n"
        "  dispatch_method: external-cli\n",
        encoding="utf-8",
    )
    return intent, result


def run_case(intent: Path, result: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "bash",
            "scripts/verify-family-dispatch.sh",
            *extra,
            "--intent",
            str(intent),
            "--result",
            str(result),
            "--adopter-root",
            str(ROOT),
        ],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def main() -> int:
    print("::: verify-family-dispatch-audit-failure-fixture :::")
    failures: list[str] = []

    def check(label: str, cond: bool) -> None:
        print(f"  {'PASS' if cond else 'FAIL'} {label}")
        if not cond:
            failures.append(label)

    with tempfile.TemporaryDirectory() as td:
        intent, result = write_bundle(Path(td), listed=True)
        proc = run_case(intent, result, "--allow-pending")
        check("listed audit-only failure passes default allow-pending sweep", proc.returncode == 0)
        check("listed audit-only failure is reported as audit-only", "INFO audit-only failed" in (proc.stdout + proc.stderr))

        strict = run_case(intent, result, "--require-complete")
        check("listed audit-only failure still fails require-complete", strict.returncode != 0)
        check("require-complete reports result-status failure", "result.status=failed" in (strict.stdout + strict.stderr))

    with tempfile.TemporaryDirectory() as td:
        intent, result = write_bundle(Path(td), listed=False)
        proc = run_case(intent, result, "--allow-pending")
        check("unlisted failed result still fails allow-pending", proc.returncode != 0)
        check("unlisted failure reports result-status failure", "result.status=failed" in (proc.stdout + proc.stderr))

    if failures:
        print("FAIL verify-family-dispatch-audit-failure-fixture:", ", ".join(failures))
        return 1
    print("PASS verify-family-dispatch-audit-failure-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
