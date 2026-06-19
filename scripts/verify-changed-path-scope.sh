#!/usr/bin/env bash
# verify-changed-path-scope.sh — R30-A (v1.13.0).
#
# Mechanical consumer for scope.allowed_path_patterns (declarative-only
# since v1.3 per the R-22 warning). Enforces a changed-path scope lock:
# every path changed since <base> (tracked diff + untracked files) must
# be in-scope — matching scope.allowed_paths OR an
# scope.allowed_path_patterns :(glob) entry — and must NOT match
# scope.forbidden_paths, which hard-wins even over an allowed match.
#
# Opt-in: enforcement activates only when scope.allowed_path_patterns is
# non-empty. A manifest that never declared glob scope-lock keeps its
# pre-R30-A behavior (no changed-path gate), so this is fully additive.
# Like verify-post-d6-scope.sh, the gate takes a --base ref and runs at
# the orchestrator's scope-lock checkpoint; it is intentionally NOT in
# verify-all.sh's no-base checks=() array (the fixture exercises it
# there instead).
#
# Glob dialect = git pathspec :(glob), identical to the existing
# consumers grep-forbidden-symbols.sh and clean-tree-scoped.sh and to
# the schema field doc (deliverable-manifest.schema.yaml
# scope.allowed_path_patterns: "Glob syntax matches git's pathspec").
# Matching is delegated to git, so the in-scope notion is byte-identical
# to those consumers — no fnmatch/PurePath reimplementation to drift.
#
# Exit: 0 in-scope (or opt-in inactive) / 1 out-of-scope or forbidden
# hit / 2 prerequisite (manifest unreadable, base ref / git unavailable)
# / 64 usage.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-changed-path-scope.sh --manifest <path> --base <git-ref>

Fails any path changed since <git-ref> that is outside the manifest's
declared scope (scope.allowed_paths ∪ scope.allowed_path_patterns globs)
or that matches scope.forbidden_paths. No-op (exit 0) when
scope.allowed_path_patterns is empty/absent.
USAGE
}

manifest=""
base=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    --base)
      shift
      base="${1:-}"
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ -z "$manifest" || -z "$base" ]]; then
  usage >&2
  exit 64
fi

if [[ ! -f "$manifest" ]]; then
  echo "verify-changed-path-scope: manifest not found: $manifest" >&2
  exit 2
fi

if ! git rev-parse --verify "$base^{commit}" >/dev/null 2>&1; then
  echo "verify-changed-path-scope: base ref not found: $base" >&2
  exit 2
fi

python3 - "$manifest" "$base" <<'PY'
import subprocess
import sys

import yaml

manifest_path, base = sys.argv[1], sys.argv[2]

try:
    with open(manifest_path) as f:
        manifest = yaml.safe_load(f) or {}
except (OSError, yaml.YAMLError) as exc:
    print(f"verify-changed-path-scope: cannot read manifest: {exc}", file=sys.stderr)
    sys.exit(2)

scope = manifest.get("scope") or {}
allowed_paths = [p for p in (scope.get("allowed_paths") or []) if isinstance(p, str) and p]
allowed_patterns = [
    p for p in (scope.get("allowed_path_patterns") or []) if isinstance(p, str) and p
]
forbidden_paths = [
    p for p in (scope.get("forbidden_paths") or []) if isinstance(p, str) and p
]

if not allowed_patterns:
    print(
        "verify-changed-path-scope: NOTE — scope.allowed_path_patterns empty; "
        "glob scope-lock is opt-in, nothing to enforce"
    )
    sys.exit(0)


def git_lines(args):
    # core.quotePath=false so non-ASCII paths are emitted as readable UTF-8
    # (not octal-escaped) in diagnostics. Applied to every invocation so the
    # changed-set and in-scope-set use identical quoting and the set
    # arithmetic stays internally consistent.
    proc = subprocess.run(
        ["git", "-c", "core.quotePath=false"] + args,
        capture_output=True, text=True, check=False
    )
    if proc.returncode != 0:
        print(
            f"verify-changed-path-scope: git failed ({' '.join(args)}): "
            f"{proc.stderr.strip()}",
            file=sys.stderr,
        )
        sys.exit(2)
    return {line for line in proc.stdout.splitlines() if line}


# In-scope union = allowed_paths verbatim + allowed_path_patterns as
# :(glob) pathspecs, exactly as clean-tree-scoped.sh / grep-forbidden-
# symbols.sh build them.
allowed_specs = list(allowed_paths) + [f":(glob){p}" for p in allowed_patterns]

# Changed = tracked diff vs base (committed or uncommitted) + untracked.
diff_changed = git_lines(["diff", "--name-only", base, "--"])
untracked = git_lines(["ls-files", "--others", "--exclude-standard"])
all_changed = diff_changed | untracked

in_scope = git_lines(["diff", "--name-only", base, "--"] + allowed_specs)
in_scope |= git_lines(["ls-files", "--others", "--exclude-standard", "--"] + allowed_specs)

# forbidden_paths (schema: <NO_TOUCH_PATHS[]>) are path PREFIXES, exactly
# like scope.allowed_paths — so they are passed as plain pathspecs (git's
# default recursive-prefix match), NOT :(glob). Only scope.allowed_path_patterns
# carries git :(glob) glob syntax. (Converting these to :(glob) would break
# directory-prefix forbidding: ':(glob)secrets/' matches only the literal dir
# entry, not files under it.) There is no forbidden_path_patterns glob axis.
forbidden_hit = set()
if forbidden_paths:
    forbidden_hit |= git_lines(["diff", "--name-only", base, "--"] + forbidden_paths)
    forbidden_hit |= git_lines(
        ["ls-files", "--others", "--exclude-standard", "--"] + forbidden_paths
    )

out_of_scope = all_changed - in_scope
forbidden_changed = all_changed & forbidden_hit
violations = out_of_scope | forbidden_changed

if violations:
    print(
        "verify-changed-path-scope: FAILED — changed paths outside declared scope:",
        file=sys.stderr,
    )
    for p in sorted(violations):
        reason = (
            "matches scope.forbidden_paths"
            if p in forbidden_changed
            else "matches no scope.allowed_paths / scope.allowed_path_patterns"
        )
        print(f"  - {p} ({reason})", file=sys.stderr)
    sys.exit(1)

print(
    f"verify-changed-path-scope: OK ({len(all_changed)} changed path(s) within scope)"
)
sys.exit(0)
PY
