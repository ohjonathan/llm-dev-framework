#!/usr/bin/env python3
"""Fixture for generated runtime overlays.

Exercises Output B generation without depending on runtime CLIs being
installed. Runtime-specific validation commands remain smoke checks outside
this deterministic fixture.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "scripts" / "generate-overlays.sh"
WRAPPER = ROOT / "scripts" / "llm-dev"
SKILLS = {
    "llm-dev-orchestrator",
    "llm-dev-dispatch",
    "llm-dev-review-board",
    "llm-dev-verifier",
    "llm-dev-adopter",
}
METADATA_REQUIRED = {
    "evidence_role: none",
    "strict_p3_evidence: false",
    "rendered_prompts_required_for_evidence: true",
    "hook_output_policy: gate-run-artifact-only",
}
V2_ROADMAP_REQUIRED = {
    "scripts/llm-dev run <manifest>",
    "scripts/llm-dev exec ...",
    "not implemented by this overlay generator",
    "evidence_role: none",
    "provider/family separation",
    "cannot silently",
    "staging sweepers",
    "re-adjudication replay",
    "Spec-diff targeted",
}


def run(cmd: list[str], *, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=False)


def expect(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def validate_overlay(root: Path, failures: list[str]) -> None:
    overlay_root = root / "overlays"
    expect(overlay_root.is_dir(), "overlays/ directory missing", failures)

    for runtime in ("shared", "codex", "claude", "gemini"):
        meta = overlay_root / runtime / "overlay-metadata.yaml"
        expect(meta.is_file(), f"{runtime}: overlay-metadata.yaml missing", failures)
        if meta.is_file():
            text = meta.read_text(encoding="utf-8")
            for needle in METADATA_REQUIRED:
                expect(needle in text, f"{runtime}: metadata missing {needle!r}", failures)

        v2_ref = overlay_root / runtime / "references" / "v2-output-a-roadmap.md"
        expect(v2_ref.is_file(), f"{runtime}: v2 roadmap reference missing", failures)
        if v2_ref.is_file():
            v2_text = v2_ref.read_text(encoding="utf-8")
            for needle in V2_ROADMAP_REQUIRED:
                expect(needle in v2_text, f"{runtime}: v2 roadmap missing {needle!r}", failures)

    shared_skills = {
        path.parent.name
        for path in (overlay_root / "shared" / "skills").glob("*/SKILL.md")
    }
    expect(shared_skills == SKILLS, f"shared skills mismatch: {sorted(shared_skills)}", failures)

    for runtime in ("codex", "claude", "gemini"):
        runtime_skills = {
            path.parent.name
            for path in (overlay_root / runtime / "skills").glob("*/SKILL.md")
        }
        expect(runtime_skills == SKILLS, f"{runtime}: skills mismatch: {sorted(runtime_skills)}", failures)
        expect((overlay_root / runtime / "references" / "evidence-boundary.md").is_file(), f"{runtime}: evidence reference missing", failures)
        expect((overlay_root / runtime / "scripts" / "run-gate-artifact.sh").is_file(), f"{runtime}: gate helper missing", failures)

    for manifest in (
        overlay_root / "codex" / ".codex-plugin" / "plugin.json",
        overlay_root / "claude" / ".claude-plugin" / "plugin.json",
        overlay_root / "gemini" / "gemini-extension.json",
    ):
        expect(manifest.is_file(), f"{manifest.relative_to(overlay_root)} missing", failures)
        if manifest.is_file():
            try:
                json.loads(manifest.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                failures.append(f"{manifest.relative_to(overlay_root)} invalid JSON: {exc}")


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="runtime-overlay-fixture-") as tmp_raw:
        tmp = Path(tmp_raw)
        direct_out = tmp / "direct"
        direct = run(["bash", str(GENERATOR), "--target", "all", "--out", str(direct_out), "--force"])
        expect(direct.returncode == 0, f"direct generation failed:\n{direct.stderr}", failures)
        validate_overlay(direct_out, failures)

        rerun_without_force = run(["bash", str(GENERATOR), "--target", "all", "--out", str(direct_out)])
        expect(
            rerun_without_force.returncode == 64 and "--out already exists" in rerun_without_force.stderr,
            "generator should refuse existing --out without --force",
            failures,
        )

        wrapper_out = tmp / "wrapper"
        wrapper = run(["bash", str(WRAPPER), "generate-overlays", "--target", "codex", "--out", str(wrapper_out), "--force"])
        expect(wrapper.returncode == 0, f"wrapper generation failed:\n{wrapper.stderr}", failures)
        expect((wrapper_out / "overlays" / "codex" / ".codex-plugin" / "plugin.json").is_file(), "wrapper codex manifest missing", failures)
        expect(not (wrapper_out / "overlays" / "claude").exists(), "wrapper target=codex should not emit claude overlay", failures)

        gate = direct_out / "overlays" / "shared" / "scripts" / "run-gate-artifact.sh"
        gate_artifact = tmp / "gate.md"
        gate_run = run([str(gate), "--out", str(gate_artifact), "--", "bash", "-c", "printf ok"])
        expect(gate_run.returncode == 0, f"gate helper failed:\n{gate_run.stderr}", failures)
        gate_text = gate_artifact.read_text(encoding="utf-8") if gate_artifact.is_file() else ""
        expect("evidence_role: gate-run-artifact-only" in gate_text, "gate artifact missing non-receipt evidence role", failures)
        expect("strict_p3_evidence: false" in gate_text, "gate artifact missing strict_p3_evidence=false", failures)
        expect("ok```" not in gate_text, "gate artifact glued command output to closing code fence", failures)
        expect("ok\n```" in gate_text, "gate artifact should newline-separate output and closing code fence", failures)

    if failures:
        print("runtime-overlay-fixture: FAIL")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("runtime-overlay-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
