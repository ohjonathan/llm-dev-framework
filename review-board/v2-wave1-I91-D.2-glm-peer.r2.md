---
id: v2-wave1-i91-glm-peer
deliverable_id: v2-wave1-i91
phase: D.2
role: peer
family: glm
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review (r2, post-D.4) — v2 Wave 1 I91 comment-aware code-only gate parser / D.2 / glm

## Verdict
Request changes

The D.4 commit closed both holes from my r1 (bash mid-word `#` word-boundary
guard; POSIX-class dialect full-line pre-test) and added 10 regression
assertions, all green. The opt-in remains cleanly separated from the unchanged
`exec git grep` default, the language model (bash/python `#`, SQL `--`/`/* */`,
C-family `//`/`/* */`) is coherent, and the safe rule is implemented
consistently for every case the fixture and my probes exercise. **However**, the
Board F charter lens asks whether the safe rule is implemented *consistently so
a real code hit is never dropped* — and I independently reproduced a residual
dangerous-direction suppression in the same-line POSIX-class collision that the
D.4 fix does not cover. Same direction as the codex-adversarial r2 finding; I
re-derived it from the code before reading that review. The fix is small and
scoped; closing it at introduction (before any production caller exists) is
cheap, after a forbidden-symbol gate silently reads "scope-lock intact" over a
real hit is not.

---

## File-existence attestation

```
git branch --show-current  →  v2/i91-parser
git rev-parse HEAD         →  15eecba8bc88cff7855d5af55c4d31c184ca3831
git ls-files scripts/grep-code-only.sh              →  scripts/grep-code-only.sh              (tracked)
git ls-files scripts/_lib/strip_comments.py        →  scripts/_lib/strip_comments.py         (tracked)
git ls-files scripts/verify-grep-gates.sh          →  scripts/verify-grep-gates.sh           (tracked)
git ls-files examples/grep-code-only-comment-aware-fixture.sh → examples/grep-code-only-comment-aware-fixture.sh (tracked)
```

All four deliverables confirmed on disk via direct-run below. Line counts:
grep-code-only.sh=164, strip_comments.py=578, verify-grep-gates.sh=419, fixture=270
(fixture grew 159→270 with the D.4 regressions; strip_comments.py 225→578 with the
word-boundary set, the full-line pre-test, the on-disk `precompute_line_states`,
and POSIX-class `warnings` silencing).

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
  PASS [D.4] escaped \#octokit is code, not a comment
  PASS [D.4] shell here-doc body # octokit is string content (counts)
  PASS [D.4] quoted here-doc body # octokit is string content (counts)
  PASS [D.4] python triple-quoted body # octokit is string content (counts)
  PASS [D.4] python real # comment-only token is NOT counted
  PASS [D.4] unterminated /* octokit COUNTS (safe rule), not dropped
  PASS [D.4] POSIX-class pattern dialect mismatch does not suppress code hit
  PASS [D.4] multi-line block: opener counts, body drops, post-close code counts
grep-code-only-comment-aware-fixture: PASS

$ bash scripts/verify-grep-gates.sh
verify-grep-gates: running comment-aware (#91) behavioral fixture
  … (all 19 PASS) …
grep-code-only-comment-aware-fixture: PASS
verify-grep-gates: OK (8 grep/rg gate(s) checked)
```

The fixture self-SKIPs (exit 0) when python3/git are unavailable, and the exit
contract (0 keep, 1 all-comment-only, ≥2 error) is consistent with both files'
docstrings.

---

## Design assessment (strengths, post-D.4)

- **r1 findings closed with regression coverage.** Finding 1 (bash mid-word `#`)
  is fixed by `_SHELL_WORD_BOUNDARY_BEFORE_HASH` + the `shell_hash` language
  gate (strip_comments.py:148, :363-377); Python keeps the always-a-comment
  semantics. Finding 2 (POSIX-class dialect) added the full-line pre-test
  (strip_comments.py:542-556) so a line is dropped only when Python `re`
  provably matches the full line AND does not match the code region. The fixture
  adds D.4-1a/b/c, D.4-2a/a'/b/b', D.4-3, D.4-4, and the multi-line block case —
  a genuine quality investment in regression proof.
- **Multi-line state reconstructed from disk (new, beyond r1 design).**
  `precompute_line_states` (strip_comments.py:389-448) reads the real file
  top-to-bottom to learn true here-doc / triple-string / block-comment state at
  each matched line, because `git grep -n` streams only matched lines. This
  closes the r1 "multi-line block comments not tracked across lines" caveat
  soundly: a token inside a *proven-open* block comment is dropped (convenience),
  while the unterminated opener and post-close code hit are kept (mlblock.js
  assertion). Unreadable binary/deleted files fall back to the safe line-local
  heuristic (fail toward counting).
- **Safe rule is well-articulated and mostly consistently applied.** Shebang,
  string literals, here-doc bodies, triple-quoted bodies, escaped `\#`,
  parameter-expansion `${x#p}`, mid-word `#`, unterminated `/*`, and
  unknown-extension files all count. The docstring states the invariant and the
  fail-toward-counting bias per construct. Clear and defensible.
- **Opt-in cleanly walled off.** The no-flag path is `exec git grep -nE …`,
  preserving the v1.3 exit-code contract byte-for-byte (legacy test #9
  confirms comment lines are still reported; my probe confirmed `--strip-comments`
  alias works and `--bogus` exits 2). Only `--code-only`/`--strip-comments`
  engages the Python post-filter.

---

## Finding (reproduced; dangerous-direction suppression; same direction as codex r2)

### A same-line comment can still suppress a real code hit when the gate pattern uses a POSIX character class

The D.4-4 regression covers the **no-comment** POSIX-class case (git grep ERE
matches the code; Python `re` does not; full-line pre-test fails → keep). It does
**not** cover the **same-line collision**: when the pattern is a POSIX-class ERE
and the line has real code *plus* a trailing comment whose text the broken
Python-dialect match can land in, the full-line pre-test *passes* (Python `re`
matches — but matches inside the comment), the code-region test *fails* (Python
`re` cannot match the real whitespace), and the helper concludes "comment-only"
→ drops the line → rc=1 with no output, even though `git grep -E` matched the
real code before the comment.

**Root cause.** Python `re` mis-parses `[[:space:]]` as a literal character class
over `{[, :, s, p, a, c, e, ]}`. So a pattern like `family:[[:space:]]*agy`:
- against the **code region** `family: agy  ` — the real space is NOT in the
  mis-parsed set, so `[[:space:]]*` matches zero chars and `agy` cannot follow
  `family: ` → **no match**;
- against the **full line** `family: agy  # family:sagy` — `re.search` retries
  from the comment's `family:sagy`, where `s` IS in the mis-parsed set, so it
  matches `family:` + `s` + `agy` = `family:sagy` (span entirely inside the
  comment) → **match**.

The drop rule (`keep = False` iff `rx.search(code_region)` is None AND
`rx.search(content)` matches) then reads "re-testable + present on the full
line + absent from code region → comment-only" and drops — but the full-line
match was a dialect artifact landing in the comment, not proof that Python `re`
agrees with git-grep on this content. The convenience assertion D.4-2b'
(`x = 1  # octokit` correctly drops) passes only because `octokit` has no POSIX
class, so Python `re` and git-grep agree.

**Reproduction** (throwaway repo, one tracked `.sh` line; the pattern shape
`family:[[:space:]]*agy` is already used in this repo's own manifests):

```
content:  family: agy  # family:sagy

legacy mode (ERE)   →  f.sh:1:family: agy  # family:sagy      rc=0   (git grep matches the CODE via [:space:]=whitespace)
--code-only mode    →  (no output)                          rc=1   (gate suppressed a real code hit)   ← DANGEROUS

Python re forensics:
  rx.search(code_region="family: agy  ")  →  None
  rx.search(content)                      →  match at span (15,26) = 'family:sagy'   (entirely inside the comment)
```

**Severity / realism.** `--code-only` has **no production callers** in the bundle
(only the fixture and docstrings reference it) — `rg -- '--code-only|--strip-comments'`
outside examples/review-board/docs returns nothing. So the bug is latent, not
active. It is not hostile/contrived: POSIX-class patterns are used throughout
this repo's own manifests and gates (e.g.
`manifest/v1-10-0-antigravity-cli-migration-probe-schema.yaml:163` uses
`'^[[:space:]]*family:[[:space:]]*agy([[:space:]]|$)'` verbatim) and a same-line
descriptive comment is ordinary. It will manifest for the first adopter who runs
an `--code-only` cardinality/keyword gate with a POSIX-class pattern over a
source line that carries both a real code hit and a same-line comment.

**Recommended fix (small, scoped — promote the r1 "defense-in-depth" to load-bearing).**
Normalize POSIX character classes to Python `re` equivalents before the re-test
(`[:space:]`→`\s`, `[:alpha:]`→`[A-Za-z]`, `[:digit:]`→`[0-9]`, `[:alnum:]`→
`[0-9A-Za-z]`, `[:upper:]`/`[:lower:]`/`[:punct:]`/`[:blank:]`/`[:xdigit:]`/
`[:cntrl:]`/`[:graph:]`/`[:print:]`). With `family:[[:space:]]*agy` →
`family:\s*agy`, the translated pattern matches the code region (`\s` matches
the real space) → `rx.search(code_region)` succeeds → keep → rc=0, and the
legitimate plain-token convenience drops (`x = 1  # octokit`) are unchanged
because the pattern has no POSIX class to translate. If any construct remains
untranslatable, keep every line (fail toward counting) — same posture as today's
`rx is None` branch. Then add a regression assertion for the same-line collision
(the current D.4-4 only covers the no-comment case) so this cannot regress.

(An equivalent span-aware rule — drop only when Python `re`'s full-line match
is NOT entirely inside the stripped comment tail — would also close this hole,
but it is trickier to keep sound alongside the same-line convenience case;
POSIX-class normalization is the cleaner, more direct fix and was already
flagged in r1.)

---

## Optional polish (non-blocking, unchanged from r1)

- `_QUOTES = {'"', "'", "`"}` is applied uniformly across languages. For SQL,
  backticks are identifier quotes (not command substitution); for C-family,
  backslash escapes act only inside string literals. The conservative bias
  (treat every quote as opaque, unterminated → counts) is *safe* per the
  charter, so this remains a doc-clarification item, not a correctness hole.
- `verify-grep-gates.sh:54-60` runs the #91 runtime fixture only in default
  (bundled-examples) mode and skips it under `--manifest`. Reasonable, but a
  one-line note under `--manifest` would let an adopter linting a single
  manifest know the comment-aware runtime proof lives elsewhere.

---

## Conclusion

The D.4 revision materially improved the parser: both r1 holes are closed for
the cases the fixture covers, multi-line block/string state is now soundly
reconstructed from disk, the fixture grew from 9 to 19 assertions, and the opt-in
stays cleanly separated from the unchanged default. But the Board F lens is
explicit — "can NEVER suppress a genuine code-only gate hit" — and I
independently reproduced a residual dangerous-direction drop: a same-line comment
plus a POSIX-class gate pattern (a pattern style already in this repo's
manifests) makes `--code-only` return rc=1 over a real code hit. The fix is
small and scoped (make POSIX-class normalization load-bearing in the re-test, as
r1 anticipated, plus a same-line collision regression assertion). The feature
has no production callers yet, so the right time to close this is at
introduction. Hence: **Request changes**.
