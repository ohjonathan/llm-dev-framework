#!/usr/bin/env bash
# verify-gate-commands.sh — v1.11
#
# Executes the commands declared in a manifest's
# scope.cardinality_assertions[] and gate_prerequisites[].verification
# entries, asserts each produces the declared expectation, and reports
# pass/fail per entry. Pairs with verify-adopter.sh — verify-adopter
# validates manifest STRUCTURE + semantic invariants; this script
# validates that the declared commands actually WORK against the
# adopter's workspace.
#
# v1.11 (issue #64 item 3):
#   - `--category <name>` (repeatable) filters executed rows to the
#     named gate categories (test / scope / cardinality /
#     verdict-presence / blocker-closure / branch). Cardinality
#     assertions run under the pseudo-category `cardinality`.
#   - When the manifest declares `gate_env[]`, the env table is printed
#     BEFORE any command executes; a `required: true` entry without a
#     `default` that is unset in the caller environment fails closed
#     with an `environment-setup` classification and NO gate commands
#     execute — an environment-setup failure must never be misread as
#     a product-behavior failure. Declared defaults are exported for
#     the duration of the run and reported. FAIL rows whose command
#     references a defaulted/unset declared variable get an env hint.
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

# v1.11.1: strict mode. Previously `set -u` only — a failing python
# extraction below left an empty rows/env file and the script continued
# to a clean "OK (0 passed)" exit (false pass on malformed manifests).
# Every intentionally-tolerated non-zero site is explicitly guarded.
set -euo pipefail

manifest=""
category_filters=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    --category)
      shift
      if [[ -z "${1:-}" ]]; then
        echo "verify-gate-commands: --category requires a value" >&2
        exit 2
      fi
      category_filters="$category_filters $1"
      ;;
    -h|--help)
      sed -n '2,42p' "$0"
      exit 0
      ;;
    *)
      echo "verify-gate-commands: unknown argument: $1" >&2
      echo "usage: bash scripts/verify-gate-commands.sh --manifest <path> [--category <name>]..." >&2
      exit 2
      ;;
  esac
  shift || true
done

if [[ -z "$manifest" || ! -r "$manifest" ]]; then
  echo "verify-gate-commands: --manifest <path> required and must be readable" >&2
  exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-gate-commands: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-gate-commands: SKIP (python3 pyyaml missing)" >&2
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
env_file="$(mktemp)"
trap 'rm -f "$rows_file" "$env_file"' EXIT

# Emit a newline-delimited TSV on stdout:
#   type<TAB>category<TAB>id<TAB>command<TAB>expect
# `type` is cardinality|gate (display label); `category` is the gate's
# six-category field, or the pseudo-category `cardinality` for
# cardinality assertions (the --category filter operates on this).
rows_rc=0
python3 - "$manifest" <<'PY' > "$rows_file" || rows_rc=$?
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
        print(f"cardinality\tcardinality\t{name}\t{cmd}\t{expect}")

# Gate prerequisites
for gp in (m.get("gate_prerequisites") or []):
    gid = gp.get("id", "<no-id>")
    gcat = gp.get("category", "<no-category>")
    ver = gp.get("verification") or {}
    cmd = ver.get("command", "")
    expect = ver.get("expect", "")
    if cmd and expect:
        print(f"gate\t{gcat}\t{gid}\t{cmd}\t{expect}")
PY
if [[ "$rows_rc" -ne 0 ]]; then
  echo "verify-gate-commands: FAILED — could not extract gate rows from manifest (malformed YAML?): $manifest" >&2
  exit 2
fi

# gate_env rows (v1.11+, issue #64 item 3):
#   name<TAB>required<TAB>default-or-marker<TAB>scope<TAB>example
env_extract_rc=0
python3 - "$manifest" <<'PY' > "$env_file" || env_extract_rc=$?
import sys, yaml

NO_DEFAULT = "__NO_DEFAULT__"

path = sys.argv[1]
with open(path) as f:
    m = yaml.safe_load(f)

for entry in (m.get("gate_env") or []):
    name = entry.get("name", "")
    if not name:
        continue
    required = "true" if entry.get("required") else "false"
    default = entry.get("default", NO_DEFAULT)
    if default is None:
        default = NO_DEFAULT
    scope = entry.get("scope") or "both"
    example = entry.get("example") or f"{name}=<value>"
    print(f"{name}\t{required}\t{default}\t{scope}\t{example}")
PY
if [[ "$env_extract_rc" -ne 0 ]]; then
  echo "verify-gate-commands: FAILED — could not extract gate_env from manifest (malformed YAML?): $manifest" >&2
  exit 2
fi

# ---------------------------------------------------------------------------
# gate_env phase (v1.11+): print the table, reject reserved names, apply
# declared defaults, and fail closed on required-unset BEFORE any gate
# command executes.
# ---------------------------------------------------------------------------
env_rc=0
env_names_defaulted_or_unset=""
if [[ -s "$env_file" ]]; then
  echo "verify-gate-commands: declared gate environment (gate_env, v1.11.0+):"
  printf '  %-24s %-9s %-6s %s\n' "NAME" "REQUIRED" "SCOPE" "STATE"
  while IFS=$'\t' read -r name required default scope example; do
    [[ -z "$name" ]] && continue
    # Reserved-name denylist (defense-in-depth alongside
    # verify-gate-environment.sh; schema pattern cannot express this).
    case "$name" in
      PATH|IFS|BASH_ENV|ENV|PYTHONSTARTUP|LD_*|DYLD_*)
        echo "  FAIL  env/$name — gate-env-reserved-name: $name may not be declared in gate_env"
        env_rc=1
        continue
        ;;
    esac
    if [[ -n "${!name:-}" ]]; then
      printf '  %-24s %-9s %-6s %s\n' "$name" "$required" "$scope" "set (caller environment)"
    elif [[ "$default" != "__NO_DEFAULT__" ]]; then
      printf '  %-24s %-9s %-6s %s\n' "$name" "$required" "$scope" "unset (default \"$default\" available)"
      export "$name=$default"
      echo "  note: $name unset — declared default \"$default\" applied for this run"
      env_names_defaulted_or_unset="$env_names_defaulted_or_unset $name"
    elif [[ "$required" == "true" && ( "$scope" == "gate" || "$scope" == "both" ) ]]; then
      printf '  %-24s %-9s %-6s %s\n' "$name" "$required" "$scope" "UNSET — required"
      echo "  FAIL  env/$name — environment-setup: required gate_env variable unset. Set it, e.g.: $example. This is an environment-setup failure, NOT a product-behavior failure."
      env_rc=1
      env_names_defaulted_or_unset="$env_names_defaulted_or_unset $name"
    else
      printf '  %-24s %-9s %-6s %s\n' "$name" "$required" "$scope" "unset (optional)"
      env_names_defaulted_or_unset="$env_names_defaulted_or_unset $name"
    fi
  done < "$env_file"
  echo
  if [[ $env_rc -ne 0 ]]; then
    echo "verify-gate-commands: FAILED — environment-setup. NO gate commands executed; fix the environment and re-run. This failure class is environment-setup, NOT product-behavior."
    exit 1
  fi
fi

# Append an env hint to a FAIL row when the failed command references a
# declared gate_env variable that was defaulted or remains unset.
env_hint() {
  local cmd="$1"
  local name
  for name in $env_names_defaulted_or_unset; do
    if [[ "$cmd" == *"\$$name"* || "$cmd" == *"\${$name"* || "$cmd" == *"$name="* ]]; then
      echo "        hint: possible environment-setup failure — gate_env $name (run scripts/verify-gate-environment.sh --manifest $manifest)"
    fi
  done
}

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
  # Gate commands are EXPECTED to fail for exit-nonzero rows; the
  # `|| exit_code=$?` guard keeps a failing command from killing the
  # runner under `set -e`.
  exit_code=0
  out="$(eval "$cmd" </dev/null 2>&1)" || exit_code=$?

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
      # No early-exit consumers on $out pipelines anywhere in this
      # function: under pipefail an early exit (awk `exit`, head -1,
      # grep -q) SIGPIPEs the printf on >pipe-buffer output and turns
      # a matching row into a spurious 141 failure. Consumers read all
      # input instead.
      trimmed="$(printf '%s' "$out" | awk 'NR==1 {sub(/[[:space:]]+$/, ""); print}')"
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
      # grep -c (not -q) so grep reads all input — see pipefail note in
      # the literal: branch. Count discarded; only the exit status used.
      if printf '%s' "$out" | grep -cE "$pattern" >/dev/null; then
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
      # D.4 fix for D.2 review ADV-3: a malformed threshold (e.g. bare
      # "gte:") used to be coerced to 0 by [[ -ge ]] and false-pass.
      # Fail closed as a malformed expectation instead; schema
      # validation rejects this shape in the full suite, this guards
      # the standalone runner.
      if ! [[ "$n" =~ ^-?[0-9]+$ ]]; then
        failed=$((failed + 1))
        rc=1
        echo "  FAIL  $category/$id — malformed numeric expectation '$expect' (threshold must be an integer)"
        return
      fi
      local got
      got="$(printf '%s' "$out" | awk 'NR==1 {gsub(/[[:space:]]/, ""); print}')"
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
if [[ -n "$category_filters" ]]; then
  echo "verify-gate-commands: category filter:$category_filters"
fi
echo

while IFS=$'\t' read -r rtype gcat id cmd expect; do
  [[ -z "$rtype" ]] && continue
  if [[ -n "$category_filters" ]]; then
    case " $category_filters " in
      *" $gcat "*) ;;
      *) continue ;;
    esac
  fi
  failed_before=$failed
  check_row "$rtype" "$id" "$cmd" "$expect"
  if [[ $failed -gt $failed_before ]]; then
    env_hint "$cmd"
  fi
done < "$rows_file"

# rows_file cleanup handled by trap above.

echo
if [[ $rc -eq 0 ]]; then
  echo "verify-gate-commands: OK ($passed passed)"
else
  echo "verify-gate-commands: FAILED ($passed passed, $failed failed)"
fi
exit $rc
