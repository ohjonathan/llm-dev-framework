#!/usr/bin/env bash
# post-rebase-tracker-restamp.sh — v1.3
#
# Rewrites stale SHA citations in a tracker's Evidence column after the
# branch has been rebased (typically onto a post-sibling-merge main
# under the parallel-execution protocol). Matches pre-rebase commits to
# post-rebase commits by **commit-message subject** — subjects are
# stable across rebase unless the rebase intentionally rewords.
#
# Addresses D7 §What-broke #6 (tracker cited pre-rebase SHAs after the
# rebase onto post-D5+D6 main; no framework sweep re-stamped them).
# Proven pattern; this script mechanizes it.
#
# Usage:
#   bash scripts/post-rebase-tracker-restamp.sh --tracker <tracker-path>
#
# Invariants:
#   - Run on the post-rebase branch (current HEAD is the rebased tip).
#   - Pre-rebase commits must still be reachable in the object store
#     (git's reflog keeps them for ~90 days by default; a freshly-
#     rebased state qualifies).
#
# Exit codes:
#   0  — all stale SHAs rewritten cleanly (or the tracker had no stale
#        SHAs to begin with).
#   1  — at least one stale SHA could not be resolved (no matching
#        subject on the post-rebase branch, or ambiguous matches).
#        The tracker is partially rewritten; unresolved SHAs logged.
#   64 — usage error.

set -u

tracker=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --tracker)
      shift
      tracker="${1:-}"
      ;;
    -h|--help)
      sed -n '2,30p' "$0"
      exit 0
      ;;
    *)
      echo "post-rebase-tracker-restamp: unknown argument: $1" >&2
      echo "usage: bash scripts/post-rebase-tracker-restamp.sh --tracker <path>" >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ -z "$tracker" ]]; then
  echo "post-rebase-tracker-restamp: --tracker <path> is required" >&2
  exit 64
fi
if [[ ! -w "$tracker" ]]; then
  echo "post-rebase-tracker-restamp: tracker $tracker is not writable" >&2
  exit 64
fi

# Collect unique SHA-like tokens (7-40 hex chars, lowercase) from the tracker.
# Uppercase and mixed-case SHAs are rare in git output; lowercase-only keeps
# false-positive risk low on incidental hex strings.
# Portable read-loop form (macOS default bash 3.2 lacks `mapfile`).
candidates=()
while IFS= read -r _line; do
  [[ -n "$_line" ]] && candidates+=("$_line")
done < <(grep -oE '\b[0-9a-f]{7,40}\b' "$tracker" | sort -u)

rewrites=0
unresolved=0

if [[ ${#candidates[@]} -eq 0 ]]; then
  echo "post-rebase-tracker-restamp: no SHA-like tokens in $tracker; nothing to do."
  exit 0
fi

for sha in "${candidates[@]}"; do
  # Fast path: SHA already on current branch → nothing to rewrite.
  if git merge-base --is-ancestor "$sha" HEAD 2>/dev/null; then
    continue
  fi

  # Is the SHA reachable at all (object present)?
  if ! git cat-file -e "${sha}^{commit}" 2>/dev/null; then
    # Not a commit or not reachable — likely false positive
    # (incidental hex string, not a SHA). Skip silently.
    continue
  fi

  # Pull the pre-rebase commit's subject.
  subject="$(git log -1 --format='%s' "$sha" 2>/dev/null)"
  if [[ -z "$subject" ]]; then
    continue
  fi

  # Look up post-rebase SHAs on HEAD with the same subject. `--fixed-strings`
  # makes the --grep match literal (avoids regex-special chars in subjects).
  # Portable read-loop form.
  matches=()
  while IFS= read -r _m; do
    [[ -n "$_m" ]] && matches+=("$_m")
  done < <(git log HEAD --format='%H' --grep="$subject" --fixed-strings | head -5)

  if [[ ${#matches[@]} -eq 0 ]]; then
    echo "post-rebase-tracker-restamp: no post-rebase SHA on HEAD with subject '$subject' (pre-rebase SHA $sha) — leaving as-is, manual review required." >&2
    unresolved=$((unresolved + 1))
    continue
  elif [[ ${#matches[@]} -gt 1 ]]; then
    echo "post-rebase-tracker-restamp: ${#matches[@]} post-rebase SHAs on HEAD with subject '$subject' (pre-rebase SHA $sha) — ambiguous, leaving as-is." >&2
    unresolved=$((unresolved + 1))
    continue
  fi

  new_sha="${matches[0]}"

  # Preserve the original's length (7-char short SHAs stay short).
  replacement="${new_sha:0:${#sha}}"

  # v1.3 CLAUDE-BLK-3 + CLAUDE-SF-13 closure: use Python re.sub for
  # the word-boundary substitution (BSD sed on macOS does NOT
  # interpret `\b` as a word boundary; it treats the escape as
  # literal `b`, producing silent no-ops). Python's re `\b` works
  # cross-platform. Also: cmp the file before/after and only
  # increment rewrites if the content actually changed — closes the
  # counting-masks-failure defect where the old script reported
  # rewrites>0 on a no-op sed.
  pre_hash="$(python3 -c 'import hashlib,sys; print(hashlib.sha1(open(sys.argv[1],"rb").read()).hexdigest())' "$tracker")"

  if python3 - "$tracker" "$sha" "$replacement" <<'PY'
import re, sys
path, sha, repl = sys.argv[1], sys.argv[2], sys.argv[3]
with open(path) as f:
    content = f.read()
new_content = re.sub(r"\b" + re.escape(sha) + r"\b", repl, content)
with open(path, "w") as f:
    f.write(new_content)
PY
  then
    post_hash="$(python3 -c 'import hashlib,sys; print(hashlib.sha1(open(sys.argv[1],"rb").read()).hexdigest())' "$tracker")"
    if [[ "$pre_hash" == "$post_hash" ]]; then
      echo "post-rebase-tracker-restamp: $sha not found via \\b word-boundary in $tracker (no change) — skip" >&2
      unresolved=$((unresolved + 1))
      continue
    fi
  else
    echo "post-rebase-tracker-restamp: python3 re.sub failed for $sha" >&2
    unresolved=$((unresolved + 1))
    continue
  fi

  rewrites=$((rewrites + 1))
  echo "post-rebase-tracker-restamp: $sha -> $replacement ($subject)"
done

echo "post-rebase-tracker-restamp: rewrites=$rewrites unresolved=$unresolved"

if [[ $unresolved -gt 0 ]]; then
  exit 1
fi
exit 0
