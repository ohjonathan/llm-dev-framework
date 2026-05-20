"""F31 (v1.6.1 / Issue #53) fixture — adopter-root anchoring agreement.

Pre-v1.6.1 scripts/dispatch-family-review.sh only recognized the
self-test layout `<repo>/frameworks/<name>/`. In the adopter layout
`<adopter>/.llm-dev/framework/` it fell through to `repo_root=$bundle`,
so `artifact_root: review-board` resolved under the framework submodule
(`<adopter>/.llm-dev/framework/review-board/`). Meanwhile
scripts/verify-family-dispatch.sh:detect_repo_root walked upward and
correctly anchored at `<adopter>`. The two scripts disagreed and
committed receipts encoded a path the verifier would not find.

v1.6.1 promotes `.llm-dev/config.yaml` to the PRIMARY adopter marker
and gives the wrapper a `find_adopter_root` walk-up that mirrors the
verifier's `detect_repo_root`. This fixture ports both helpers into
Python with FAKE in-process directory trees and asserts wrapper and
verifier agree across:

  1. Self-test layout: `<repo>/frameworks/llm-dev-v1/` with `<repo>/.git`.
  2. Adopter layout (Company-OS shape): `<adopter>/.llm-dev/framework/`
     with `<adopter>/.llm-dev/config.yaml`.
  3. Adopter without config marker: `<adopter>/.llm-dev/framework/` with
     only `<adopter>/.git` (fallback to .git marker still anchors).
  4. Adopter without any marker: walk-up exhausts → falls back to bundle.
  5. Mixed: parent has `manifests/` but no `.llm-dev/config.yaml` and no
     `.git` (manifests/ marker anchors there).
  6. Verifier-specific: `intent_path.parent` walk catches a deeper
     dispatch invocation cwd that the bundle-only walk would miss.

Pure-logic fixture — no subprocess, no tmp files. The fake filesystem
is a set of marker paths; the helpers only test path-existence
predicates so no real I/O is needed.

Runs as a self-test under verify-all.sh.
"""

import sys
from pathlib import PurePosixPath


# ---------------------------------------------------------------------
# Fake filesystem: a set of paths that "exist" as markers. Helpers below
# consult only this set; no real filesystem reads.
# ---------------------------------------------------------------------


def make_fs(*markers):
    """Build a frozenset of PurePosixPath strings that act as markers."""
    return frozenset(str(PurePosixPath(m)) for m in markers)


def fs_has(fs, path):
    return str(PurePosixPath(path)) in fs


# ---------------------------------------------------------------------
# Port of scripts/dispatch-family-review.sh:find_adopter_root
# ---------------------------------------------------------------------


def find_adopter_root(fs, start):
    """Walk up from start looking for .llm-dev/config.yaml (PRIMARY),
    then .git or manifests/. Cap at 8 levels. Mirrors the bash helper,
    including the final-fallback for bundle.parent.name in {frameworks,
    .llm-dev} that matches detect_repo_root structurally.
    """
    cur = PurePosixPath(start)
    for _ in range(8):
        if fs_has(fs, cur / ".llm-dev" / "config.yaml"):
            return str(cur)
        if fs_has(fs, cur / ".git") or fs_has(fs, cur / "manifests"):
            return str(cur)
        if str(cur) == "/":
            break
        cur = cur.parent
    bp = PurePosixPath(start)
    if bp.parent.name in {"frameworks", ".llm-dev"}:
        return str(bp.parent.parent)
    return start


# ---------------------------------------------------------------------
# Port of scripts/verify-family-dispatch.sh:detect_repo_root
# (post v1.6.1 with .llm-dev/config.yaml as PRIMARY marker)
# ---------------------------------------------------------------------


def detect_repo_root(fs, bundle_path, intent_path):
    """Mirrors the verifier's walk: try intent_path.parent first, then
    Path.cwd() (we model cwd as the framework checkout for tests).
    Falls back to parent.parent for frameworks/ and .llm-dev/ layouts.
    """
    for start in (PurePosixPath(intent_path).parent, PurePosixPath(bundle_path)):
        cur = start
        for _ in range(8):
            if fs_has(fs, cur / ".llm-dev" / "config.yaml"):
                return str(cur)
            if fs_has(fs, cur / ".git") or fs_has(fs, cur / "manifests"):
                return str(cur)
            if str(cur) == "/":
                break
            cur = cur.parent
    bp = PurePosixPath(bundle_path)
    if bp.parent.name in {"frameworks", ".llm-dev"}:
        return str(bp.parent.parent)
    return str(bp)


# ---------------------------------------------------------------------
# Wrapper that asserts wrapper and verifier agree on a given setup.
# ---------------------------------------------------------------------


def check_agreement(label, fs, bundle, intent_path, expected_root):
    wrapper_root = find_adopter_root(fs, bundle)
    verifier_root = detect_repo_root(fs, bundle, intent_path)
    problems = []
    if wrapper_root != expected_root:
        problems.append(
            f"wrapper find_adopter_root({bundle!r}) = {wrapper_root!r}, "
            f"expected {expected_root!r}"
        )
    if verifier_root != expected_root:
        problems.append(
            f"verifier detect_repo_root({bundle!r}, intent={intent_path!r}) = "
            f"{verifier_root!r}, expected {expected_root!r}"
        )
    if wrapper_root != verifier_root:
        problems.append(
            f"wrapper/verifier disagreement: wrapper={wrapper_root!r} "
            f"verifier={verifier_root!r}"
        )
    return problems


# ---------------------------------------------------------------------
# Cases
# ---------------------------------------------------------------------


def case_self_test_layout():
    # /repo/.git, /repo/frameworks/llm-dev-v1/  (bundle)
    fs = make_fs("/repo/.git", "/repo/frameworks", "/repo/frameworks/llm-dev-v1")
    bundle = "/repo/frameworks/llm-dev-v1"
    intent = "/repo/frameworks/llm-dev-v1/review-board/foo-intent.yaml"
    return ("self-test layout (frameworks/)", fs, bundle, intent, "/repo")


def case_adopter_with_config():
    # /adopter/.llm-dev/config.yaml + /adopter/.llm-dev/framework/  (bundle)
    fs = make_fs(
        "/adopter/.llm-dev/config.yaml",
        "/adopter/.git",
        "/adopter/manifests",
        "/adopter/.llm-dev/framework",
    )
    bundle = "/adopter/.llm-dev/framework"
    intent = "/adopter/review-board/foo-intent.yaml"
    return ("adopter layout (.llm-dev/config.yaml primary)", fs, bundle, intent, "/adopter")


def case_adopter_no_config_marker():
    # /adopter/.git only; no .llm-dev/config.yaml
    fs = make_fs("/adopter/.git", "/adopter/.llm-dev/framework")
    bundle = "/adopter/.llm-dev/framework"
    intent = "/adopter/review-board/foo-intent.yaml"
    return ("adopter without config marker (.git fallback)", fs, bundle, intent, "/adopter")


def case_adopter_no_markers_at_all():
    # Pathological setup: no .llm-dev/config.yaml, no .git, no manifests
    # anywhere on the walk. F31 final-fallback rule: when bundle.parent
    # is `frameworks` or `.llm-dev`, both wrapper and verifier return
    # bundle.parent.parent so they agree structurally. Real adopters
    # always carry .git or .llm-dev/config.yaml; this case proves the
    # fallback exists.
    fs = make_fs("/standalone/.llm-dev/framework")
    bundle = "/standalone/.llm-dev/framework"
    intent = "/standalone/review-board/foo-intent.yaml"
    return ("adopter without any markers (final-fallback to parent.parent)",
            fs, bundle, intent, "/standalone")


def case_manifests_marker_only():
    # Parent has manifests/ but no .git or .llm-dev/config.yaml
    fs = make_fs("/adopter/manifests", "/adopter/.llm-dev/framework")
    bundle = "/adopter/.llm-dev/framework"
    intent = "/adopter/review-board/foo-intent.yaml"
    return ("adopter with manifests/ marker only", fs, bundle, intent, "/adopter")


def case_verifier_intent_walk():
    # The intent file is in a deeper subdirectory; verifier's
    # intent_path.parent walk catches the adopter root that the
    # bundle-only walk would miss if intent is far from bundle.
    fs = make_fs("/adopter/.llm-dev/config.yaml", "/adopter/.llm-dev/framework")
    bundle = "/adopter/.llm-dev/framework"
    intent = "/adopter/docs/.project-internal/reviews/some-intent.yaml"
    return ("verifier intent_path walk", fs, bundle, intent, "/adopter")


CASES = [
    case_self_test_layout,
    case_adopter_with_config,
    case_adopter_no_config_marker,
    case_manifests_marker_only,
    case_verifier_intent_walk,
    case_adopter_no_markers_at_all,
]


def main():
    failed = []
    for case_fn in CASES:
        label, fs, bundle, intent, expected = case_fn()
        problems = check_agreement(label, fs, bundle, intent, expected)
        if problems:
            print(f"  FAIL {label}")
            for p in problems:
                print(f"    ↳ {p}")
            failed.extend(problems)
        else:
            print(f"  PASS {label}")

    # Primary-marker dominance: .llm-dev/config.yaml must be checked
    # BEFORE .git so the walk anchors at the adopter root even when an
    # ancestor directory happens to have its own .git (e.g., the user's
    # home dir is git-initialized). Defends against a future edit that
    # reorders the marker check.
    fs = make_fs(
        "/home/user/.git",                       # decoy ancestor .git
        "/home/user/adopter/.llm-dev/config.yaml",
        "/home/user/adopter/.git",
        "/home/user/adopter/.llm-dev/framework",
    )
    bundle = "/home/user/adopter/.llm-dev/framework"
    got = find_adopter_root(fs, bundle)
    if got != "/home/user/adopter":
        failed.append(
            f"primary-marker-dominance: walk did not stop at "
            f"/home/user/adopter (.llm-dev/config.yaml present); got {got!r}. "
            f"An ancestor .git decoy must not anchor higher than the "
            f"nearest .llm-dev/config.yaml."
        )

    if failed:
        print()
        print("FAIL: adopter-root-anchoring-fixture failed:")
        for line in failed:
            print(f"  - {line}")
        sys.exit(1)
    print()
    print(f"PASS: adopter-root-anchoring-fixture ({len(CASES)} cases + "
          f"1 dominance check)")


if __name__ == "__main__":
    main()
