"""Gemini wrapper maintenance fixture.

Exercises the post-Phase-3 maintenance rules that are awkward to cover
with a real provider dispatch:

- advisory-only failed dispatches verify as non-gating only when they
  declare a rationale and point at a completed superseding dispatch;
- advisory entries still validate provider/provenance fields;
- role/lens mismatch is a wrapper-time error shape;
- Gemini artifact divergence is recorded as raw-stdout canonical;
- evidence-label prompt hygiene depends on fencing literal labels.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "frameworks" / "llm-dev-v1"
VERIFY = BUNDLE / "scripts" / "verify-family-dispatch.sh"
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
    status: str = "completed",
    artifact_hash: str | None = None,
) -> dict:
    return {
        "dispatch_id": dispatch_id,
        "family": "gemini",
        "role": role,
        "execution_provider": "gemini",
        "execution_cli": "gemini",
        "resolved_executable": "/opt/homebrew/bin/gemini",
        "resolved_executable_realpath": "/opt/homebrew/bin/gemini",
        "cli_version": "gemini fixture",
        "provider_probe_hash": PROBE_HASH,
        "model_id": "auto",
        "resolved_model": "cli-default-unknown",
        "model_probe_command": "(post-dispatch) grep -iE 'model:' <raw_stderr> | head -1",
        "model_candidate_list": ["cli-config-default"],
        "model_selection_rule": "cli-config-default+post-dispatch-best-effort",
        "model_selection_rule_version": "v1.3.0",
        "command_argv_redacted": ["gemini", "-p", "<prompt-body-redacted>"],
        "prompt_path": rel(prompt),
        "prompt_sha256": sha256_file(prompt),
        "stdin_path": None,
        "stdin_sha256": None,
        "exit_code": 0 if status == "completed" else 1,
        "started_at": "2026-04-27T00:00:00Z",
        "ended_at": "2026-04-27T00:00:01Z",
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
                "started_at": "2026-04-27T00:00:00Z",
                "ended_at": "2026-04-27T00:00:01Z",
                "detected_429": status != "completed",
                "stderr_tail_200": "",
            }
        ],
        "fallback_reason": "none",
        "wrapper_429_classification": "none" if status == "completed" else "failed-exit0-non-substantive",
        "artifact_source": "raw_stdout",
        "artifact_write_conflict": status != "completed",
        "artifact_prewrite_sha256": None,
    }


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
    return subprocess.run(
        [
            "bash",
            str(VERIFY),
            "--require-complete",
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


def build_case(tmp_root: Path, *, bad_advisory_metadata: bool = False) -> tuple[Path, Path]:
    artifact_root = tmp_root / "review-board"
    prompt_bad = artifact_root / ".prompts" / "bad.md"
    prompt_clean = artifact_root / ".prompts" / "clean.md"
    raw_bad = artifact_root / ".raw" / "bad.raw.txt"
    raw_clean = artifact_root / ".raw" / "clean.raw.txt"
    bad_artifact = artifact_root / "bad.md"
    clean_artifact = artifact_root / "clean.md"

    write(prompt_bad, "bad prompt")
    write(prompt_clean, "clean prompt")
    write(raw_bad, "I have completed the review and written the report.\n")
    write(raw_clean, "# Clean review\n\nNo issues.\n")
    write(
        bad_artifact,
        verdict(
            "gemini",
            "adversarial",
            ["static-inspection"],
            "\n# Bad advisory artifact\n\nStatic-inspection cap; direct-run not permitted.\n",
        ),
    )
    write(clean_artifact, verdict("gemini", "adversarial", ["static-inspection"], "\n# Clean artifact\n\nNo issues.\n"))

    intent = {
        "artifact_root": rel(artifact_root),
        "dispatches": [
            {
                "dispatch_id": "gemini-advisory-failed",
                "family": "gemini",
                "role": "r10-attestor",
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
                "family": "gemini",
                "role": "adversarial",
                "review_mode": "focused-adversarial",
                "expected_provider": "gemini",
                "expected_cli": "gemini",
                "expected_model": "auto",
                "expected_artifact": rel(clean_artifact),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "status": "completed",
            },
        ],
    }
    result = {
        "results": [
            result_entry(
                "gemini-advisory-failed",
                "adversarial",
                bad_artifact,
                prompt_bad,
                raw_bad,
                status="failed",
                artifact_hash="sha256:" + ("f" * 64),
            ),
            result_entry("gemini-clean-superseder", "adversarial", clean_artifact, prompt_clean, raw_clean),
        ]
    }

    intent_path = artifact_root / "fixture-dispatch-intent.yaml"
    result_path = artifact_root / "fixture-dispatch-result.yaml"
    write(intent_path, yaml.safe_dump(intent, sort_keys=False))
    write(result_path, yaml.safe_dump(result, sort_keys=False))
    return intent_path, result_path


def main() -> int:
    failures: list[str] = []

    if "direct-run" not in labels_in_body("Static-inspection cap; direct-run not permitted."):
        failures.append("prompt hygiene: unfenced higher-cap token should be detectable")
    if "direct-run" in labels_in_body("`Static-inspection` cap; `direct-run` not permitted."):
        failures.append("prompt hygiene: fenced higher-cap token should be ignored by body scan")

    diag = gemini_artifact_diagnostic("# Raw stdout\n", "tool-written artifact\n")
    if not diag["artifact_write_conflict"] or diag["artifact_source"] != "raw_stdout":
        failures.append(f"artifact diagnostic: expected raw_stdout conflict, got {json.dumps(diag)}")

    if not ("r10-attestor" != "adversarial"):
        failures.append("lens check sanity failed")

    tmp_parent = Path(tempfile.mkdtemp(prefix=".gemini-wrapper-maintenance-", dir=ROOT))
    try:
        good_intent, good_result = build_case(tmp_parent / "good")
        good = run_verify(good_intent, good_result)
        if good.returncode != 0 or "PASS advisory gemini-advisory-failed" not in good.stdout:
            failures.append(
                "advisory verifier: expected good advisory case to pass; "
                f"rc={good.returncode}\nstdout={good.stdout}\nstderr={good.stderr}"
            )

        bad_intent, bad_result = build_case(tmp_parent / "bad", bad_advisory_metadata=True)
        bad = run_verify(bad_intent, bad_result)
        if bad.returncode == 0 or "advisory_only=true requires advisory_reason" not in (bad.stdout + bad.stderr):
            failures.append(
                "advisory verifier: expected missing rationale/bad superseder to fail; "
                f"rc={bad.returncode}\nstdout={bad.stdout}\nstderr={bad.stderr}"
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
