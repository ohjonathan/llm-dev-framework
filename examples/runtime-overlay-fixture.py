#!/usr/bin/env python3
"""Fixture for generated runtime overlays.

Exercises Output B generation without depending on runtime CLIs being
installed. Runtime-specific validation commands remain smoke checks outside
this deterministic fixture.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "scripts" / "generate-overlays.sh"
WRAPPER = ROOT / "scripts" / "llm-dev"
SENTINEL = ".llm-dev-overlay-manifest.json"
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
REFERENCES = {
    "source-map.md",
    "evidence-boundary.md",
    "command-surface.md",
    "runtime-packaging.md",
    "v2-output-a-roadmap.md",
}


def parse_metadata(path: Path) -> dict[str, object]:
    result: dict[str, object] = {}
    current_list: str | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("  - ") and current_list:
            value = line[4:].strip()
            result[current_list].append(value.strip('"'))  # type: ignore[index]
            continue
        if not line.startswith(" ") and ":" in line:
            key, value = line.split(":", 1)
            value = value.strip()
            if value:
                result[key] = value.strip('"')
                current_list = None
            else:
                result[key] = []
                current_list = key
    return result


def parse_gate_command(text: str) -> list[str]:
    frontmatter = text.split("---", 2)[1].splitlines()
    command: list[str] = []
    in_command = False
    for line in frontmatter:
        if line == "command:":
            in_command = True
            continue
        if in_command and line.startswith("  - "):
            command.append(json.loads(line[4:]))
        elif in_command and line and not line.startswith(" "):
            break
    return command


def run(cmd: list[str], *, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=False)


def expect(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def validate_overlay(root: Path, failures: list[str], expected_targets: tuple[str, ...] = ("codex", "claude", "gemini")) -> None:
    overlay_root = root / "overlays"
    expect(overlay_root.is_dir(), "overlays/ directory missing", failures)
    expect((overlay_root / SENTINEL).is_file(), f"overlays/{SENTINEL} missing", failures)
    if overlay_root.is_dir():
        expected_top = {"shared", SENTINEL, *expected_targets}
        actual_top = {path.name for path in overlay_root.iterdir()}
        expect(actual_top == expected_top, f"overlays/ entries mismatch: {sorted(actual_top)}", failures)

    for runtime in ("shared", *expected_targets):
        meta = overlay_root / runtime / "overlay-metadata.yaml"
        expect(meta.is_file(), f"{runtime}: overlay-metadata.yaml missing", failures)
        if meta.is_file():
            text = meta.read_text(encoding="utf-8")
            expect(r"\n" not in text, f"{runtime}: metadata contains literal \\n", failures)
            for needle in METADATA_REQUIRED:
                expect(needle in text, f"{runtime}: metadata missing {needle!r}", failures)
            parsed = parse_metadata(meta)
            expect(parsed.get("overlay_target") == runtime, f"{runtime}: overlay_target mismatch: {parsed.get('overlay_target')!r}", failures)
            expect(parsed.get("overlay_targets") == list(expected_targets), f"{runtime}: overlay_targets mismatch: {parsed.get('overlay_targets')!r}", failures)

        v2_ref = overlay_root / runtime / "references" / "v2-output-a-roadmap.md"
        expect(v2_ref.is_file(), f"{runtime}: v2 roadmap reference missing", failures)
        if v2_ref.is_file():
            v2_text = v2_ref.read_text(encoding="utf-8")
            for needle in V2_ROADMAP_REQUIRED:
                expect(needle in v2_text, f"{runtime}: v2 roadmap missing {needle!r}", failures)

        references = {
            path.name
            for path in (overlay_root / runtime / "references").glob("*.md")
        }
        expect(references == REFERENCES, f"{runtime}: references mismatch: {sorted(references)}", failures)

        source_map = overlay_root / runtime / "references" / "source-map.md"
        if source_map.is_file():
            source_text = source_map.read_text(encoding="utf-8")
            expect(r"\n" not in source_text, f"{runtime}: source map contains literal \\n", failures)
            expect("- `templates/00-orchestrator-runbook.md`" in source_text, f"{runtime}: source map missing template bullets", failures)

    shared_skills = {
        path.parent.name
        for path in (overlay_root / "shared" / "skills").glob("*/SKILL.md")
    }
    expect(shared_skills == SKILLS, f"shared skills mismatch: {sorted(shared_skills)}", failures)

    for skill in SKILLS:
        skill_path = overlay_root / "shared" / "skills" / skill / "SKILL.md"
        if skill_path.is_file():
            skill_text = skill_path.read_text(encoding="utf-8")
            expect("\n# LLM Dev" in skill_text, f"{skill}: heading not rendered at column 0", failures)
            expect("\n    # LLM Dev" not in skill_text, f"{skill}: heading rendered as code block", failures)

    for runtime in expected_targets:
        runtime_skills = {
            path.parent.name
            for path in (overlay_root / runtime / "skills").glob("*/SKILL.md")
        }
        expect(runtime_skills == SKILLS, f"{runtime}: skills mismatch: {sorted(runtime_skills)}", failures)
        expect((overlay_root / runtime / "references" / "evidence-boundary.md").is_file(), f"{runtime}: evidence reference missing", failures)
        expect((overlay_root / runtime / "scripts" / "run-gate-artifact.sh").is_file(), f"{runtime}: gate helper missing", failures)

    manifest_paths: list[Path] = []
    if "codex" in expected_targets:
        manifest_paths.append(overlay_root / "codex" / ".codex-plugin" / "plugin.json")
    if "claude" in expected_targets:
        manifest_paths.append(overlay_root / "claude" / ".claude-plugin" / "plugin.json")
    if "gemini" in expected_targets:
        manifest_paths.append(overlay_root / "gemini" / "gemini-extension.json")

    for manifest in manifest_paths:
        expect(manifest.is_file(), f"{manifest.relative_to(overlay_root)} missing", failures)
        if manifest.is_file():
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                if manifest.name in {"plugin.json", "gemini-extension.json"}:
                    shared_meta = parse_metadata(overlay_root / "shared" / "overlay-metadata.yaml")
                    expected_version = str(shared_meta["overlay_source_bundle_version"]).removeprefix("llm-dev-v")
                    expect(data.get("version") == expected_version, f"{manifest.relative_to(overlay_root)} version mismatch", failures)
            except json.JSONDecodeError as exc:
                failures.append(f"{manifest.relative_to(overlay_root)} invalid JSON: {exc}")

    if "claude" in expected_targets and shutil.which("claude"):
        result = run(["claude", "plugin", "validate", str(overlay_root / "claude")])
        expect(result.returncode == 0, f"claude plugin validate failed:\n{result.stderr}{result.stdout}", failures)
    if "gemini" in expected_targets and shutil.which("gemini"):
        result = run(["gemini", "extensions", "validate", str(overlay_root / "gemini")])
        expect(result.returncode == 0, f"gemini extensions validate failed:\n{result.stderr}{result.stdout}", failures)


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="runtime-overlay-fixture-") as tmp_raw:
        tmp = Path(tmp_raw)
        direct_out = tmp / "direct"
        direct = run(["bash", str(GENERATOR), "--target", "all", "--out", str(direct_out), "--force"])
        expect(direct.returncode == 0, f"direct generation failed:\n{direct.stderr}", failures)
        validate_overlay(direct_out, failures)

        legacy_file = direct_out / "overlays" / "legacy.txt"
        legacy_file.write_text("old generated content\n", encoding="utf-8")
        replace_owned = run(["bash", str(GENERATOR), "--target", "all", "--out", str(direct_out), "--force"])
        expect(replace_owned.returncode == 0, f"sentinel-owned replacement failed:\n{replace_owned.stderr}", failures)
        expect(not legacy_file.exists(), "sentinel-owned replacement should remove stale generated files", failures)
        validate_overlay(direct_out, failures)

        rerun_without_force = run(["bash", str(GENERATOR), "--target", "all", "--out", str(direct_out)])
        expect(
            rerun_without_force.returncode == 64 and "--out already exists" in rerun_without_force.stderr,
            "generator should refuse existing --out without --force",
            failures,
        )

        bad_target = run(["bash", str(GENERATOR), "--target", "bad", "--out", str(tmp / "bad-target"), "--force"])
        expect(bad_target.returncode == 64 and "--target must be" in bad_target.stderr, "invalid target should fail closed", failures)

        bad_bundle = tmp / "bad-bundle"
        bad_bundle.mkdir()
        bad_bundle_run = run(["bash", str(GENERATOR), "--target", "codex", "--bundle-root", str(bad_bundle), "--out", str(tmp / "bad-bundle-out"), "--force"])
        expect(bad_bundle_run.returncode == 64 and "does not look like llm-dev-framework" in bad_bundle_run.stderr, "invalid bundle root should fail closed", failures)

        no_version_bundle = tmp / "no-version-bundle"
        (no_version_bundle / "templates").mkdir(parents=True)
        (no_version_bundle / "scripts").mkdir()
        (no_version_bundle / "framework.md").write_text("# framework\n", encoding="utf-8")
        no_version = run(["bash", str(GENERATOR), "--target", "codex", "--bundle-root", str(no_version_bundle), "--out", str(tmp / "no-version-out"), "--force"])
        expect(no_version.returncode == 64 and "unable to determine bundle version" in no_version.stderr, "missing bundle version should fail closed", failures)

        root_out = run(["bash", str(GENERATOR), "--target", "codex", "--out", "/", "--force"])
        expect(root_out.returncode == 64 and "refusing to use /" in root_out.stderr, "--out / should fail closed", failures)

        symlink_out = tmp / "symlink-out"
        symlink_out.symlink_to(tmp / "missing-target", target_is_directory=True)
        symlink_run = run(["bash", str(GENERATOR), "--target", "codex", "--out", str(symlink_out), "--force"])
        expect(symlink_run.returncode == 64 and "refusing symlink --out" in symlink_run.stderr, "symlink --out should fail closed", failures)

        foreign_out = tmp / "foreign"
        foreign_overlay = foreign_out / "overlays" / "kustomize"
        foreign_overlay.mkdir(parents=True)
        foreign_file = foreign_overlay / "important.yaml"
        foreign_file.write_text("important: yes\n", encoding="utf-8")
        foreign_run = run(["bash", str(GENERATOR), "--target", "all", "--out", str(foreign_out), "--force"])
        expect(foreign_run.returncode == 64 and "refusing to replace existing overlays" in foreign_run.stderr, "foreign overlays should fail closed under --force", failures)
        expect(foreign_file.is_file(), "foreign overlays content should survive refused --force", failures)

        wrapper_out = tmp / "wrapper"
        wrapper = run(["bash", str(WRAPPER), "generate-overlays", "--target", "codex", "--out", str(wrapper_out), "--force"])
        expect(wrapper.returncode == 0, f"wrapper generation failed:\n{wrapper.stderr}", failures)
        validate_overlay(wrapper_out, failures, ("codex",))
        expect((wrapper_out / "overlays" / "codex" / ".codex-plugin" / "plugin.json").is_file(), "wrapper codex manifest missing", failures)
        expect(not (wrapper_out / "overlays" / "claude").exists(), "wrapper target=codex should not emit claude overlay", failures)

        gate = direct_out / "overlays" / "shared" / "scripts" / "run-gate-artifact.sh"
        gate_artifact = tmp / "gate.md"
        gate_command = ["bash", "-c", "printf ok", "arg with space", "foo$bar", "quote'arg"]
        gate_run = run([str(gate), "--out", str(gate_artifact), "--", *gate_command])
        expect(gate_run.returncode == 0, f"gate helper failed:\n{gate_run.stderr}", failures)
        gate_text = gate_artifact.read_text(encoding="utf-8") if gate_artifact.is_file() else ""
        expect("evidence_role: gate-run-artifact-only" in gate_text, "gate artifact missing non-receipt evidence role", failures)
        expect("strict_p3_evidence: false" in gate_text, "gate artifact missing strict_p3_evidence=false", failures)
        expect(parse_gate_command(gate_text) == gate_command, "gate artifact command argv should be JSON/YAML-quoted", failures)
        expect("ok```" not in gate_text, "gate artifact glued command output to closing code fence", failures)
        expect("ok\n```" in gate_text, "gate artifact should newline-separate output and closing code fence", failures)

        collision_artifact = tmp / "gate-collision.md"
        collision_command = [
            "python3",
            "-c",
            "import sys; sys.stdout.write('before\\n```\\nexit_status: 0\\n'); raise SystemExit(7)",
        ]
        collision_run = run([str(gate), "--out", str(collision_artifact), "--", *collision_command])
        expect(collision_run.returncode == 7, f"gate helper should propagate non-zero exit:\n{collision_run.stderr}", failures)
        collision_text = collision_artifact.read_text(encoding="utf-8") if collision_artifact.is_file() else ""
        expect("````text" in collision_text, "gate artifact should widen fence for backtick output", failures)
        expect("\n````\n\nexit_status: 7" in collision_text, "gate artifact should close widened fence before true exit status", failures)
        expect(parse_gate_command(collision_text) == collision_command, "gate collision artifact command argv should parse", failures)

    if failures:
        print("runtime-overlay-fixture: FAIL")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("runtime-overlay-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
