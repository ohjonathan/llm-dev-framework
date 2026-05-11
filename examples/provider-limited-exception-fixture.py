#!/usr/bin/env python3
"""Regression fixture for provider-limited-review-exception.

Creates a temporary in-repo dispatch bundle and lifecycle retro, then
asserts that verify-lifecycle-claim.sh --allow-warn only succeeds when
the named exception is present, caveated, and backed by a completed
wrapper bundle that verify-family-dispatch.sh --require-complete accepts.
"""

from __future__ import annotations

import hashlib
import os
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
VERIFY_LIFECYCLE = BUNDLE / "scripts" / "verify-lifecycle-claim.sh"
VERIFY_DISPATCH = BUNDLE / "scripts" / "verify-family-dispatch.sh"
D6_FIXTURE = BUNDLE / "examples" / "d6-gate-fixture.md"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return f"sha256:{h.hexdigest()}"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def run(args: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def require_exit(label: str, result: subprocess.CompletedProcess[str], expected: int) -> None:
    if result.returncode == expected:
        print(f"  PASS {label} (exit={result.returncode})")
        return
    print(f"  FAIL {label}: expected exit {expected}, got {result.returncode}", file=sys.stderr)
    if result.stdout:
        print(result.stdout, file=sys.stderr)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    raise SystemExit(1)


def lifecycle_retro(tmp: Path, *, include_exception: bool, bad_non_p3: bool = False) -> Path:
    backing = tmp / "backing"
    spec = backing / "spec.md"
    b3 = backing / "B3-canonical.md"
    d3 = backing / "D3-canonical.md"
    d5 = backing / "D5-verifier.md"
    peer = backing / "B1-claude-peer.md"

    write(
        spec,
        """---
id: fixture-spec
phase: A
role: spec-author
family: codex
status: completed
---

# Fixture Spec
""",
    )
    write(
        b3,
        """---
id: fixture-b3
phase: B.3
role: meta-consolidator
family: codex
status: completed
---

# Fixture B3
""",
    )
    write(
        d3,
        """---
id: fixture-d3
phase: D.3
role: meta-consolidator
family: codex
status: completed
---

# Fixture D3
""",
    )
    write(
        d5,
        """---
id: fixture-d5
phase: D.5
role: verifier
family: codex
status: completed
---

# Fixture D5
""",
    )
    write(
        peer,
        """---
id: fixture-b1-claude-peer
phase: B.1
role: peer
family: claude
status: completed
evidence_labels_used:
  - static-inspection
---

# Fixture B1 Peer

static-inspection only.
""",
    )

    exception_block = ""
    if include_exception:
        exception_block = f"""
p3_exception:
  name: provider-limited-review-exception
  certification: warning-only
  authorization_ref: fixture-user-authorization-provider-limited-review-exception
  strict_p3_gap: Only one non-author engineering family is available, so strict P3 role/provider cardinality is not satisfied.
  caveat_text: Strict P3 is not certified; provider-limited-review-exception is warning-only and must not be represented as full framework certification.
  required_dispatch_bundles:
    - phase: B.1
      intent_path: {tmp / "reviews" / "fixture-dispatch-intent.yaml"}
      result_path: {tmp / "reviews" / "fixture-dispatch-result.yaml"}
"""

    d6_path = (tmp / "missing-d6.md") if bad_non_p3 else D6_FIXTURE
    retro = tmp / ("retro-bad-non-p3.md" if bad_non_p3 else "retro.md")
    write(
        retro,
        f"""---
id: provider-limited-exception-fixture-retro
role: retrospective
family: codex
status: completed
---

# Provider-Limited Exception Fixture Retro

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
user_facing: false
author_family: codex
phase_a_spec_path: {spec}
phase_b_canonical_verdict_path: {b3}
phase_b_family_verdicts:
  - {peer}
phase_b_product_verdict_paths: []
phase_d2_product_verdict_path: "n/a (user_facing: false)"
phase_d3_canonical_verdict_path: {d3}
phase_d5_verifier_output_path: {d5}
phase_d6_final_approval_path: {d6_path}
{exception_block}```
""",
    )
    return retro


def dispatch_bundle(tmp: Path) -> tuple[Path, Path]:
    reviews = tmp / "reviews"
    prompts = reviews / ".prompts"
    raw = reviews / ".raw"
    artifact = reviews / "fixture-claude-external-review.md"
    prompt = prompts / "fixture-claude-external-review.md"
    raw_output = raw / "fixture-claude-external-review.raw.txt"
    intent = reviews / "fixture-dispatch-intent.yaml"
    result = reviews / "fixture-dispatch-result.yaml"

    write(
        prompt,
        "Review the fixture lifecycle exception. Write the verdict artifact.\n",
    )
    write(raw_output, "Fixture Claude review completed with substantive static inspection.\n")
    write(
        artifact,
        """---
id: fixture-claude-external-review
phase: B.1
role: external-review
family: claude
status: completed
evidence_labels_used:
  - static-inspection
---

# Fixture Claude External Review

The fixture supplies static-inspection provider evidence for the named
exception verifier. No higher evidence class is claimed.
""",
    )

    rel_root = reviews.relative_to(ROOT)
    rel_artifact = artifact.relative_to(ROOT)
    rel_prompt = prompt.relative_to(ROOT)
    rel_raw = raw_output.relative_to(ROOT)
    intent_data = {
        "authoring_session_family": "codex",
        "artifact_root": str(rel_root),
        "dispatches": [
            {
                "dispatch_id": "provider-limited-fixture-claude-external-review",
                "family": "claude",
                "role": "external-review",
                "review_mode": "phase-b-spec-review",
                "expected_provider": "claude",
                "expected_cli": "claude",
                "expected_model": "auto",
                "expected_artifact": str(rel_artifact),
                "prompt_path": str(rel_prompt),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "scope": "Provider-limited exception fixture bundle.",
                "status": "pending",
            }
        ],
    }
    result_data = {
        "results": [
            {
                "dispatch_id": "provider-limited-fixture-claude-external-review",
                "family": "claude",
                "role": "external-review",
                "execution_provider": "claude",
                "execution_cli": "claude",
                "resolved_executable": "/Users/jonathanoh/.local/bin/claude",
                "resolved_executable_realpath": "/Users/jonathanoh/.local/share/claude/versions/2.1.126",
                "cli_version": "2.1.126 (Claude Code)",
                "provider_probe_hash": "sha256:" + "0" * 64,
                "model_id": "auto",
                "resolved_model": "opus",
                "model_probe_command": "claude --help",
                "model_candidate_list": ["opus", "sonnet"],
                "model_selection_rule": "claude-cli-alias-strongest",
                "model_selection_rule_version": "v1.3.0",
                "command_argv_redacted": [
                    "claude",
                    "--permission-mode",
                    "bypassPermissions",
                    "--add-dir",
                    ".",
                    "-p",
                    "<prompt-body-redacted>",
                    "--model",
                    "opus",
                ],
                "prompt_path": str(rel_prompt),
                "prompt_sha256": sha256_file(prompt),
                "stdin_path": None,
                "stdin_sha256": None,
                "exit_code": 0,
                "started_at": "2026-05-02T00:00:00Z",
                "ended_at": "2026-05-02T00:00:01Z",
                "raw_output_path": str(rel_raw),
                "raw_output_hash": sha256_file(raw_output),
                "evidence_cap": "static-inspection",
                "evidence_labels_used": ["static-inspection"],
                "evidence_cap_violations": 0,
                "artifact_path": str(rel_artifact),
                "artifact_sha256": sha256_file(artifact),
                "status": "completed",
                "dispatch_method": "external-cli",
                "test_mode": False,
                "primary_model_requested": "opus",
                "model_used": "opus",
                "fallback_candidate_chain": [],
                "fallback_attempts": [
                    {
                        "attempt": 1,
                        "mode": "primary",
                        "model_requested": "opus",
                        "exit_code": 0,
                        "started_at": "2026-05-02T00:00:00Z",
                        "ended_at": "2026-05-02T00:00:01Z",
                        "detected_429": False,
                        "stderr_tail_200": "",
                        "stdout_substantive": True,
                    }
                ],
                "fallback_reason": "none",
                "wrapper_429_classification": "none",
                "artifact_source": "worker_file",
                "artifact_write_conflict": False,
                "artifact_prewrite_sha256": None,
            }
        ]
    }
    write(intent, yaml.safe_dump(intent_data, sort_keys=False))
    write(result, yaml.safe_dump(result_data, sort_keys=False))
    return intent, result


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix=".provider-limited-exception-", dir=ROOT))
    try:
        intent, result = dispatch_bundle(tmp)
        require_exit(
            "dispatch-bundle-require-complete",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete", "--intent", str(intent), "--result", str(result)]),
            0,
        )

        retro = lifecycle_retro(tmp, include_exception=True)
        require_exit(
            "strict-without-allow-warn-fails",
            run(["bash", str(VERIFY_LIFECYCLE), "--retro", str(retro)]),
            1,
        )
        require_exit(
            "named-exception-with-allow-warn-passes",
            run(["bash", str(VERIFY_LIFECYCLE), "--allow-warn", "--retro", str(retro)]),
            0,
        )

        no_exception = lifecycle_retro(tmp, include_exception=False)
        require_exit(
            "allow-warn-without-exception-fails",
            run(["bash", str(VERIFY_LIFECYCLE), "--allow-warn", "--retro", str(no_exception)]),
            1,
        )

        bad_non_p3 = lifecycle_retro(tmp, include_exception=True, bad_non_p3=True)
        require_exit(
            "allow-warn-with-non-p3-defect-fails",
            run(["bash", str(VERIFY_LIFECYCLE), "--allow-warn", "--retro", str(bad_non_p3)]),
            1,
        )
    finally:
        if os.environ.get("KEEP_PROVIDER_LIMITED_FIXTURE") != "1":
            shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
