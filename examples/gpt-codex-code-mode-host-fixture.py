#!/usr/bin/env python3
"""Regression fixture for GPT-via-Codex code-mode-host isolation.

Runs fixture-only GPT dispatches against synthetic ``codex`` binaries.  The
stubs record argv and write verdict-shaped final-message artifacts; no
external model is contacted.  The assertions bind both sides of the contract:

* a CLI that advertises ``code_mode_host`` receives the disable flag before
  the normal execution flags; and
* a CLI whose feature list omits that feature receives no unsupported flag
  and records the corresponding redacted argv.

This keeps the asynchronous code-mode host from racing GPT's
``--output-last-message`` artifact path without claiming support on older
Codex CLIs that predate that host.
"""

from __future__ import annotations

import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


def find_bundle_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "dispatch-family-review.sh").is_file():
            return parent
    raise RuntimeError("could not locate llm-dev framework bundle")


BUNDLE = find_bundle_root()
DISPATCH = BUNDLE / "scripts" / "dispatch-family-review.sh"


def write(path: Path, text: str, *, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if executable:
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def make_adopter(root: Path) -> Path:
    adopter = root / "adopter"
    (adopter / ".llm-dev").mkdir(parents=True)
    (adopter / ".llm-dev" / "config.yaml").write_text(
        "framework_ref: fixture\n", encoding="utf-8"
    )
    (adopter / ".llm-dev" / "framework").symlink_to(BUNDLE)
    (adopter / "review-board").mkdir()
    return adopter


def run_case(root: Path, *, mode: str, expect_disable: bool) -> str | None:
    adopter = make_adopter(root / mode)
    prompt = adopter / "review-board" / "prompt.md"
    prompt.write_text("Fixture-only GPT review prompt.\n", encoding="utf-8")

    dispatch_id = "gpt-codex-code-mode-host-fixture-B.1-peer"
    artifact_rel = "review-board/gpt-codex-code-mode-host-fixture-B.1-peer.md"
    intent_path = (
        adopter
        / "review-board"
        / "gpt-codex-code-mode-host-fixture-dispatch-intent.yaml"
    )
    result_path = (
        adopter
        / "review-board"
        / "gpt-codex-code-mode-host-fixture-dispatch-result.yaml"
    )
    argv_capture = root / f"codex-{mode}-argv.txt"
    intent = {
        "artifact_root": "review-board",
        "authoring_session_family": "gpt",
        "dispatches": [
            {
                "dispatch_id": dispatch_id,
                "family": "gpt",
                "role": "peer",
                "review_mode": "fixture",
                "expected_provider": "openai",
                "expected_cli": "codex",
                "expected_model": "gpt-5.6-terra",
                "expected_artifact": artifact_rel,
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "status": "pending",
            }
        ],
    }
    intent_path.write_text(yaml.safe_dump(intent, sort_keys=False), encoding="utf-8")

    cli = adopter / "bin" / "codex"
    write(
        cli,
        """#!/usr/bin/env bash
set -eu
if [[ "${1:-}" == "--version" ]]; then
  printf '%s\\n' 'codex fixture 0.0.0'
  exit 0
fi
if [[ "${1:-}" == "features" && "${2:-}" == "list" ]]; then
  case "${GPT_CODE_MODE_HOST_FEATURE_MODE:?}" in
    available)
      printf '%s\\n' 'code_mode_host stable true'
      ;;
    absent)
      printf '%s\\n' 'code_mode under-development false'
      ;;
    *)
      printf '%s\\n' 'unknown fixture feature mode' >&2
      exit 64
      ;;
  esac
  exit 0
fi
printf '%s\\n' "$@" > "${GPT_CODE_MODE_HOST_ARGV_CAPTURE:?}"
artifact=""
while [[ "$#" -gt 0 ]]; do
  case "$1" in
    --output-last-message)
      artifact="${2:?missing artifact argument}"
      shift 2
      ;;
    *)
      shift
      ;;
  esac
done
[[ -n "$artifact" ]] || { echo 'missing --output-last-message' >&2; exit 64; }
mkdir -p "$(dirname "$artifact")"
printf '%s\\n' \\
  '---' \\
  'id: gpt-codex-code-mode-host-fixture-B.1-peer' \\
  'deliverable_id: gpt-codex-code-mode-host-fixture' \\
  'phase: B.1' \\
  'role: peer' \\
  'family: gpt' \\
  'status: completed' \\
  'evidence_labels_used: [static-inspection]' \\
  '---' \\
  '' \\
  '# GPT code-mode-host fixture' \\
  '' \\
  '## Summary' \\
  'Synthetic test-mode dispatch completed.' \\
  '' \\
  '## Verdict' \\
  'Approve' \\
  '' \\
  '## Findings' \\
  'No findings.' > "$artifact"
""",
        executable=True,
    )

    command = [
        "bash",
        str(DISPATCH),
        "--adopter-root",
        str(adopter),
        "--artifact-root",
        "review-board",
        "--family",
        "gpt",
        "--expected-cli",
        "codex",
        "--orchestrator-family",
        "gpt",
        "--lens",
        "peer",
        "--prompt-file",
        str(prompt),
        "--model",
        "gpt-5.6-terra",
        "--dispatch-id",
        dispatch_id,
        "--artifact-path",
        artifact_rel,
        "--intent-file",
        str(intent_path),
        "--result-file",
        str(result_path),
        "--cli-binary",
        str(cli),
        "--test-mode",
    ]
    env = os.environ.copy()
    env["GPT_CODE_MODE_HOST_ARGV_CAPTURE"] = str(argv_capture)
    env["GPT_CODE_MODE_HOST_FEATURE_MODE"] = mode
    completed = subprocess.run(
        command,
        cwd=adopter,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        return (
            f"{mode}: synthetic GPT dispatch did not complete\n"
            f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
        )

    argv = argv_capture.read_text(encoding="utf-8").splitlines()
    expected_prefix = ["exec"]
    if expect_disable:
        expected_prefix += ["--disable", "code_mode_host"]
    expected_prefix += [
        "--dangerously-bypass-approvals-and-sandbox",
        "--sandbox",
        "workspace-write",
        "--skip-git-repo-check",
        "--output-last-message",
        str((adopter / artifact_rel).resolve()),
        "--model",
        "gpt-5.6-terra",
    ]
    if argv[: len(expected_prefix)] != expected_prefix:
        return (
            f"{mode}: GPT Codex argv did not preserve the capability-conditioned "
            f"code-mode-host contract\nexpected prefix: {expected_prefix!r}\n"
            f"actual argv: {argv!r}"
        )
    if argv[len(expected_prefix) :] != ["Fixture-only GPT review prompt."]:
        return f"{mode}: unexpected positional prompt argv: {argv!r}"

    result_doc = yaml.safe_load(result_path.read_text(encoding="utf-8")) or {}
    entries = result_doc.get("results") or []
    if len(entries) != 1:
        return f"{mode}: expected one dispatch result, got {entries!r}"
    entry = entries[0]
    expected_redacted = ["codex", "exec"]
    if expect_disable:
        expected_redacted += ["--disable", "code_mode_host"]
    expected_redacted += [
        "--dangerously-bypass-approvals-and-sandbox",
        "--sandbox",
        "workspace-write",
        "--skip-git-repo-check",
        "--output-last-message",
        "<artifact-path>",
        "--model",
        "gpt-5.6-terra",
        "<prompt-body-redacted>",
    ]
    if entry.get("command_argv_redacted") != expected_redacted:
        return (
            f"{mode}: redacted argv lost the capability-conditioned contract\n"
            f"expected: {expected_redacted!r}\n"
            f"actual: {entry.get('command_argv_redacted')!r}"
        )
    if entry.get("status") != "completed" or entry.get("test_mode") is not True:
        return f"{mode}: unexpected result status: {entry!r}"
    return None


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="gpt-codex-code-mode-host-") as raw_tmp:
        tmp = Path(raw_tmp)
        failures = [
            failure
            for mode, expect_disable in (
                ("available", True),
                ("absent", False),
            )
            if (failure := run_case(tmp, mode=mode, expect_disable=expect_disable))
        ]

    if failures:
        print("FAIL: " + "\n\n".join(failures), file=sys.stderr)
        return 1

    print(
        "PASS: GPT-via-Codex disables code_mode_host only when advertised "
        "and records the exact capability-conditioned argv."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
