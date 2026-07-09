#!/usr/bin/env python3
"""Fixture for require-complete executable path temp/mock detection.

The verifier must not reject legitimate in-repo fixture binaries merely because
the checkout itself is under /tmp, but it must reject parent-traversal and
symlink escapes whose resolved target is /tmp, /private/tmp, or mock_bin.
"""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
SCRIPT = ROOT / "scripts" / "verify-family-dispatch.sh"
TEMP_PREFIXES = ("/tmp/", "/private/tmp/")


def load_helper(repo_root: Path):
    text = SCRIPT.read_text(encoding="utf-8")
    match = re.search(
        r"\ndef is_temp_or_mock_exec_path\(path_value\):\n(?P<body>.*?)(?=\n\ndef sha256_file\(p\):)",
        text,
        re.S,
    )
    if not match:
        raise AssertionError("could not extract is_temp_or_mock_exec_path from verifier source")
    ns = {"Path": Path, "repo_root": repo_root}
    exec(match.group(0).lstrip("\n"), ns)
    return ns["is_temp_or_mock_exec_path"]


def temp_traversal_path(target: Path) -> str:
    candidates = [
        f"/var/../tmp/{target.name}",
        f"/usr/../tmp/{target.name}",
        f"/Users/../../private/tmp/{target.name}",
    ]
    for raw in candidates:
        resolved = Path(raw).expanduser().resolve()
        if not raw.startswith(TEMP_PREFIXES) and str(resolved).startswith(TEMP_PREFIXES):
            return raw
    raise AssertionError("could not build a non-temp-looking path that resolves to /tmp")


def main() -> int:
    print("::: verify-family-dispatch-exec-path-fixture :::")
    failures: list[str] = []

    def check(label: str, cond: bool) -> None:
        print(f"  {'PASS' if cond else 'FAIL'} {label}")
        if not cond:
            failures.append(label)

    with tempfile.TemporaryDirectory(prefix="exec-path-repo-", dir="/tmp") as repo_td, tempfile.TemporaryDirectory(
        prefix="exec-path-outside-",
        dir="/tmp",
    ) as outside_td:
        repo = Path(repo_td).resolve()
        outside = Path(outside_td).resolve()
        helper = load_helper(repo)

        in_repo_bin = repo / "bin" / "opencode"
        in_repo_bin.parent.mkdir(parents=True)
        in_repo_bin.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        in_repo_bin.chmod(0o755)
        check("in-repo executable under temp checkout is allowed", helper(str(in_repo_bin)) is False)

        target = outside / "payload.sh"
        target.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        target.chmod(0o755)
        traversal = temp_traversal_path(target)
        check("parent traversal resolving to temp is rejected", helper(traversal) is True)

        symlink = repo / "bin" / "opencode-symlink-to-temp"
        symlink.symlink_to(target)
        check("in-repo symlink resolving to temp is rejected", helper(str(symlink)) is True)

        mock_parent = outside / "mock_bin" / "opencode"
        mock_parent.parent.mkdir(parents=True, exist_ok=True)
        mock_parent.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        mock_parent.chmod(0o755)
        check("mock_bin path is rejected", helper(str(mock_parent)) is True)

    if failures:
        print("FAIL verify-family-dispatch-exec-path-fixture:", ", ".join(failures))
        return 1
    print("PASS verify-family-dispatch-exec-path-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
