#!/usr/bin/env bash
# verify-post-d6-scope.sh — fail post-D.6 normative edits unless they
# carry an explicit re-review or non-normative scope-down disposition.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-post-d6-scope.sh --base <git-ref> [--allow-marker-regex <regex>] <path>...

Checks git diff against <git-ref>. Changed markdown/template/spec paths
must contain a disposition marker such as:
  post_d6_change_disposition: re_reviewed
  post_d6_change_disposition: scope_down_non_normative
USAGE
}

base=""
allow_marker='^[[:space:]]*post[_ -]?d6[_ -]?change[_ -]?disposition:[[:space:]]*(re[_ -]?reviewed|scope[_ -]?down[_ -]?non[_ -]?normative)'
paths=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --base)
      shift
      base="${1:-}"
      ;;
    --allow-marker-regex)
      shift
      allow_marker="${1:-}"
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --*)
      usage >&2
      exit 64
      ;;
    *)
      paths+=("$1")
      ;;
  esac
  shift || true
done

if [[ -z "$base" || ${#paths[@]} -eq 0 ]]; then
  usage >&2
  exit 64
fi

if ! git rev-parse --verify "$base^{commit}" >/dev/null 2>&1; then
  echo "verify-post-d6-scope: base ref not found: $base" >&2
  exit 2
fi

changed=()
changed_count=0
while IFS= read -r changed_path; do
  [[ -n "$changed_path" ]] || continue
  changed+=("$changed_path")
  changed_count=$((changed_count + 1))
done < <(git diff --name-only "$base" -- "${paths[@]}")
failures=()
if [[ "$changed_count" -gt 0 ]]; then
  for file in "${changed[@]}"; do
    case "$file" in
      *.md|*.yaml|*.yml) ;;
      *) continue ;;
    esac
    if [[ ! -f "$file" ]]; then
      continue
    fi
    frontmatter="$(
      awk '
        NR == 1 {
          if ($0 !~ /^---[[:space:]]*$/) {
            exit
          }
          in_frontmatter = 1
          next
        }
        in_frontmatter && /^---[[:space:]]*$/ {
          closed = 1
          exit
        }
        in_frontmatter {
          body = body $0 "\n"
        }
        END {
          if (closed) {
            printf "%s", body
          }
        }
      ' "$file"
    )"
    if [[ -n "$frontmatter" ]] && printf '%s\n' "$frontmatter" | grep -qiE "$allow_marker"; then
      continue
    fi
    failures+=("$file")
  done
fi

if [[ ${#failures[@]} -gt 0 ]]; then
  echo "verify-post-d6-scope: FAILED — post-D.6 normative-looking edits lack disposition marker" >&2
  for f in "${failures[@]}"; do
    echo "  - $f" >&2
  done
  exit 1
fi

echo "verify-post-d6-scope: OK ($changed_count changed path(s) inspected)"
