#!/usr/bin/env bash
# verify-defense-in-isolation.sh — V2-I125 / EH-15-C mechanical guard.
#
# The defense-in-isolation convention (issue #125) holds that "a declared
# defense that no test exercises in isolation is treated as absent." This
# verifier ships the mandatory, promoted EH-15-C lint of that program: a
# deterministic, code-aware guard against UNAUTHORIZED raw SQLite connection
# construction, plus the executable must-fire / defense-in-isolation fixture
# that proves the guard actually fires (is non-vacuous).
#
# It does two things:
#   1. Runs scripts/_lib/raw_sqlite_scan.py over the repository. The scanner
#      parses every tracked *.py (and the Python embedded in *.sh here-docs /
#      `python3 -c`) to an AST — so docstrings, string literals, comments and
#      Markdown prose never match — and fails closed unless every detected raw
#      connect is on the exact-path, purpose-justified allowlist
#      (manifest/raw-sqlite-connect-allowlist.tsv).
#   2. Runs the must-fire fixture (examples/defense-in-isolation/fixture.py),
#      which proves each supported connect/alias form fires, negative controls
#      (comment/docstring/string/Markdown/bare-import) do not, the policy fails
#      closed on malformed data, neutering the detection lets an unauthorized
#      connect through (non-vacuity), and each detection layer fires in
#      isolation while the other is disabled.
#
# FULLY LOCAL / CREDENTIAL-FREE: pure python over local files; it never shells
# to a provider. (The orchestrator owns registration in verify-all.sh; this
# script does NOT register itself.)
#
# Exit convention (matches verify-all.sh):
#   0 — guard passed and the fixture passed
#   2 — a required dependency is missing (treated as SKIP by verify-all)
#   1 — the guard found an unauthorized connect, the policy was malformed, or
#       the fixture failed

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
root="$bundle"

usage() {
  cat >&2 <<'USAGE'
usage: bash scripts/verify-defense-in-isolation.sh [--root <repo-root>]
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --root)
      shift
      root="${1:-}"
      [[ -n "$root" ]] || { echo "verify-defense-in-isolation: missing path after --root" >&2; exit 64; }
      ;;
    -h|--help) usage; exit 0 ;;
    *) usage; exit 64 ;;
  esac
  shift || true
done

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-defense-in-isolation: SKIP (python3 missing)" >&2
  exit 2
fi

scanner="$bundle/scripts/_lib/raw_sqlite_scan.py"
allowlist="$bundle/manifest/raw-sqlite-connect-allowlist.tsv"
fixture="$bundle/examples/defense-in-isolation/fixture.py"

fail=0
for f in "$scanner" "$allowlist" "$fixture"; do
  if [[ ! -f "$f" ]]; then
    echo "verify-defense-in-isolation: missing required file: $f" >&2
    fail=1
  fi
done
[[ "$fail" -eq 0 ]] || exit 1

# 1. Guard over the repository.
if ! python3 "$scanner" --root "$root" --allowlist "$allowlist"; then
  echo "verify-defense-in-isolation: raw-sqlite guard FAILED (see above)" >&2
  exit 1
fi

# 2. Must-fire / defense-in-isolation fixture.
python3 "$fixture"
rc=$?
if [[ "$rc" -eq 2 ]]; then
  echo "verify-defense-in-isolation: fixture SKIP" >&2
  exit 2
elif [[ "$rc" -ne 0 ]]; then
  echo "verify-defense-in-isolation: fixture FAILED (exit=$rc)" >&2
  exit 1
fi

echo "verify-defense-in-isolation: PASS"
exit 0
