#!/usr/bin/env python3
"""--explain-recovery (v1.7.0, Issue #17 handoff §E) fixture.

Runs `scripts/verify-lifecycle.sh --mode strict-p3 --skip-dispatch-
verification --explain-recovery` against three lifecycle-receipt
fixtures and asserts that the recovery classifier emits the expected
class strings:

  1. manifest-parallel-batch-missing.yaml →
        recovery_class: parallelism-attestation-missing
  2. manifest-frontmatter-mismatch.yaml →
        recovery_class: receipt-present-artifact-frontmatter-invalid
  3. manifest-self-authored.yaml →
        recovery_class: dispatch-attestation-failed  (author-family overlap)

Also asserts the diagnostic-only invariant: no inventory file mtime
changes after --explain-recovery runs (no mutation).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
VERIFY = BUNDLE / "scripts" / "verify-lifecycle.sh"
FIX = BUNDLE / "examples" / "lifecycle-receipt-fixtures"


def run_explain(manifest_path: Path) -> tuple[int, str]:
    env = os.environ.copy()
    env["LLM_DEV_TEST_FIXTURE"] = "1"
    cp = subprocess.run(
        [
            "bash", str(VERIFY),
            str(manifest_path),
            "--mode", "strict-p3",
            "--skip-dispatch-verification",
            "--explain-recovery",
        ],
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    return cp.returncode, cp.stdout + cp.stderr


def main() -> int:
    failures: list[str] = []

    cases = [
        (
            "manifest-parallel-batch-missing.yaml",
            "parallelism-attestation-missing",
            "Coordinate the sibling-slot wave with --dispatch-batch-id",
        ),
        (
            "manifest-frontmatter-mismatch.yaml",
            "receipt-present-artifact-frontmatter-invalid",
            "Re-dispatch the receipt's role/family to regenerate the artifact",
        ),
        (
            "manifest-self-authored.yaml",
            "dispatch-attestation-failed",
            "Receipt-vs-manifest invariant violated",
        ),
        (
            "manifest-hash-mismatch.yaml",
            "receipt-present-artifact-frontmatter-invalid",
            "update the receipt's output_artifact_sha256",
        ),
    ]

    for fixture, expected_class, expected_next_action in cases:
        manifest = FIX / fixture
        rc, out = run_explain(manifest)
        if rc == 0:
            failures.append(
                f"{fixture}: expected non-zero exit (manifest is intentionally invalid); got 0"
            )
            continue
        if f"recovery_class: {expected_class}" not in out:
            failures.append(
                f"{fixture}: expected `recovery_class: {expected_class}` in --explain-recovery output\n"
                f"output excerpt:\n{out[-800:]}"
            )
            continue
        if expected_next_action not in out:
            failures.append(
                f"{fixture}: expected next_action substring {expected_next_action!r} in --explain-recovery output\n"
                f"output excerpt:\n{out[-800:]}"
            )
            continue
        print(f"  PASS {fixture} -> {expected_class}")

    # Diagnostic-only invariant: --explain-recovery must not mutate
    # the inventory or any manifest. Run against batch-missing and
    # check inventory mtime is unchanged.
    inv = FIX / "receipts-parallel-batch-missing.yaml"
    if inv.exists():
        mtime_before = inv.stat().st_mtime_ns
        run_explain(FIX / "manifest-parallel-batch-missing.yaml")
        mtime_after = inv.stat().st_mtime_ns
        if mtime_before != mtime_after:
            failures.append(
                "diagnostic-only invariant violated: receipts inventory "
                f"mtime changed during --explain-recovery (before={mtime_before}, after={mtime_after})"
            )
        else:
            print("  PASS diagnostic-only invariant (inventory mtime unchanged)")

    # Confirm that --explain-recovery on a passing fixture is a no-op
    # for classifications (no `recovery_class:` lines emitted).
    rc, out = run_explain(FIX / "manifest-parallel-batch-happy.yaml")
    if rc != 0:
        failures.append(
            f"happy fixture under --explain-recovery: expected exit 0; got {rc}\n{out[-400:]}"
        )
    elif "recovery_class:" in out:
        failures.append(
            "happy fixture: --explain-recovery emitted classifications when there were no problems"
        )
    else:
        print("  PASS happy fixture under --explain-recovery emits no classifications")

    if failures:
        print()
        print("--explain-recovery fixture: FAIL")
        for f in failures:
            print(f"  ↳ {f}")
        return 1
    print()
    print(
        "--explain-recovery fixture: PASS — F35/F36/F37 recovery "
        "classifier maps the four exercised problem classes to the "
        "expected `recovery_class:` strings with actionable next-action "
        "hints; diagnostic-only invariant holds (inventory mtime "
        "unchanged); passing fixtures emit no classifications."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
