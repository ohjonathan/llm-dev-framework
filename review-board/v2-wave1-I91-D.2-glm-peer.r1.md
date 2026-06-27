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
Request changes

The design is clear, well-documented, and the opt-in is cleanly separated from
the unchanged default. The fixture passes all nine cases. However, I reproduced
two concrete paths by which `--code-only` **silently suppresses a genuine
code-only gate hit** — the dangerous direction the Board F charter holds
absolute ("can NEVER suppress"). Both are fixable with small, well-scoped
changes; neither is a hostile attack (finding #2 reuses a pattern style already
present in this repo's own manifest gates). The feature is newly introduced
with no production callers yet, so the right time to close these holes is at
introduction, before the first adopter's forbidden-symbol gate falsely reads
"scope-lock intact."

---

## File-existence attestation

```
git branch --show-current  →  v2/i91-parser
git rev-parse HEAD         →  4646c08c705d24e296446c08f0c62980b9c80a97
git ls-files scripts/grep-code-only.sh                          →  scripts/grep-code-only.sh       (tracked)
git ls-files scripts/_lib/strip_comments.py                    →  scripts/_lib/strip_comments.py  (tracked)
git ls-files scripts/verify-grep-gates.sh                      →  scripts/verify-grep-gates.sh    (tracked)
git ls-files examples/grep-code-only-comment-aware-fixture.sh  →  examples/grep-code-only-comment-aware-fixture.sh (tracked)
```

All four deliverables confirmed present on disk by direct-run below. Line
counts: grep-code-only.sh=164, strip_comments.py=225, verify-grep-gates.sh=419,
fixture=159.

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
grep-code-only-comment-aware-fixture: PASS

$ bash scripts/verify-grep-gates.sh
verify-grep-gates: running comment-aware (#91) behavioral fixture
  … (all 9 PASS) …
grep-code-only-comment-aware-fixture: PASS
verify-grep-gates: OK (8 grep/rg gate(s) checked)
```

Fixture self-SKIPs when python3/git are unavailable; exit-code contract (0 if a
line survived, 1 if all comment-only, ≥2 on error) is consistent with the
contract documented in both files.

---

## Design assessment (strengths)

- **Clear, honest docstrings.** `strip_comments.py` states the single hard
  invariant up front and articulates the safe rule ("when in doubt, COUNT it")
  per construct. The bash/python-`#`, SQL `--`/`/* */`, C-family `//`/`/* */`
  decomposition is coherent; unknown extension → "no known comment syntax"
  → whole line is code (fails toward counting). Triple-quoted docstrings are
  deliberately NOT stripped (they are strings — a forbidden token in a
  docstring still counts). Explicit and defensible.
- **Conservative string handling.** Quote state is tracked with backslash
  escapes honored; an unterminated quote runs to EOL so a trailing `#`/`--`/
  `//` stays in the (unterminated) string and counts. Backticks are opaque.
  This is correctly fail-toward-counting.
- **Shebang-aware.** A `#!` line at start-of-line is treated as code, not a
  comment. Correct.
- **Multi-line block comments are not tracked across lines** — by design. A
  token inside an already-open multi-line block comment is treated as code
  (over-counted), which is the *safe* failure direction per the charter ("fail
  toward firing the gate"). Documented in the docstring.
- **Clean opt-in separation.** The no-flag path is `exec git grep -nE …`,
  preserving the v1.3 exit-code contract exactly (fixture test #9 confirms the
  legacy whole-line behavior, including reporting comment lines). Only
  `--code-only`/`--strip-comments` engages the Python post-filter. Unknown
  long-options are rejected with exit 2.
- **Fixture quality.** Nine well-chosen cases spanning dangerous (multi-line +
  same-line), convenience, string-literal, SQL `--`/`/* */`, repo-wide, and
  legacy-back-compat. All PASS.

---

## Findings (both reproduced; both suppress real code hits)

### Finding 1 — bash mid-word `#` is wrongly treated as a comment leader

In bash, `#` starts a comment **only at a word boundary** (start-of-line or
preceded by whitespace / a shell operator). A `#` *mid-word* — `a#b`, an
unquoted URL fragment `path#frag`, the parameter-expansion operator `${x#p}`
when unquoted — is **real code, not a comment.** `find_code_region()` treats
*any* `#` outside a string as a comment leader (strip_comments.py:168-174) and
truncates the code region there. A forbidden token that appears only after
such a `#` on the same line is silently dropped → hard-invariant breach
(dangerous direction). The unquoted-URL-fragment case is explicitly named in
the Board F charter's "counts as code" list.

Reproduction (throwaway repo, one tracked `.sh` line):

```
content:  x=a#b call_octokit_now                 # bash: `a#b` is ONE word; # is NOT a comment
real bash:  $ echo a#b  →  a#b                    # confirms # is mid-word, not a comment

legacy mode        →  midword_only.sh:1:x=a#b call_octokit_now   rc=0   (gate fires: octokit is code)
--code-only mode   →  (no output)                                rc=1   (gate suppressed a real code hit)  ← DANGEROUS
```

The `--code-only` mode — whose entire purpose is to drop *comment-only* tokens
safely — instead dropped a genuine code token. A quoted variant is safe
(`echo "${payload#octokit=}"` survives because the `#` sits inside `"…"`,
protected by quote tracking), but the unquoted mid-word case is not.

**Recommended fix (small, bash-scoped).** For `_BASH_LIKE` langs only, treat
`#` as a comment leader when it is at start-of-line OR the immediately
preceding char is whitespace / a shell metacharacter (`; & | ( ) < > \n`).
Leave a mid-word `#` in the code region so the pattern keeps matching. Python
(`.py`/`.pyi`) keeps its current "always-a-comment" semantics — in Python `#`
is a comment regardless of position — so the boundary check must be gated on
language, not applied globally.

### Finding 2 — pattern re-test uses a different regex dialect than git grep; POSIX classes silently drop matches

`strip_comments.py` re-compiles the *same* pattern string with Python `re`
(strip_comments.py:191) and re-tests the code region. Python `re` is **not**
ERE-compatible: it has no POSIX character classes (`[[:space:]]`,
`[[:alpha:]]`, …), which are used by gate patterns already present in this
repo's manifests (e.g. `grep -rnE '^[[:space:]]*family:[[:space:]]*agy…'`).
When git grep (ERE) matches a line but Python `re` fails to match the code
region purely on dialect grounds, the line is dropped with rc=1 — a genuine
code hit that git grep *found* is silently suppressed, and rc=1 reads to the
caller as "scope-lock intact."

Reproduction (throwaway repo, one tracked `.sh` line, repo-style pattern):

```
content:  `  family: agy`                          (no comment anywhere on the line)

legacy mode (ERE)     →  f.sh:1:  family: agy      rc=0   (git grep matches [[:space:]] = whitespace)
--code-only mode      →  FutureWarning: Possible nested set ...
                          (no output)              rc=1   (Python re misreads [[:space:]] → no match → dropped)  ← DANGEROUS
```

Note the suppression here is *silent*: there is no comment on the line at all;
the line is dropped only because the re-test engine disagrees with git grep's
engine about what the pattern means.

**Recommended fix (logic-level, not a giant translator).** The post-filter
should DROP a line only when it can *prove* the match was comment-only. A safe
rule: drop iff (a) Python `re` matches the **full original line** (proving the
pattern is Python-`re`-compatible and genuinely matches this content) AND (b)
Python `re` does **not** match the code region. If Python `re` fails even on
the full line (dialect mismatch, e.g. `[[:space:]]`), the helper cannot prove
the match was comment-only → keep the line (fail toward counting). This closes
the dialect-suppression hole without building a full ERE→Python translator.
(Optionally also translate the common POSIX classes on ingest as defense in
depth, but the full-line pre-test is the load-bearing fix.)

### Severity / realism notes

- `--code-only` currently has **no production callers** in the bundle (only the
  fixture and docstrings reference it), so neither finding breaks a gate today.
  Both are latent and will manifest for the first adopter who (a) writes a
  forbidden-symbol gate over bash sources containing a mid-word `#` or an
  unquoted URL fragment, or (b) writes an `--code-only` cardinality gate using
  a POSIX-class pattern — a pattern style already used elsewhere in the
  repo's own manifests. Closing them at introduction is cheap; closing them
  after a forbidden symbol ships through a silently-passing gate is not.
- Neither finding is a hostile/contrived input. Finding #2 reuses a pattern
  already present in `manifest/*`.

### Optional polish (non-blocking)

- `_QUOTES = {'"', "'", "`"}` is applied uniformly across languages. For SQL,
  backticks are identifier quotes (not command substitution); for C-family,
  backslash escapes only act inside string literals. The current conservative
  bias (treat every quote as opaque, unterminated → counts) is *safe* per the
  charter, so this is a doc-clarification item, not a correctness hole.
- `verify-grep-gates.sh:97-101` — the `#91` runtime fixture runs only in
  default (bundled-examples) mode and is skipped under `--manifest`. Reasonable,
  but consider emitting a one-line note under `--manifest` so an adopter linting
  a single manifest knows the comment-aware runtime proof lives elsewhere.

---

## Conclusion

Design quality is high and the language model is coherent; the opt-in is
cleanly walled off from the unchanged default and the fixture is well-chosen
and green. But the board's own lens asks whether the safe rule is implemented
*consistently* so a real code hit is *never* dropped, and I can answer that
question only with "not yet" — I reproduced two distinct drops of genuine code
hits (bash mid-word `#`; Python-`re` dialect re-test of POSIX-class patterns),
both silent, both in the dangerous direction the charter holds absolute. Both
have small, targeted fixes (a word-boundary guard for bash `#`; a full-line
pre-test before dropping). Approving would let a future forbidden-symbol gate
silently read "scope-lock intact" over a real hit; requesting these two
scoped changes closes that. Hence: **Request changes**.
