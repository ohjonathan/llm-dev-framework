#!/usr/bin/env bash
# grep-code-only.sh — v1.3
#
# Canonical helper for scope-lock greps that must scan CODE paths only
# and must not false-positive on legitimate prose citations of the
# pattern (e.g., a spec that documents `sqlite3.connect` in a
# negative-space exclusion paragraph while the code correctly avoids
# the call). Wraps `git grep` with default exclusions for documentation
# / review-artifact surfaces.
#
# Usage:
#   bash scripts/grep-code-only.sh <pattern> [<pathspec> ...]
#
# Exit behavior mirrors `git grep`:
#   0 — at least one match in code paths.
#   1 — no matches (scope-lock intact).
#   ≥2 — error (invalid pattern, not a git repo, etc.).
#
# Default path exclusions (applied as pathspec `:(exclude)` entries):
#   docs/, *.md, *.markdown, README*, CHANGELOG*, ROADMAP*, PROVENANCE*,
#   frameworks/*/docs/, examples/*.md, review-board/
#
# Additional <pathspec> args (if given) restrict the scan further;
# they are unioned with the default code-only scope via git-grep
# pathspec semantics.
#
# Addresses D7 FL-gate-spec-scope + FL-gate-scope-3 (G-scope-1 /
# G-scope-3 false-positived on spec / tracker prose because the
# pattern covered both code AND prose in a single `grep -rE`).

set -u

if [[ $# -lt 1 ]]; then
  echo "usage: grep-code-only.sh <pattern> [<pathspec> ...]" >&2
  exit 2
fi

pattern="$1"
shift

# Default exclusions — prose / documentation / review-artifact surfaces.
exclusions=(
  ':(exclude)docs/'
  ':(exclude)*.md'
  ':(exclude)*.markdown'
  ':(exclude)README*'
  ':(exclude)CHANGELOG*'
  ':(exclude)ROADMAP*'
  ':(exclude)PROVENANCE*'
  ':(exclude)frameworks/*/docs/'
  ':(exclude)examples/*.md'
  ':(exclude)review-board/'
)

# Apply caller-provided pathspecs (if any) as a restriction; otherwise
# default to all files minus exclusions.
extra_paths=("$@")

if [[ ${#extra_paths[@]} -eq 0 ]]; then
  exec git grep -nE "$pattern" -- "${exclusions[@]}"
else
  exec git grep -nE "$pattern" -- "${extra_paths[@]}" "${exclusions[@]}"
fi
