---
id: v2-wave1-i91-glm-peer
deliverable_id: v2-wave1-i91
phase: D.2
role: peer
family: glm
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review — v2 Wave 1 I91 comment-aware code-only gate parser / D.2 / glm

## Verdict
Approve

The two dangerous-direction suppressions that drove the earlier r1/r2 glm "Request
changes" verdicts are closed, and the D.4-r3 follow-up (the `${#var}` shell
parameter-**length** operator and unquoted `${value#…}` / `${value##…}`
prefix-strip operators being mis-classified as comment leaders) is fixed and
regression-guarded. `scripts/grep-code-only.sh --code-only` now drops a line
only when the gate pattern provably fails to match the line's CODE REGION under
the SAME POSIX-ERE engine the gate fires under (`grep -E`) — so a real code
hit can no longer be suppressed by an adjacent same-line comment, a
POSIX-bracket-class dialect mismatch, or an operator-shaped `#`. The opt-in
remains cleanly walled off from the unchanged `exec git grep` default, the
language model is coherent across bash/python `#`, SQL `--`/`/* */`, and
C-family `//`/`/* */`, and the safe rule ("when in doubt, COUNT it") is
applied consistently at every ambiguity point I probed. (As family author is
excluded from its own deliverable's adjudication, I am reviewing the non-glm
fix lineage here.)

---

## File-existence attestation

```
git branch --show-current  →  v2/i91-parser
git rev-parse HEAD         →  4e2580c3 (D.4 r3: ${#var} / { boundary fix)
git ls-files scripts/grep-code-only.sh                          →  tracked
git ls-files scripts/_lib/strip_comments.py                    →  tracked
git ls-files scripts/verify-grep-gates.sh                      →  tracked
git ls-files examples/grep-code-only-comment-aware-fixture.sh  →  tracked
```

All four deliverables present on disk; line counts grep-code-only.sh=169,
strip_comments.py=663, verify-grep-gates.sh=419, fixture=381.

---

## Direct-run evidence (fixture + verifier)

```
$ bash examples/grep-code-only-comment-aware-fixture.sh
  PASS dangerous direction fires on real code hit (multi-line)
  PASS dangerous direction fires when code + comment share a line
  PASS convenience direction does not count comment-only token
  PASS string-literal occurrence counts as code (not a comment)
  PASS SQL code before -- comment fires
  PASS SQL -- comment-only token is not counted
  PASS SQL block-comment-only token is not counted
  PASS repo-wide scan fires on real hits, drops comment-only files
  PASS legacy mode (no flag) still reports comment lines
  PASS [D.4] shell mid-word # (allow#octokit) is code, not a comment
  PASS [D.4] shell parameter expansion ${value#octokit} is code
  PASS [D.4r3] shell parameter LENGTH expansion ${#octokit} is code (codex r3)
  PASS [D.4r3] unquoted prefix-strip ${value#octokit} is code
  PASS [D.4r3] unquoted longest-prefix-strip ${value##octokit} is code
  PASS [D.4r3] real # comment after balanced ${x} is NOT counted
  PASS [D.4] escaped \#octokit is code, not a comment
  PASS [D.4] shell here-doc body # octokit is string content (counts)
  PASS [D.4] quoted here-doc body # octokit is string content (counts)
  PASS [D.4] python triple-quoted body # octokit is string content (counts)
  PASS [D.4] python real # comment-only token is NOT counted
  PASS [D.4] unterminated /* octokit COUNTS (safe rule), not dropped
  PASS [D.4] POSIX-class pattern dialect mismatch does not suppress code hit
  PASS [D.4] multi-line block: opener counts, body drops, post-close code counts
  PASS [D.4r2] POSIX-class real code hit survives same-line comment (codex repro)
  PASS [D.4r2] [[:alpha:]] real code hit survives same-line comment
  PASS [D.4r2] [[:digit:]] real code hit survives same-line comment
  PASS [D.4r2] POSIX-class match only inside comment is NOT counted
grep-code-only-comment-aware-fixture: PASS        (27/27)

$ bash scripts/verify-grep-gates.sh
verify-grep-gates: running comment-aware (#91) behavioral fixture
  … (all 27 PASS) …
verify-grep-gates: OK (8 grep/rg gate(s) checked)
```

Fixture self-SKIPs (exit 0) when python3/git are unavailable; exit-code contract
(0 if a line survived, 1 if all comment-only, ≥2 on error) is consistent with
the contract documented in both files.

---

## How the prior "Request changes" findings were closed

### Finding 1 (bash mid-word `#` mis-treated as comment leader) — CLOSED by D.4 r1 + r3
`find_code_region()` now applies a shell word-boundary rule for `_BASH_LIKE`
langs only (`_SHELL_WORD_BOUNDARY_BEFORE_HASH = set(" \t;&|()<>")`): a `#` is a
comment leader only at start-of-line or after whitespace / a shell
metacharacter. A mid-word `#` (`allow#octokit`) stays in the code region.
Python (`.py`/`.pyi`) keeps its "always-a-comment" semantics, correctly gated
on language (`shell_hash`), not applied globally. The unquoted URL-fragment
case explicitly named in the Board F charter's "counts as code" list is now
preserved. Verified: assertion D.4-1a (`echo allow#octokit` → rc=0, line kept).

D.4 r3 then closed the `codex r3` blocker the round-1 word-boundary fix had
opened: a `#` immediately inside `${…}` is the parameter **length** operator
(`${#var}`) or the prefix-strip operator (`${var#pat}` / `${var##pat}`), not a
comment. `find_code_region()` now tracks an unquoted `${ … }` parameter-expansion
depth (`param_depth`) and keeps EVERY `#` inside the span as code. Critically,
`{` and `}` are deliberately *excluded* from the boundary set (a `#` right
after `{` is the length operator). Verified: D.4r3-1 `${#octokit}` unquoted →
rc=0, plus D.4r3-1b/1c unquoted `${value#octokit}` / `${value##octokit}` → rc=0,
plus the convenience contrast D.4r3-1d (a real `#` comment AFTER a balanced
`${x}` correctly drops, rc=1, because depth returns to 0 before the `#`).

### Finding 2 (Python-`re` dialect re-test of POSIX-class patterns) — CLOSED by D.4 r2
The code-region re-test no longer goes through Python `re`. `ere_matches()`
(-strip_comments.py:514) feeds the code region to `grep -E -q -e <pattern> --`
on stdin — the SAME POSIX-ERE engine `git grep -E` compiles to (the platform C
regex library) — so POSIX bracket classes (`[[:space:]]`, `[[:alpha:]]`,
`[[:digit:]]`, …) evaluate identically on both sides. codex's exact r2 repro
(`family: agy  # family:sagy` under `family:[[:space:]]*agy`) now returns rc=0
with the line preserved; `[[:alpha:]]`/`[[:digit:]]` siblings and a
convenience contrast (POSIX-class match inside a comment only → dropped, rc=1)
are guarded. Verified outside the fixture harness as well.

---

## Design assessment (strengths)

- **Engine parity is the load-bearing fix, and it is the right one.** Rather
  than build an ERE→Python translator (which the round-1 "full-line pre-test"
  suggestion would have patched around), D.4 r2 removed Python `re` from the
  re-test path entirely. The decision "does the gate pattern still match the
  code region?" is now made by the gate's OWN engine, so the two sides can
  never disagree about a pattern's meaning. This is cleaner and stronger than
  the round-1 proposal.
- **Safe rule is applied consistently.** Every ambiguity resolves toward
  counting: unknown extension → whole line code (probed: `.xyz` and `.rb`
  both kept, rc=0); unterminated `/*` → opener + remainder kept, block marked
  open for the next matched line; `grep` missing on PATH → keep every line;
  `grep -E` errors (rc≥2 / bad pattern / OS error / 30s timeout) → keep;
  file unreadable → fall back to line-local heuristic which itself fails
  toward counting; unexpected `git grep` output shape → keep. No path I
  found drops a line it cannot *prove* is comment-only.
- **Multi-line state reconstruction is correct.** `precompute_line_states()`
  reads each matched file from disk top-to-bottom (git grep `-n` emits only
  matched lines, so the opener of a here-doc / triple-string / block comment
  is usually absent from the stream) and records the true `(in_string_region,
  in_block)` state coming INTO each matched line number. Inside a string /
  here-doc region the content is always counted (never a comment); inside an
  open block-comment region it may be dropped. Falls back to None → safe
  line-local heuristic on read failure.
- **Language coverage is coherent.** bash/python `#` (with the right
  per-language semantics), SQL `--`/`/* */`, C-family `//`/`/* */`, and
  yaml/toml/ini treated like shell. Triple-quoted docstrings are STRINGS (a
  forbidden token in a docstring still counts); here-doc bodies are STRINGS;
  shebang `#!` at start-of-line is code; string literals count as code;
  backslash escapes (`\#`) keep the next char as code. Backticks are opaque
  spans. All defensible and matching the charter's "counts as code" list.
- **Clean opt-in separation.** The no-flag path is `exec git grep -nE …`,
  preserving the v1.3 exit-code contract verbatim (legacy back-compat asserted
  by fixture case #9 — comment lines still reported, rc=0). Only
  `--code-only`/`--strip-comments` engages the Python post-filter; unknown
  long-options exit 2; missing pattern exits 2.
- **Verifier integration.** `verify-grep-gates.sh` runs the runtime fixture in
  default (bundled-examples) mode and the fixture self-SKIPs gracefully when
  python3/git are absent. The static manifest linter remains unchanged.

---

## Candor (non-blocking, all safe-direction)

- **Language coverage table omits Ruby/Perl/Haskell/Lua/R/…** (e.g. `.rb` uses
  `#` comments but is not in `_EXT_LANG`). Files of these types resolve to
  `lang=None` → whole line is code → the convenience direction is not extended
  to them (a comment-only token in a `.rb` is counted). This is the SAFE
  failure direction per the charter ("when in doubt, COUNT it") and is
  explicitly documented ("an unknown extension is treated as 'no known comment
  syntax' → the whole line is code (counts)"), so it is a convenience gap, not
  a dangerous-direction breach. Worth a follow-up entry if Ruby/Perl sources
  ever become gate targets — not a blocker for this deliverable.
- **Pattern beginning with `-` is not remapped to `-e`.** `grep-code-only.sh`
  passes `"$pattern"` positionally to `git grep -nE "$pattern"`, so a pattern
  like `-y` is read by git grep as a switch (git grep errors rc=129). This is
  pre-existing behavior IDENTICAL in legacy (no-flag) mode (lines 130-133 use
  the same `git grep -nE "$pattern"` shape) — it is not introduced or worsened
  by #91, and the charter's scope is the comment-aware path. Noting for
  completeness as a separate, future convenience hardening (adopt `-e` in both
  paths); not in scope here.
- **`_C_LIKE` block handling assumes a single closer and finds "the first
  close"** per the loop over `block_pairs`. Adequate for `/* */` (and SQL
  `/* */`); no language in the table has multiple distinct block pairs. Fine.

None of these can suppress a genuine code hit, so none moves the verdict off
Approve.

---

## Conclusion

The deliverable is implementation-complete against the Board F charter: a real
code-only gate hit is never suppressed by comment/prose, the convenience
direction is honored where the comment boundary is unambiguous, string-literal /
shebang / flag / URL constructs count as code, and the default no-flag behavior
is provably unchanged. The D.4 r1/r2/r3 fix lineage closed every dangerous
direction the prior rounds identified, with regression assertions guarding each.
Hence: **Approve**.
