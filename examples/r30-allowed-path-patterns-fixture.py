#!/usr/bin/env python3
"""R30-A fixture — scope.allowed_path_patterns glob enforcement.

Exercises scripts/verify-changed-path-scope.sh end-to-end against real
temporary git repositories, proving:

  * a changed path matching an allowed glob passes;
  * a changed path matching nothing in scope fails (named in stderr);
  * allowed_paths and allowed_path_patterns union as in-scope;
  * scope.forbidden_paths hard-wins even over an allowed glob match;
  * empty allowed_path_patterns is a no-op (opt-in, back-compat);
  * git :(glob) `**` semantics match deep paths (dialect parity with
    grep-forbidden-symbols.sh / clean-tree-scoped.sh);
  * untracked files are caught, not just tracked diffs.

Self-asserting: exits 0 when all cases hold, 1 otherwise.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fixture_lib as fl  # noqa: E402

BUNDLE = fl.bundle_root()
SCRIPT = str(BUNDLE / "scripts" / "verify-changed-path-scope.sh")


def _git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )


def _stage(tmp, name):
    """Create a git repo with one base commit; return (repo, base_sha)."""
    repo = Path(tmp) / name
    repo.mkdir(parents=True)
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "fixture@example.com")
    _git(repo, "config", "user.name", "Fixture")
    _git(repo, "config", "commit.gpgsign", "false")
    (repo / "README.md").write_text("base\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    base = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return repo, base


def _write(repo, rel, content="x\n"):
    p = Path(repo) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)


def _write_manifest(repo, scope):
    # Write OUTSIDE the repo working tree so the manifest file itself is
    # not counted as a changed in-repo path.
    p = Path(repo).parent / f"{Path(repo).name}.manifest.yaml"
    p.write_text(yaml.safe_dump({"scope": scope}, sort_keys=False))
    return str(p)


def _run(repo, manifest):
    return subprocess.run(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        cwd=str(repo),
        capture_output=True,
        text=True,
        check=False,
    )


def _commit(repo, msg="change"):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)


def case_in_scope_passes(tmp, failures):
    repo, _ = _stage(tmp, "in-scope")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": [],
            "allowed_path_patterns": ["tests/**/regression_*.py"],
            "forbidden_paths": [],
        },
    )
    _write(repo, "tests/unit/regression_foo.py")
    _commit(repo)
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        0,
        "in-scope changed path passes",
        failures,
        cwd=str(repo),
    )


def case_out_of_scope_fails(tmp, failures):
    repo, _ = _stage(tmp, "out-of-scope")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": [],
            "allowed_path_patterns": ["tests/**/regression_*.py"],
            "forbidden_paths": [],
        },
    )
    _write(repo, "src/secret.py")
    _commit(repo)
    proc = fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        1,
        "out-of-scope changed path fails",
        failures,
        cwd=str(repo),
    )
    if "src/secret.py" not in proc.stderr:
        print("  FAIL out-of-scope diagnostic does not name the offending path")
        failures.append("out-of-scope diagnostic names path")
    else:
        print("  PASS out-of-scope diagnostic names the offending path")


def case_union_passes(tmp, failures):
    repo, _ = _stage(tmp, "union")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": ["docs/"],
            "allowed_path_patterns": ["tests/**/regression_*.py"],
            "forbidden_paths": [],
        },
    )
    _write(repo, "docs/a.md")
    _write(repo, "tests/unit/regression_x.py")
    _commit(repo)
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        0,
        "allowed_paths + allowed_path_patterns union both in-scope",
        failures,
        cwd=str(repo),
    )


def case_union_violation_fails(tmp, failures):
    repo, _ = _stage(tmp, "union-violation")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": ["docs/"],
            "allowed_path_patterns": ["tests/**/regression_*.py"],
            "forbidden_paths": [],
        },
    )
    _write(repo, "docs/a.md")
    _write(repo, "src/x.py")
    _commit(repo)
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        1,
        "union with an out-of-scope sibling fails",
        failures,
        cwd=str(repo),
    )


def case_forbidden_hardwins(tmp, failures):
    repo, _ = _stage(tmp, "forbidden")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": [],
            "allowed_path_patterns": ["docs/**"],
            "forbidden_paths": ["docs/secret/"],
        },
    )
    # docs/secret/leak.md matches the allowed docs/** glob but is also
    # under the forbidden prefix → forbidden must hard-win.
    _write(repo, "docs/secret/leak.md")
    _commit(repo)
    proc = fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        1,
        "forbidden_paths hard-wins over an allowed glob match",
        failures,
        cwd=str(repo),
    )
    if "forbidden" not in proc.stderr:
        print("  FAIL forbidden diagnostic does not cite scope.forbidden_paths")
        failures.append("forbidden diagnostic cites forbidden_paths")
    else:
        print("  PASS forbidden diagnostic cites scope.forbidden_paths")


def case_forbidden_sibling_passes(tmp, failures):
    repo, _ = _stage(tmp, "forbidden-ok")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": [],
            "allowed_path_patterns": ["docs/**"],
            "forbidden_paths": ["docs/secret/"],
        },
    )
    _write(repo, "docs/ok.md")
    _commit(repo)
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        0,
        "allowed glob match outside the forbidden prefix passes",
        failures,
        cwd=str(repo),
    )


def case_empty_patterns_noop(tmp, failures):
    repo, _ = _stage(tmp, "empty-noop")
    # allowed_path_patterns empty → opt-in inactive; an out-of-scope
    # change must NOT fail (preserves pre-R30-A behavior).
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": ["src/"],
            "allowed_path_patterns": [],
            "forbidden_paths": [],
        },
    )
    _write(repo, "anywhere/out.py")
    _commit(repo)
    proc = fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        0,
        "empty allowed_path_patterns is a no-op (opt-in, back-compat)",
        failures,
        cwd=str(repo),
    )
    if "NOTE" not in proc.stdout:
        print("  FAIL no-op path did not emit the opt-in NOTE")
        failures.append("no-op emits opt-in NOTE")
    else:
        print("  PASS no-op path emits the opt-in NOTE")


def case_glob_deep_parity(tmp, failures):
    repo, _ = _stage(tmp, "deep-parity")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": [],
            "allowed_path_patterns": ["docs/**"],
            "forbidden_paths": [],
        },
    )
    _write(repo, "docs/x/y/z/deep.md")
    _commit(repo)
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD~1"],
        0,
        "git :(glob) ** matches a deeply nested path (dialect parity)",
        failures,
        cwd=str(repo),
    )


def case_untracked_caught(tmp, failures):
    repo, _ = _stage(tmp, "untracked")
    manifest = _write_manifest(
        repo,
        {
            "allowed_paths": [],
            "allowed_path_patterns": ["docs/**"],
            "forbidden_paths": [],
        },
    )
    # Out-of-scope file left UNTRACKED (never git-added) — must still be
    # caught via git ls-files --others.
    _write(repo, "src/untracked_out.py")
    proc = fl.run_expect(
        ["bash", SCRIPT, "--manifest", manifest, "--base", "HEAD"],
        1,
        "untracked out-of-scope file is caught",
        failures,
        cwd=str(repo),
    )
    if "src/untracked_out.py" not in proc.stderr:
        print("  FAIL untracked diagnostic does not name the offending path")
        failures.append("untracked diagnostic names path")
    else:
        print("  PASS untracked diagnostic names the offending path")


def case_usage_errors(tmp, failures):
    repo, _ = _stage(tmp, "usage")
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", "x.yaml"],
        64,
        "missing --base is a usage error (64)",
        failures,
        cwd=str(repo),
    )
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", "nope.yaml", "--base", "HEAD"],
        2,
        "missing manifest is a prerequisite error (2)",
        failures,
        cwd=str(repo),
    )
    good_manifest = _write_manifest(
        repo,
        {"allowed_paths": [], "allowed_path_patterns": ["docs/**"], "forbidden_paths": []},
    )
    fl.run_expect(
        ["bash", SCRIPT, "--manifest", good_manifest, "--base", "deadbeefdeadbeef"],
        2,
        "unknown base ref is a prerequisite error (2)",
        failures,
        cwd=str(repo),
    )


def main():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        case_in_scope_passes(tmp, failures)
        case_out_of_scope_fails(tmp, failures)
        case_union_passes(tmp, failures)
        case_union_violation_fails(tmp, failures)
        case_forbidden_hardwins(tmp, failures)
        case_forbidden_sibling_passes(tmp, failures)
        case_empty_patterns_noop(tmp, failures)
        case_glob_deep_parity(tmp, failures)
        case_untracked_caught(tmp, failures)
        case_usage_errors(tmp, failures)

    if failures:
        print(f"\nr30-allowed-path-patterns-fixture: FAIL ({len(failures)} case(s))")
        return 1
    print(
        "\nr30-allowed-path-patterns-fixture: PASS — scope.allowed_path_patterns "
        "enforced as a git :(glob) changed-path scope lock; forbidden_paths "
        "hard-wins; empty patterns no-op; untracked files caught."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
