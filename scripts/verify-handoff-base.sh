#!/usr/bin/env bash
# verify-handoff-base.sh — fetch remote main and confirm a handoff's
# declared base is fresh before implementation starts.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-handoff-base.sh --handoff <path> [--repo <path>] [--remote origin] [--branch main]

The handoff must contain one of:
  handoff_base_sha: <sha>
  handoff_base_ref: <sha>
  base_sha: <sha>
USAGE
}

handoff=""
repo="."
remote="origin"
branch="main"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --handoff) shift; handoff="${1:-}" ;;
    --repo) shift; repo="${1:-}" ;;
    --remote) shift; remote="${1:-}" ;;
    --branch) shift; branch="${1:-}" ;;
    -h|--help) usage; exit 0 ;;
    --*) usage >&2; exit 64 ;;
    *) usage >&2; exit 64 ;;
  esac
  shift || true
done

if [[ -z "$handoff" || ! -r "$handoff" ]]; then
  echo "verify-handoff-base: --handoff <readable-path> is required" >&2
  exit 64
fi
if ! git -C "$repo" rev-parse --show-toplevel >/dev/null 2>&1; then
  echo "verify-handoff-base: --repo is not a git repository: $repo" >&2
  exit 64
fi

declared="$(
  python3 - "$handoff" <<'PY'
import re
import sys
text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
patterns = [
    r"^handoff_base_sha:\s*([0-9a-f]{7,40})\s*$",
    r"^handoff_base_ref:\s*([0-9a-f]{7,40})\s*$",
    r"^base_sha:\s*([0-9a-f]{7,40})\s*$",
]
for pat in patterns:
    m = re.search(pat, text, re.MULTILINE | re.IGNORECASE)
    if m:
        print(m.group(1))
        break
PY
)"

if [[ -z "$declared" ]]; then
  echo "verify-handoff-base: no handoff_base_sha / handoff_base_ref / base_sha found in $handoff" >&2
  exit 1
fi

git -C "$repo" fetch --quiet "$remote" "$branch"
remote_sha="$(git -C "$repo" rev-parse "$remote/$branch")"
declared_full="$(git -C "$repo" rev-parse "$declared^{commit}" 2>/dev/null || true)"

if [[ -z "$declared_full" ]]; then
  echo "verify-handoff-base: declared base is not a commit in repo: $declared" >&2
  exit 1
fi
if [[ "$declared_full" != "$remote_sha" ]]; then
  echo "verify-handoff-base: FAILED — handoff base $declared_full is stale; $remote/$branch is $remote_sha" >&2
  exit 1
fi

echo "verify-handoff-base: OK ($remote/$branch at $remote_sha)"
