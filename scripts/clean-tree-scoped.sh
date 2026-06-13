#!/usr/bin/env bash
# clean-tree-scoped.sh — v1.11.0
#
# Deliverable-scoped clean-tree check for branch-category gates
# (issue #64 item 1; the company-os G-branch-2 incident, where a
# repo-wide `git status --porcelain` gate tripped on ambient untracked
# noise from sibling sessions and had to be hand-rescoped). Checks ONLY
# deliverable-owned surfaces; ambient files outside the scoped pathspec
# are ignored by design.
#
# Usage:
#   bash scripts/clean-tree-scoped.sh --manifest <path> [--print-pathspec]
#
# Positive pathspec derivation:
#   * scope.cleanliness.pathspecs, verbatim, when non-empty (overrides
#     derivation entirely); ELSE:
#       - scope.allowed_paths verbatim
#       - each scope.allowed_path_patterns entry as ':(glob)<pattern>'
#       - each artifacts.* string value with every <placeholder> run
#         (regex `<[a-z_]+>`) replaced by '*', emitted as
#         ':(glob)<glob>' (NOT the bare dirname — docs/reviews/ is
#         shared across deliverables)
#       - tracker.path when present
#     Deduped, order preserved.
#   * scope.cleanliness.exclude_pathspecs entries are appended
#     normalized to ':(exclude)...' (prefix added when missing).
#
# Works when scope.cleanliness is absent entirely (pure derivation).
#
# --print-pathspec prints the exact `git status --porcelain -- ...`
# command (shell-quoted) and exits 0 without running it.
#
# Exit codes:
#   0 — scoped working tree clean (or --print-pathspec)
#   1 — dirty entries inside deliverable scope
#   2 — python3/pyyaml missing, unreadable manifest, or not a git repo

set -u

usage() {
  echo "usage: clean-tree-scoped.sh --manifest <path> [--print-pathspec]" >&2
}

manifest=""
print_pathspec=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    --print-pathspec)
      print_pathspec=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "clean-tree-scoped: unknown argument: $1" >&2
      usage
      exit 2
      ;;
  esac
  shift || true
done

if [[ -z "$manifest" ]]; then
  usage
  exit 2
fi
if [[ ! -r "$manifest" ]]; then
  echo "clean-tree-scoped: cannot read manifest: $manifest" >&2
  exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "clean-tree-scoped: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "clean-tree-scoped: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "clean-tree-scoped: not inside a git work tree" >&2
  exit 2
fi

tmp_out="$(mktemp)"
trap 'rm -f "$tmp_out"' EXIT

# Emit the derived pathspec list NUL-delimited (positives first, then
# normalized excludes), so entries with spaces survive intact.
if ! python3 - "$manifest" >"$tmp_out" <<'PY'
import re
import sys

import yaml

manifest_path = sys.argv[1]
try:
    with open(manifest_path) as f:
        manifest = yaml.safe_load(f) or {}
except (OSError, yaml.YAMLError) as exc:
    print(f"clean-tree-scoped: cannot read manifest: {exc}", file=sys.stderr)
    sys.exit(2)

scope = manifest.get("scope") or {}
cleanliness = scope.get("cleanliness") or {}

pathspecs = []
seen = set()


def add(spec):
    if isinstance(spec, str) and spec and spec not in seen:
        seen.add(spec)
        pathspecs.append(spec)


declared = [p for p in (cleanliness.get("pathspecs") or []) if isinstance(p, str) and p]
if declared:
    for spec in declared:
        add(spec)
else:
    for path in scope.get("allowed_paths") or []:
        add(path)
    for pattern in scope.get("allowed_path_patterns") or []:
        if isinstance(pattern, str) and pattern:
            add(f":(glob){pattern}")
    placeholder = re.compile(r"<[a-z_]+>")
    for value in (manifest.get("artifacts") or {}).values():
        if isinstance(value, str) and value:
            add(f":(glob){placeholder.sub('*', value)}")
    tracker_path = (manifest.get("tracker") or {}).get("path")
    if isinstance(tracker_path, str) and tracker_path:
        add(tracker_path)

if not pathspecs:
    print(
        "clean-tree-scoped: no positive pathspecs derivable "
        "(scope.cleanliness.pathspecs, scope.allowed_paths, artifacts, tracker all empty)",
        file=sys.stderr,
    )
    sys.exit(2)

for spec in cleanliness.get("exclude_pathspecs") or []:
    if not isinstance(spec, str) or not spec:
        continue
    if not spec.startswith(":(exclude)"):
        spec = f":(exclude){spec}"
    add(spec)

sys.stdout.write("\0".join(pathspecs) + "\0")
PY
then
  exit 2
fi

pathspecs=()
while IFS= read -r -d '' spec; do
  pathspecs+=("$spec")
done <"$tmp_out"

if [[ ${#pathspecs[@]} -eq 0 ]]; then
  echo "clean-tree-scoped: internal error: empty pathspec list" >&2
  exit 2
fi

# Single-quote shell quoting that preserves the raw pathspec text
# (printf %q backslash-escapes `:(glob)` magic into noise).
shquote() {
  local s=$1
  printf "'%s'" "${s//\'/\'\\\'\'}"
}

if [[ "$print_pathspec" -eq 1 ]]; then
  cmd="git status --porcelain --"
  for spec in "${pathspecs[@]}"; do
    cmd+=" $(shquote "$spec")"
  done
  printf '%s\n' "$cmd"
  exit 0
fi

if ! status_out="$(git status --porcelain -- "${pathspecs[@]}")"; then
  echo "clean-tree-scoped: git status failed for the derived pathspec" >&2
  exit 2
fi

if [[ -z "$status_out" ]]; then
  echo "clean-tree-scoped: OK (scoped working tree clean)"
  exit 0
fi

count="$(printf '%s\n' "$status_out" | wc -l | tr -d '[:space:]')"
echo "clean-tree-scoped: DIRTY ($count entries inside deliverable scope):"
printf '%s\n' "$status_out"
echo "clean-tree-scoped: ambient files outside the scoped pathspec are ignored by design (scope.cleanliness, v1.11.0+)"
exit 1
