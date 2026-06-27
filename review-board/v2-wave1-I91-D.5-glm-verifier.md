---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave1-i91
status: completed
evidence_mode: direct-run
---

# D.5 Verifier — v2-wave1-i91 (glm)

Narrow scope (Template 15): no-regression confirmation after D.4 fixes. Author family = anthropic (excluded); glm is reviewing the non-glm fix lineage.

Direct run in worktree on branch `v2/i91-parser` @ `4e2580c3`:

```
$ bash scripts/verify-grep-gates.sh && bash examples/grep-code-only-comment-aware-fixture.sh
  (28/28 PASS) … grep-code-only-comment-aware-fixture: PASS
verify-grep-gates: OK (8 grep/rg gate(s) checked)
```

| Check | Result | Notes |
|---|---|---|
| Verification command | GREEN | `bash scripts/verify-grep-gates.sh && bash examples/grep-code-only-comment-aware-fixture.sh` exited 0. |
| No regression | PASS | All 8 grep/rg gates + 28 comment-aware fixture assertions PASS (incl. D.4 r1/r2/r3 regression guards). |
| Board finding 1 — bash mid-word `#` as comment leader | FIXED | D.4 r1 word-boundary (`_SHELL_WORD_BOUNDARY_BEFORE_HASH`, `{`/`}` excluded) + r3 `${#var}` / `${value#…}` / `${value##…}` param-expansion depth (`param_depth`). Guarded: `allow#octokit`, `${#octokit}`, unquoted prefix-strips, and real `#` comment after balanced `${x}` dropped (rc=1). |
| Board finding 2 — Python-`re` ERE-dialect suppression of POSIX classes | FIXED | D.4 r2 removed Python `re` from the re-test; `ere_matches()` (`scripts/_lib/strip_comments.py:514`) feeds the code region to `grep -E -q` — the SAME POSIX-ERE engine `git grep -E` compiles to. Guarded: `[[:alpha:]]`/`[[:digit:]]` hits survive same-line comment (codex r2 repro); match inside comment only dropped. |
| Safe rule consistency | PASS | Unknown ext → whole line code; unterminated `/*` → counted; `grep` missing / `-E` error / unreadable file / unexpected shape → all fail toward counting. No path found that suppresses a provable code hit. |
| Opt-in separation / legacy back-compat | PASS | No-flag path is `exec git grep -nE …` (exit-code contract unchanged; legacy mode still reports comment lines, rc=0). |
| Residual | KNOWN | Multi-line shell strings / JS template literals (deep tokenization edge; common cases hold). Quote state is line-local; the multi-line precompute tracks Python triples, shell here-docs, and C/SQL block comments only (`strip_comments.py:147-153`, `:174`). Documented across B.1/D.2/D.5 board artifacts and in-code; safe-direction (fail toward counting). Not a new blocker. |

## Verdict

Approve
