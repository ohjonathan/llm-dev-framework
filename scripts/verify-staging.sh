#!/usr/bin/env bash
# verify-staging.sh — staging + path verification helper (v1.7.1, Workstream E).
#
# Catches the path / staging mistakes observed in adopter lifecycles
# BEFORE commit and before D.6 final approval. Distinct from
# verify-artifact-paths.sh (which validates placeholder shapes inside
# manifests) and verify-lifecycle.sh (which validates committed
# receipts after the fact): this verifier inspects git index state +
# working-tree dirt + framework-submodule untracked artifacts in real
# time.
#
# Catches:
#   - expected paths not staged (operator forgot to `git add`);
#   - unexpected paths staged (operator accidentally `git add .`'d
#     a forbidden surface);
#   - review-board artifacts dirtied INSIDE the framework submodule
#     by an adopter lifecycle (the v1.7.1 Workstream A class of bug:
#     paths land under <adopter>/.llm-dev/framework/review-board/
#     instead of <adopter>/review-board/);
#   - framework commands changing adopter or sibling branches without
#     an explicit operator request (branch-state agreement check).
#
# Wired into adopter CI via `scripts/llm-dev verify-staging` (which
# delegates to this script with auto-resolved adopter + framework
# roots). The standalone script is shellcheck-clean and re-usable
# from any CI surface.
#
# Exit codes:
#   0  — every assertion held; summary printed to stdout.
#   1  — at least one hard failure (see stderr for per-check diagnostics).
#   64 — usage error.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage:
  verify-staging.sh [--manifest <path>]
                    [--adopter-root <path>] [--framework-root <path>]
                    [--expect <repo-relative-path>] ...
                    [--forbid <repo-relative-path>] ...
                    [--forbid-unstaged <repo-relative-path>] ...
                    [--summary-untracked]
                    [--allow-submodule-untracked]
                    [--branch-check <repo>=<expected-ref>] ...
                    [--max-untracked <n>]

Adopter staging + path verifier (v1.7.1 Workstream E).

Defaults:
  - When --manifest is supplied and the adopter installs the framework
    under .llm-dev/framework, the default forbid list includes
    `.llm-dev/framework/**` so adopter lifecycles cannot accidentally
    write artifacts inside the submodule.
  - --max-untracked defaults to unset (no threshold).

Exit codes:
  0   pass
  1   one or more failures
  64  usage error
USAGE
}

# -------------------- CLI parsing --------------------

manifest=""
adopter_root_arg=""
framework_root_arg=""
expect_paths=()
forbid_paths=()
forbid_unstaged_paths=()
branch_checks=()
summary_untracked=0
allow_submodule_untracked=0
max_untracked=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --manifest)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing path after --manifest" >&2; exit 64; }
      manifest="$1"
      ;;
    --adopter-root)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing path after --adopter-root" >&2; exit 64; }
      adopter_root_arg="$1"
      ;;
    --framework-root)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing path after --framework-root" >&2; exit 64; }
      framework_root_arg="$1"
      ;;
    --expect)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing path after --expect" >&2; exit 64; }
      expect_paths+=("$1")
      ;;
    --forbid)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing path after --forbid" >&2; exit 64; }
      forbid_paths+=("$1")
      ;;
    --forbid-unstaged)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing path after --forbid-unstaged" >&2; exit 64; }
      forbid_unstaged_paths+=("$1")
      ;;
    --summary-untracked)
      summary_untracked=1
      ;;
    --allow-submodule-untracked)
      allow_submodule_untracked=1
      ;;
    --branch-check)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing arg after --branch-check" >&2; exit 64; }
      branch_checks+=("$1")
      ;;
    --max-untracked)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-staging: missing arg after --max-untracked" >&2; exit 64; }
      max_untracked="$1"
      ;;
    --)
      shift
      break
      ;;
    *)
      echo "verify-staging: unknown argument: $1" >&2
      echo "run with -h for usage" >&2
      exit 64
      ;;
  esac
  shift || true
done

# -------------------- Resolve roots --------------------
#
# adopter_root resolution mirrors scripts/dispatch-family-review.sh's
# find_adopter_root walk-up (which itself is the F31/F32 fix). Use the
# new _lib/adopter_root module as the source of truth so wrapper and
# verifier never disagree about where the adopter boundary is.

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-staging: SKIP (python3 missing)" >&2
  exit 2
fi

resolve_roots="$(python3 - "$bundle" "$adopter_root_arg" "$framework_root_arg" "${manifest}" <<'PY'
import sys
from pathlib import Path

bundle_str, ar_arg, fr_arg, manifest_arg = sys.argv[1:5]
sys.path.insert(0, str(Path(bundle_str) / "scripts" / "_lib"))
from adopter_root import resolve_adopter_root, resolve_framework_root

start = Path(manifest_arg).resolve().parent if manifest_arg else Path.cwd().resolve()
if fr_arg:
    framework_root = Path(fr_arg).expanduser().resolve()
else:
    framework_root = resolve_framework_root(Path(bundle_str))
if ar_arg:
    adopter_root = Path(ar_arg).expanduser().resolve()
else:
    adopter_root = resolve_adopter_root(start)
print(f"{adopter_root}\t{framework_root}")
PY
)"
adopter_root="${resolve_roots%%	*}"
framework_root="${resolve_roots##*	}"

if [[ ! -d "$adopter_root" ]]; then
  echo "verify-staging: adopter root does not exist: $adopter_root" >&2
  exit 1
fi
if [[ ! -d "$framework_root" ]]; then
  echo "verify-staging: framework root does not exist: $framework_root" >&2
  exit 1
fi

# -------------------- Default forbid list --------------------
#
# When the framework is installed at <adopter>/.llm-dev/framework and the
# operator did NOT supply explicit --forbid entries, default-forbid the
# entire submodule so adopter lifecycles cannot accidentally stage
# artifacts inside the framework checkout.

is_submodule_install=0
if [[ -n "$adopter_root" && -n "$framework_root" && "$adopter_root" != "$framework_root" ]]; then
  case "$framework_root" in
    "$adopter_root"/.llm-dev/framework*) is_submodule_install=1 ;;
    "$adopter_root"/frameworks/*)        is_submodule_install=1 ;;
  esac
fi
if [[ ${#forbid_paths[@]} -eq 0 && "$is_submodule_install" -eq 1 ]]; then
  rel="${framework_root#"$adopter_root"/}"
  forbid_paths+=("$rel")
fi

# -------------------- Checks --------------------

failures=0
diagnostics=()

# Helper: is `git` available in adopter_root?
if [[ ! -d "$adopter_root/.git" && ! -f "$adopter_root/.git" ]]; then
  echo "verify-staging: SKIP (adopter root is not a git repo: $adopter_root)" >&2
  exit 2
fi

# --untracked-files=all recurses into untracked directories so the
# submodule-untracked check below sees individual files inside
# .llm-dev/framework/, not just the directory entry. Without this the
# default (normal) collapses untracked directories to a single line
# and the per-file detection below silently misses violations.
cached_status="$(git -C "$adopter_root" status --porcelain=v1 --untracked-files=all 2>/dev/null || true)"

# Build sorted lists of staged / working-tree / untracked paths.
staged_paths="$(
  printf '%s\n' "$cached_status" | awk '/^[MADRCU][ MADRCU?!]/ {print substr($0, 4)}'
)"
working_paths="$(
  printf '%s\n' "$cached_status" | awk '/^[ MADRCU?!][MADRCU?!]/ {print substr($0, 4)}'
)"
untracked_paths="$(
  printf '%s\n' "$cached_status" | awk '/^\?\?/ {print substr($0, 4)}'
)"

path_in_list() {
  local needle="$1" list="$2"
  printf '%s\n' "$list" | grep -F -x -- "$needle" >/dev/null 2>&1
}

path_under_prefix() {
  local path="$1" prefix="$2"
  case "$path" in
    "$prefix"|"$prefix"/*) return 0 ;;
  esac
  return 1
}

# ---- (1) Every --expect path must be staged or dirty ----
for p in "${expect_paths[@]:-}"; do
  [[ -n "$p" ]] || continue
  if path_in_list "$p" "$staged_paths" || path_in_list "$p" "$working_paths" || path_in_list "$p" "$untracked_paths"; then
    echo "  PASS expected: $p" >&2
  else
    echo "  FAIL expected path not staged or dirty: $p" >&2
    diagnostics+=("expected-missing:$p")
    failures=$((failures + 1))
  fi
done

# ---- (2) No --forbid path may be staged ----
for p in "${forbid_paths[@]:-}"; do
  [[ -n "$p" ]] || continue
  while IFS= read -r staged; do
    [[ -z "$staged" ]] && continue
    if path_under_prefix "$staged" "$p"; then
      echo "  FAIL forbidden path staged: $staged (under $p)" >&2
      diagnostics+=("forbidden-staged:$staged")
      failures=$((failures + 1))
    fi
  done <<< "$staged_paths"
done

# ---- (3) No --forbid-unstaged path may be dirty ----
for p in "${forbid_unstaged_paths[@]:-}"; do
  [[ -n "$p" ]] || continue
  while IFS= read -r dirty; do
    [[ -z "$dirty" ]] && continue
    if path_under_prefix "$dirty" "$p"; then
      echo "  FAIL forbidden path dirty: $dirty (under $p)" >&2
      diagnostics+=("forbidden-unstaged:$dirty")
      failures=$((failures + 1))
    fi
  done <<< "$working_paths"
done

# ---- (4) Untracked review-board artifacts inside framework submodule ----
if [[ "$is_submodule_install" -eq 1 && "$allow_submodule_untracked" -eq 0 ]]; then
  fw_rel="${framework_root#"$adopter_root"/}"
  fw_rb_prefix="$fw_rel/review-board"
  while IFS= read -r u; do
    [[ -z "$u" ]] && continue
    if path_under_prefix "$u" "$fw_rb_prefix"; then
      echo "  FAIL review-board artifact untracked inside framework submodule: $u" >&2
      echo "       (adopter lifecycle should write under <adopter>/review-board, not under the framework checkout)" >&2
      diagnostics+=("submodule-untracked:$u")
      failures=$((failures + 1))
    fi
  done <<< "$untracked_paths"
fi

# ---- (5) Branch-state checks ----
for bc in "${branch_checks[@]:-}"; do
  [[ -n "$bc" ]] || continue
  IFS='=' read -r repo expected_ref <<< "$bc"
  [[ -n "$repo" && -n "$expected_ref" ]] || {
    echo "  FAIL --branch-check argument malformed (expected <repo>=<ref>): $bc" >&2
    diagnostics+=("branch-check-malformed:$bc")
    failures=$((failures + 1))
    continue
  }
  case "$repo" in
    adopter)  repo_path="$adopter_root" ;;
    framework) repo_path="$framework_root" ;;
    /*)       repo_path="$repo" ;;
    *)        repo_path="$adopter_root/$repo" ;;
  esac
  if [[ ! -d "$repo_path/.git" && ! -f "$repo_path/.git" ]]; then
    echo "  FAIL --branch-check $repo: not a git repo at $repo_path" >&2
    diagnostics+=("branch-check-no-git:$repo")
    failures=$((failures + 1))
    continue
  fi
  current="$(git -C "$repo_path" rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
  if [[ "$current" == "HEAD" ]]; then
    # detached — compare HEAD oid to expected ref's oid (tag or branch).
    current="$(git -C "$repo_path" rev-parse HEAD 2>/dev/null || true)"
    expected_oid="$(git -C "$repo_path" rev-parse -q --verify "$expected_ref^{commit}" 2>/dev/null || true)"
    if [[ -z "$expected_oid" || "$current" != "$expected_oid" ]]; then
      echo "  FAIL --branch-check $repo: HEAD ($current) is not $expected_ref" >&2
      diagnostics+=("branch-check-mismatch:$repo:$current:$expected_ref")
      failures=$((failures + 1))
    else
      echo "  PASS --branch-check $repo HEAD == $expected_ref" >&2
    fi
  else
    if [[ "$current" != "$expected_ref" ]]; then
      echo "  FAIL --branch-check $repo: on $current, expected $expected_ref" >&2
      diagnostics+=("branch-check-mismatch:$repo:$current:$expected_ref")
      failures=$((failures + 1))
    else
      echo "  PASS --branch-check $repo on $expected_ref" >&2
    fi
  fi
done

# ---- (6) Summary --------------------

if [[ "$summary_untracked" -eq 1 ]]; then
  untracked_count="$(printf '%s\n' "$untracked_paths" | grep -c . || true)"
  echo "verify-staging: untracked file count: ${untracked_count:-0}"
  if [[ -n "${untracked_paths// }" ]]; then
    printf '  %s\n' "$untracked_paths" | grep -v '^  $' || true
  fi
  if [[ -n "$max_untracked" && "$untracked_count" -gt "$max_untracked" ]]; then
    echo "  FAIL untracked file count $untracked_count exceeds --max-untracked $max_untracked" >&2
    diagnostics+=("max-untracked-exceeded:$untracked_count")
    failures=$((failures + 1))
  fi
fi

if [[ "$failures" -gt 0 ]]; then
  echo "verify-staging: FAILED ($failures failure(s)): ${diagnostics[*]}" >&2
  exit 1
fi
echo "verify-staging: PASS (adopter_root=$adopter_root framework_root=$framework_root)"
exit 0
