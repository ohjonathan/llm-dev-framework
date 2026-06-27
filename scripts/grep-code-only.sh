#!/usr/bin/env bash
# grep-code-only.sh — v2.0 (I91 comment-aware)
#
# Canonical helper for scope-lock greps that must scan CODE paths only
# and must not false-positive on legitimate prose citations of the
# pattern (e.g., a spec that documents `sqlite3.connect` in a
# negative-space exclusion paragraph while the code correctly avoids
# the call). Wraps `git grep` with default exclusions for documentation
# / review-artifact surfaces.
#
# Usage:
#   bash scripts/grep-code-only.sh [--code-only] <pattern> [<pathspec> ...]
#
#   --code-only (alias --strip-comments)
#       Comment-aware mode (issue #91). EXCLUDES documentation by PATH
#       as always, AND additionally drops a matched line when the
#       pattern matches ONLY inside a CODE COMMENT on that line (a
#       gate-trigger token sitting in a `# …` / `-- …` / `/* … */`
#       comment tail). A line is KEPT whenever the pattern still matches
#       in the line's CODE region (outside any comment) — so a real code
#       hit is never suppressed by an adjacent comment. See the hard
#       invariant below.
#
# Exit behavior mirrors `git grep`:
#   0 — at least one match in code paths (in --code-only mode: at least
#       one match that is NOT comment-only).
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
# ---------------------------------------------------------------------
# THE ONE HARD INVARIANT (issue #91, Board F charter):
#   Comment/prose can NEVER SUPPRESS a genuine code-only gate hit.
#   * convenience direction — a trigger token that appears ONLY inside a
#     comment is not counted (no false cardinality hit);
#   * dangerous direction — if the SAME token also appears in real CODE
#     (outside a comment, or on any other line), the gate STILL FIRES.
#   The safe rule is "when in doubt, COUNT it": a token is dropped ONLY
#   when it is UNAMBIGUOUSLY in a comment tail. A `#` inside a string
#   literal, a `#!` shebang, a `--flag` argument, or any construct whose
#   comment boundary cannot be proven is treated as CODE and counts.
#   We fail TOWARD firing the gate.
# ---------------------------------------------------------------------
#
# Addresses D7 FL-gate-spec-scope + FL-gate-scope-3 (G-scope-1 /
# G-scope-3 false-positived on spec / tracker prose because the
# pattern covered both code AND prose in a single `grep -rE`), and
# issue #91 (cardinality / keyword gates colliding with descriptive
# comments INSIDE code files).

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  echo "usage: grep-code-only.sh [--code-only] <pattern> [<pathspec> ...]" >&2
}

code_only=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --code-only|--strip-comments)
      code_only=1
      shift
      ;;
    --)
      shift
      break
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --*)
      echo "grep-code-only: unknown option: $1" >&2
      usage
      exit 2
      ;;
    *)
      break
      ;;
  esac
done

if [[ $# -lt 1 ]]; then
  usage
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

run_git_grep() {
  if [[ ${#extra_paths[@]} -eq 0 ]]; then
    git grep -nE "$pattern" -- "${exclusions[@]}"
  else
    git grep -nE "$pattern" -- "${extra_paths[@]}" "${exclusions[@]}"
  fi
}

if [[ "$code_only" -eq 0 ]]; then
  # Legacy whole-line behavior (path exclusions only). exec preserves
  # the original v1.3 exit-code contract exactly.
  if [[ ${#extra_paths[@]} -eq 0 ]]; then
    exec git grep -nE "$pattern" -- "${exclusions[@]}"
  else
    exec git grep -nE "$pattern" -- "${extra_paths[@]}" "${exclusions[@]}"
  fi
fi

# --------------------------------------------------------------------
# Comment-aware mode (issue #91).
#
# git grep -nE prints `path:line:content`. The Python helper computes
# each matched line's CODE REGION (the source with any UNAMBIGUOUS comment
# tail removed) and re-tests the ORIGINAL gate pattern against that code
# region using the SAME engine the gate fired under (`grep -E`, POSIX
# ERE) — NOT Python `re`. A line is KEPT iff the code region still matches;
# lines whose ONLY match lay in a comment tail are dropped. Using the
# gate's own engine for the re-test removes the ERE-vs-Python-`re` dialect
# gap, so POSIX bracket classes (`[[:space:]]`, `[[:alpha:]]`, …) can no
# longer cause a real code hit to be suppressed by a same-line comment.
#
# git grep exits 1 when there are no matches; in that case there is
# nothing to post-filter and we propagate exit 1 (scope-lock intact).
# git grep exits >=2 on real error; we propagate that verbatim.
# --------------------------------------------------------------------

raw_matches="$(run_git_grep)"
grep_rc=$?

if [[ "$grep_rc" -ge 2 ]]; then
  exit "$grep_rc"
fi
if [[ "$grep_rc" -eq 1 ]]; then
  # No matches at all.
  exit 1
fi

# Post-filter the raw matches. The Python helper prints surviving
# (non-comment-only) lines on stdout and exits 0 if any survived, 1 if
# all matched lines were comment-only, >=2 on internal error.
printf '%s\n' "$raw_matches" | python3 "$here/_lib/strip_comments.py" --pattern "$pattern"
exit $?
