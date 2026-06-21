#!/usr/bin/env python3
"""Optional live probe for S4a Neuralwatt + OpenCode advisory routing.

The probe is intentionally skipped unless the operator provides Neuralwatt
configuration through environment variables. It records no secrets and verifies
only the existing verdict/receipt shape.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
VERIFY = ROOT / "scripts" / "verify-family-dispatch.sh"
DEFAULT_MODEL = "Qwen/Qwen3-Coder-480B-A35B-Instruct"
FAILURE_CLASSES = {
    "missing-auth",
    "auth-401-403",
    "not-found-404",
    "rate-limit-429",
    "server-5xx",
    "timeout",
    "malformed-output",
}


def rel(path: Path) -> str:
    return str(Path(path).resolve().relative_to(ROOT))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_yaml(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def main() -> int:
    missing = [
        name
        for name in ("NEURALWATT_BASE_URL", "NEURALWATT_API_KEY")
        if not os.environ.get(name)
    ]
    if missing:
        print(
            "SKIP neuralwatt-opencode-live-probe: missing "
            + ", ".join(missing)
            + "; S4a runtime is configured but live Neuralwatt evidence is pending."
        )
        return 0

    if shutil.which("opencode") is None:
        print("FAIL neuralwatt-opencode-live-probe: opencode binary not found on PATH")
        return 1

    model_id = os.environ.get("NEURALWATT_MODEL_ID", DEFAULT_MODEL)
    model_ref = f"neuralwatt/{model_id}"

    with tempfile.TemporaryDirectory(prefix=".neuralwatt-opencode-live-", dir=ROOT / "examples") as td:
        tmp = Path(td)
        rb = tmp / "review-board"
        did = "s4a-neuralwatt-opencode-live-probe"
        prompt = rb / ".prompts" / f"{did}.md"
        artifact = rb / f"{did}.md"
        intent = rb / f"{did}-dispatch-intent.yaml"
        result = rb / f"{did}-dispatch-result.yaml"

        write_text(
            prompt,
            "Return only a minimal markdown review artifact with YAML frontmatter "
            "phase B.1, role peer, family qwen, deliverable_id "
            "s4a-neuralwatt-opencode-live-probe, status completed, then an H1, "
            "a '## Verdict' heading, and the single verdict word Approve. "
            "Do not include reasoning.\n",
        )
        write_yaml(
            intent,
            {
                "manifest_version": "1.13.0",
                "authoring_session_family": "codex",
                "meta_orchestrator_family": "codex",
                "deliverable_author_family": "codex",
                "artifact_root": rel(rb),
                "dispatches": [
                    {
                        "dispatch_id": did,
                        "family": "qwen",
                        "role": "peer",
                        "review_mode": "neuralwatt-opencode-live-probe",
                        "expected_provider": "qwen",
                        "expected_cli": "opencode",
                        "expected_model": model_id,
                        "expected_artifact": rel(artifact),
                        "evidence_cap": "static-inspection",
                        "dispatch_method": "external-cli",
                        "advisory_only": True,
                        "advisory_mode": "route",
                        "advisory_reason": "optional S4a Neuralwatt live response-shape probe",
                        "serving_provider": "neuralwatt",
                        "wire_protocol": "openai-compatible",
                        "evidence_trust_tier": "self-asserted-router",
                        "opencode_provider_id": "neuralwatt",
                        "opencode_model_ref": model_ref,
                        "opencode_base_url_env": "NEURALWATT_BASE_URL",
                        "opencode_api_key_env": "NEURALWATT_API_KEY",
                        "endpoint_origin_label": "neuralwatt",
                    }
                ],
            },
        )

        try:
            proc = subprocess.run(
                [
                    "bash",
                    str(DISPATCH),
                    "--family",
                    "qwen",
                    "--expected-cli",
                    "opencode",
                    "--lens",
                    "peer",
                    "--prompt-file",
                    rel(prompt),
                    "--model",
                    model_id,
                    "--dispatch-id",
                    did,
                    "--artifact-path",
                    rel(artifact),
                    "--intent-file",
                    rel(intent),
                    "--result-file",
                    rel(result),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=180,
            )
        except subprocess.TimeoutExpired:
            print("FAIL neuralwatt-opencode-live-probe: timeout")
            return 1
        if not result.exists():
            print(
                "FAIL neuralwatt-opencode-live-probe: dispatcher produced no result "
                f"(rc={proc.returncode})"
            )
            return 1

        data = yaml.safe_load(result.read_text(encoding="utf-8")) or {}
        rows = data.get("results") or []
        if len(rows) != 1:
            print(f"FAIL neuralwatt-opencode-live-probe: result count {len(rows)}")
            return 1
        row = rows[0]
        failure_class = row.get("opencode_dispatch_failure_class")
        if row.get("status") == "failed":
            if failure_class in FAILURE_CLASSES:
                print(f"FAIL neuralwatt-opencode-live-probe: classified provider/tool failure {failure_class}")
            else:
                print(
                    "FAIL neuralwatt-opencode-live-probe: failed result missing valid "
                    f"failure class ({failure_class!r})"
                )
            return 1
        if row.get("status") == "completed" and failure_class:
            print("FAIL neuralwatt-opencode-live-probe: completed result carried failure class")
            return 1

        verify = subprocess.run(
            [
                "bash",
                str(VERIFY),
                "--allow-pending",
                "--intent",
                str(intent),
                "--result",
                str(result),
                "--adopter-root",
                str(ROOT),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if verify.returncode != 0:
            print("FAIL neuralwatt-opencode-live-probe: verifier rejected live receipt")
            return 1

    print("PASS neuralwatt-opencode-live-probe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
