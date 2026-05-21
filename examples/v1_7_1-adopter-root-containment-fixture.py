"""v1.7.1 Workstream A fixture — adopter-root realpath containment.

Exercises the new `scripts/_lib/adopter_root.py` module against real
tempdir adopter layouts:

  1. Adopter layout `<adopter>/.llm-dev/framework`: artifact under
     adopter root → pass.
  2. Same adopter, candidate provided as adopter-root-relative path
     from inside the framework checkout → pass (realpath anchors at
     adopter regardless of $PWD).
  3. Artifact path `.llm-dev/framework/docs/foo.md` (under the framework
     submodule but inside the adopter tree) → fail with adopter-root
     containment ContainmentError (the v1.7.1 contract: adopter-owned
     deliverables MUST NOT write under the framework submodule).
  4. Absolute path outside the adopter repo (e.g., `/etc/passwd`) →
     fail with "path resolves outside adopter repository".
  5. Symlink escape: `<adopter>/exit-link` → `/tmp/outside-something`,
     candidate `<adopter>/exit-link/foo.md` → fail AFTER realpath
     resolution.
  6. Self-test mode (adopter_root == framework_root): writes under the
     framework checkout pass, because every path is framework-owned by
     definition.

Also asserts the 6-line operator diagnostic the v1.7.1 handoff
Workstream A requires:
  - resolved adopter root
  - resolved framework root (only if != adopter root)
  - offending path as provided
  - offending path after realpath
  - expected containment root
  - source (manifest field or CLI flag name)

Runs as a self-test under verify-all.sh. Exit 0 = pass.
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
LIB_DIR = BUNDLE / "scripts" / "_lib"

if not (LIB_DIR / "adopter_root.py").is_file():
    print(
        f"v1_7_1-adopter-root-containment-fixture: missing {LIB_DIR / 'adopter_root.py'}",
        file=sys.stderr,
    )
    sys.exit(2)

sys.path.insert(0, str(LIB_DIR))
from adopter_root import (  # noqa: E402  (sys.path set above)
    ContainmentError,
    assert_path_contained,
    is_self_test,
    resolve_adopter_root,
    resolve_framework_root,
)


# ---------------------------------------------------------------------------
# Tempdir adopter layout helpers
# ---------------------------------------------------------------------------


def make_adopter_layout(tmp: Path) -> dict:
    """Create a minimal <adopter>/.llm-dev/framework layout.

    Returns a dict of canonical paths the cases below reference.
    """
    adopter = tmp / "fixture-adopter"
    framework = adopter / ".llm-dev" / "framework"
    framework.mkdir(parents=True)
    (adopter / ".git").mkdir()  # marker
    (adopter / ".llm-dev" / "config.yaml").write_text("framework_path: .llm-dev/framework\n")
    # Minimal framework markers so resolve_framework_root identifies bundle.
    (framework / "framework.md").write_text("# framework\n")
    (framework / "scripts").mkdir()
    (framework / "scripts" / "llm-dev").write_text("#!/usr/bin/env bash\n")
    (adopter / "review-board").mkdir()
    return {
        "adopter": adopter.resolve(),
        "framework": framework.resolve(),
        "framework_docs": (framework / "docs").resolve(),
    }


def make_self_test_layout(tmp: Path) -> dict:
    """Create a layout where adopter_root == framework_root (self-test)."""
    repo = tmp / "self-test-framework"
    repo.mkdir()
    (repo / ".git").mkdir()
    (repo / "framework.md").write_text("# framework\n")
    (repo / "scripts").mkdir()
    (repo / "scripts" / "llm-dev").write_text("#!/usr/bin/env bash\n")
    (repo / "review-board").mkdir()
    return {"adopter": repo.resolve(), "framework": repo.resolve()}


# ---------------------------------------------------------------------------
# Assertions
# ---------------------------------------------------------------------------


CASES_RUN = []


def case(label: str):
    """Decorator that records the case ran and prints a PASS/FAIL line."""

    def deco(fn):
        try:
            fn()
        except AssertionError as e:
            print(f"  FAIL {label}: {e}", file=sys.stderr)
            CASES_RUN.append((label, False))
            return fn
        except Exception as e:
            print(f"  FAIL {label}: unexpected {type(e).__name__}: {e}", file=sys.stderr)
            CASES_RUN.append((label, False))
            return fn
        print(f"  PASS {label}")
        CASES_RUN.append((label, True))
        return fn

    return deco


def main() -> int:
    print("::: v1.7.1 Workstream A — adopter-root containment :::")

    with tempfile.TemporaryDirectory(prefix="v171-containment-") as tmpstr:
        tmp = Path(tmpstr)
        layout = make_adopter_layout(tmp)
        adopter = layout["adopter"]
        framework = layout["framework"]

        @case("(1) adopter-relative artifact path → contained")
        def _():
            cand = adopter / "review-board" / "B1.md"
            resolved = assert_path_contained(
                cand, adopter, framework, command_or_field="--artifact-path"
            )
            assert resolved == cand.resolve(strict=False), f"resolved={resolved}"

        @case("(2) resolve_adopter_root from inside .llm-dev/framework returns adopter")
        def _():
            saved_cwd = os.getcwd()
            try:
                os.chdir(framework)
                ar = resolve_adopter_root(framework)
                assert ar == adopter, f"got {ar}, want {adopter}"
            finally:
                os.chdir(saved_cwd)

        @case("(3) path under .llm-dev/framework rejected in adopter mode")
        def _():
            cand = framework / "docs" / "foo.md"
            try:
                assert_path_contained(
                    cand, adopter, framework, command_or_field="--artifact-path"
                )
            except ContainmentError as e:
                diag = e.format_diagnostic()
                assert "framework submodule" in e.failure.reason, diag
                assert "offending path after realpath:" in diag, diag
                assert "source:" in diag, diag
                assert "--artifact-path" in diag, diag
                return
            raise AssertionError("expected ContainmentError, got pass")

        @case("(4) absolute path outside adopter rejected")
        def _():
            try:
                assert_path_contained(
                    "/etc/this-fixture-does-not-write-here",
                    adopter,
                    framework,
                    command_or_field="--result-file",
                )
            except ContainmentError as e:
                assert "outside adopter repository" in e.failure.reason, e.failure.reason
                assert "/etc/this-fixture-does-not-write-here" in e.format_diagnostic()
                return
            raise AssertionError("expected ContainmentError, got pass")

        @case("(5) symlink escape fails after realpath")
        def _():
            outside = tmp / "outside-target"
            outside.mkdir()
            link = adopter / "exit-link"
            link.symlink_to(outside)
            cand = link / "foo.md"
            try:
                assert_path_contained(
                    cand, adopter, framework, command_or_field="--artifact-path"
                )
            except ContainmentError as e:
                assert "outside adopter repository" in e.failure.reason, e.failure.reason
                # The realpath should NOT mention the symlink path; it
                # should mention the resolved target outside the adopter.
                assert str(outside) in e.failure.candidate_after_realpath, (
                    e.failure.candidate_after_realpath
                )
                return
            finally:
                link.unlink()
            raise AssertionError("expected ContainmentError, got pass")

        @case("(6) self-test mode allows paths under framework")
        def _():
            with tempfile.TemporaryDirectory(prefix="v171-selftest-") as tmp2str:
                tmp2 = Path(tmp2str)
                st = make_self_test_layout(tmp2)
                assert is_self_test(st["adopter"], st["framework"]), "expected self-test"
                cand = st["adopter"] / "review-board" / "selftest.md"
                resolved = assert_path_contained(
                    cand, st["adopter"], st["framework"], command_or_field="self-test"
                )
                assert resolved == cand.resolve(strict=False)

        @case("(7) ContainmentError diagnostic contains all six contract lines")
        def _():
            try:
                assert_path_contained(
                    framework / "docs" / "diag-test.md",
                    adopter,
                    framework,
                    command_or_field="manifest.canonical_verdict",
                )
            except ContainmentError as e:
                diag = e.format_diagnostic()
                # Strict line-by-line contract from handoff Workstream A.
                must_have = [
                    "adopter-root containment: refusing —",
                    "resolved adopter root:",
                    "resolved framework root:",
                    "offending path as provided:",
                    "offending path after realpath:",
                    "expected containment root:",
                    "source:",
                ]
                for needle in must_have:
                    assert needle in diag, f"missing: {needle!r}\n{diag}"
                # The diagnostic explicitly names the manifest field.
                assert "manifest.canonical_verdict" in diag, diag
                return
            raise AssertionError("expected ContainmentError, got pass")

        @case("(8) resolve_framework_root walks up to framework.md + scripts/llm-dev")
        def _():
            saved_cwd = os.getcwd()
            try:
                os.chdir(framework)
                fr = resolve_framework_root(framework)
                assert fr == framework, f"got {fr}, want {framework}"
                # From a subdirectory inside the framework, still resolves.
                (framework / "templates").mkdir(exist_ok=True)
                fr2 = resolve_framework_root(framework / "templates")
                assert fr2 == framework, f"got {fr2}, want {framework}"
            finally:
                os.chdir(saved_cwd)

    passed = sum(1 for _, ok in CASES_RUN if ok)
    failed = sum(1 for _, ok in CASES_RUN if not ok)
    print(f"::: v1.7.1 Workstream A: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
