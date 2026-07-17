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

# i150-token v1.8 end-to-end corpus (A1-A49).
printf '%s' $'msg="first\n# octokit inside dq\n"\n' >"$repo/i150-a01.sh"
printf '%s' $'msg="first\nbody\n"\n# octokit after closer\n' >"$repo/i150-a02.sh"
printf '%s' $'msg=\'first \\\n# octokit inside sq\n\'\n' >"$repo/i150-a03.sh"
printf '%s' $'msg=\'first\nbody\n\'\n# octokit after closer\n' >"$repo/i150-a04.sh"
printf '%s' $'x=`cmd\n# octokit inside backtick\n`\n' >"$repo/i150-a05.sh"
printf '%s' $'msg="a \\" still open\n# octokit body\n"\n# octokit after closer\n' >"$repo/i150-a06.sh"
printf '%s' $'const msg = `\n// octokit inside template\n`;\n' >"$repo/i150-a07.js"
printf '%s' $'const msg = `\nbody\n`;\n// octokit after closer\n' >"$repo/i150-a08.js"
printf '%s' $'const msg = `a \\` still open\n// octokit body\n`;\n// octokit after closer\n' >"$repo/i150-a09.js"
printf '%s' $'echo hi # don\'t seed "\n# octokit ordinary comment\n' >"$repo/i150-a10.sh"
printf '%s' $'call(); // don\'t seed `\n// octokit ordinary comment\n' >"$repo/i150-a11.js"
printf '%s' $'# note: """ fragment\nDOC = """\n# octokit real docstring body\n"""\n' >"$repo/i150-a12.py"
printf '%s' $'echo hi # <<EOF\n# octokit ordinary comment\nEOF\n' >"$repo/i150-a13.sh"
printf '%s' $'key: "opens\n# octokit yaml comment\n' >"$repo/i150-a14.yaml"
printf '%s' $'run: <<EOF\n# octokit yaml comment\n' >"$repo/i150-a15.yaml"
printf '%s' $'token: octokit # note\n' >"$repo/i150-a16.yaml"
printf '%s' $'msg="octokit opener\nbody\n"\n' >"$repo/i150-a17.sh"
printf '%s' $'const s = `outer ${ `inner\n// octokit genuine template content\n` } outer end`;\n' >"$repo/i150-a18.js"
printf '%s' $'echo \'x\\\' # real comment contains "\nmsg="real\n# octokit is real string content\n"\n' >"$repo/i150-a19.sh"
printf '%s' $'DOC = """\nbody\n""" # note: """ fragment\nX = """\n# octokit real docstring body\n"""\n' >"$repo/i150-a20.py"
printf '%s' $'msg="before $(printf "%s\n# octokit body\n" inner) tail"\n' >"$repo/i150-a21.sh"
printf '%s' $'msg="${v:-"x\n# octokit body\n"}"\n' >"$repo/i150-a22.sh"
printf '%s' $'msg="pre \\${v} \\$(c) \\` mid\nend"\n# octokit ordinary comment after close\n' >"$repo/i150-a23.sh"
printf '%s' $'const s = `a ${ `b // octokit inside inner template` }`;\n' >"$repo/i150-a24.js"
printf '%s' $'msg=$\'first \\\'\n# octokit is string content\n\'\n' >"$repo/i150-a25.sh"
printf '%s' $'cat <<EOF\nbody\n EOF\n# octokit still inside heredoc\nEOF\n' >"$repo/i150-a26.sh"
printf '%s' $'cat <<-EOF\n\t# octokit inside tab-heredoc body\n\tEOF\n# octokit comment after tab-close\n' >"$repo/i150-a27.sh"
printf '%s' $'cat <<$T\n# octokit ambiguous heredoc body\n$T\n' >"$repo/i150-a28.sh"
printf '%s' $'const s = `prefix \\` // octokit still template`;\n' >"$repo/i150-a29.js"
printf '%s' $'const a = 1; /* octokit opens ` here\nstill comment\n*/ code();\n// octokit only a real comment now\n' >"$repo/i150-a30.js"
printf '%s' $'DOC = """\nprefix \\""" still inside\n# octokit genuine triple body\n"""\n' >"$repo/i150-a31.py"
printf '%s' $'cat <<A <<B\nbody A\nA\n# octokit inside B\nB\n' >"$repo/i150-a32.sh"
printf '%s' $'DOC = """prefix \\""" still inside\n# octokit genuine triple body\n"""\n' >"$repo/i150-a33.py"
printf '%s' $'DOC = """text " # inside"""\nX = """\n# octokit real docstring body\n"""\n' >"$repo/i150-a34.py"
printf '%s' $'DOC = """text " # octokit inside"""\n' >"$repo/i150-a35.py"
printf '%s' $'#!/usr/bin/env python """\nDOC = """\n# octokit genuine docstring body\n"""\n' >"$repo/i150-a36.py"
printf '%s' $'#!/usr/bin/env bash "\nmsg="\n# octokit genuine string body\n"\n' >"$repo/i150-a37.sh"
printf '%s' $'#!/usr/bin/env node `\nconst x = `;\n// octokit genuine template body\n`;\n' >"$repo/i150-a38.js"
printf '%s' $'#if __has_include(<stddef.h/*>)\n#endif\nconst char *s = "octokit";\n' >"$repo/i150-a39.c"
printf '%s' $'#if __has_include(<x//octokit>)\n#endif\nconst char *s = "plain";\n' >"$repo/i150-a40.c"
printf '%s' $'%:if __has_include(<stddef.h/*>)\n%:endif\nconst char *s = "octokit";\n' >"$repo/i150-a41.c"
printf '%s' $'??=if __has_include(<stddef.h/*>)\n??=endif\nconst char *s = "octokit";\n' >"$repo/i150-a42.c"
printf '%s' $'#if 0\n#include <x//octokit>\n#endif\nconst char *s = "plain";\n' >"$repo/i150-a43.c"
printf '%s' $'#if __has_include(<stddef.h>) /* opener\noctokit_in_comment\n*/\n#endif\nconst char *t = "octokit";\n' >"$repo/i150-a44.c"
printf '%s' $'.print /*\nSELECT \'octokit\';\n' >"$repo/i150-a45.sql"
printf '%s' $'\\echo /*\nSELECT \'octokit\';\n' >"$repo/i150-a46.sql"
printf '%s' $'delimiter /*\nSELECT \'octokit\';\n' >"$repo/i150-a47.sql"
printf '%s' $'# octokit /*\nSELECT \'octokit\';\n' >"$repo/i150-a48.sql"
printf '%s' $'/* block opens here\noctokit_in_body\n*/\nSELECT \'octokit\';\n' >"$repo/i150-a49.sql"

# Post-D.5 advisory regressions. These are deliberately outside the frozen
# A1-A49 matrix: they pin the accepted Claude falsification finding without
# rewriting the historical lifecycle target or its evidence.
printf '%s' $'INSERT INTO docs(body) VALUES (\'\n# Heading octokit section\nmore text\n\');\n# octokit real client comment\n' >"$repo/post-d5-sql-hash-in-string.sql"
printf '%s' $'INSERT INTO docs(body) VALUES (\'\n-- octokit is string data\nmore text\n\');\n-- octokit real SQL comment\n' >"$repo/post-d5-sql-dash-in-string.sql"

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
  local status_bad=0 required_bad=0 forbidden_bad=0
  [[ "$rc" -eq "$exp_rc" ]] || { ok=0; status_bad=1; }
  if [[ -n "$must" ]] && ! grep -qF "$must" <<<"$out"; then ok=0; required_bad=1; fi
  if [[ -n "$mustnot" ]] && grep -qF "$mustnot" <<<"$out"; then ok=0; forbidden_bad=1; fi
  if [[ "$ok" -eq 1 ]]; then
    echo "  PASS $label"
  else
    echo "  FAIL $label"
    if [[ "$status_bad" -eq 1 ]]; then
      echo "    exit status: expected=$exp_rc actual=$rc"
    fi
    if [[ "$required_bad" -eq 1 ]]; then
      echo "    required output missing: $must"
    fi
    if [[ "$forbidden_bad" -eq 1 ]]; then
      echo "    forbidden output present: $mustnot"
    fi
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

# i150-token v1.8: exactly 49 end-to-end assertions.
assert "[i150] shell multi-line double-quote body # octokit is string content (counts)" 0 "i150-a01.sh:2:# octokit inside dq" "" -- --code-only octokit i150-a01.sh
assert "[i150] shell comment on the line after the double-quote closer is NOT counted" 1 "" "octokit" -- --code-only octokit i150-a02.sh
assert "[i150] shell multi-line single-quote body counts; backslash stays literal" 0 "i150-a03.sh:2:# octokit inside sq" "" -- --code-only octokit i150-a03.sh
assert "[i150] shell comment on the line after the single-quote closer is NOT counted" 1 "" "octokit" -- --code-only octokit i150-a04.sh
assert "[i150] shell multi-line backtick body # octokit counts" 0 "i150-a05.sh:2:# octokit inside backtick" "" -- --code-only octokit i150-a05.sh
assert "[i150] shell escaped double-quote preserves state then closes deterministically" 0 "i150-a06.sh:2:# octokit body" "i150-a06.sh:4:# octokit after closer" -- --code-only octokit i150-a06.sh
assert "[i150] JS template literal body // octokit is string content (counts)" 0 "i150-a07.js:2:// octokit inside template" "" -- --code-only octokit i150-a07.js
assert "[i150] JS comment on the line after the template closer is NOT counted" 1 "" "octokit" -- --code-only octokit i150-a08.js
assert "[i150] JS escaped backtick preserves carried state then closes deterministically" 0 "i150-a09.js:2:// octokit body" "i150-a09.js:4:// octokit after closer" -- --code-only octokit i150-a09.js
assert "[i150] quote-like text in a real shell comment does not seed state" 1 "" "octokit" -- --code-only octokit i150-a10.sh
assert "[i150] quote-like text in a real JS comment does not seed state" 1 "" "octokit" -- --code-only octokit i150-a11.js
assert "[i150] comment-seeded triple fragment cannot invert a later real docstring (counts)" 0 "i150-a12.py:3:# octokit real docstring body" "" -- --code-only octokit i150-a12.py
assert "[i150] heredoc-like text in a real shell comment does not seed heredoc state" 1 "" "octokit" -- --code-only octokit i150-a13.sh
assert "[i150] yaml keeps hash comments without shell quote state" 1 "" "octokit" -- --code-only octokit i150-a14.yaml
assert "[i150] yaml does not inherit shell heredoc state" 1 "" "octokit" -- --code-only octokit i150-a15.yaml
assert "[i150] yaml real value hit still counts (dangerous-direction control)" 0 "i150-a16.yaml:1:token: octokit" "" -- --code-only octokit i150-a16.yaml
assert "[i150] shell opener line with code hit still counts (control)" 0 "i150-a17.sh:1:msg=\"octokit opener" "" -- --code-only octokit i150-a17.sh
assert "[i150] JS nested template interpolation goes sticky; inner-open body line counts" 0 "i150-a18.js:2:// octokit genuine template content" "" -- --code-only octokit i150-a18.js
assert "[i150] aligned shell single-quote semantics: the codex reproduction counts" 0 "i150-a19.sh:3:# octokit is real string content" "" -- --code-only octokit i150-a19.sh
assert "[i150] python triple close-tail comment fragment cannot reopen phantom state" 0 "i150-a20.py:5:# octokit real docstring body" "" -- --code-only octokit i150-a20.py
assert "[i150] embedded command substitution in an open double quote goes sticky" 0 "i150-a21.sh:2:# octokit body" "" -- --code-only octokit i150-a21.sh
assert "[i150] parameter expansion in an open double quote goes sticky" 0 "i150-a22.sh:2:# octokit body" "" -- --code-only octokit i150-a22.sh
assert "[i150] escaped sticky-trigger forms do not enter ambiguity" 1 "" "octokit" -- --code-only octokit i150-a23.sh
assert "[i150] sticky trigger force-counts its own physical line" 0 "i150-a24.js:1:const s =" "" -- --code-only octokit i150-a24.js
assert "[i150] ANSI-C quoting honors escapes across lines" 0 "i150-a25.sh:2:# octokit is string content" "" -- --code-only octokit i150-a25.sh
assert "[i150] heredoc terminator requires column-zero exact match" 0 "i150-a26.sh:4:# octokit still inside heredoc" "" -- --code-only octokit i150-a26.sh
assert "[i150] dash-heredoc strips leading tabs only" 0 $'i150-a27.sh:2:\t# octokit inside tab-heredoc body' "i150-a27.sh:4:# octokit comment after tab-close" -- --code-only octokit i150-a27.sh
assert "[i150] unrecognized heredoc introducer goes sticky" 0 "i150-a28.sh:2:# octokit ambiguous heredoc body" "" -- --code-only octokit i150-a28.sh
assert "[i150] escaped backtick on one line keeps the template open past a slash-comment shape" 0 "i150-a29.js:1:const s =" "" -- --code-only octokit i150-a29.js
assert "[i150] unterminated block tail counts but never seeds" 0 "i150-a30.js:1:const a = 1; /* octokit opens" "i150-a30.js:4:// octokit only a real comment now" -- --code-only octokit i150-a30.js
assert "[i150] escaped triple delimiter does not close; the later body hit counts" 0 "i150-a31.py:3:# octokit genuine triple body" "" -- --code-only octokit i150-a31.py
assert "[i150] queued heredocs close in order; the second body still counts" 0 "i150-a32.sh:4:# octokit inside B" "" -- --code-only octokit i150-a32.sh
assert "[i150] escaped triple delimiter on the opener line stays open; the body hit counts" 0 "i150-a33.py:2:# octokit genuine triple body" "" -- --code-only octokit i150-a33.py
assert "[i150] closed same-line triple containing a hash does not seed phantom state; the later real docstring body counts" 0 "i150-a34.py:3:# octokit real docstring body" "" -- --code-only octokit i150-a34.py
assert "[i150] same-line triple content holding the token is retained, not truncated at the hash" 0 "i150-a35.py:1:DOC =" "" -- --code-only octokit i150-a35.py
assert "[i150] python shebang directive is counted but seeds no triple state; the real docstring body counts" 0 "i150-a36.py:3:# octokit genuine docstring body" "" -- --code-only octokit i150-a36.py
assert "[i150] shell shebang directive is counted but seeds no quote state; the real string body counts" 0 "i150-a37.sh:3:# octokit genuine string body" "" -- --code-only octokit i150-a37.sh
assert "[i150] node hashbang ending in a template delimiter is counted but seeds no template state; the real template body counts" 0 "i150-a38.js:3:// octokit genuine template body" "" -- --code-only octokit i150-a38.js
assert "[i150] c header-name /* does not open a phantom block; later genuine hit counts" 0 "i150-a39.c:3:const char *s = \"octokit\";" "" -- --code-only octokit i150-a39.c
assert "[i150] c header-name // is inert; same-line header-name token is retained and counts" 0 "i150-a40.c:1:#if __has_include(<x//octokit>)" "" -- --code-only octokit i150-a40.c
assert "[i150] %: preprocessing introducer shields the header name identically" 0 "i150-a41.c:3:const char *s = \"octokit\";" "" -- --code-only octokit i150-a41.c
assert "[i150] legacy ??= trigraph introducer shields the header name identically" 0 "i150-a42.c:3:const char *s = \"octokit\";" "" -- --code-only octokit i150-a42.c
assert "[i150] direct include-like angle operand is shielded in an inactive group" 0 "i150-a43.c:2:#include <x//octokit>" "" -- --code-only octokit i150-a43.c
assert "[i150] after a recognized > a real /* opens and carries (C PRESERVATION CONTROL)" 0 "i150-a44.c:5:const char *t = \"octokit\";" "octokit_in_comment" -- --code-only octokit i150-a44.c
assert "[i150] sqlite .print client command cannot poison the following SELECT" 0 "i150-a45.sql:2:SELECT 'octokit';" "" -- --code-only octokit i150-a45.sql
assert "[i150] psql backslash meta-command cannot poison the following SELECT" 0 "i150-a46.sql:2:SELECT 'octokit';" "" -- --code-only octokit i150-a46.sql
assert "[i150] mysql delimiter client command cannot poison the following SELECT" 0 "i150-a47.sql:2:SELECT 'octokit';" "" -- --code-only octokit i150-a47.sql
assert "[i150] sqlite column-zero # client comment is dropped and cannot poison the SELECT" 0 "i150-a48.sql:2:SELECT 'octokit';" "i150-a48.sql:1:# octokit /*" -- --code-only octokit i150-a48.sql
assert "[i150] ordinary real SQL block comment still suppresses its body (SQL PRESERVATION CONTROL)" 0 "i150-a49.sql:4:SELECT 'octokit';" "octokit_in_body" -- --code-only octokit i150-a49.sql

# Claude advisory B1 plus the same-root B2 case: a client/comment-shaped
# line inside an open SQL string is data, so the original matched line must
# survive. These do not alter the frozen A1-A49 cardinality.
assert "[post-D.5] SQL string body column-zero # is data and counts" 0 "post-d5-sql-hash-in-string.sql:2:# Heading octokit section" "post-d5-sql-hash-in-string.sql:5:# octokit real client comment" -- --code-only octokit post-d5-sql-hash-in-string.sql
assert "[post-D.5] SQL string body -- is data and counts" 0 "post-d5-sql-dash-in-string.sql:2:-- octokit is string data" "post-d5-sql-dash-in-string.sql:5:-- octokit real SQL comment" -- --code-only octokit post-d5-sql-dash-in-string.sql

if [[ "$failures" -gt 0 ]]; then
  echo "grep-code-only-comment-aware-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "grep-code-only-comment-aware-fixture: PASS"
