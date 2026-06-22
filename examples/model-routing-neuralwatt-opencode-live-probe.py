#!/usr/bin/env python3
"""Optional live probe for S4/S4a Neuralwatt + OpenCode advisory routing.

The probe is intentionally skipped unless the operator provides Neuralwatt
configuration through environment variables. It records no secrets and verifies
only the existing verdict/receipt shape.
"""

from __future__ import annotations

import os
import hashlib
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
DEFAULT_MODELS = {
    "glm": "glm-5.2",
    "qwen": "Qwen/Qwen3-Coder-480B-A35B-Instruct",
}
MODEL_ENV_BY_FAMILY = {
    "glm": "NEURALWATT_GLM_MODEL_ID",
    "qwen": "NEURALWATT_QWEN_MODEL_ID",
}
FAILURE_CLASSES = {
    "missing-auth",
    "auth-401-403",
    "not-found-404",
    "rate-limit-429",
    "server-5xx",
    "timeout",
    "malformed-output",
}
S6A_PROFILE_ID = "neuralwatt-opencode-glm-5-2-v1"
LIVE_PROBE_PRODUCER = "model-routing-neuralwatt-opencode-live-probe.py"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_yaml(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def select_probe_families() -> list[str] | None:
    """Families to probe this run. Default covers BOTH the S4 GLM dogfood
    target and the S4a Qwen target; pin one via NEURALWATT_PROBE_FAMILY."""
    pinned = os.environ.get("NEURALWATT_PROBE_FAMILY", "").strip().lower()
    if not pinned:
        return ["glm", "qwen"]
    if pinned not in DEFAULT_MODELS:
        print(
            "FAIL neuralwatt-opencode-live-probe: NEURALWATT_PROBE_FAMILY must be "
            f"one of {sorted(DEFAULT_MODELS)}, got {pinned!r}"
        )
        return None
    return [pinned]


def model_id_for(family: str) -> str:
    return (
        os.environ.get(MODEL_ENV_BY_FAMILY[family])
        or os.environ.get("NEURALWATT_MODEL_ID")
        or DEFAULT_MODELS[family]
    )


def run_probe(family: str, model_id: str) -> int:
    """Run one live GLM/Qwen Neuralwatt/OpenCode dispatch. Returns 0 on a
    clean completed+verified receipt (including an F38-promoted sibling
    file), 1 on any classified failure or rejection.

    Uses an EXTERNAL adopter root (outside the framework checkout) so that
    when the real OpenCode CLI writes its verdict to a sibling file under
    --dir, F38 promotes a short adopter-relative path — matching a real
    adopter layout and avoiding framework-root pollution."""
    model_ref = f"neuralwatt/{model_id}"
    s6a_attested = family == "glm" and model_id == "glm-5.2"
    with tempfile.TemporaryDirectory(prefix="nw-opencode-live-") as td:
        adopter = Path(td)
        rb = adopter / "review-board"
        did = f"s4-{family}-live"
        prompt = rb / ".prompts" / f"{did}.md"
        artifact = rb / f"{did}.md"
        intent = rb / f"{did}-dispatch-intent.yaml"
        result = rb / f"{did}-dispatch-result.yaml"

        def arel(p: Path) -> str:
            return str(p.resolve().relative_to(adopter.resolve()))

        # Bind the OUTPUT LOCATION: OpenCode is agentic and, given an unbound
        # prompt, may write the artifact to its own temp scratch dir (outside
        # the adopter root), which is correctly refused. Tell it the exact
        # artifact path under --dir (the relative path also equals the
        # --artifact-path the dispatcher passes, so a compliant write lands at
        # the expected path -> worker_file). Relative (not absolute) keeps the
        # prompt free of the random temp-dir path that would trip redaction.
        write_text(
            prompt,
            "You are reviewing code. Write the COMPLETE review artifact — and "
            f"nothing else — to the file '{arel(artifact)}' relative to the "
            "project working directory (the --dir you were given). Do not create "
            "any other files. Do not write to any temporary, scratch, or system "
            "directory. The file must contain exactly: YAML frontmatter with "
            f"phase: B.1, role: peer, family: {family}, deliverable_id: {did}, "
            "status: completed; then an H1 heading; then a '## Verdict' heading; "
            "then the single word Approve. Do not include reasoning. Do not print "
            "the artifact to stdout.\n",
        )
        dispatch = {
            "dispatch_id": did,
            "family": family,
            "role": "peer",
            "review_mode": "neuralwatt-opencode-live-probe",
            "expected_provider": family,
            "expected_cli": "opencode",
            "expected_model": model_id,
            "expected_artifact": arel(artifact),
            "evidence_cap": "static-inspection",
            "dispatch_method": "external-cli",
            "serving_provider": "neuralwatt",
            "wire_protocol": "openai-compatible",
            "opencode_provider_id": "neuralwatt",
            "opencode_model_ref": model_ref,
            "opencode_base_url_env": "NEURALWATT_BASE_URL",
            "opencode_api_key_env": "NEURALWATT_API_KEY",
            "endpoint_origin_label": "neuralwatt",
        }
        if s6a_attested:
            dispatch.update(
                {
                    "evidence_trust_tier": "attested-third-party",
                    "route_attestation_profile_id": S6A_PROFILE_ID,
                }
            )
        else:
            dispatch.update(
                {
                    "advisory_only": True,
                    "advisory_mode": "route",
                    "advisory_reason": f"optional S4 {family.upper()} Neuralwatt live response-shape probe",
                    "evidence_trust_tier": "self-asserted-router",
                }
            )
        write_yaml(
            intent,
            {
                "manifest_version": "1.13.0",
                "authoring_session_family": "codex",
                "meta_orchestrator_family": "codex",
                "deliverable_author_family": "codex",
                "artifact_root": "review-board",
                "dispatches": [dispatch],
            },
        )

        try:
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
                    arel(prompt),
                    "--model",
                    model_id,
                    "--dispatch-id",
                    did,
                    "--artifact-path",
                    arel(artifact),
                    "--intent-file",
                    arel(intent),
                    "--result-file",
                    arel(result),
                    "--adopter-root",
                    str(adopter),
                ],
                cwd=adopter,
                capture_output=True,
                text=True,
                timeout=180,
            )
        except subprocess.TimeoutExpired:
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: timeout")
            return 1
        if not result.exists():
            print(
                f"FAIL neuralwatt-opencode-live-probe[{family}]: dispatcher produced no result "
                f"(rc={proc.returncode})"
            )
            return 1

        data = yaml.safe_load(result.read_text(encoding="utf-8")) or {}
        rows = data.get("results") or []
        if len(rows) != 1:
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: result count {len(rows)}")
            return 1
        row = rows[0]
        failure_class = row.get("opencode_dispatch_failure_class")
        if row.get("status") == "failed":
            if failure_class in FAILURE_CLASSES:
                print(f"FAIL neuralwatt-opencode-live-probe[{family}]: classified provider/tool failure {failure_class}")
            else:
                print(
                    f"FAIL neuralwatt-opencode-live-probe[{family}]: failed result missing valid "
                    f"failure class ({failure_class!r})"
                )
            return 1
        if row.get("status") == "completed" and failure_class:
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: completed result carried failure class")
            return 1
        if s6a_attested:
            sidecar = rb / ".route-attestation" / f"{did}.live-probe.yaml"
            artifact_source = row.get("artifact_source") or "worker_file"
            sidecar_payload = {
                "schema_version": 1,
                "producer": LIVE_PROBE_PRODUCER,
                "status": "passed",
                "profile_id": S6A_PROFILE_ID,
                "family": row.get("family"),
                "model_id": row.get("model_id") or model_id,
                "artifact_source": artifact_source,
                "captured_at": row.get("ended_at"),
                "prompt_sha256": row.get("prompt_sha256"),
                "artifact_sha256": row.get("artifact_sha256"),
            }
            write_yaml(sidecar, sidecar_payload)
            sidecar_hash = sha256_file(sidecar)
            row["route_attestation_profile_id"] = S6A_PROFILE_ID
            row["route_attestation_evidence"] = {
                "live_probe": {
                    **sidecar_payload,
                    "evidence_artifact_path": arel(sidecar),
                    "evidence_artifact_sha256": sidecar_hash,
                }
            }
            write_yaml(result, data)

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
                str(adopter),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if verify.returncode != 0:
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: verifier rejected live receipt")
            print(verify.stdout[-800:])
            return 1
        promoted = row.get("artifact_source")
        note = " (F38 promoted)" if promoted == "opencode_written_file_promoted" else f" ({promoted})"
        if s6a_attested:
            note += " + S6a sidecar"
        print(f"  PASS neuralwatt-opencode-live-probe[{family}] {model_id}{note}")
    return 0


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
            + "; S4/S4a runtime is configured but live Neuralwatt evidence is pending."
        )
        return 0

    if shutil.which("opencode") is None:
        print("FAIL neuralwatt-opencode-live-probe: opencode binary not found on PATH")
        return 1

    families = select_probe_families()
    if families is None:
        return 1

    for family in families:
        rc = run_probe(family, model_id_for(family))
        if rc != 0:
            return rc

    print("PASS neuralwatt-opencode-live-probe (" + ", ".join(families) + ")")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
