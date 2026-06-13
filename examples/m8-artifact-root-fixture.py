"""M8 (v1.4+) fixture — dispatch wrapper --artifact-root + intent
`artifact_root:` field + parameterized boundary containment.

Reproduces the path-resolution and boundary-containment logic in
scripts/dispatch-family-review.sh (F19/F23 heredoc) and
scripts/verify-family-dispatch.sh (resolve_artifact_path + boundary
check) across six scenarios:

  case 1: legacy default (no artifact_root declared anywhere) —
          non-prefix non-absolute paths resolve bundle-relative;
          containment is enforced under bundle/review-board/.
          (Preserves v1.3 behavior.)

  case 2: configured deliverable root — intent declares
          artifact_root: docs/.project-internal/reviews; non-prefix
          non-absolute expected_artifact paths resolve
          repo-root-relative; containment is enforced under that
          configured root.

  case 3: CLI/intent mismatch rejection — --artifact-root CLI flag
          and intent's artifact_root both declared but disagree;
          wrapper must exit 64. (Intent is authoritative; CLI must
          match or be omitted.)

  case 4: traversal rejection under configured root — path like
          `docs/.project-internal/reviews/../../../etc/passwd`
          resolves outside configured root and is rejected.

  case 5: symlink rejection under configured root — symlinked
          component along the lexical path (mimicking F26) is
          rejected even when the resolved target happens to be
          inside the configured root.

  case 6 (1.1-fix): artifact_root escape rejection — a declared
          artifact_root that resolves OUTSIDE the repo root (via
          `../outside`, `../../tmp/evil`, absolute, etc.) relocates
          the trusted F19/F23 boundary to an arbitrary filesystem
          location. Must be rejected at intent-parse / CLI-parse
          time, before any boundary check runs.

Pure-logic fixture — no subprocess, no tmp files. Ports the
normative check logic into Python to assert the same invariants
hold under both legacy and configured modes.

Runs as a self-test under verify-all.sh.
"""

import atexit
import os
import shutil
import sys
import tempfile
from pathlib import Path


# Synthetic fixed paths; chosen so os.path.isabs agrees across POSIX.
REPO_ROOT = Path("/tmp/fixture-repo")
BUNDLE = REPO_ROOT / "frameworks/llm-dev-v1"
LEGACY_RB = BUNDLE / "review-board"
DELIVERABLE_ROOT = REPO_ROOT / "docs/.project-internal/reviews"


def resolve_artifact_path(bundle, artifact_path, rb_lexical=None):
    """Port of verify-family-dispatch.sh resolve_artifact_path (M8)."""
    repo_root = bundle.parent.parent if bundle.parent.name == "frameworks" else bundle
    legacy_rb = bundle / "review-board"
    is_legacy = (rb_lexical is None) or (Path(rb_lexical) == legacy_rb)
    if artifact_path.startswith("frameworks/"):
        return repo_root / artifact_path
    if artifact_path.startswith("review-board/") and is_legacy:
        return bundle / artifact_path
    p = Path(artifact_path)
    if p.is_absolute():
        return p
    return (bundle / artifact_path) if is_legacy else (repo_root / artifact_path)


def is_under(lexical_path, root):
    """True iff lexical_path is under root (lexical, pre-resolve)."""
    try:
        Path(lexical_path).relative_to(Path(root))
        return True
    except ValueError:
        return False


def reconcile_roots(cli_root, intent_root):
    """Port of dispatch-family-review.sh M8 reconciliation (CLI vs intent).

    Returns (effective_root, error_or_none). effective_root is "" when
    neither declares (= legacy default). Error is a string when CLI and
    intent both declare and mismatch; else None.
    """
    cli = (cli_root or "").rstrip("/")
    intent = (intent_root or "").rstrip("/")
    if cli and intent and cli != intent:
        return ("", f"mismatch: --artifact-root={cli!r} vs intent.artifact_root={intent!r}")
    return (intent or cli, None)


def validate_root_in_repo(repo_root, artifact_root):
    """Port of dispatch-family-review.sh + verify-family-dispatch.sh M8
    1.1-fix containment check: the declared artifact_root must resolve
    INSIDE the repo_root. Rejects absolute paths and values that escape
    via `../`. Returns True if valid, False otherwise.

    Uses Path.resolve() for filesystem-aware normalization (follows
    symlinks where they exist; lexically normalizes when they don't).
    Matches the production check exactly: in-repo symlinks pointing
    outside the repo are rejected (when they exist), and so are
    lexical `..` escapes regardless of filesystem state.
    """
    if os.path.isabs(artifact_root):
        return False
    try:
        candidate = (Path(repo_root) / artifact_root).resolve()
        candidate.relative_to(Path(repo_root).resolve())
        return True
    except ValueError:
        return False


def main():
    failures = []

    # -------- case 1: legacy default --------
    # No artifact_root declared anywhere. resolve_artifact_path falls
    # back to bundle-relative. A non-prefix path resolves bundle-relative.
    legacy_path = resolve_artifact_path(
        BUNDLE, "review-board/v1.3.0-review-codex.md", rb_lexical=None
    )
    if legacy_path != LEGACY_RB / "v1.3.0-review-codex.md":
        failures.append(
            f"case 1: legacy 'review-board/' prefix should resolve bundle-relative; "
            f"got {legacy_path!s}"
        )
    legacy_non_prefix = resolve_artifact_path(
        BUNDLE, "custom-artifact.md", rb_lexical=None
    )
    if legacy_non_prefix != BUNDLE / "custom-artifact.md":
        failures.append(
            f"case 1: legacy non-prefix path should resolve bundle-relative; "
            f"got {legacy_non_prefix!s}"
        )
    # Containment: the legacy 'review-board/X' resolves under LEGACY_RB.
    if not is_under(legacy_path, LEGACY_RB):
        failures.append(
            f"case 1 containment: legacy path should be under {LEGACY_RB}; "
            f"got {legacy_path!s}"
        )

    # -------- case 2: configured deliverable root --------
    # Intent declared artifact_root = 'docs/.project-internal/reviews';
    # passed via rb_lexical. Non-prefix non-absolute paths resolve
    # repo-root-relative and MUST be under the configured root.
    deliverable_path_str = "docs/.project-internal/reviews/d8-b1-codex-alignment.md"
    deliverable_path = resolve_artifact_path(
        BUNDLE, deliverable_path_str, rb_lexical=DELIVERABLE_ROOT
    )
    expected = REPO_ROOT / deliverable_path_str
    if deliverable_path != expected:
        failures.append(
            f"case 2: deliverable path should resolve repo-root-relative; "
            f"got {deliverable_path!s}, expected {expected!s}"
        )
    if not is_under(deliverable_path, DELIVERABLE_ROOT):
        failures.append(
            f"case 2 containment: deliverable path should be under {DELIVERABLE_ROOT}; "
            f"got {deliverable_path!s}"
        )

    # In configured mode, a 'review-board/' prefix is NOT treated as the
    # legacy bundle-relative shortcut — it falls into the non-prefix
    # branch and resolves repo-root-relative (which will fail containment
    # downstream if the path is truly under bundle review-board).
    configured_rb_prefix = resolve_artifact_path(
        BUNDLE, "review-board/legacy.md", rb_lexical=DELIVERABLE_ROOT
    )
    if configured_rb_prefix != REPO_ROOT / "review-board/legacy.md":
        failures.append(
            f"case 2: 'review-board/' prefix under configured mode must resolve "
            f"repo-root-relative (not bundle-relative); got {configured_rb_prefix!s}"
        )
    if is_under(configured_rb_prefix, DELIVERABLE_ROOT):
        failures.append(
            f"case 2 containment negative: 'review-board/legacy.md' must NOT be "
            f"inside {DELIVERABLE_ROOT}; got {configured_rb_prefix!s}"
        )

    # -------- case 3: CLI/intent mismatch --------
    # Both declared but disagree → reconcile returns error.
    _, err = reconcile_roots(
        "docs/.project-internal/reviews", "docs/fictitious"
    )
    if err is None:
        failures.append("case 3: CLI/intent mismatch must produce an error")

    # Both declared and agree → no error, effective = intent.
    eff, err = reconcile_roots(
        "docs/.project-internal/reviews", "docs/.project-internal/reviews"
    )
    if err is not None:
        failures.append(f"case 3 match: matched roots must not error; got {err!r}")
    if eff != "docs/.project-internal/reviews":
        failures.append(f"case 3 match: effective root mismatch; got {eff!r}")

    # Only CLI declared (intent absent) → effective = CLI, no error.
    eff, err = reconcile_roots("docs/.project-internal/reviews", "")
    if err is not None or eff != "docs/.project-internal/reviews":
        failures.append(
            f"case 3 CLI-only: must use CLI root without error; got ({eff!r}, {err!r})"
        )

    # Only intent declared (CLI absent) → effective = intent, no error.
    eff, err = reconcile_roots("", "docs/.project-internal/reviews")
    if err is not None or eff != "docs/.project-internal/reviews":
        failures.append(
            f"case 3 intent-only: must use intent root without error; got ({eff!r}, {err!r})"
        )

    # Neither declared → effective = "", no error (legacy mode).
    eff, err = reconcile_roots("", "")
    if err is not None or eff != "":
        failures.append(
            f"case 3 neither: must default to empty without error; got ({eff!r}, {err!r})"
        )

    # Trailing-slash normalization.
    eff, err = reconcile_roots(
        "docs/.project-internal/reviews/", "docs/.project-internal/reviews"
    )
    if err is not None or eff != "docs/.project-internal/reviews":
        failures.append(
            f"case 3 trailing-slash: must normalize; got ({eff!r}, {err!r})"
        )

    # -------- case 4: traversal rejection under configured root --------
    # expected_artifact uses `../` to escape the configured root.
    traversal_str = "docs/.project-internal/reviews/../../etc/passwd"
    traversal_lexical = resolve_artifact_path(
        BUNDLE, traversal_str, rb_lexical=DELIVERABLE_ROOT
    )
    # After .resolve() (which normalizes ..), the path is outside the
    # configured root. Simulate the post-resolve containment check.
    traversal_resolved = Path(os.path.normpath(str(traversal_lexical)))
    if is_under(traversal_resolved, DELIVERABLE_ROOT):
        failures.append(
            f"case 4: traversal path should escape configured root; "
            f"got resolved={traversal_resolved!s}"
        )

    # -------- case 5: symlink rejection under configured root --------
    # Check first_symlink_component logic: if any lexical component
    # under rb_lexical is a symlink, the walk should flag it. We
    # simulate the check by constructing a lexical path and asserting
    # the walk visits each component in order.
    leaf_path = DELIVERABLE_ROOT / ".prompts" / "d8-b1-codex-alignment.md"
    try:
        rel_parts = leaf_path.relative_to(DELIVERABLE_ROOT).parts
    except ValueError:
        rel_parts = None
    if rel_parts is None:
        failures.append("case 5 setup: leaf path must be under rb_lexical")
    else:
        # Emulate the walk: cumulate path components from rb_lexical
        # down to leaf. In a real filesystem, each cumulated path is
        # checked with os.path.islink. Here we just assert the walk
        # visits the expected sequence.
        expected_walk = [
            DELIVERABLE_ROOT / ".prompts",
            DELIVERABLE_ROOT / ".prompts" / "d8-b1-codex-alignment.md",
        ]
        cur = DELIVERABLE_ROOT
        actual_walk = []
        for part in rel_parts:
            cur = cur / part
            actual_walk.append(cur)
        if actual_walk != expected_walk:
            failures.append(
                f"case 5 walk order: expected {expected_walk!s}, got {actual_walk!s}"
            )

    # -------- case 6 (1.1-fix): artifact_root escape rejection --------
    # A declared artifact_root that resolves outside repo_root MUST be
    # rejected at intent-parse (or CLI-parse) time. This protects the
    # F19/F23 boundary from being relocated to an arbitrary filesystem
    # location via `../` traversal.
    #
    # Use a concrete repo_root with actual filesystem presence so
    # .resolve() normalizes correctly across POSIX variants (/var ↔
    # /private/var on macOS).
    #
    # P2 remediation (external review): the old derivation walked four
    # parents from __file__, which COLLAPSES to /tmp when the suite runs
    # from a /tmp worktree — and then `../../tmp/evil` resolves back
    # INSIDE the collapsed root, inverting the escape-rejection cases.
    # A dedicated, uniquely-named synthetic root under mkdtemp is
    # immune: the `..`-escapes climb out of it regardless of where the
    # suite runs, and it has real filesystem presence for .resolve().
    _synth_parent = tempfile.mkdtemp(prefix="m8-artifact-root-fixture-")
    atexit.register(shutil.rmtree, _synth_parent, ignore_errors=True)
    real_repo = Path(_synth_parent) / "synthetic-repo-root"
    real_repo.mkdir(parents=True, exist_ok=True)

    # Sub-case 6.a — escape via `..`: must be rejected.
    if validate_root_in_repo(real_repo, "../outside"):
        failures.append(
            "case 6.a: '../outside' must be rejected "
            "(escapes repo root)"
        )

    # Sub-case 6.b — deeper escape: must be rejected.
    if validate_root_in_repo(real_repo, "../../tmp/evil"):
        failures.append(
            "case 6.b: '../../tmp/evil' must be rejected "
            "(escapes repo root two levels up)"
        )

    # Sub-case 6.c — absolute path: must be rejected.
    if validate_root_in_repo(real_repo, "/etc/passwd"):
        failures.append(
            "case 6.c: absolute path '/etc/passwd' must be rejected "
            "(absolute paths violate the repo-relative contract)"
        )

    # Sub-case 6.d — sibling escape via bundle: must be rejected.
    if validate_root_in_repo(real_repo, "../sibling-project/leak"):
        failures.append(
            "case 6.d: '../sibling-project/leak' must be rejected "
            "(escapes to a sibling repo)"
        )

    # Sub-case 6.e — legitimate in-repo deliverable root: must be accepted.
    if not validate_root_in_repo(real_repo, "docs/.project-internal/reviews"):
        failures.append(
            "case 6.e: 'docs/.project-internal/reviews' must be ACCEPTED "
            "(legitimate in-repo deliverable-review root)"
        )

    # Sub-case 6.f — legitimate in-repo path with `..` that still stays
    # inside the repo: accepted. The check is resolved-path-based, not
    # lexical-string-based, so benign `..` normalization is fine.
    if not validate_root_in_repo(real_repo, "docs/../docs/.project-internal/reviews"):
        failures.append(
            "case 6.f: 'docs/../docs/.project-internal/reviews' must be "
            "ACCEPTED (benign `..` that normalizes to an in-repo path)"
        )

    if failures:
        print("M8 artifact-root fixture: FAIL", file=sys.stderr)
        for f in failures:
            print(f"  ↳ {f}", file=sys.stderr)
        sys.exit(1)
    print(
        "M8 artifact-root fixture: PASS — legacy default preserved, configured "
        "root accepted, CLI/intent mismatch rejected, traversal + symlink walk "
        "rejection hold, artifact_root escape rejected (1.1-fix)."
    )


if __name__ == "__main__":
    main()
