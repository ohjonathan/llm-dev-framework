#!/usr/bin/env python3
"""R30-B fixture — writes_files_non_interactively ↔ receipt cross-check.

Builds a real dispatch bundle (intent + result + artifacts with valid
hashes, test_mode: False) that verify-family-dispatch.sh --require-complete
accepts — mirroring provider-limited-exception-fixture.py — and varies only
the manifest's cli_capability_matrix and the receipt's artifact_source so
R30-B is the sole variable. Proves:

  * writes_files_non_interactively: false + artifact_source worker_file
    → FAIL under --require-complete (the contradiction R30-B catches);
  * false + a wrapper-capture artifact_source → pass;
  * true (or field absent → default true) + worker_file → pass;
  * no --manifest → no-op (back-compat: verify-all runs without it);
  * mode gating: the same contradiction is INFO (non-gating, exit 0)
    under --allow-pending;
  * unreadable --manifest → usage error (exit 1).

The gemini-via-agy clause of the consumer (_must_capture via _is_agy) is
deliberately NOT bundled here, and its coverage gap is acknowledged: for
the only family it applies to (gemini external-cli), the pre-existing
gemini block in verify-family-dispatch.sh is STRICTLY STRONGER — it already
requires artifact_source == "raw_stdout" exactly (R30-B's agy branch also
accepts "raw_transcript_promoted"), so the gemini block dominates every
gemini+agy outcome and the agy clause is redundant defense-in-depth (it
would only matter if that gemini block were ever relaxed). Building a
passing gemini+agy --require-complete bundle to exercise it in isolation is
not possible precisely because the gemini block fires first; this fixture
covers the non-gemini false-declared path, which is the consumer's
load-bearing case.

Self-asserting: exits 0 when all cases hold, 1 otherwise.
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
VERIFY_DISPATCH = BUNDLE / "scripts" / "verify-family-dispatch.sh"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return f"sha256:{h.hexdigest()}"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def dispatch_bundle(tmp: Path, artifact_source: str) -> tuple[Path, Path]:
    """Build a claude external-review bundle (passes --require-complete
    when artifact_source is a benign value), parameterized by the receipt
    artifact_source field."""
    reviews = tmp / "reviews"
    prompts = reviews / ".prompts"
    raw = reviews / ".raw"
    artifact = reviews / "fixture-claude-external-review.md"
    prompt = prompts / "fixture-claude-external-review.md"
    raw_output = raw / "fixture-claude-external-review.raw.txt"
    intent = reviews / "fixture-dispatch-intent.yaml"
    result = reviews / "fixture-dispatch-result.yaml"

    write(prompt, "Review the fixture. Write the verdict artifact.\n")
    write(raw_output, "Fixture claude review completed with static inspection.\n")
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

Static-inspection evidence only.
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
                "dispatch_id": "r30b-fixture-claude-external-review",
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
                "scope": "R30-B capability-receipt cross-check fixture.",
                "status": "pending",
            }
        ],
    }
    result_data = {
        "results": [
            {
                "dispatch_id": "r30b-fixture-claude-external-review",
                "family": "claude",
                "role": "external-review",
                "execution_provider": "claude",
                "execution_cli": "claude",
                "resolved_executable": "/usr/local/bin/claude",
                # basename must match the provider allowlist (ALLOW_RE);
                # host_audit is off so the path need not exist on disk.
                "resolved_executable_realpath": "/usr/local/bin/claude",
                "cli_version": "2.1.126 (Claude Code)",
                "provider_probe_hash": "sha256:" + "0" * 64,
                "model_id": "auto",
                "resolved_model": "opus",
                "model_probe_command": "claude --help",
                "model_candidate_list": ["opus", "sonnet"],
                "model_selection_rule": "claude-cli-alias-strongest",
                "model_selection_rule_version": "v1.3.0",
                "command_argv_redacted": [
                    "claude", "-p", "<prompt-body-redacted>", "--model", "opus",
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
                "artifact_source": artifact_source,
                "artifact_write_conflict": False,
                "artifact_prewrite_sha256": None,
            }
        ]
    }
    # artifact_source=None means OMIT the field entirely (it is an optional
    # receipt field) — exercises the omission-bypass guard.
    if artifact_source is None:
        del result_data["results"][0]["artifact_source"]
    write(intent, yaml.safe_dump(intent_data, sort_keys=False))
    write(result, yaml.safe_dump(result_data, sort_keys=False))
    return intent, result


def write_manifest(tmp: Path, name: str, claude_caps: dict | None) -> Path:
    matrix = {}
    if claude_caps is not None:
        matrix["claude"] = claude_caps
    m = {"manifest_version": "1.12.0", "cli_capability_matrix": matrix}
    p = tmp / f"{name}.yaml"
    p.write_text(yaml.safe_dump(m, sort_keys=False))
    return p


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)


def expect(label, proc, exit_code, failures, needle=None, anti_needle=None):
    ok = proc.returncode == exit_code
    out = (proc.stdout or "") + (proc.stderr or "")
    if needle is not None and needle not in out:
        ok = False
    if anti_needle is not None and anti_needle in out:
        ok = False
    if ok:
        print(f"  PASS {label}")
    else:
        print(
            f"  FAIL {label} (rc={proc.returncode} wanted {exit_code})\n"
            f"    out: {out[:400]}"
        )
        failures.append(label)


def main() -> int:
    failures: list[str] = []
    tmp = Path(tempfile.mkdtemp(prefix=".r30b-", dir=ROOT))
    try:
        # 1. false + worker_file, --require-complete → FAIL
        i, r = dispatch_bundle(tmp, "worker_file")
        mf = write_manifest(tmp, "false", {"writes_files_non_interactively": False})
        expect(
            "false + worker_file fails under --require-complete",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete",
                 "--intent", str(i), "--result", str(r), "--manifest", str(mf)]),
            1, failures, needle="R30-B capability",
        )

        # 1b. false + OMITTED artifact_source → FAIL (omission-bypass guard).
        # artifact_source is optional; gating the check on its presence would
        # let a non-interactive family evade by simply dropping the field.
        i, r = dispatch_bundle(tmp, None)
        expect(
            "false + omitted artifact_source fails (omission bypass closed)",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete",
                 "--intent", str(i), "--result", str(r), "--manifest", str(mf)]),
            1, failures, needle="omits artifact_source",
        )

        # 2. false + wrapper-capture artifact_source → pass
        i, r = dispatch_bundle(tmp, "raw_stdout")
        expect(
            "false + raw_stdout passes",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete",
                 "--intent", str(i), "--result", str(r), "--manifest", str(mf)]),
            0, failures,
        )

        # 3. true + worker_file → pass (no constraint)
        i, r = dispatch_bundle(tmp, "worker_file")
        mf_true = write_manifest(tmp, "true", {"writes_files_non_interactively": True})
        expect(
            "true + worker_file passes (no constraint)",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete",
                 "--intent", str(i), "--result", str(r), "--manifest", str(mf_true)]),
            0, failures, anti_needle="R30-B capability",
        )

        # 4. capability field absent (default true) + worker_file → pass
        mf_empty = write_manifest(tmp, "empty", {})
        expect(
            "absent writes field defaults true + worker_file passes",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete",
                 "--intent", str(i), "--result", str(r), "--manifest", str(mf_empty)]),
            0, failures, anti_needle="R30-B capability",
        )

        # 5. no --manifest → no-op (back-compat)
        expect(
            "no --manifest is a no-op",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete",
                 "--intent", str(i), "--result", str(r)]),
            0, failures, anti_needle="R30-B capability",
        )

        # 6. mode gating: false + worker_file under --allow-pending → INFO, exit 0
        i, r = dispatch_bundle(tmp, "worker_file")
        expect(
            "false + worker_file is non-gating INFO under --allow-pending",
            run(["bash", str(VERIFY_DISPATCH), "--allow-pending",
                 "--intent", str(i), "--result", str(r), "--manifest", str(mf)]),
            0, failures, needle="INFO r30b-capability",
        )

        # 7. unreadable --manifest → usage error (exit 1)
        expect(
            "unreadable --manifest is a usage error",
            run(["bash", str(VERIFY_DISPATCH), "--require-complete",
                 "--intent", str(i), "--result", str(r),
                 "--manifest", str(tmp / "nope.yaml")]),
            1, failures, needle="must be readable",
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if failures:
        print(f"\nr30-writes-noninteractive-fixture: FAIL ({len(failures)} case(s))")
        return 1
    print(
        "\nr30-writes-noninteractive-fixture: PASS — writes_files_non_"
        "interactively: false is cross-checked against receipt artifact_source "
        "(must be a wrapper capture); FAIL under --require-complete, INFO under "
        "--allow-pending; no --manifest is a no-op."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
