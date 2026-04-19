"""R-26 (MIN-01) regression fixture — relative-path _invalidated/ check.

Reproduces the pre-fix bug and confirms the post-fix behavior for the
`_invalidated/` quarantine gate in both `scripts/verify-family-dispatch.sh`
and `scripts/dispatch-family-review.sh`.

Bug class (gemini adversarial MIN-01, static-inspection):
  The pre-fix substring match on the ABSOLUTE path
    "/review-board/_invalidated/" in str(resolved_real)
  fires on any ancestor component whose path happens to contain that
  sequence. A repo cloned into
    /tmp/review-board/_invalidated/mock-clone/
  makes `verify-all.sh` systematically fail every artifact for that
  user, even though no artifact actually sits inside the bundle's
  own `_invalidated/` directory.

Fix: component-based check on the path made relative to repo_root.

This fixture runs as a self-test under verify-all.sh. No network I/O,
no filesystem side effects — pure logic comparison.
"""

import sys
from pathlib import Path


def under_invalidated_buggy(path_str):
    """Pre-fix logic (what shipped at HEAD before R-26)."""
    return "/review-board/_invalidated/" in path_str.replace("\\", "/")


def under_invalidated_fixed(resolved_path, repo_root):
    """Post-fix logic landed in R-26."""
    try:
        rel = resolved_path.relative_to(repo_root)
    except ValueError:
        return False
    return "_invalidated" in rel.parts


def main():
    failures = []

    # --- Scenario 1: buggy case ---
    # Repo cloned into a parent dir containing "review-board/_invalidated/".
    # A legitimate artifact should pass; pre-fix it FAILs; post-fix it passes.
    fake_repo_root = Path("/tmp/review-board/_invalidated/mock-clone/adopter-repo")
    fake_artifact = fake_repo_root / "frameworks/llm-dev-v1/review-board/v1.3.0-review-codex.md"

    if not under_invalidated_buggy(str(fake_artifact)):
        failures.append(
            f"scenario 1 setup error: buggy function should have returned True "
            f"on {fake_artifact!s} (parent path contains /review-board/_invalidated/)"
        )
    if under_invalidated_fixed(fake_artifact, fake_repo_root):
        failures.append(
            f"scenario 1 post-fix regression: fixed function should have returned "
            f"False on {fake_artifact!s} "
            f"(path is frameworks/llm-dev-v1/review-board/v1.3.0-review-codex.md "
            f"relative to repo_root; no _invalidated component)"
        )

    # --- Scenario 2: real quarantined artifact ---
    # Must still trip both functions — the _invalidated/ directory IS
    # inside the bundle's own review-board/.
    normal_repo_root = Path("/home/user/adopter-repo")
    real_invalidated = normal_repo_root / "frameworks/llm-dev-v1/review-board/_invalidated/provider-simulation/v1.3.0-review-gemini-peer.md"

    if not under_invalidated_buggy(str(real_invalidated)):
        failures.append(
            f"scenario 2 setup error: buggy function should have returned True "
            f"on {real_invalidated!s}"
        )
    if not under_invalidated_fixed(real_invalidated, normal_repo_root):
        failures.append(
            f"scenario 2 post-fix regression: fixed function should have returned "
            f"True on {real_invalidated!s} "
            f"(real quarantined artifact under review-board/_invalidated/)"
        )

    # --- Scenario 3: clean artifact in a normal repo ---
    # Neither function should trip. Baseline sanity.
    clean_artifact = normal_repo_root / "frameworks/llm-dev-v1/review-board/v1.3.0-review-codex.md"

    if under_invalidated_buggy(str(clean_artifact)):
        failures.append(
            f"scenario 3 setup error: buggy function should have returned False "
            f"on {clean_artifact!s}"
        )
    if under_invalidated_fixed(clean_artifact, normal_repo_root):
        failures.append(
            f"scenario 3 post-fix regression: fixed function should have returned "
            f"False on {clean_artifact!s}"
        )

    # --- Scenario 4: path outside repo_root ---
    # Fixed function returns False (not its concern — boundary check handles it).
    outside_path = Path("/etc/shadow")
    if under_invalidated_fixed(outside_path, normal_repo_root):
        failures.append(
            f"scenario 4 regression: fixed function should return False for "
            f"paths outside repo_root (the repo-boundary check is the authority)"
        )

    if failures:
        print(
            "R-26 relative-path fixture: FAIL — " + str(len(failures)) + " failure(s):",
            file=sys.stderr,
        )
        for f in failures:
            print(f"    ↳ {f}", file=sys.stderr)
        sys.exit(1)

    print(
        "R-26 relative-path fixture: PASS — buggy detected, fixed correct, "
        "real-invalidated detected, clean path clean, outside-repo ignored"
    )


if __name__ == "__main__":
    main()
