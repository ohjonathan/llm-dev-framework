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

# --- D.4 REGRESSIONS: codex Board-F Reject + glm RC --------------------
# Each of these is a DANGEROUS-direction suppression proven against the
# pre-D.4 parser (code/string hit silently dropped). Every code/string
# case MUST yield rc=0 with the matching line preserved.

# (D.4-1a) Shell mid-word `#`: `allow#octokit` is ONE word; the `#` is
# NOT a comment leader. The token is CODE and must be counted.
printf 'echo allow#octokit\n' >"$repo/midword.sh"

# (D.4-1b) Shell parameter expansion `${value#octokit}` — the `#` is the
# remove-prefix operator, not a comment. CODE; must be counted.
# shellcheck disable=SC2016  # the literal ${...} text IS the fixture content
printf 'echo "${value#octokit}"\n' >"$repo/param.sh"

# (D.4r3-1) codex r3 blocker: shell parameter LENGTH expansion `${#octokit}`.
# The `#` IMMEDIATELY AFTER `{` is the length operator, NOT a comment. The
# pre-r3 parser had `{` in the word-boundary set AND no `${…}` span guard,
# so it misclassified the `#` as a comment leader, truncated the code region
# to `echo $`, and SUPPRESSED the real `octokit` code hit (dangerous-direction
# violation). UNQUOTED here so the `#` is not merely inside `"…"`. CODE; rc=0.
# shellcheck disable=SC2016  # the literal ${#...} text IS the fixture content
printf 'echo ${#octokit}\n' >"$repo/param-len.sh"

# (D.4r3-1b) Unquoted prefix-strip `${value#octokit}` (no surrounding `"…"`):
# the `#` inside `${…}` is the remove-prefix operator, code via the span
# guard (not merely via quote-tracking). CODE; rc=0.
# shellcheck disable=SC2016  # the literal ${...} text IS the fixture content
printf 'echo ${value#octokit}\n' >"$repo/param-strip.sh"

# (D.4r3-1c) Unquoted longest-prefix-strip `${value##octokit}` — same rule.
# CODE; rc=0.
# shellcheck disable=SC2016  # the literal ${...} text IS the fixture content
printf 'echo ${value##octokit}\n' >"$repo/param-strip2.sh"

# (D.4r3-1d) CONVENIENCE contrast: a REAL `#` comment AFTER a balanced
# `${x}` expansion. The span closes at `}` (depth back to 0), then the
# whitespace+`#` is a genuine comment leader; the token lives only in that
# comment. Code region is `echo ${x} ` -> no match -> dropped (rc=1).
# shellcheck disable=SC2016  # the literal ${...} text IS the fixture content
printf 'echo ${x}  # octokit only in this real comment\n' >"$repo/param-then-comment.sh"

# (D.4-1c) Escaped `\#octokit` — the backslash escapes the `#`, so it is
# a literal, not a comment leader. CODE; must be counted.
printf 'echo \\#octokit\n' >"$repo/escaped.sh"

# (D.4-2a) Shell here-doc body — a `# octokit` INSIDE a here-doc is
# string/document content, not a comment. Must be counted (rc=0).
printf 'cat <<EOF\n# octokit lives in this heredoc body\nEOF\n' >"$repo/heredoc.sh"

# (D.4-2a') Quoted here-doc terminator `<<'\''EOF'\''` — same rule.
printf 'cat <<'\''END'\''\n# octokit in a quoted heredoc\nEND\n' >"$repo/heredoc-quoted.sh"

# (D.4-2b) Python triple-quoted string body — a `# octokit` inside a
# `"""..."""` block is STRING content, not a comment. Must be counted.
printf 'DOC = """\n# octokit appears in this docstring\n"""\n' >"$repo/triple.py"

# (D.4-2b') Convenience contrast: a REAL python `#` comment (NOT inside a
# string) with a token-only occurrence -> dropped (rc=1).
printf 'x = 1  # octokit only in this real comment\n' >"$repo/pycomment.py"

# (D.4-3) Unterminated `/* octokit` — ambiguous/unterminated block
# construct. Per the safe rule it COUNTS (the close may be on an unseen
# later line). Must be counted (rc=0), never silently dropped.
printf 'const x = 1; /* octokit\n' >"$repo/unterminated.js"

# (D.4-4, glm finding #2) POSIX character class in the pattern: git grep
# (ERE) accepts `[[:space:]]`, Python `re` does not match it the same
# way. A real code hit found by git grep must NOT be suppressed merely
# because the re-test engine disagrees about the dialect. No comment on
# the line at all. Must be counted (rc=0).
printf '  family: agy\n' >"$repo/posixclass.sh"

# (D.4 convenience polish) Multi-line C block comment whose OPENER also
# matches: opener line counts (unterminated->safe), body line drops, a
# real code hit after the close counts.
printf '/* octokit opens here\nstill octokit inside block\n*/ octokit_call()\n' >"$repo/mlblock.js"

# --- D.4 ROUND 2: codex+glm POSIX-class SAME-LINE-COMMENT suppression ---
# Root cause: the round-1 parser re-tested the code region with Python
# `re`, which mis-handles POSIX bracket classes (`[[:space:]]` parses as
# the char set `[:space]`). A real CODE hit found by `git grep -E` was
# dropped when a same-line comment also contained a string the broken
# Python class happened to match. The fix re-tests the code region with
# the SAME engine the gate uses (`grep -E`), so these all preserve.

# (D.4r2-1) codex's EXACT repro. `family: agy` is real code; the trailing
# comment `# family:sagy` is the only thing Python `re`'s broken
# `[[:space:]]` class matched. The CODE region `family: agy` still matches
# under `grep -E`, so the line MUST be kept (rc=0).
printf 'family: agy  # family:sagy\n' >"$repo/posix-sameline.sh"

# (D.4r2-2) `[[:alpha:]]` real code hit with a trailing comment. The code
# region `role = admin` matches; keep (rc=0).
printf 'role = admin  # role: guest\n' >"$repo/posix-alpha.py"

# (D.4r2-3) `[[:digit:]]` real code hit with a trailing comment. The code
# region `port = 8080` matches; keep (rc=0).
printf 'port = 8080  # port=00\n' >"$repo/posix-digit.py"

# (D.4r2-4) CONVENIENCE contrast: a POSIX-class pattern that matches ONLY
# inside the comment (no code occurrence). The code region `echo hi` does
# NOT match under `grep -E`, so the line is dropped (rc=1).
printf 'echo hi  # family: agy lives here\n' >"$repo/posix-convenience.sh"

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

# ---------------------------------------------------------------------
# D.4 REGRESSION ASSERTIONS — each FAILED on the pre-D.4 parser
# (dangerous-direction suppression) and must PASS now. Every "code or
# string occurrence" case asserts rc=0 with the line PRESERVED; the one
# real-comment contrast case asserts rc=1.
# ---------------------------------------------------------------------

# D.4-1a Shell mid-word `#` is CODE (codex blocker 1).
assert "[D.4] shell mid-word # (allow#octokit) is code, not a comment" 0 \
  "midword.sh:1:echo allow#octokit" "" \
  -- --code-only 'octokit' midword.sh

# D.4-1b Shell parameter expansion ${value#octokit} is CODE.
# shellcheck disable=SC2016  # asserting on the literal ${...} expansion text
assert "[D.4] shell parameter expansion \${value#octokit} is code" 0 \
  'param.sh:1:echo "${value#octokit}"' "" \
  -- --code-only 'octokit' param.sh

# D.4r3-1 codex r3 blocker: parameter LENGTH expansion ${#octokit} is CODE.
# Pre-r3 this rc=1 (real code hit suppressed); post-r3 rc=0, line preserved.
# shellcheck disable=SC2016  # asserting on the literal ${#...} expansion text
assert "[D.4r3] shell parameter LENGTH expansion \${#octokit} is code (codex r3)" 0 \
  'param-len.sh:1:echo ${#octokit}' "" \
  -- --code-only 'octokit' param-len.sh

# D.4r3-1b Unquoted ${value#octokit} (no surrounding quotes) is CODE.
# shellcheck disable=SC2016  # asserting on the literal ${...} expansion text
assert "[D.4r3] unquoted prefix-strip \${value#octokit} is code" 0 \
  'param-strip.sh:1:echo ${value#octokit}' "" \
  -- --code-only 'octokit' param-strip.sh

# D.4r3-1c Unquoted ${value##octokit} (longest-prefix) is CODE.
# shellcheck disable=SC2016  # asserting on the literal ${...} expansion text
assert "[D.4r3] unquoted longest-prefix-strip \${value##octokit} is code" 0 \
  'param-strip2.sh:1:echo ${value##octokit}' "" \
  -- --code-only 'octokit' param-strip2.sh

# D.4r3-1d CONVENIENCE contrast: real # comment after a balanced ${x} drops.
assert "[D.4r3] real # comment after balanced \${x} is NOT counted" 1 \
  "" "octokit" \
  -- --code-only 'octokit' param-then-comment.sh

# D.4-1c Escaped \#octokit is CODE.
assert "[D.4] escaped \\#octokit is code, not a comment" 0 \
  'escaped.sh:1:echo \#octokit' "" \
  -- --code-only 'octokit' escaped.sh

# D.4-2a Shell here-doc body is STRING content (codex blocker 2).
assert "[D.4] shell here-doc body # octokit is string content (counts)" 0 \
  "heredoc.sh:2:# octokit lives in this heredoc body" "" \
  -- --code-only 'octokit' heredoc.sh

# D.4-2a' Quoted here-doc terminator is also a body region.
assert "[D.4] quoted here-doc body # octokit is string content (counts)" 0 \
  "heredoc-quoted.sh:2:# octokit in a quoted heredoc" "" \
  -- --code-only 'octokit' heredoc-quoted.sh

# D.4-2b Python triple-quoted string body is STRING content.
assert "[D.4] python triple-quoted body # octokit is string content (counts)" 0 \
  "triple.py:2:# octokit appears in this docstring" "" \
  -- --code-only 'octokit' triple.py

# D.4-2b' Convenience contrast: a REAL python comment-only token drops.
assert "[D.4] python real # comment-only token is NOT counted" 1 \
  "" "octokit" \
  -- --code-only 'octokit' pycomment.py

# D.4-3 Unterminated /* counts (codex blocker 3, safe rule).
assert "[D.4] unterminated /* octokit COUNTS (safe rule), not dropped" 0 \
  "unterminated.js:1:const x = 1; /* octokit" "" \
  -- --code-only 'octokit' unterminated.js

# D.4-4 POSIX-class pattern: dialect mismatch must NOT suppress a real
#       code hit (glm finding #2). No comment on the line.
assert "[D.4] POSIX-class pattern dialect mismatch does not suppress code hit" 0 \
  "posixclass.sh:1:  family: agy" "" \
  -- --code-only 'family:[[:space:]]' posixclass.sh

# D.4 polish: multi-line block-comment convenience — body-only token in a
# block whose opener is also in the matched stream is dropped, while the
# unterminated opener and a real post-close code hit are kept.
assert "[D.4] multi-line block: opener counts, body drops, post-close code counts" 0 \
  "mlblock.js:3:*/ octokit_call()" "still octokit inside block" \
  -- --code-only 'octokit' mlblock.js

# ---------------------------------------------------------------------
# D.4 ROUND 2 REGRESSION ASSERTIONS — POSIX-class + same-line comment.
# Each of these FAILED on the round-1 parser (the Python-`re` code-region
# re-test mis-decided POSIX bracket classes and DROPPED a real code hit
# whenever a same-line comment contained text the broken class matched).
# The fix re-tests the code region with `grep -E` — the SAME engine the
# gate fires under — so the dialect gap is gone. The first is codex's
# EXACT repro; #2/#3 cover [[:alpha:]]/[[:digit:]]; #4 is the convenience
# contrast (POSIX-class match ONLY in a comment -> dropped).
# ---------------------------------------------------------------------

# D.4r2-1 codex's EXACT repro: `family: agy` is real CODE; `# family:sagy`
# is the only thing the broken Python class matched. MUST be kept (rc=0).
assert "[D.4r2] POSIX-class real code hit survives same-line comment (codex repro)" 0 \
  "posix-sameline.sh:1:family: agy  # family:sagy" "" \
  -- --code-only 'family:[[:space:]]*agy' posix-sameline.sh

# D.4r2-2 [[:alpha:]] real code hit + trailing comment -> kept.
assert "[D.4r2] [[:alpha:]] real code hit survives same-line comment" 0 \
  "posix-alpha.py:1:role = admin" "" \
  -- --code-only 'role[[:space:]]*=[[:space:]]*[[:alpha:]]+' posix-alpha.py

# D.4r2-3 [[:digit:]] real code hit + trailing comment -> kept.
assert "[D.4r2] [[:digit:]] real code hit survives same-line comment" 0 \
  "posix-digit.py:1:port = 8080" "" \
  -- --code-only 'port[[:space:]]*=[[:space:]]*[[:digit:]]+' posix-digit.py

# D.4r2-4 CONVENIENCE: POSIX-class pattern matches ONLY in the comment ->
# code region does not match under grep -E -> dropped (rc=1).
assert "[D.4r2] POSIX-class match only inside comment is NOT counted" 1 \
  "" "family: agy" \
  -- --code-only 'family:[[:space:]]*agy' posix-convenience.sh

if [[ "$failures" -gt 0 ]]; then
  echo "grep-code-only-comment-aware-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "grep-code-only-comment-aware-fixture: PASS"
