#!/usr/bin/env bash
# Regression coverage for the comment-aware (--code-only) mode of
# scripts/grep-code-only.sh (issue #91 — cardinality / keyword gates
# colliding with descriptive comments INSIDE code files).
#
# The ONE hard invariant under test (Board F charter):
#   comment/prose can NEVER SUPPRESS a genuine code-only gate hit.
#     * dangerous direction — a trigger token in BOTH a comment AND real
#       code STILL FIRES the gate on the code hit;
#     * convenience direction — a token ONLY in a comment is not counted;
#     * a token inside a STRING LITERAL is code (counts), not a comment.
#
# This fixture builds a throwaway git repo (git grep needs a work tree)
# and exercises grep-code-only.sh end to end.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/grep-code-only.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1; then
  echo "grep-code-only-comment-aware-fixture: SKIP (python3 missing)"
  exit 0
fi
if ! command -v git >/dev/null 2>&1; then
  echo "grep-code-only-comment-aware-fixture: SKIP (git missing)"
  exit 0
fi

repo="$tmp/repo"
mkdir -p "$repo"
git init -q "$repo"
git -C "$repo" config user.email "fixture@example.invalid"
git -C "$repo" config user.name "Fixture"

# --- the dangerous-direction proof -----------------------------------
# `octokit` appears BOTH in a comment AND in real code. The gate MUST
# still fire on the code line; the comment occurrence must be ignored
# for counting. The shebang line (`#!`) is code, never a comment.
printf '#!/usr/bin/env bash\n# NO octokit allowed in this file\noctokit_client_init()\n' \
  >"$repo/dangerous.sh"

# Same defect on ONE line: code call + comment mention of the token.
printf 'use_octokit()  # octokit reference, see G-scope-1\n' \
  >"$repo/dangerous-sameline.sh"

# --- the convenience proof -------------------------------------------
# `octokit` appears ONLY inside comments — no code occurrence anywhere.
# Comment-aware mode must report NOTHING (no false cardinality hit).
printf '#!/usr/bin/env bash\n# octokit is forbidden here; cite G-scope-1\necho approved\n' \
  >"$repo/convenience.sh"

# --- the string-literal proof ----------------------------------------
# `octokit` sits inside a STRING LITERAL with a trailing real comment.
# A string literal is CODE — the line must be counted (fail toward
# firing). The `#` inside the string must NOT be mistaken for a comment.
printf 'msg = "octokit is not allowed"  # explanatory note only\n' \
  >"$repo/stringlit.py"

# --- SQL comment syntaxes --------------------------------------------
# `--` line comment (only) -> dropped; `--` after code -> fires.
printf 'SELECT forbidden FROM t; -- harmless note\n' >"$repo/code-then-comment.sql"
printf 'SELECT 1;\n-- forbidden appears only in this comment\n' >"$repo/comment-only.sql"
# `/* ... */` inline block comment (only) -> dropped.
printf 'SELECT 2; /* forbidden in block comment */\n' >"$repo/block-only.sql"

git -C "$repo" add -A
git -C "$repo" commit -qm "seed comment-aware fixtures"

failures=0

run() {
  # Run the helper inside the throwaway repo. Capture rc without
  # tripping set -e.
  local out rc=0
  out="$(cd "$repo" && bash "$script" "$@" 2>&1)" || rc=$?
  printf '%s' "$out"
  return "$rc"
}

assert() {
  # assert <label> <expected-rc> <must-contain|""> <must-not-contain|""> -- <args...>
  local label="$1" exp_rc="$2" must="$3" mustnot="$4"
  shift 4
  [[ "$1" == "--" ]] && shift
  local out rc=0
  out="$(run "$@")" || rc=$?
  local ok=1
  [[ "$rc" -eq "$exp_rc" ]] || ok=0
  if [[ -n "$must" ]] && ! grep -qF "$must" <<<"$out"; then ok=0; fi
  if [[ -n "$mustnot" ]] && grep -qF "$mustnot" <<<"$out"; then ok=0; fi
  if [[ "$ok" -eq 1 ]]; then
    echo "  PASS $label"
  else
    echo "  FAIL $label (rc=$rc exp=$exp_rc)"
    echo "    --- output ---"
    printf '    %s\n' "${out//$'\n'/$'\n'    }"
    failures=$((failures + 1))
  fi
}

# 1. DANGEROUS DIRECTION: token in comment AND code (different lines) ->
#    gate FIRES on the code line; comment line is NOT reported.
assert "dangerous direction fires on real code hit (multi-line)" 0 \
  "dangerous.sh:3:octokit_client_init()" "NO octokit allowed" \
  -- --code-only 'octokit' dangerous.sh

# 2. DANGEROUS DIRECTION, same line: code call + comment mention ->
#    line is KEPT because the code region still matches.
assert "dangerous direction fires when code + comment share a line" 0 \
  "use_octokit()" "" \
  -- --code-only 'octokit' dangerous-sameline.sh

# 3. CONVENIENCE: token ONLY in comments -> nothing reported, rc=1.
assert "convenience direction does not count comment-only token" 1 \
  "" "octokit" \
  -- --code-only 'octokit' convenience.sh

# 4. STRING LITERAL: token in a string -> counts as code (rc=0).
assert "string-literal occurrence counts as code (not a comment)" 0 \
  "stringlit.py:1:" "" \
  -- --code-only 'octokit' stringlit.py

# 5. SQL `--` after code -> fires.
assert "SQL code before -- comment fires" 0 \
  "code-then-comment.sql:1:" "" \
  -- --code-only 'forbidden' code-then-comment.sql

# 6. SQL `--` comment-only -> dropped.
assert "SQL -- comment-only token is not counted" 1 \
  "" "forbidden" \
  -- --code-only 'forbidden' comment-only.sql

# 7. SQL `/* ... */` block comment-only -> dropped.
assert "SQL block-comment-only token is not counted" 1 \
  "" "forbidden" \
  -- --code-only 'forbidden' block-only.sql

# 8. Whole-repo scan: across ALL files the gate still fires because real
#    code hits exist (dangerous + string-literal + sql code lines). The
#    convenience / comment-only files must NOT contribute lines.
assert "repo-wide scan fires on real hits, drops comment-only files" 0 \
  "octokit_client_init()" "octokit is forbidden here" \
  -- --code-only 'octokit'

# 9. LEGACY mode unchanged: without --code-only, the comment line is
#    still reported (backwards compatibility for callers that want the
#    raw whole-line behavior).
assert "legacy mode (no flag) still reports comment lines" 0 \
  "dangerous.sh:2:# NO octokit allowed" "" \
  -- 'octokit' dangerous.sh

if [[ "$failures" -gt 0 ]]; then
  echo "grep-code-only-comment-aware-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "grep-code-only-comment-aware-fixture: PASS"
