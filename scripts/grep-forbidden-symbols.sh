#!/usr/bin/env bash
# grep-forbidden-symbols.sh — v1.11.0
#
# Exemption-aware forbidden-symbol scan over the manifest's runtime
# surfaces (issue #64 item 4; 3rd adopter recurrence: "NO octokit"
# comments and ghp_-shaped fake tokens tripping literal gates).
#
# Symbols come from scope.forbidden_symbols[] (entries are ERE, passed
# VERBATIM — adopter manifests carry pre-escaped regex like
# 'requests\.'; re-escaping would break them) plus any --symbol args.
# The scan surface is scope.allowed_paths + scope.allowed_path_patterns
# (as pathspecs), reusing the prose exclusions of
# scripts/grep-code-only.sh. scope.forbidden_symbol_exemptions[]
# entries append ':(exclude)<path>' pathspecs; per-symbol exemptions
# are honored by partitioning — symbols sharing the same applicable
# exemption set are scanned together with that exclusion set.
#
# Exempted matches are never silent: every run recounts them and prints
# `suppressed: N match(es) across M exempted path(s)` when N>0.
# Comments are NOT exempt — cite the gate id instead of the forbidden
# literal (templates/07-final-approval-gate.md § Forbidden-symbol
# hygiene).
#
# Usage:
#   bash scripts/grep-forbidden-symbols.sh --manifest <path> \
#     [--symbol <ere>]... [--show-suppressed]
#
# Exit codes:
#   0 — no non-exempt matches (or nothing to scan)
#   1 — at least one non-exempt match on a runtime surface
#   2 — usage error, python3/pyyaml missing, unreadable manifest, or
#       git grep failure

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  echo "usage: grep-forbidden-symbols.sh --manifest <path> [--symbol <ere>]... [--show-suppressed]" >&2
}

manifest=""
show_suppressed=0
extra_symbols=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    --symbol)
      shift
      if [[ -z "${1:-}" ]]; then
        echo "grep-forbidden-symbols: missing pattern after --symbol" >&2
        exit 2
      fi
      extra_symbols+=("$1")
      ;;
    --show-suppressed)
      show_suppressed=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "grep-forbidden-symbols: unknown argument: $1" >&2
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
  echo "grep-forbidden-symbols: cannot read manifest: $manifest" >&2
  exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "grep-forbidden-symbols: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "grep-forbidden-symbols: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

python3 - "$here" "$manifest" "$show_suppressed" ${extra_symbols[@]+"${extra_symbols[@]}"} <<'PY'
import os
import re
import subprocess
import sys

import yaml

here, manifest_path, show_flag = sys.argv[1], sys.argv[2], sys.argv[3]
cli_symbols = sys.argv[4:]
show_suppressed = show_flag == "1"

try:
    with open(manifest_path) as f:
        manifest = yaml.safe_load(f) or {}
except (OSError, yaml.YAMLError) as exc:
    print(f"grep-forbidden-symbols: cannot read manifest: {exc}", file=sys.stderr)
    sys.exit(2)

scope = manifest.get("scope") or {}

symbols = []
for sym in list(scope.get("forbidden_symbols") or []) + list(cli_symbols):
    if isinstance(sym, str) and sym and sym not in symbols:
        symbols.append(sym)

if not symbols:
    print("grep-forbidden-symbols: nothing to scan (no forbidden_symbols declared)")
    sys.exit(0)

scan_pathspecs = [p for p in (scope.get("allowed_paths") or []) if isinstance(p, str) and p]
scan_pathspecs += [
    f":(glob){p}"
    for p in (scope.get("allowed_path_patterns") or [])
    if isinstance(p, str) and p
]

exemptions = [
    e
    for e in (scope.get("forbidden_symbol_exemptions") or [])
    if isinstance(e, dict) and isinstance(e.get("path"), str) and e.get("path")
]

grep_code_only = os.path.join(here, "grep-code-only.sh")


def run_grep(pattern, pathspecs):
    proc = subprocess.run(
        ["bash", grep_code_only, pattern, *pathspecs],
        capture_output=True,
        text=True,
    )
    if proc.returncode >= 2:
        sys.stderr.write(proc.stderr)
        print(
            f"grep-forbidden-symbols: git grep failed (exit {proc.returncode})",
            file=sys.stderr,
        )
        sys.exit(2)
    return [line for line in proc.stdout.splitlines() if line]


def applicable_exemption_paths(symbol):
    paths = []
    for ex in exemptions:
        ex_symbols = ex.get("symbols")
        if not ex_symbols or symbol in ex_symbols:
            if ex["path"] not in paths:
                paths.append(ex["path"])
    return paths


# Partition: symbols sharing the same applicable exemption set are
# scanned together with that exclusion set.
groups = {}
group_order = []
for sym in symbols:
    key = tuple(sorted(applicable_exemption_paths(sym)))
    if key not in groups:
        groups[key] = []
        group_order.append(key)
    groups[key].append(sym)

failing = []
for key in group_order:
    pattern = "|".join(f"({sym})" for sym in groups[key])
    pathspecs = list(scan_pathspecs) + [f":(exclude){p}" for p in key]
    for line in run_grep(pattern, pathspecs):
        if line not in failing:
            failing.append(line)

# Always recount suppressed matches inside exempted paths so the
# declared coverage reduction stays visible.
suppressed_lines = []
suppressed_paths = []
for ex in exemptions:
    ex_symbols = ex.get("symbols")
    covered = [s for s in symbols if not ex_symbols or s in ex_symbols]
    if not covered:
        continue
    pattern = "|".join(f"({sym})" for sym in covered)
    lines = run_grep(pattern, [ex["path"]])
    if lines and ex["path"] not in suppressed_paths:
        suppressed_paths.append(ex["path"])
    for line in lines:
        if line not in suppressed_lines:
            suppressed_lines.append(line)

COMMENT_LEAD = re.compile(r"^[ \t]*(#|//|\*|<!--|--|;)")


def line_content(match_line):
    # git grep -n output: file:line:content
    parts = match_line.split(":", 2)
    return parts[2] if len(parts) == 3 else match_line


exit_code = 0
if failing:
    for line in failing:
        print(line)
    if any(COMMENT_LEAD.match(line_content(line)) for line in failing):
        print(
            'hint: match looks like a comment. Comments are NOT exempt — rewrite to '
            'cite the gate id (e.g. "no direct GitHub SDK — see G-scope-1") instead '
            "of the forbidden literal. See templates/07-final-approval-gate.md "
            "§ Forbidden-symbol hygiene."
        )
    exit_code = 1

if exemptions and suppressed_lines:
    print(
        f"suppressed: {len(suppressed_lines)} match(es) across "
        f"{len(suppressed_paths)} exempted path(s) "
        "(scope.forbidden_symbol_exemptions) — coverage reduction is declared, not silent"
    )
    if show_suppressed:
        for line in suppressed_lines:
            print(line)

if exit_code == 0:
    print("grep-forbidden-symbols: OK (no non-exempt matches on runtime surfaces)")
sys.exit(exit_code)
PY
