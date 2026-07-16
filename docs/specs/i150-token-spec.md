---
id: i150-token-spec
deliverable_id: i150-token
role: spec-author
family: claude
version: 1.0
status: draft-for-review
---

# Spec v1.0 — i150-token

## 1. Overview

Close the two remaining verifier-correctness gaps (issues #150 and #207)
without weakening any existing gate. First, the code-only tokenizer behind
`scripts/grep-code-only.sh --code-only` must retain a real gate hit whose
matched line sits inside a multiline shell string or a JavaScript/TypeScript
template literal. Second, the issue-187 stale-field-count regression fixture
must run without ripgrep (`rg`-or-`grep` backend selection) and must sweep
README.md, ROADMAP.md, and a deterministic active-doc set while excluding
immutable historical/evidence records. Risk level: **medium** (verifier
behavior; wrong in the dangerous direction would mask real gate hits, wrong
in the convenience direction would false-fire the release gate).

One-sentence summary: carry shell-quote and JS-template state across
physical lines in the comment-aware tokenizer, and make the issue-187 sweep
portable and active-doc-complete, both proven by deterministic fixtures and
mutation checks.

**Watch item (verbatim invariant; every board lens re-attests it):**
Comment or prose can never suppress a genuine code-only gate hit: ambiguous
tokenization counts the row; a matched line starting inside an open
multiline shell string or JS/TS template literal counts as code; and the
issue-187 sweep fails toward firing — a missing path or backend error is
never a clean scan.

## 2. Scope

In scope:

- [x] `scripts/_lib/strip_comments.py` — carry multiline quote/template
      state across physical lines; seed multiline-region state only from
      proven code regions; split YAML-like configs off `_BASH_LIKE`.
- [x] `examples/grep-code-only-comment-aware-fixture.sh` — 17 new
      deterministic end-to-end cases (labels `[i150]`, §6.1).
- [x] `examples/strip-comments-invariant-fixture.py` — 12 new direct-import
      pins (labels `[i150]`, §6.2).
- [x] `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`
      — full rewrite: backend selection, deterministic active-doc inventory,
      ten self-tests (labels `[i150-187]`, §6.3) before the live sweep,
      preserved three-way exit contract.

Out of scope (rationale in §9):

- `scripts/grep-code-only.sh` and every read-only verifier/registration
  surface (interface, exit semantics, ERE engine, legacy mode unchanged).
- Any AST/parser dependency, complete shell/JS grammar, nested
  template-literal or interpolation parsing.
- Rewriting any historical document to make the #207 sweep pass.
- `scripts/verify-all.sh` (the single existing EH-15-A registration row for
  the issue-187 fixture already runs it; the rewritten fixture self-tests
  internally so no second registration is needed).

## 3. Dependencies

- Kickoff (frozen Meta input): `docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`
  (blob `01ac73ae29628d0c8ad9279e60f32a3f84af24a9`).
- Manifest: `manifests/i150-token.yaml` (manifest_version 2.1.0, committed
  Phase 0, commit `0960854a5148575c2b42510ee39c58ac6b085437`).
- Effective changed-path base: `8e3b9e645a54039b1c4003f7b2925641d3ca8f0a`
  (current `origin/main`; maintainer-directed re-anchor recorded in
  `docs/trackers/i150-token.md`).
- WIP parts bin (read-only): `414d85dcefd3d3fcdc369d2698b068b71d68b8a7`,
  inspected only at the three permitted #150 paths; behavior re-derived
  manually here (two deliberate deviations documented in §4.1.4).
- Host tools: bash, git, python3, POSIX `grep -E` (re-test engine), and
  optionally `rg` (the #207 fixture must work with and without it).

No blockers. All dependencies exist on the frozen base.

### 3.1 Frozen governed and read-only blobs (at spec freeze)

Governed implementation surface (the only four paths Phase C may change):

| Path | Blob at freeze |
|---|---|
| `scripts/_lib/strip_comments.py` | `046328d930769e487c165fc5af44fea050a7ab7e` |
| `examples/grep-code-only-comment-aware-fixture.sh` | `48d0a9d54e6b4a8494706ba56de442da277e8037` |
| `examples/strip-comments-invariant-fixture.py` | `0fc09cb35b773137fe68496eb5538ecd36503c50` |
| `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh` | `ae6b68dd3337083debe8a8611ad846d0afc24e77` |

Read-only regression/registration surfaces (must remain byte-identical
through the whole slice):

| Path | Blob at freeze |
|---|---|
| `scripts/grep-code-only.sh` | `0f7ce64656726059ffc97097e7c98b5bbb21ac53` |
| `scripts/verify-grep-gates.sh` | `ef910fb9339ef055dc9467ce39764e76f9121c8c` |
| `scripts/verify-all.sh` | `43d246db92bdc51839f71ca7eb596a8ab156b418` |
| `scripts/verify-fix-summary-regressions.sh` | `780c66c6035efb51d17fddafd0a061f48b8b8b2c` |

All eight blobs are byte-identical to both the original routed base
`5bdace4d` and the effective base `8e3b9e64` (verified first-hand at
re-anchor). The B.1 review target commit is the Phase-A spec commit; the
orchestrator records its SHA in `docs/trackers/i150-token.md` and in the
B.1 dispatch intent immediately after committing this file.

## 4. Technical Design

### 4.0 Baseline defect witnesses (first-hand, shipped entry points)

All four witnesses were reproduced 2026-07-16 in this worktree at base
`8e3b9e64` (working tree clean; temporary inputs outside the committed
tree, or transient-and-reverted where the shipped fixture hardcodes the
bundle root). Commands are exact; outputs are quoted verbatim except that
`<N>` replaces the digit nine so live sweep surfaces (this spec is one)
never contain the stale pattern family.

**W1 — multiline shell string body dropped (issue #150, shell).** In a
throwaway git repo: `w1.sh` =

```sh
msg="first line
# octokit inside a multi-line shell string
end of string"
echo done
```

- `bash scripts/grep-code-only.sh --code-only 'octokit' w1.sh` → **rc=1,
  no output** (the real string-body hit is silently dropped).
- Legacy control `bash scripts/grep-code-only.sh 'octokit' w1.sh` → rc=0,
  `w1.sh:2:# octokit inside a multi-line shell string` (the hit exists).
- Heredoc control (`cat <<EOF` / body / `EOF`) with `--code-only` → rc=0,
  body line emitted — the shipped multiline machinery handles heredocs but
  carries no shell-quote state.

**W2 — JS template-literal body dropped (issue #150, JS).** `w2.js` =

```js
const msg = `first line
// octokit inside a JS template literal
end`;
console.log(msg);
```

`bash scripts/grep-code-only.sh --code-only 'octokit' w2.js` → **rc=1, no
output** (real template-body hit dropped).

**W3 — unguarded rg dependency (issue #207).** With a PATH filtered to
exclude every directory containing `rg` (rg present at `/opt/homebrew/bin/rg`
at baseline):
`PATH="<filtered>" bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`
→ **rc=127**, output:
`…issue-187-active-field-count-regression.sh: line 10: rg: command not found`
then `issue-187-active-field-count-regression: rg failed with status 127`.
Baseline control with rg on PATH → rc=0. A ripgrep-less host turns the
whole `verify-all.sh` release gate red on an environment fact.

**W4 — scan surface misses README/ROADMAP/active docs (issue #207).** With
the stale wording `Template 24 § 10.5 requires <N> fields for a valid
handoff.` transiently appended to `README.md` and `ROADMAP.md` and written
to a temporary untracked `docs/trackers/w4-temp-active-doc.md`
(grep-confirmed present, count 1 in each): the shipped fixture → **rc=0
(clean)** — all three surfaces missed. Control: the same wording in a
temporary `docs/specs/w4-temp-spec.md` (a covered root) → rc=1,
`stale field-count reference found`. All temporary data was removed and
`git status --short` re-verified clean; the shipped fixture then exited 0.

### 4.1 Component 1 — `scripts/_lib/strip_comments.py` (MODIFY)

Purpose: the comment-aware post-filter used by
`scripts/grep-code-only.sh --code-only`. The defect: `find_code_region`
initializes quote state per physical line, and `precompute_line_states`
carries only Python triple-string, shell here-doc, and C/SQL block-comment
state across lines — so a matched line that begins inside an open shell
quote or JS template literal is misclassified as a comment line and
dropped (W1/W2).

#### 4.1.1 Language-config changes

| Config | Change | Semantics |
|---|---|---|
| `_BASH_LIKE` (`.sh .bash .zsh .ksh`) | add `multiline_quotes: {"'", '"', "`"}` | carry single-quote, double-quote, and backtick state across physical lines |
| `_JS_LIKE` (new; `.js .mjs .cjs .ts .tsx .jsx`) | `{**_C_LIKE, "multiline_quotes": {"`"}}` | carry template-literal (backtick) state only |
| `_HASH_LIKE` (new; `.yaml .yml .toml .cfg .ini .conf`) | `line ["#"], block [], shebang_aware True, shell_hash True, heredoc False, multiline_quotes set(), py_triple False` | retain present boundary-aware hash comments; inherit **neither** shell heredoc nor multiline-quote semantics |
| `_PY_LIKE`, `_C_LIKE`, `_SQL_LIKE` | add `multiline_quotes: set()` | no behavior change; `.c .h .cc .cpp .hpp .go .java .rs` keep `_C_LIKE` with no carried quote state |

#### 4.1.2 New scanners

`detect_open_multiline_quote(content, open_quote, quote_chars) -> str` —
advance quote state across one physical line. Rules: inside an open `"` or
backtick region a backslash escapes the next character (escaped delimiters
do not close state); inside `'` the backslash is literal (shell
single-quote semantics) and only the next `'` closes; outside any quote a
backslash skips the next character and any character in `quote_chars`
opens its region. Returns the still-open delimiter or `""`.

`scan_multiline_quote_close(content, open_quote) -> (still_open, tail_start)`
— for a line that STARTS inside an open quote region: same escape rules;
returns `("", index_past_close)` when the region closes on this line, else
`(open_quote, len(content))`.

#### 4.1.3 `precompute_line_states` restructure

Per physical line, in order:

1. `in_string := bool(triple_open) or (heredoc_term is not None) or bool(quote_open)`;
   record `states[idx] = (in_string, block_open and not in_string)`.
2. Advance state:
   - open triple string → `detect_open_triple(content, triple_open)` on the
     full line (existing behavior preserved), next line;
   - open heredoc → exact terminator-line check (existing), next line;
   - open quote/template → `scan_multiline_quote_close`; if still open,
     next line; if closed, the tail after the closing delimiter falls
     through to step 3 as fresh code (closing state restores ordinary
     comment recognition, including for state seeded later on the same
     physical line);
   - otherwise the whole line falls through as code.
3. Code context: `code, block_open = find_code_region(seed_text, lang,
   block_open)`, then seed every region opener **from the proven code
   region only**: `detect_open_triple(code, …)`, `detect_heredoc_open(code)`,
   `detect_open_multiline_quote(code, "", quote_chars)`.

`main()` is unchanged except doc wording: a matched line whose
`in_string_region` is true (now including shell quotes and JS templates) is
string/code and is always counted. `find_code_region` — the per-line
comment stripper and its safe rules — is byte-unchanged.

#### 4.1.4 Deliberate behavior boundaries

1. **Opener seeding moves from full-line to code-region (behavior change,
   mandated).** Quote-like, triple-quote-like, or heredoc-like text inside
   a proven comment tail no longer seeds state for later lines. This fixes
   a latent dangerous-direction inversion in shipped code: a triple-quote
   fragment inside a comment previously OPENED a phantom string region
   which a later real docstring opener then CLOSED, so genuine docstring
   body hits were dropped (case A12 fails on current main). Deterministic
   regressions pin the exact boundary: A10–A13 (§6.1), P8–P11 (§6.2).
2. **Two deviations from the WIP parts (re-derivation, not import).**
   (a) YAML-like configs keep `shebang_aware: True` — present behavior for
   a leading `#!` line in `.yaml`-family files is preserved (the WIP parts
   flipped it to False; that is an unmandated behavior change).
   (b) A closing line's tail is processed through `find_code_region` before
   seeding (step 2/3 above) — the WIP parts seeded from the raw tail, so an
   apostrophe in a trailing comment on the closing line could seed phantom
   single-quote state (violates "state is opened only from a proven code
   region").
3. **Conservative residuals (all fail toward counting).** A quote opened in
   code and never closed keeps the rest of the file in a string region
   (over-count). Shell backticks model command substitution as a carried
   region (its body is genuinely code and counts). Nested JS template
   literals / interpolation are NOT parsed (kickoff exclusion): an embedded
   backtick inside `${…}` may toggle state early; single-level literals —
   the gate corpus norm — are exact, and every misjudgment in this family
   surfaces as over-counting on later comment-only lines, never as a
   suppressed code hit on a line inside a real open region, except the
   documented nested-backtick residual in §8 R3.

### 4.2 Component 2 — `examples/grep-code-only-comment-aware-fixture.sh` (MODIFY)

Add the 17 `[i150]` end-to-end cases of §6.1 to the existing throwaway-repo
harness (existing `assert` helper; PASS label prefix `[i150]`). Existing
cases stay byte-identical.

### 4.3 Component 3 — `examples/strip-comments-invariant-fixture.py` (MODIFY)

Add the 12 `[i150]` direct-import pins of §6.2 (PASS label prefix
`[i150]`). The YAML routing pin is REWRITTEN (the existing pin asserts
`.yaml` routes to the SAME object as `.sh`, which the config split
invalidates by design): the new pin asserts `.yaml` keeps the shell
word-boundary hash rule while carrying no shell quote/heredoc state.
Every other existing pin stays byte-identical.

### 4.4 Component 4 — issue-187 fixture (MODIFY, full rewrite)

`examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`.

Contract preserved: the stale wording pattern family is byte-identical
(built by interpolating `nine="9"` exactly as today — the alternation is
`<N>-field | <N> fields | all <N> fields | <N>/<N> fields | <N> required
fields | same <N>-field`), and the three-way exit contract is preserved:
match → exit 1 (matches printed), no match → exit 0, operational error →
the backend's status (≥ 2) propagates with a backend-specific diagnostic.

New structure:

1. **Backend selection** — `select_backend()`: `rg` when `command -v rg`
   succeeds, else the recursive line-numbered extended-regex grep path
   (`grep -rnE`). The live invocation always derives its backend and its
   root from production selection; the self-test seams are plain function
   parameters (`scan <backend> <root>`), so no ambient environment variable
   can bypass the live path.
2. **Deterministic active-doc inventory** — one explicit, reviewable path
   list evaluated identically by both backends (§4.5).
3. **Existence pre-check** — every inventory path must exist; a missing
   path is an operational failure (diagnostic + nonzero), never a clean
   scan.
4. **Self-tests before the live sweep** — the ten `[i150-187]` cases of
   §6.3, built in `mktemp -d` trees mirroring the inventory layout
   (temporary data never touches the repo). Any self-test failure exits 1
   before the live sweep runs.
5. **Live sweep** — selected backend over the inventory rooted at the
   bundle; exit contract above.

Backend parity boundary (stated truthfully): both backends receive the
same pattern and the exact same path list. `rg` keeps its shipped default
ignore semantics (gitignore/hidden-file aware); `grep -rnE` reads every
file under the listed paths and is therefore strictly broader — a
divergence can only ever fire the gate on MORE surfaces (fail toward
firing), and S6/S7 prove agreement on controlled trees.

### 4.5 Exact active-doc inventory (issue #207)

Included (live/active surfaces — scanned):

| Inventory entry | Why |
|---|---|
| `manifest` `docs/specs` `scripts` `examples` `framework.md` `playbook.md` `templates` | existing live roots, preserved |
| `README.md`, `ROADMAP.md` | issue-187's proven miss class (W4; the ROADMAP line the 2026-07-09 review hand-fixed) |
| `docs/trackers/*.md` MINUS `docs/trackers/v1-10-0-antigravity-cli-migration*.md` | current live trackers; the six archived v1-10-0 migration trackers are immutable history and one holds a truthful stale-era record |
| `docs/v2/trackers/*.md` | the live v2 slice/status trackers |

The tracker globs are expanded by bash once and the identical resulting
file list is passed to whichever backend runs; an empty glob expansion
reaches the backend as a literal unmatched pattern and fails as an
operational error (missing path ≠ clean scan).

Excluded (immutable historical/evidence records — never scanned; every
category verified at base to hold truthful stale-era wording where noted):

| Excluded | Category (kickoff) | Truthful matches at base |
|---|---|---|
| `CHANGELOG.md` | historical release doctrine | yes (2) |
| `docs/handoffs/**` | historical handoffs | yes (May 2026 handoffs) |
| `docs/v2/handoffs/**` | historical handoffs + wave closure reports + this slice's own kickoff | yes (4 closure reports + kickoff) |
| `docs/logs/**` | logs | yes |
| `docs/reviews/**` | reviews | (category excluded) |
| `docs/retros/**` | retros | yes |
| `docs/v2/specs/**` and every other non-tracker `docs/v2/**` path | wave-era design/execution history incl. the Wave-0 board-A verifier-registration record | yes (registration record) |
| `docs/trackers/v1-10-0-antigravity-cli-migration*.md` | archived migration trackers | yes (1) |
| `review-board/**` | evidence trees | yes (many) |
| other `docs/` subtrees not named in the inventory (adopter guides, proposals, atom, …) | outside the deterministic active set | n/a |

A naive all-docs sweep is therefore invalid at this base — the excluded
rows above are truthful history that must never be rewritten (kickoff
hard rule), and the fixture's own comments state this boundary.

Discipline for this slice's own lifecycle artifacts: this spec,
`docs/trackers/i150-token.md`, and the rewritten fixture live INSIDE the
sweep, so none of them may spell the pattern family literally; this spec
uses `<N>` and the fixture keeps the `nine="9"` interpolation.

## 5. Open Questions

None open. Resolved during authoring:

1. YAML `shebang_aware` — RESOLVED: keep True (present-behavior
   preservation; §4.1.4(2a)).
2. Closing-line tail seeding — RESOLVED: through `find_code_region`
   (§4.1.4(2b)).
3. Migration-tracker exclusion granularity — RESOLVED: the deterministic
   name family `docs/trackers/v1-10-0-antigravity-cli-migration*.md`
   (6 files at base), not a per-file judgment call.
4. Self-test conditionality without rg — RESOLVED: S6/S7/S10 print a
   truthful `SKIP` line (never a vacuous PASS) on rg-less hosts and PASS on
   rg hosts; S8 proves the grep path executes everywhere; the manifest's
   `eq:10` PASS-count assertion documents the rg-present gate environment.

## 6. Test Strategy

Every case below is deterministic, self-contained, and labeled so the
manifest's cardinality assertions can count exactly.

### 6.1 End-to-end cases (comment-aware fixture; PASS label prefix `[i150]`; count 17)

| # | Label (suffix after `[i150] `) | Input shape | Expected |
|---|---|---|---|
| A1 | `shell multi-line double-quote body # octokit is string content (counts)` | `msg="first` ⏎ `# octokit …` ⏎ `"` | rc0; line 2 emitted |
| A2 | `shell comment after multi-line quote closes is NOT counted` | dq string closes, then `# octokit …` | rc1 |
| A3 | `shell multi-line single-quote body counts; backslash stays literal` | `msg='first \` ⏎ `# octokit …` ⏎ `'` | rc0; line 2 emitted |
| A4 | `shell comment after single-quote close is NOT counted` | sq closes, then `# octokit …` | rc1 |
| A5 | `shell multi-line backtick body # octokit counts` | `` x=`cmd `` ⏎ `# octokit …` ⏎ `` ` `` | rc0; line 2 emitted |
| A6 | `shell escaped double-quote preserves state then closes deterministically` | `msg="a \" still open` ⏎ body ⏎ `"` ⏎ real comment | rc0; body emitted; post-close comment NOT emitted |
| A7 | `JS template literal body // octokit is string content (counts)` | ``const msg = ` `` ⏎ `// octokit …` ⏎ `` `; `` | rc0; line 2 emitted |
| A8 | `JS comment after template closes is NOT counted` | template closes, then `// octokit …` | rc1 |
| A9 | `JS escaped backtick preserves state then closes deterministically` | `` `a \` still open `` ⏎ body ⏎ `` `; `` ⏎ real comment | rc0; body emitted; post-close comment NOT emitted |
| A10 | `quote-like text in a real shell comment does not seed state` | `echo hi # don't seed "…` ⏎ `# octokit …` | rc1 |
| A11 | `quote-like text in a real JS comment does not seed state` | ``call(); // don't seed ` …`` ⏎ `// octokit …` | rc1 |
| A12 | `comment-seeded triple fragment cannot invert a later real docstring (counts)` | `# note: """ fragment` ⏎ `DOC = """` ⏎ `# octokit …` ⏎ `"""` | rc0; line 3 emitted (**fails on current main** — latent inversion) |
| A13 | `heredoc-like text in a real shell comment does not seed heredoc state` | `echo hi # <<EOF` ⏎ `# octokit …` ⏎ `EOF` | rc1 |
| A14 | `yaml keeps hash comments without shell quote state` | `key: "opens` ⏎ `# octokit …` | rc1 |
| A15 | `yaml does not inherit shell heredoc state` | `run: <<EOF` ⏎ `# octokit …` | rc1 (**rc0 on current main** — mandated boundary change) |
| A16 | `yaml real value hit still counts (dangerous-direction control)` | `token: octokit # note` | rc0 |
| A17 | `shell opener line with code hit still counts (control)` | `msg="octokit opener` ⏎ … | rc0; line 1 emitted |

A1/A7 are the two mutation targets (§6.4). A2/A4/A8 prove closing restores
comment recognition. A10–A13 pin the seeding boundary (§4.1.4(1)).
A14–A16 pin the `_HASH_LIKE` split. Every existing (pre-i150) case must
stay green and byte-identical.

### 6.2 Direct-import pins (invariant fixture; PASS label prefix `[i150]`; count 12)

| # | Pin |
|---|---|
| P1 | shell config carries exactly the three delimiters `' " \`` in `multiline_quotes` |
| P2 | `.js`/`.ts` route to a config whose `multiline_quotes` is exactly the backtick |
| P3 | `.go`/`.java`/`.rs` keep C-like configs with empty `multiline_quotes` |
| P4 | `.yaml` keeps `shell_hash` True with `heredoc` False, empty `multiline_quotes`, `shebang_aware` True |
| P5 | `detect_open_multiline_quote` opens on `"` and stays open at EOL |
| P6 | escaped `\"` (dq) and `` \` `` (backtick) do not close their regions |
| P7 | single-quote region is literal: backslash does not escape; next `'` closes |
| P8 | `precompute_line_states`: a `"` inside a proven comment tail does not seed state (next line not in-string) |
| P9 | `precompute_line_states`: a real unclosed `msg="` opener does seed state (next line in-string) |
| P10 | `precompute_line_states`: A12's shape — comment triple fragment cannot invert; docstring body line is in-string |
| P11 | `precompute_line_states`: `# <<EOF` in a comment does not seed heredoc state |
| P12 | `scan_multiline_quote_close` returns the exact tail index past the closer |

### 6.3 Issue-187 fixture self-tests (PASS label prefix `[i150-187]`; count 10 on rg hosts)

| # | Label (suffix after `[i150-187] `) | Proof |
|---|---|---|
| S1 | `clean live-shaped tree passes` | temp tree mirroring the inventory, clean content → exit 0 path |
| S2 | `stale README.md fails` | stale wording only in temp README.md → match detected |
| S3 | `stale ROADMAP.md fails` | stale wording only in temp ROADMAP.md → match detected |
| S4 | `stale active doc fails` | stale wording only in a temp live tracker (docs/trackers/) → match detected |
| S5 | `excluded historical categories stay clean` | stale wording planted in CHANGELOG.md, docs/handoffs, docs/v2/handoffs (closure report), docs/logs, docs/reviews, docs/retros, docs/v2/specs (registration record), docs/trackers/v1-10-0-antigravity-cli-migration.md, review-board → scan stays clean |
| S6 | `rg and grep backends agree on stale input` | forced-rg vs forced-grep on the S2 tree: both match (SKIP with reason on rg-less hosts) |
| S7 | `rg and grep backends agree on clean input` | forced-rg vs forced-grep on the S1 tree: both clean (SKIP with reason on rg-less hosts) |
| S8 | `rg-less PATH selects and executes the grep backend` | PATH filtered of every rg-bearing dir → `select_backend` returns grep AND a real grep scan runs clean on the S1 tree |
| S9 | `grep operational error fails closed with a backend diagnostic` | forced-grep scan of a nonexistent path → status ≥ 2 propagates, diagnostic names grep + status |
| S10 | `rg operational error fails closed with a backend diagnostic` | forced-rg scan of a nonexistent path → status ≥ 2 propagates, diagnostic names rg + status (SKIP with reason on rg-less hosts) |

### 6.4 Mutation matrix (Phase C evidence; each mutation independently kills its positive)

| Mutation | Applied to | Expected |
|---|---|---|
| M-A: empty the shell `multiline_quotes` set (`{"'", '"', "\`"}` → `set()`) | `scripts/_lib/strip_comments.py` `_BASH_LIKE` | A1 FAILS (and A3/A5 family); A7 still PASSES; restore → all green |
| M-B: empty the JS `multiline_quotes` set (`{"\`"}` → `set()`) | `scripts/_lib/strip_comments.py` `_JS_LIKE` | A7 FAILS; A1 still PASSES; restore → all green |

Procedure: deterministic in-place `python3 -c` edit of the one config line,
run the comment-aware fixture capturing the targeted FAIL lines and exit 1,
`git checkout -- scripts/_lib/strip_comments.py`, rerun green. Output and
exits are preserved in `review-board/i150-token/phase-c-mutation-evidence.md`.

### 6.5 Manual / integration steps

Kickoff §7 validation commands after Phase C and after every D.4 change:
the three fixtures, `scripts/verify-grep-gates.sh`,
`scripts/verify-fix-summary-regressions.sh --manifest manifests/i150-token.yaml`,
`python3 -m py_compile scripts/_lib/strip_comments.py`, `git diff --check`,
full `bash scripts/verify-all.sh`, and the emitted
`scripts/llm-dev strict-p3-commands manifests/i150-token.yaml` block.

## 7. Migration / Compatibility

- No interface, flag, exit-code, or engine change on
  `scripts/grep-code-only.sh`; legacy (non `--code-only`) mode untouched.
- `strip_comments.py` changes are additive state carriers plus the seeding
  boundary of §4.1.4(1) (regressed-pinned) and the YAML heredoc removal
  (A15, mandated). All existing fixture cases must pass byte-identically.
- The issue-187 fixture keeps its path, its single EH-15-A registration row
  in `scripts/verify-all.sh` (expected exit 0), its pattern family, and its
  three-way exit contract. Hosts without rg change behavior from hard
  exit 127 (W3) to a working grep-backend sweep — that is the fix.
- Rollback: revert the four governed paths; no other surface depends on
  the new behavior.

## 8. Risk Assessment

| # | Risk | Direction | Mitigation |
|---|---|---|---|
| R1 | New carried state drops a real hit (dangerous) | dangerous | state only ever FORCES counting (`in_string_region` → keep); the per-line comment stripper is unchanged; A16/A17 controls; watch-item re-attestation at every lens |
| R2 | Seeding change (§4.1.4(1)) silently changes triple/heredoc opener detection | both | deterministic boundary regressions A10–A13 + P8–P11; A12 proves the shipped dangerous-direction inversion is FIXED, not introduced |
| R3 | Nested JS template with embedded backtick inside `${…}` toggles state early → a later genuinely-in-template `//` line could drop | dangerous (residual) | out of scope by kickoff (no nested-template/interpolation parsing); documented honestly here and in module docs; single-level literals exact; gate corpus contains no nested-template gate tokens |
| R4 | #207 inventory misses a live surface or flags truthful history | convenience/false-fire | explicit reviewable inventory (§4.5) verified against the base's full match map; S2–S5 prove both directions |
| R5 | Backend divergence (rg ignore semantics vs grep -r) | convenience (grep broader → fires more) | documented; S6/S7 agreement on controlled trees; live divergence only ever fail-toward-firing |
| R6 | Self-test seams leak into live behavior | integrity | seams are function arguments only; live path always derives backend+root from production selection; S8 exercises the real selection |
| R7 | This slice's own lifecycle docs trip the widened sweep | operational | indirection discipline (§4.5 last paragraph); live sweep runs in verify-all before every commit gate |

Monitoring: the fixtures run inside `verify-all.sh` (EH-15-A row + EH-5 row
+ verify-grep-gates behavioral run) on every full verification.

## 9. Exclusion List

- Do NOT change `scripts/grep-code-only.sh` (interface, git-grep scope,
  POSIX-ERE engine, exit semantics, legacy mode).
- Do NOT touch the read-only surfaces (`scripts/verify-grep-gates.sh`,
  `scripts/verify-all.sh`, `scripts/verify-fix-summary-regressions.sh`) —
  a reproduced registration defect is a scope-violation halt for Meta.
- Do NOT weaken "ambiguity counts"; never add a rule that drops a row it
  cannot PROVE is comment-only.
- Do NOT add an AST/parser dependency (`ast.parse`, tree-sitter, …) or an
  unrelated language grammar; do NOT claim nested-template/interpolation
  parsing.
- Do NOT rewrite ROADMAP.md, README.md, CHANGELOG.md, historical handoffs/
  logs/reviews/retros/evidence, or any truthful stale-era record to make
  the #207 sweep pass.
- Do NOT add a second verify-all registration or an ambient (env-var)
  bypass seam to the issue-187 fixture.
- Do NOT import WIP-branch work beyond the three permitted #150 paths'
  re-derived behavior; never merge/rebase/cherry-pick the WIP branch.
- Do NOT touch schemas, runtime/provider behavior, receipt formats, route
  redaction, lifecycle verification, `strict_p3_core`, or provider
  equivalence.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
                    gate pattern (POSIX ERE)
                          |
             scripts/grep-code-only.sh --code-only          [read-only]
                          |
              git grep -nE  ->  path:line:content rows
                          |
                          v
        scripts/_lib/strip_comments.py (MODIFY)
        +----------------------------------------------------------+
        | per matched file                                         |
        |   precompute_line_states(path, lang)   <- reads real file|
        |     carried regions:                                     |
        |       triple-string  heredoc  block-comment   [existing] |
        |       shell ' " ` quotes      [NEW _BASH_LIKE]           |
        |       JS/TS ` template        [NEW _JS_LIKE]             |
        |       (none for YAML-like)    [NEW _HASH_LIKE split]     |
        |     openers seeded ONLY from find_code_region(code) [NEW]|
        |   per matched line:                                      |
        |     in_string_region? -> COUNT (emit verbatim)           |
        |     else find_code_region -> comment-tail strip [as-is]  |
        |          -> re-test via external `grep -E`  [as-is] -----+--> ext: /usr/bin/grep
        |     any error/ambiguity -> COUNT (fail toward firing)    |
        +----------------------------------------------------------+
                          |
              exit 0 (>=1 surviving row) / 1 / >=2

        issue-187 fixture (MODIFY)                    [EH-15-A row in
        +------------------------------------------+  verify-all.sh:
        | select_backend: command -v rg ? rg       |  read-only]
        |                 : grep -rnE  (portable)  |
        | inventory: existing roots + README.md    |
        |   + ROADMAP.md + live trackers           |
        |   (archived migration trackers, handoffs,|
        |    logs, reviews, retros, v2 history,    |
        |    review-board, CHANGELOG excluded)     |
        | existence pre-check -> error, not clean  |
        | self-tests S1..S10 (mktemp trees)        |
        | live sweep -> match:1 / clean:0 / err>=2 |
        +------------------------------------------+
                   |                      |
              ext: rg (optional)     ext: grep -rnE
```

External dependencies (`ext:`) are marked; everything else is
repo-internal. Read-only surfaces are labeled.

### 10.2 State Machine (per-file line-state; error paths included)

```text
                +--------------------- CODE ----------------------+
                | seed openers from find_code_region(code) ONLY   |
                +--+--------+-----------+-----------+---------+---+
       opener:     |        |           |           |         |
       ''' / """   |     <<TERM        ' " `      ` (JS)    /* (no close)
                   v        v           v           v         v
              IN_TRIPLE  IN_HEREDOC  IN_SHELL_Q  IN_TEMPLATE IN_BLOCK
              (line in   (line in    (line in    (line in    (line in
               region     region      region      region      block =>
               COUNTS)    COUNTS)     COUNTS)     COUNTS)     strippable)
                   |        |           |           |         |
       closer:  same '''  exact TERM  matching    unescaped  */
                on line   line        unescaped   ` closes
                          (strip==)   delim; \x
                                      inert in '
                   |        |           |           |         |
                   +--------+-----+-----+-----------+---------+
                                  v
                     tail after close -> re-enters CODE
                     (comment recognition restored; tail runs
                      through find_code_region before seeding)

   error / ambiguity paths (ALL terminate in COUNT):
     unreadable file -> no state map -> line-local heuristic -> COUNT bias
     unterminated quote/region at EOF -> remaining lines COUNT
     grep -E re-test failure/missing -> COUNT
     unknown extension -> whole line is code -> COUNT
```

## 11. Contract enumeration checklist (v1.2+)

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §4.1.1 configs | `_BASH_LIKE.multiline_quotes = {' " \`}` | `_BASH_LIKE["multiline_quotes"]` + pin P1 | schema-field |
| §4.1.1 configs | `_JS_LIKE` (backtick only; 6 extensions) | `_JS_LIKE` dict + pin P2 | schema-field |
| §4.1.1 configs | `_HASH_LIKE` (yaml/yml/toml/cfg/ini/conf) | `_HASH_LIKE` dict + pin P4 | schema-field |
| §4.1.1 configs | `_PY_LIKE/_C_LIKE/_SQL_LIKE.multiline_quotes = set()` | config dicts + pin P3 | schema-field |
| §4.1.2 scanners | forward quote-state scanner | `detect_open_multiline_quote` + P5–P7 | function |
| §4.1.2 scanners | close-scan with tail index | `scan_multiline_quote_close` + P12 | function |
| §4.1.3 states | in-string includes quote/template regions | `precompute_line_states` + P9 | function |
| §4.1.3 states | openers seeded from code region only | `precompute_line_states` step 3 + P8/P10/P11 | function |
| §6.1 cases | A1–A17 | `examples/grep-code-only-comment-aware-fixture.sh` `[i150]` asserts | test |
| §6.2 pins | P1–P12 | `examples/strip-comments-invariant-fixture.py` `[i150]` checks | test |
| §6.3 self-tests | S1–S10 | issue-187 fixture `[i150-187]` self-tests | test |
| §6.4 mutations | M-A, M-B | `review-board/i150-token/phase-c-mutation-evidence.md` | test |
| §4.4 backend | `select_backend` rg-or-grep | fixture function `select_backend` + S8 | function |
| §4.4 exit contract | match→1 / clean→0 / error→status≥2 | fixture main scan block + S9/S10 | function |
| §4.5 inventory | include/exclude table | fixture inventory array + S2–S5 | schema-field |

## 12. Helper-divergence disclosure (v1.3+)

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---------------------------|-------------------------|-------------------|-------------|-----------|
| `detect_open_triple(content, open_delim)` | full-line seeding in `precompute_line_states` | seed from proven code region | **Extend call-site input** (signature unchanged) | §4.1.4(1); regressions P10/A12 pin the boundary |
| `detect_heredoc_open(content)` | full-line seeding | seed from proven code region | **Extend call-site input** (signature unchanged) | §4.1.4(1); regressions P11/A13 |
| `find_code_region(content, lang, in_block)` | matched-line comment stripping | additionally strip closing-line tails / seed inputs | **Reuse as-is** (no signature change) | single comment-boundary authority; no parallel helper |
| shipped issue-187 `rg` invocation | hard-coded `rg -n` | backend-neutral `scan` | **Diverge (rewrite within the same fixture)** | the hard dependency IS the defect (W3); the fixture is the governed surface; pattern + exit contract preserved |

## A.5 Self-review

| Item | Result | Evidence |
|---|---|---|
| No TBD/placeholder content | yes | direct-run: full-text pass over this file |
| Implementable without follow-up questions | yes | §4.1–§4.5 name every config key, function, case input, and inventory entry; §6 pins counts (17/12/10) |
| Both diagrams present, components match prose, error paths shown | yes | §10.1/§10.2 cross-checked against §4 component names and §8 error paths |
| Every open question has a recommendation | yes | §5 — all four resolved with decisions |
| Every referenced path exists (or is CREATE) | yes | direct-run: all §3.1 paths verified at `8e3b9e64`; the only CREATE surfaces are lifecycle artifacts declared in the manifest |
| Honest risk rating defensible under adversarial review | yes | §8 documents the nested-template residual (R3) and both failure directions rather than claiming a parser |
