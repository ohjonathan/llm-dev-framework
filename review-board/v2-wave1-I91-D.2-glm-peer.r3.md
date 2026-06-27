---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-i91
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review (r3, post-D.4-r2) — v2 Wave 1 I91 comment-aware code-only gate parser / D.2 / glm

## Verdict

Approve

The D.4-r2 commit (`fa3f24ae` — "re-test code region with `grep -E`, not Python `re`")
closes the dangerous-direction suppression that drove both the r1 and r2 glm
"Request changes" verdicts, and it does so in the cleaner of the two ways r2
anticipated: it removes Python `re` from the re-test path entirely and re-evaluates
the code region with the SAME POSIX-ERE dialect `git grep -E` compiles to (`grep -E`
via the platform C regex library). codex's EXACT r2 repro
(`family: agy  # family:sagy` under `family:[[:space:]]*agy`) now returns rc=0 with
the line preserved — re-verified by me outside the fixture harness — and a
same-line-collision regression assertion (D.4r2-1) plus `[[:alpha:]]`/`[[:digit:]]`
siblings and a convenience contrast guarding it. The opt-in remains cleanly walled
off from the unchanged `exec git grep` default, the language model is coherent,
and the safe rule ("when in doubt, COUNT it") is implemented consistently across
every construct the fixture and my probes exercise. The feature has no production
callers yet, so approving at introduction is the right posture; the residual
theoretical dialect surface is non-blocking candor, documented below.

---

## File-existence attestation

```
git branch --show-current  →  v2/i91-parser
git rev-parse HEAD         →  fa3f24ae35319c6d3896b31d144fd48e97165d7e
git ls-files scripts/grep-code-only.sh              →  scripts/grep-code-only.sh              (tracked)
git ls-files scripts/_lib/strip_comments.py        →  scripts/_lib/strip_comments.py         (tracked)
git ls-files scripts/verify-grep-gates.sh          →  scripts/verify-grep-gates.sh           (tracked)
git ls-files examples/grep-code-only-comment-aware-fixture.sh → examples/grep-code-only-comment-aware-fixture.sh (tracked)
```

All four deliverables confirmed on disk; line counts: grep-code-only.sh=169,
strip_comments.py=625, verify-grep-gates.sh=419, fixture=330 (fixture grew
270→330 with the D.4-r2 same-line-collision regressions; strip_comments.py
578→625 replacing the Python-`re` re-test with the `ere_matches` `grep -E`
subprocess and dropping the now-redundant full-line pre-test).

---

## Direct-run evidence (fixture + verifier + independent repro)

```
$ bash examples/grep-code-only-comment-aware-fixture.sh
  PASS (×23, incl. [D.4r2] codex repro / [[:alpha:]] / [[:digit:]] / convenience-contrast)
grep-code-only-comment-aware-fixture: PASS

$ bash scripts/verify-grep-gates.sh
verify-grep-gates: running comment-aware (#91) behavioral fixture
  … (all 23 PASS) …
verify-grep-gates: OK (8 grep/rg gate(s) checked)

# Independent manual repro (outside the fixture) of codex's r2 blocker:
content:  family: agy  # family:sagy     pattern: family:[[:space:]]*agy
--code-only  →  codex-repro.sh:1:family: agy  # family:sagy   rc=0   (DANGEROUS dir. no longer suppressed) ✓
# convenience contrast (token only in the comment):
content:  echo hi  # family: agy note
--code-only  →  (no output)                              rc=1   (convenience dir. still drops) ✓
```

Syntax / lint: `bash -n` clean on all three shell files; `python3 -m py_compile
scripts/_lib/strip_comments.py` OK; `scripts/verify-shellcheck.sh` reports "OK (78
scripts clean at severity=warning)". The fixture self-SKIPs (exit 0) when
python3/git are unavailable, and the exit-code contract (0 keep, 1 all-comment-only,
≥2 error) is consistent with both files' docstrings.

---

## How the r1 / r2 findings were closed

- **r1 finding #1 (bash mid-word `#` wrongly treated as a comment leader)** —
  closed by the D.4 word-boundary guard. `_BASH_LIKE` carries `shell_hash: True`;
  `find_code_region` (strip_comments.py:373-387) treats `#` as a comment leader
  only at start-of-line or when the preceding char is in
  `_SHELL_WORD_BOUNDARY_BEFORE_HASH` (` \t;&|(){}<>`). Mid-word `allow#octokit`,
  parameter-expansion `${value#octokit}` (the `#` sits inside `"…"`, quote-tracked,
  but even unquoted the preceding `}` is non-boundary), and escaped `\#octokit`
  (backslash-consumed) all stay in the code region. Python (`.py`/`.pyi`) keeps
  always-a-comment semantics via `shell_hash: False`. Regressions
  D.4-1a/1b/1c cover each.
- **r1/r2 finding #2 (Python-`re` dialect re-test silently drops POSIX-class code
  hits, including the same-line collision)** — closed by D.4-r2. `ere_matches`
  (strip_comments.py:476-512) re-tests the code region by feeding it to
  `grep -E -q -e <pattern> --` on stdin: rc 0 → match → keep; rc 1 → no match →
  drop (the convenience direction); rc≥2 → raise → caller catches and keeps the
  line (safe). Because `git grep -E` and system `grep -E` both compile to
  `REG_EXTENDED` via the platform C regex library, they agree on POSIX bracket
  classes (`[[:space:]]`, `[[:alpha:]]`, `[[:digit:]]`), which was the
  documented and reproducible hole. codex's exact repro is now green; D.4r2-1/2/3
  guard the same-line collision for space/alpha/digit; D.4r2-4 guards the
  convenience contrast (POSIX-class match only inside the comment still drops).
- **r1 caveat (multi-line block comments not tracked across lines)** — closed by
  the D.4 `precompute_line_states` (strip_comments.py:399-458), which reads the
  real file from disk top-to-bottom to learn true here-doc / triple-string /
  open-block-comment state at each matched line number (git grep -n streams only
  matched lines, so the opener `<<EOF` / `/*` is usually absent from the
  stream). Unreadable binary/deleted/permission files fall back to the
  line-local heuristic, which fails toward counting.

---

## Design assessment ( strengths, post-D.4-r2 )

- **Safe rule is consistently load-bearing, not advisory.** Every ambiguity
  resolves toward counting: shebang (strip_comments.py:305), string-literal
  spans with escape honoring (:312-341), here-doc & triple-quoted bodies
  (:574-580), unterminated `/*` (:355-361 — opener + remainder stay in the code
  region AND the block is marked open so the carry is correct), unknown
  extension → `lang_for_path` returns None → whole line is code (:617-621),
  unreadable file → `precompute_line_states` returns None → safe line-local
  heuristic, missing `grep` / re-test error / timeout → `keep = True`
  (:599-603). The docstring states the invariant and the fail-toward-firing
  bias per construct. Clear, defensible, and genuinely implemented.
- **Opt-in cleanly walled off.** `code_only == 0` is `exec git grep -nE …`
  (grep-code-only.sh:126-134), preserving the v1.3 exit-code contract
  byte-for-byte (fixture test #9 confirms comment lines are still reported;
  `--strip-comments` alias and `--bogus`→exit 2 verified). `strip_comments.py`
  is reached ONLY via the `--code-only` post-filter pipe (:168); a bug in the
  helper can never reach a legacy caller.
- **Language model coherent.** bash/python `#` (with the shell word-boundary
  distinction — bash needs the boundary, Python does not), SQL `--` /
  `/* … */`, C-family `//` / `/* … */`, plus yaml/toml/ini treated as
  bash-like for the boundary rule. Unknown extension → no known comment syntax
  → whole line is code (safe). The `_BASH_LIKE` / `_PY_LIKE` / `_C_LIKE` /
  `_SQL_LIKE` config tables are readable and the per-language behavioral knobs
  (`shell_hash`, `shebang_aware`, `heredoc`, `py_triple`, `block`) are
  well-named.
- **Engine parity is the right fix shape, not a translator.** r2 floated two
  options (POSIX-class normalization to Python `re`; or a span-aware full-line
  pre-test). The author chose a third, cleaner option: remove Python `re` from
  the decision entirely and re-test with `grep -E`. This eliminates the whole
  class of ERE-vs-Python-`re` dialect disagreements (not just the classes r2
  enumerated) and shrinks the helper. It is implementable without follow-up for
  every POSIX-construct the charter cares about.
- **Fixture quality.** 23 assertions spanning: dangerous (multi-line + same-line),
  convenience, string-literal, SQL `--`/`/* */`, repo-wide, legacy back-compat,
  the full D.4 word-boundary/escape/heredoc/triple/unterminated/POSIX-class/multiline-block
  set, and the D.4-r2 same-line POSIX-class collision set including codex's
  exact repro. Every dangerous-direction case asserts rc=0 with the line
  preserved; every convenience contrast asserts rc=1 with no output. This is a
  genuine quality investment in regression proof.

---

## Residual candor (non-blocking)

- **"SAME engine" wording overstates literal truth by a hair.** The re-test
  engine is SYSTEM `grep -E`, not the `git grep -E` binary. They are the same
  DIALECT (POSIX ERE) and both compile to `REG_EXTENDED` via the platform C
  regex library, so they agree on POSIX bracket classes — the documented and
  reproducible concern — but they are not literally the same implementation.
  The only theoretical residual hole is a non-POSIX extension (`\b`, GNU-`\s`/
  `\d`, backrefs) on which the two implementations disagree AND system `grep`
  returns rc=1 (not error → not caught by the `:601-603` safe-rule catch). This
  is bounded: no repo gate pattern uses such constructs (gate patterns use
  POSIX bracket classes); genuine POSIX ERE is well-standardized; and the
  convenience direction fundamentally requires trusting SOME re-test engine's
  rc=1, otherwise nothing is ever droppable as comment-only. Recommend the
  docstring soften "the SAME engine the gate fires under" to "the same
  POSIX-ERE dialect `git grep -E` compiles to (system `grep -E` via the C
  regex library)" — a precision nit, not a correctness blocker.
- **`_QUOTES = {'"', "'", "`"}` applied uniformly across languages**
  (strip_comments.py:153). For SQL, backticks are identifier quotes (not
  command substitution); for C-family, backslash escapes act only inside
  string literals. The conservative bias (every quote opaque, unterminated →
  counts) is SAFE per the charter, so this is a doc-clarification item, not a
  correctness hole. Carried forward unchanged from r1/r2 optional polish.
- **`verify-grep-gates.sh:54-60` runs the #91 runtime fixture only in default
  (bundled-examples) mode and skips it under `--manifest`.** Reasonable (a
  caller-supplied manifest is a static-lint target, not a runtime-proof one),
  but a one-line note under `--manifest` would let an adopter linting a single
  manifest know the comment-aware runtime proof lives elsewhere. Also carried
  forward unchanged.

None of these blocks approval; they are noted for the author's optional
follow-up and so a future reviewer inherits the same candor.

---

## Conclusion

The D.4-r2 revision closes the dangerous-direction suppression that drove the
prior two "Request changes" verdicts: codex's exact same-line POSIX-class repro
is now green (rc=0, line preserved), and a `[[:space:]]`/`[[:alpha:]]`/`[[:digit:]]`
regression trio plus a convenience contrast guard it. The opt-in is cleanly
separated from the unchanged `exec git grep` default; the language model is
coherent; the safe rule is implemented consistently and resolves every ambiguity
toward counting; the fixture is green end-to-end (23/23) and integrated into
`verify-grep-gates.sh`; syntax/lint are clean. The feature is newly introduced
with no production callers yet, so approving at introduction is appropriate — the
dangerous-direction cases the charter holds absolute are provably handled, and
the residual theoretical dialect surface is bounded, documented, and non-blocking.
Hence: **Approve**.
