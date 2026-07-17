#!/usr/bin/env bash
set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
nine="9"
pattern="${nine}-field|${nine} fields|all ${nine} fields|${nine}/${nine} fields|${nine} required fields|same ${nine}-field"
failures=0
SCAN_PATHS=()

path_has() {
  local name="$1" dir
  local IFS=:
  for dir in $PATH; do
    [[ -n "$dir" ]] || dir=.
    if [[ -f "$dir/$name" && -x "$dir/$name" ]]; then
      return 0
    fi
  done
  return 1
}

select_backend() {
  local requested="${1:-auto}"
  case "$requested" in
    rg)
      path_has rg || return 127
      printf '%s\n' rg
      ;;
    grep)
      path_has grep || return 127
      printf '%s\n' grep
      ;;
    auto)
      if path_has rg; then
        printf '%s\n' rg
      elif path_has grep; then
        printf '%s\n' grep
      else
        return 127
      fi
      ;;
    *) return 2 ;;
  esac
}

build_inventory() {
  local root="$1" path
  SCAN_PATHS=(
    "$root/manifest"
    "$root/docs/specs"
    "$root/scripts"
    "$root/examples"
    "$root/framework.md"
    "$root/playbook.md"
    "$root/templates"
    "$root/manifests"
    "$root/README.md"
    "$root/ROADMAP.md"
  )
  for path in "$root"/docs/trackers/*.md; do
    case "${path##*/}" in
      v1-10-0-antigravity-cli-migration*.md) ;;
      *) SCAN_PATHS+=("$path") ;;
    esac
  done
  for path in "$root"/docs/v2/trackers/*.md; do
    SCAN_PATHS+=("$path")
  done
  for path in "$root"/docs/v2/specs/*.md; do
    case "${path##*/}" in
      v2-wave0-board-*-verifier-registration.md) ;;
      *) SCAN_PATHS+=("$path") ;;
    esac
  done
}

scan_raw() {
  local backend="$1" expression="$2"
  shift 2
  local path status
  for path in "$@"; do
    if [[ ! -e "$path" ]]; then
      status=2
      echo "issue-187-active-field-count-regression: $backend operational error (status $status): missing path $path" >&2
      return "$status"
    fi
  done
  if [[ "$backend" == rg ]]; then
    status=0
    rg -n -e "$expression" -- "$@" || status=$?
  else
    status=0
    grep -R -nE -e "$expression" -- "$@" || status=$?
  fi
  if [[ "$status" -ge 2 ]]; then
    echo "issue-187-active-field-count-regression: $backend operational error (status $status)" >&2
  fi
  return "$status"
}

run_sweep() {
  local root="$1" requested="${2:-auto}" backend status
  if backend="$(select_backend "$requested")"; then
    :
  else
    status=$?
    echo "issue-187-active-field-count-regression: $requested backend selection failed with status $status" >&2
    return "$status"
  fi
  build_inventory "$root"
  status=0
  scan_raw "$backend" "$pattern" "${SCAN_PATHS[@]}" || status=$?
  if [[ "$status" -eq 0 ]]; then
    echo "issue-187-active-field-count-regression: stale field-count reference found" >&2
    return 1
  fi
  if [[ "$status" -eq 1 ]]; then
    return 0
  fi
  return "$status"
}

outcome() {
  local kind="$1" label="$2"
  echo "  $kind [i150-187] $label"
  [[ "$kind" != FAIL ]] || failures=$((failures + 1))
}

make_tree() {
  local root="$1" dir
  mkdir -p \
    "$root/manifest" "$root/docs/specs" "$root/scripts" "$root/examples" \
    "$root/templates" "$root/manifests" "$root/docs/trackers" \
    "$root/docs/v2/trackers" "$root/docs/v2/specs" "$root/docs/handoffs" \
    "$root/docs/v2/handoffs" "$root/docs/logs" "$root/docs/reviews" \
    "$root/docs/retros" "$root/review-board"
  printf '%s\n' clean >"$root/framework.md"
  printf '%s\n' clean >"$root/playbook.md"
  printf '%s\n' clean >"$root/README.md"
  printf '%s\n' clean >"$root/ROADMAP.md"
  for dir in manifest docs/specs scripts examples templates manifests; do
    printf '%s\n' clean >"$root/$dir/clean.txt"
  done
  printf '%s\n' clean >"$root/docs/trackers/live.md"
  printf '%s\n' clean >"$root/docs/v2/trackers/live.md"
  printf '%s\n' clean >"$root/docs/v2/specs/live-spec.md"
}

tmp_root="$(mktemp -d "${TMPDIR:-/tmp}/i150-187.XXXXXX")"
trap '[[ -n "${tmp_root:-}" && -d "$tmp_root" ]] && rm -rf "$tmp_root"' EXIT
stale="${nine}-field"

# S1
root="$tmp_root/s1"; make_tree "$root"
if run_sweep "$root" auto >/dev/null 2>&1; then outcome PASS "clean live-shaped tree passes"; else outcome FAIL "clean live-shaped tree passes"; fi

# S2
root="$tmp_root/s2"; make_tree "$root"; printf '%s\n' "$stale" >"$root/README.md"
if run_sweep "$root" auto >/dev/null 2>&1; then outcome FAIL "stale README.md fails"; else outcome PASS "stale README.md fails"; fi

# S3
root="$tmp_root/s3"; make_tree "$root"; printf '%s\n' "$stale" >"$root/ROADMAP.md"
if run_sweep "$root" auto >/dev/null 2>&1; then outcome FAIL "stale ROADMAP.md fails"; else outcome PASS "stale ROADMAP.md fails"; fi

# S4
root="$tmp_root/s4"; make_tree "$root"; printf '%s\n' "$stale" >"$root/docs/trackers/live.md"
if run_sweep "$root" auto >/dev/null 2>&1; then outcome FAIL "stale active doc fails"; else outcome PASS "stale active doc fails"; fi

# S5
root="$tmp_root/s5"; make_tree "$root"
printf '%s\n' "$stale" >"$root/CHANGELOG.md"
for path in \
  docs/handoffs/old.md docs/v2/handoffs/closure.md docs/logs/old.md \
  docs/reviews/old.md docs/retros/old.md review-board/evidence.md \
  docs/trackers/v1-10-0-antigravity-cli-migration.md \
  docs/v2/specs/v2-wave0-board-a-verifier-registration.md \
  docs/v2/specs/v2-wave0-board-b-verifier-registration.md \
  docs/v2/specs/v2-wave0-board-c-verifier-registration.md; do
  printf '%s\n' "$stale" >"$root/$path"
done
if run_sweep "$root" auto >/dev/null 2>&1; then outcome PASS "excluded historical categories stay clean"; else outcome FAIL "excluded historical categories stay clean"; fi

# S6/S7
if command -v rg >/dev/null 2>&1; then
  root="$tmp_root/s6"; make_tree "$root"; printf '%s\n' "$stale" >"$root/README.md"; build_inventory "$root"
  set +e; scan_raw rg "$pattern" "${SCAN_PATHS[@]}" >/dev/null 2>&1; rg_status=$?; scan_raw grep "$pattern" "${SCAN_PATHS[@]}" >/dev/null 2>&1; grep_status=$?; set -e
  if [[ "$rg_status" -eq 0 && "$grep_status" -eq 0 ]]; then outcome PASS "rg and grep backends agree on stale input"; else outcome FAIL "rg and grep backends agree on stale input"; fi
  root="$tmp_root/s7"; make_tree "$root"; build_inventory "$root"
  set +e; scan_raw rg "$pattern" "${SCAN_PATHS[@]}" >/dev/null 2>&1; rg_status=$?; scan_raw grep "$pattern" "${SCAN_PATHS[@]}" >/dev/null 2>&1; grep_status=$?; set -e
  if [[ "$rg_status" -eq 1 && "$grep_status" -eq 1 ]]; then outcome PASS "rg and grep backends agree on clean input"; else outcome FAIL "rg and grep backends agree on clean input"; fi
else
  outcome SKIP "rg and grep backends agree on stale input"
  outcome SKIP "rg and grep backends agree on clean input"
fi

# S8
root="$tmp_root/s8"; make_tree "$root"; mkdir -p "$tmp_root/grep-only-bin"
ln -s "$(command -v grep)" "$tmp_root/grep-only-bin/grep"
set +e
selected="$(PATH="$tmp_root/grep-only-bin" select_backend auto)"; select_status=$?
build_inventory "$root"; PATH="$tmp_root/grep-only-bin" scan_raw grep "$pattern" "${SCAN_PATHS[@]}" >/dev/null 2>&1; clean_status=$?
set -e
if [[ "$select_status" -eq 0 && "$selected" == grep && "$clean_status" -eq 1 ]]; then outcome PASS "rg-less PATH selects and executes the grep backend"; else outcome FAIL "rg-less PATH selects and executes the grep backend"; fi

# S9
set +e; diag="$(scan_raw grep "$pattern" "$tmp_root/nonexistent" 2>&1)"; status=$?; set -e
if [[ "$status" -ge 2 && "$diag" == *grep* && "$diag" == *"status $status"* ]]; then outcome PASS "grep operational error fails closed with a backend diagnostic"; else outcome FAIL "grep operational error fails closed with a backend diagnostic"; fi

# S10
if command -v rg >/dev/null 2>&1; then
  set +e; diag="$(scan_raw rg "$pattern" "$tmp_root/nonexistent-rg" 2>&1)"; status=$?; set -e
  if [[ "$status" -ge 2 && "$diag" == *rg* && "$diag" == *"status $status"* ]]; then outcome PASS "rg operational error fails closed with a backend diagnostic"; else outcome FAIL "rg operational error fails closed with a backend diagnostic"; fi
else
  outcome SKIP "rg operational error fails closed with a backend diagnostic"
fi

# S11
root="$tmp_root/s11"; make_tree "$root"; printf '%s\n' "$stale" >"$root/manifests/slice.yaml"
if run_sweep "$root" auto >/dev/null 2>&1; then outcome FAIL "stale manifests root fails"; else outcome PASS "stale manifests root fails"; fi

# S12
root="$tmp_root/s12"; make_tree "$root"; printf '%s\n' "$stale" >"$root/docs/v2/specs/active-spec.md"; printf '%s\n' "$stale" >"$root/docs/v2/specs/v2-wave0-board-a-verifier-registration.md"
if run_sweep "$root" auto >/dev/null 2>&1; then outcome FAIL "stale active v2 spec fails"; else outcome PASS "stale active v2 spec fails"; fi

if [[ "$failures" -gt 0 ]]; then
  echo "issue-187-active-field-count-regression: self-tests failed ($failures)" >&2
  exit 1
fi

run_sweep "$bundle" auto
