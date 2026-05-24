#!/usr/bin/env bash
# verify-gate-commands.sh — v1.3
#
# Executes the commands declared in a manifest's
# scope.cardinality_assertions[] and gate_prerequisites[].verification
# entries, asserts each produces the declared expectation, and reports
# pass/fail per entry. Pairs with verify-adopter.sh — verify-adopter
# validates manifest STRUCTURE + semantic invariants; this script
# validates that the declared commands actually WORK against the
# adopter's workspace.
#
# Addresses folio F-056 (v1.2.0 slice 6b.1 shipped with 2 of 12
# cardinality-gate commands pointing at nonexistent test paths;
# verify-adopter passed schema+P3+gate-categories+artifact-paths but
# didn't execute the commands; caught by 2-lens direct-run at D.2).
#
# **Adopter-side tool.** Not wired into the bundle's `verify-all.sh`
# by default because the bundle's example manifests reference paths
# that only exist in adopter workspaces (`src/currency/`, `pytest
# tests/...`). Run manually at 0-setup against your own manifest:
#
#   bash scripts/verify-gate-commands.sh --manifest <path>
#
# Exit codes:
#   0  — every command executed and matched its expectation.
#   1  — at least one command failed (exited non-zero when expected
#        to pass, or produced wrong output).
#   2  — manifest unreadable, python3/pyyaml unavailable, or a
#        command itself was malformed.

set -u

manifest=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    -h|--help)
      sed -n '2,30p' "$0"
      exit 0
      ;;
    *)
      echo "verify-gate-commands: unknown argument: $1" >&2
      echo "usage: bash scripts/verify-gate-commands.sh --manifest <path>" >&2
      exit 2
      ;;
  esac
  shift || true
done

if [[ -z "$manifest" || ! -r "$manifest" ]]; then
  echo "verify-gate-commands: --manifest <path> required and must be readable" >&2
  exit 2
fi

# CLAUDE-SF-4 warning banner (v1.3+): this script EXECUTES manifest-
# declared command strings via `eval`. Any adopter running it against
# a vendored or sibling manifest is running those commands with their
# own permissions. Print the warning unconditionally on start so the
# operator has no "I didn't realize" defense.
cat >&2 <<BANNER
==============================================================================
WARNING: verify-gate-commands.sh executes manifest-declared commands verbatim
         via the shell (bash `eval`). Only run against a manifest you trust.
         Malicious or buggy commands will execute with your shell's permissions.
         Manifest: $manifest
==============================================================================
BANNER

# CLAUDE-SF-4 mktemp (v1.3+): replace /tmp/<pid> with mktemp to avoid
# TOCTOU symlink-race on multi-user hosts. Previous pattern could be
# pre-planted as a symlink to an arbitrary path and tricked into
# overwriting.
rows_file="$(mktemp)"
trap 'rm -f "$rows_file"' EXIT

# Emit a newline-delimited TSV on stdout: category<TAB>id<TAB>command<TAB>expect
python3 - "$manifest" <<'PY' > "$rows_file"
import sys, yaml

path = sys.argv[1]
with open(path) as f:
    m = yaml.safe_load(f)

# Cardinality assertions
for ca in ((m.get("scope") or {}).get("cardinality_assertions") or []):
    name = ca.get("name", "<unnamed>")
    cmd = ca.get("command", "")
    expect = ca.get("expect", "")
    if cmd and expect:
        print(f"cardinality\t{name}\t{cmd}\t{expect}")

# Gate prerequisites
for gp in (m.get("gate_prerequisites") or []):
    gid = gp.get("id", "<no-id>")
    ver = gp.get("verification") or {}
    cmd = ver.get("command", "")
    expect = ver.get("expect", "")
    if cmd and expect:
        print(f"gate\t{gid}\t{cmd}\t{expect}")
PY

rc=0
passed=0
failed=0

# Evaluate one <command, expect> pair; echo a per-row result.
check_row() {
  local category="$1"
  local id="$2"
  local cmd="$3"
  local expect="$4"

  local out exit_code
  # Detach stdin from the evaluated command so it cannot consume the
  # rows_file that the caller's `while read ... < "$rows_file"` loop is
  # iterating over. Without this, any gate command that reads stdin
  # (e.g., a pipeline whose first stage reads from FD 0) will silently
  # advance the rows_file read position and cause subsequent rows to
  # be skipped — only the rows before the first stdin-consuming command
  # would execute, with no diagnostic. (PR #38 review finding.)
  out="$(eval "$cmd" </dev/null 2>&1)"
  exit_code=$?

  case "$expect" in
    exit-0)
      if [[ $exit_code -eq 0 ]]; then
        passed=$((passed + 1))
        echo "  PASS  $category/$id — $expect"
      else
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — expected exit-0, got exit-$exit_code"
      fi
      ;;
    exit-nonzero)
      if [[ $exit_code -ne 0 ]]; then
        passed=$((passed + 1))
        echo "  PASS  $category/$id — $expect"
      else
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — expected exit-nonzero, got exit-0"
      fi
      ;;
    empty)
      if [[ -z "$(printf '%s' "$out" | tr -d '[:space:]')" ]]; then
        passed=$((passed + 1))
        echo "  PASS  $category/$id — $expect"
      else
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — expected empty, got non-empty: ${out:0:80}"
      fi
      ;;
    literal:*)
      local needle="${expect#literal:}"
      local trimmed
      trimmed="$(printf '%s' "$out" | awk 'NR==1 {sub(/[[:space:]]+$/, ""); print; exit}')"
      if [[ "$trimmed" == "$needle" ]]; then
        passed=$((passed + 1))
        echo "  PASS  $category/$id — $expect"
      else
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — expected literal '$needle', got '$trimmed'"
      fi
      ;;
    regex:*)
      local pattern="${expect#regex:}"
      if printf '%s' "$out" | grep -qE "$pattern"; then
        passed=$((passed + 1))
        echo "  PASS  $category/$id — $expect"
      else
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — expected regex '$pattern' match, got '${out:0:80}'"
      fi
      ;;
    gte:*|lte:*|eq:*)
      local op="${expect%%:*}"
      local n="${expect#*:}"
      local got
      got="$(printf '%s' "$out" | head -1 | tr -d '[:space:]')"
      if ! [[ "$got" =~ ^-?[0-9]+$ ]]; then
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — expected integer, got '$got'"
        return
      fi
      local ok=0
      case "$op" in
        gte) [[ "$got" -ge "$n" ]] && ok=1 ;;
        lte) [[ "$got" -le "$n" ]] && ok=1 ;;
        eq)  [[ "$got" -eq "$n" ]] && ok=1 ;;
      esac
      if [[ $ok -eq 1 ]]; then
        passed=$((passed + 1))
        echo "  PASS  $category/$id — $expect (got $got)"
      else
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — expected $expect, got $got"
      fi
      ;;
    *)
      failed=$((failed + 1))
      rc=1
      echo "  FAIL  $category/$id — unknown expectation shape: $expect"
      ;;
  esac
}

echo "verify-gate-commands: executing cardinality + gate-prerequisite commands from $manifest"
echo

while IFS=$'\t' read -r category id cmd expect; do
  [[ -z "$category" ]] && continue
  check_row "$category" "$id" "$cmd" "$expect"
done < "$rows_file"

# rows_file cleanup handled by trap above.

echo
if [[ $rc -eq 0 ]]; then
  echo "verify-gate-commands: OK ($passed passed)"
else
  echo "verify-gate-commands: FAILED ($passed passed, $failed failed)"
fi
exit $rc
