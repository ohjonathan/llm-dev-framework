#!/usr/bin/env python3
"""Post-cutoff legacy Gemini advisory fixture.

The fixture stubs all worker CLIs on PATH so cli-probe and llm-dev
doctor warning behavior is deterministic and does not touch real
Gemini or AGY credentials.
"""

from __future__ import annotations

import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root, run_expect


BUNDLE = bundle_root(__file__)
PROBE = BUNDLE / "scripts" / "cli-probe.sh"
LLM_DEV = BUNDLE / "scripts" / "llm-dev"
FIXTURES = BUNDLE / "examples" / "post-cutoff-legacy-gemini-warning-fixtures"
TOKEN = "post-cutoff-legacy-gemini-warning"


def write_executable(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def install_cli_stubs(bin_dir: Path, include_agy: bool = True) -> None:
    write_executable(
        bin_dir / "claude",
        """#!/bin/bash
case "$1" in
  --version) echo "2.1.181 (Claude Code)" ;;
  --help) echo "claude --permission-mode --add-dir" ;;
  *) echo "claude fixture" ;;
esac
""",
    )
    write_executable(
        bin_dir / "codex",
        """#!/bin/bash
case "$1" in
  --version) echo "codex 0.130.0" ;;
  --help|help) echo "codex exec --sandbox --dangerously-bypass-approvals-and-sandbox" ;;
  *) echo "codex fixture" ;;
esac
""",
    )
    write_executable(
        bin_dir / "gemini",
        """#!/bin/bash
case "$1" in
  --version) echo "gemini 0.44.0" ;;
  --help) echo "gemini -p" ;;
  *) echo "gemini fixture" ;;
esac
""",
    )
    if include_agy:
        write_executable(
            bin_dir / "agy",
            """#!/bin/bash
case "$1" in
  --version)
    echo "1.0.9"
    ;;
  --help)
    echo "agy --sandbox --print --print-timeout"
    ;;
  auth)
    if [[ "$2" == "status" ]]; then
      echo "authenticated fixture"
      exit 0
    fi
    echo "unknown auth subcommand" >&2
    exit 2
    ;;
  *)
    echo "agy fixture"
    ;;
esac
""",
        )
    write_executable(bin_dir / "check-jsonschema", "#!/bin/bash\nexit 0\n")
    os.symlink(sys.executable, bin_dir / "python3")


def fixture_env(bin_dir: Path, **extra: str) -> dict[str, str]:
    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}:/bin:/usr/bin:/usr/sbin:/sbin"
    env.update(extra)
    return env


def run_probe(bin_dir: Path, failures: list[str], label: str, expect_rc: int, *args: str, **env: str):
    cmd = ["/bin/bash", str(PROBE), *args]
    return run_expect(cmd, expect_rc, label, failures, cwd=BUNDLE, env=fixture_env(bin_dir, **env))


def assert_contains(proc, needle: str, label: str, failures: list[str]) -> None:
    haystack = proc.stdout + proc.stderr
    if needle in haystack:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label} (missing {needle!r})")
        failures.append(label)


def assert_not_contains(proc, needle: str, label: str, failures: list[str]) -> None:
    haystack = proc.stdout + proc.stderr
    if needle not in haystack:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label} (unexpected {needle!r})")
        failures.append(label)


def warning_lines(proc) -> list[str]:
    return [line for line in (proc.stdout + proc.stderr).splitlines() if TOKEN in line]


def assert_warning_avoids_family_agy(proc, label: str, failures: list[str]) -> None:
    lines = warning_lines(proc)
    if lines and all("family: agy" not in line for line in lines):
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label} (warning lines={lines!r})")
        failures.append(label)


def main() -> int:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="llm-dev-cutoff-fixture-") as td:
        tmp = Path(td)
        healthy_bin = tmp / "healthy-bin"
        missing_agy_bin = tmp / "missing-agy-bin"
        healthy_bin.mkdir()
        missing_agy_bin.mkdir()
        install_cli_stubs(healthy_bin, include_agy=True)
        install_cli_stubs(missing_agy_bin, include_agy=False)

        clean_intent = FIXTURES / "clean-intent.yaml"
        legacy_intent = FIXTURES / "legacy-expected-cli-intent.yaml"
        fallback_intent = FIXTURES / "fallback-allowed-intent.yaml"
        clean_manifest = FIXTURES / "clean-manifest.yaml"
        invalid_intent = FIXTURES / "invalid-intent.yaml"

        proc = run_probe(
            healthy_bin,
            failures,
            "pre-cutoff legacy intent does not warn",
            0,
            "--intent",
            str(legacy_intent),
            LLM_DEV_PROBE_DATE="2026-06-17",
        )
        assert_not_contains(proc, TOKEN, "pre-cutoff warning absent", failures)

        proc = run_probe(
            missing_agy_bin,
            failures,
            "post-cutoff host warning with Gemini present and AGY missing",
            0,
            "--intent",
            str(clean_intent),
            LLM_DEV_PROBE_DATE="2026-06-18",
        )
        assert_contains(proc, "triggers=host-gemini-without-healthy-agy", "host trigger present", failures)

        proc = run_probe(
            healthy_bin,
            failures,
            "post-cutoff expected_cli gemini warns with healthy AGY",
            0,
            "--intent",
            str(legacy_intent),
            LLM_DEV_PROBE_DATE="2026-06-18",
        )
        assert_contains(proc, "intent-expected-cli-gemini", "expected_cli trigger present", failures)
        assert_warning_avoids_family_agy(proc, "warning does not imply family agy", failures)

        output_path = tmp / "tokens.local.md"
        proc = run_probe(
            healthy_bin,
            failures,
            "post-cutoff warning stays out of --output stanza",
            0,
            "--output",
            str(output_path),
            "--intent",
            str(legacy_intent),
            LLM_DEV_PROBE_DATE="2026-06-18",
        )
        assert_contains(proc, "intent-expected-cli-gemini", "stderr warning still visible with --output", failures)
        if TOKEN not in output_path.read_text(encoding="utf-8"):
            print("  PASS --output file excludes advisory warning")
        else:
            print("  FAIL --output file excludes advisory warning")
            failures.append("--output file excludes advisory warning")

        proc = run_probe(
            healthy_bin,
            failures,
            "post-cutoff fallback allowed_clis gemini warns",
            0,
            "--intent",
            str(fallback_intent),
            LLM_DEV_PROBE_DATE="2026-06-18",
        )
        assert_contains(proc, "intent-fallback-allows-gemini", "fallback trigger present", failures)

        proc = run_probe(
            healthy_bin,
            failures,
            "manifest fallback capability alone does not warn",
            0,
            "--manifest",
            str(clean_manifest),
            LLM_DEV_PROBE_DATE="2026-06-18",
        )
        assert_not_contains(proc, TOKEN, "manifest capability warning absent", failures)

        proc = run_probe(
            healthy_bin,
            failures,
            "post-cutoff AGY disable env warns",
            0,
            "--intent",
            str(clean_intent),
            LLM_DEV_PROBE_DATE="2026-06-18",
            LLM_DEV_AGY_DISABLE="1",
        )
        assert_contains(proc, "agy-disable-env", "kill-switch trigger present", failures)

        proc = run_probe(
            healthy_bin,
            failures,
            "invalid probe date exits 64",
            64,
            "--intent",
            str(clean_intent),
            LLM_DEV_PROBE_DATE="2026-6-18",
        )
        assert_contains(proc, "invalid LLM_DEV_PROBE_DATE", "invalid date diagnostic present", failures)

        proc = run_probe(
            healthy_bin,
            failures,
            "invalid intent YAML exits 64",
            64,
            "--intent",
            str(invalid_intent),
            LLM_DEV_PROBE_DATE="2026-06-18",
        )
        assert_contains(proc, "intent-load-failed", "invalid intent diagnostic present", failures)

        adopter = tmp / "adopter"
        (adopter / "scripts").mkdir(parents=True)
        (adopter / ".llm-dev").mkdir()
        shutil.copy2(LLM_DEV, adopter / "scripts" / "llm-dev")
        (adopter / ".llm-dev" / "config.yaml").write_text(
            f"framework_path: {BUNDLE}\nframework_ref: fixture\nframework_repo_url: fixture\n",
            encoding="utf-8",
        )
        proc = run_expect(
            [
                "/bin/bash",
                str(adopter / "scripts" / "llm-dev"),
                "doctor",
                "--intent",
                str(legacy_intent),
            ],
            0,
            "doctor --intent surfaces advisory without failing",
            failures,
            cwd=adopter,
            env=fixture_env(healthy_bin, LLM_DEV_PROBE_DATE="2026-06-18"),
        )
        assert_contains(proc, TOKEN, "doctor advisory line present", failures)

    if failures:
        print("post-cutoff-legacy-gemini-warning-fixture: FAIL " + ", ".join(failures))
        return 1
    print("post-cutoff-legacy-gemini-warning-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
