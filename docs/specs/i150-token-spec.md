---
id: i150-token-spec
deliverable_id: i150-token
role: spec-author
family: claude
version: 1.1
status: draft-for-review
---

# Spec v1.1 — i150-token

## 0. Revision record (v1.0 → v1.1)

v1.0 (frozen at `9195a1bdba59cd0e0d4e6a388ea69a8cf606bd74`) was reviewed by
the preserved, failed B.1 round 1 (2/3 countable; adjudicated in
`docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`). v1.1 closes
the codex peer seat's three preserved findings and incorporates the
maintainer's independent pre-board audit, under the maintainer's recorded
continuous-through-D.5 authority:

1. **Sticky ambiguity replaces the nested-template residual** (codex
   P-blocker 1). Unsupported grammar inside an open string region no longer
   leaves a suppression window: it transitions the file's scan to a sticky
   `ambiguous_open` state that maps to `in_string_region == true` for every
   later physical line and never clears (§4.1.2b). Applies to JavaScript
   template interpolation and to embedded shell command substitution inside
   open double-quote/backtick regions (audit extension).
2. **Shell single-quote semantics aligned** (codex P-blocker 2),
   constrained to `_BASH_LIKE`: `find_code_region`, heredoc detection, and
   the multiline scanners all treat a backslash inside `'…'` as literal for
   shell files (§4.1.4(2c)); backtick spans honor backslash escapes in all
   three parsers. The exact codex reproduction traces incoming states
   `[false, false, true, true]` and is pinned end-to-end and directly.
3. **Count/seed split** (audit). Text retained so an ambiguous CURRENT row
   still counts is not automatically safe to SEED future state: the line
   scanner now yields a conservative `count_region` (matched-line re-test;
   byte-compatible with the shipped safe rule) and a proven `seed_region`
   (future-state seeding only; unproven tails excluded) (§4.1.2a).
4. **Proven close-tail handling generalized to Python triple strings**
   (audit): a triple-quote fragment in a closing line's trailing comment
   can no longer reopen phantom state and suppress a later real docstring
   body (§4.1.3, case A20/P20).
5. **Inventory**: both `manifest` and `manifests` are live roots, with a
   dedicated stale-`manifests/` self-test (codex P-major 3; §4.5, S11).
6. **A2/A4/A8 clarified**: the convenience drop is for an ordinary comment
   on the physical line AFTER the closer; a comment-only match on the
   closing line itself is a documented conservative overcount because a
   matched physical line that starts inside a string is emitted whole
   (§6.1 note).
7. **Recalculated cardinalities**: 21 end-to-end cases, 21 direct pins,
   11 fixture self-tests, 4 mutations (adds ambiguity-poisoning and
   shell-quote-alignment mutations). Manifest assertions updated to match.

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
physical lines with proven-code seeding and a sticky ambiguity fallback,
and make the issue-187 sweep portable and active-doc-complete, all proven
by deterministic fixtures and mutation checks.

**Watch item (verbatim invariant; every board lens re-attests it):**
Comment or prose can never suppress a genuine code-only gate hit: ambiguous
tokenization counts the row; a matched line starting inside an open
multiline shell string or JS/TS template literal counts as code; and the
issue-187 sweep fails toward firing — a missing path or backend error is
never a clean scan.

## 2. Scope

In scope:

- [x] `scripts/_lib/strip_comments.py` — carry multiline quote/template
      state across physical lines; count/seed split; sticky `ambiguous_open`
      for unsupported embedded grammar; shell single-quote alignment; YAML
      config split; Python triple close-tail hardening.
- [x] `examples/grep-code-only-comment-aware-fixture.sh` — 21 new
      deterministic end-to-end cases (labels `[i150]`, §6.1).
- [x] `examples/strip-comments-invariant-fixture.py` — 21 new direct-import
      pins (labels `[i150]`, §6.2).
- [x] `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`
      — full rewrite: backend selection, deterministic active-doc inventory
      (including `manifest` AND `manifests`), eleven self-tests (labels
      `[i150-187]`, §6.3) before the live sweep, preserved three-way exit
      contract.

Out of scope (rationale in §9):

- `scripts/grep-code-only.sh` and every read-only verifier/registration
  surface (interface, exit semantics, ERE engine, legacy mode unchanged).
- Any AST/parser dependency, complete shell/JS grammar, or nested
  template/interpolation PARSING — unsupported grammar is handled by the
  sticky counting state, never by grammar emulation.
- Rewriting any historical document to make the #207 sweep pass.
- `scripts/verify-all.sh` (the single existing EH-15-A registration row for
  the issue-187 fixture already runs it; the rewritten fixture self-tests
  internally so no second registration is needed).

## 3. Dependencies

- Kickoff (frozen Meta input): `docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`
  (blob `01ac73ae29628d0c8ad9279e60f32a3f84af24a9`).
- Maintainer authority of record for this revision: the 2026-07-16
  continuous-through-D.5 directive plus the independent pre-board audit,
  both recorded in `docs/trackers/i150-token.md` (working notes) and
  `docs/logs/2026-07-14_i150-token.md`. D.6, post-board falsification,
  Phase E, push, PR, merge, closure, tags, releases, and all GitHub
  contact remain held.
- Manifest: `manifests/i150-token.yaml` (manifest_version 2.1.0; assertion
  values recalibrated by this revision).
- Effective changed-path base: `8e3b9e645a54039b1c4003f7b2925641d3ca8f0a`.
- Preserved round-1 board evidence (immutable): commits `fd76bde2`,
  `35e9e41c`, `349e8fbd`.
- WIP parts bin (read-only): `414d85dcefd3d3fcdc369d2698b068b71d68b8a7`,
  inspected only at the three permitted #150 paths; behavior re-derived
  here (deviations documented in §4.1.4).
- Host tools: bash, git, python3, POSIX `grep -E`, optionally `rg`.

### 3.1 Frozen governed and read-only blobs (unchanged from base)

Governed implementation surface (the only four paths Phase C may change):

| Path | Blob at freeze |
|---|---|
| `scripts/_lib/strip_comments.py` | `046328d930769e487c165fc5af44fea050a7ab7e` |
| `examples/grep-code-only-comment-aware-fixture.sh` | `48d0a9d54e6b4a8494706ba56de442da277e8037` |
| `examples/strip-comments-invariant-fixture.py` | `0fc09cb35b773137fe68496eb5538ecd36503c50` |
| `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh` | `ae6b68dd3337083debe8a8611ad846d0afc24e77` |

Read-only regression/registration surfaces (byte-identical through the
whole slice):

| Path | Blob at freeze |
|---|---|
| `scripts/grep-code-only.sh` | `0f7ce64656726059ffc97097e7c98b5bbb21ac53` |
| `scripts/verify-grep-gates.sh` | `ef910fb9339ef055dc9467ce39764e76f9121c8c` |
| `scripts/verify-all.sh` | `43d246db92bdc51839f71ca7eb596a8ab156b418` |
| `scripts/verify-fix-summary-regressions.sh` | `780c66c6035efb51d17fddafd0a061f48b8b8b2c` |

All eight blobs remain byte-identical to the effective base `8e3b9e64`
(and to the original routed base `5bdace4d`). The B.1 round-2 review
target is the commit carrying THIS v1.1 revision; the orchestrator records
its SHA in the tracker and the round-2 dispatch intent immediately after
committing.

## 4. Technical Design

### 4.0 Baseline defect witnesses (first-hand, shipped entry points)

Unchanged from v1.0 and independently reproduced by the round-1 codex seat
at the frozen v1.0 target. Summarized; full commands/outputs preserved in
the v1.0 spec at `9195a1bd` and in the codex round-1 verdict copy.

- **W1** (shell): a multiline double-quoted string whose body line starts
  `# octokit …` — `--code-only` rc=1 with the hit dropped; legacy mode
  rc=0 shows it; the heredoc control rc=0 proves the multiline machinery
  exists but carries no quote state.
- **W2** (JS): a template-literal body line starting `// octokit …` —
  `--code-only` rc=1, hit dropped.
- **W3** (#207): with every rg-bearing PATH dir removed, the shipped
  fixture exits 127 (`rg: command not found`); with rg, rc=0.
- **W4** (#207): stale wording planted in README.md, ROADMAP.md, and an
  active tracker is MISSED (rc=0) while the same wording under covered
  `docs/specs` FIRES (rc=1). Temporary data reverted; tree verified clean.

Two additional latent dangerous-direction defects in shipped code are
witnessed BY the new deterministic cases themselves (each fails on current
main): comment-seeded triple-string inversion (A12) and same-line
backtick-escape misclose (subsumed by the alignment rule, §4.1.4(2c)); the
close-tail reopen (A20) and embedded-grammar desync (A21) likewise fail on
main.

### 4.1 Component 1 — `scripts/_lib/strip_comments.py` (MODIFY)

The defect: `find_code_region` resets quote state per physical line, and
`precompute_line_states` carries only Python triple-string, shell heredoc,
and C/SQL block-comment state — so a matched line beginning inside an open
shell quote or JS template literal is misclassified and dropped (W1/W2).

#### 4.1.1 Language-config changes

| Config | Change | Semantics |
|---|---|---|
| `_BASH_LIKE` (`.sh .bash .zsh .ksh`) | `multiline_quotes: {"'", '"', "`"}`; `sq_literal: True`; `embedded_sticky: True` | carry all three delimiters across lines; single-quote backslash is LITERAL in every parser; unsupported embedded substitution grammar inside open `"`/`` ` `` regions goes sticky |
| `_JS_LIKE` (new; `.js .mjs .cjs .ts .tsx .jsx`) | `{**_C_LIKE, multiline_quotes: {"`"}, template_interpolation_sticky: True}` | carry template state; `${` while a template is open goes sticky |
| `_HASH_LIKE` (new; `.yaml .yml .toml .cfg .ini .conf`) | `line ["#"], block [], shebang_aware True, shell_hash True, heredoc False, multiline_quotes set()` | present boundary-aware hash comments retained; NO heredoc, NO multiline quotes, NO shell sq-literal rule (the alignment is constrained to `_BASH_LIKE`) |
| `_PY_LIKE`, `_C_LIKE`, `_SQL_LIKE` | `multiline_quotes: set()` | no carried quote state; `.go .java .rs .c …` keep `_C_LIKE` |

#### 4.1.2 Scanning model

**(a) Count/seed split.** One internal line scan produces two regions:

- `count_region` — the shipped conservative comment-strip result,
  byte-compatible with today's `find_code_region` output (ambiguous tails,
  e.g. an unterminated `/*` remainder, are KEPT so the current row counts).
  `find_code_region(content, lang, in_block)` keeps its exact public
  signature and count semantics.
- `seed_region` — the PROVEN-code subset used exclusively to open future
  multiline state: identical to `count_region` except that text kept only
  under the ambiguity safe-rule (the unterminated-block tail) is EXCLUDED.
  Block-comment continuation itself is proven state and stays carried via
  `block_open` exactly as shipped.

Rationale (audit): text retained to count an ambiguous current row is not
automatically safe to seed future state — seeding from it manufactured the
round-1 phantom-state class.

**(b) Sticky `ambiguous_open`.** A dedicated sentinel state. Once a scan
enters it, `in_string_region` is `true` for every later physical line of
the file and the state NEVER clears (through EOF). Entry conditions:

| Context | Trigger |
|---|---|
| JS-family, template literal open | `${` (unescaped) — unsupported interpolation |
| shell, double-quote region open | unescaped `` ` `` or `$(` — embedded command substitution |
| shell, backtick region open | `$(` — nested substitution |

Escaped forms (`\$…`, `` \` ``) do not trigger. `${…}` inside a shell
double quote does NOT trigger (parameter expansion; residual documented in
§8 R5). Direction: sticky can only ever ADD counted rows — fail toward
firing; it can never suppress.

**(c) Scanners.**

- `detect_open_multiline_quote(content, open_quote, lang) -> state`:
  advances `""` / open-delimiter / `AMBIGUOUS` across one line from code
  context. Escape rules: backslash escapes the next character inside `"`
  and `` ` `` regions and OUTSIDE any region; inside `'` it is literal for
  `_BASH_LIKE` (`sq_literal`). Sticky triggers per (b).
- `scan_multiline_quote_close(content, open_quote, lang) -> (state, tail_start)`:
  for a line STARTING inside an open quote region; same escape and sticky
  rules; on close returns the index just past the closer.
- `scan_triple_close(content, delim) -> (still_open, tail_start)`: for a
  line starting inside an open Python triple string; returns the tail
  index past the closing delimiter.

#### 4.1.3 `precompute_line_states` restructure

Per physical line:

1. `in_string := ambiguous_open or bool(triple_open) or (heredoc_term is
   not None) or bool(quote_open)`; record
   `states[idx] = (in_string, block_open and not in_string)`. When
   `ambiguous_open` is set, every remaining line records in-string.
2. Advance state:
   - sticky `ambiguous_open` → nothing can change it; next line.
   - open triple string → `scan_triple_close`; if still open, next line;
     if closed, the TAIL past the closer falls through to step 3
     (generalized proven close-tail handling — a `"""` fragment in the
     closing line's trailing comment can no longer reopen state, A20/P20).
   - open heredoc → exact terminator-line check (unchanged); next line.
   - open quote/template → `scan_multiline_quote_close`; sticky trigger →
     `ambiguous_open`; still open → next line; closed → tail falls through
     to step 3.
   - otherwise the whole line is the fall-through text.
3. Code context: scan the fall-through text once for
   `(count_region, seed_region, block_open)`; then seed every region
   opener FROM `seed_region` ONLY: `detect_open_triple(seed_region, …)`,
   `detect_heredoc_open(seed_region)`,
   `detect_open_multiline_quote(seed_region, "", lang)` (which may itself
   yield a proven open OR `ambiguous_open` if a proven open's remainder
   hits a sticky trigger).

`main()` is unchanged except documentation: a matched line whose
`in_string_region` is true (now including quote, template, and ambiguous
regions) is emitted verbatim.

#### 4.1.4 Deliberate behavior boundaries

1. **Opener seeding moves from full-line to proven seed region** (v1.0
   boundary, retained). Quote-like, triple-like, or heredoc-like text in a
   proven comment tail seeds nothing (A10–A13, P8–P11); the shipped
   dangerous-direction triple inversion is fixed (A12).
2. **Deviations from the WIP parts bin and from shipped bytes** (all
   re-derivations with pinned regressions):
   (a) YAML-like configs keep `shebang_aware: True` (present behavior).
   (b) Closing-line tails re-enter code context through the comment
   stripper before seeding — quotes AND triples (A20).
   (c) **Alignment (constrained to `_BASH_LIKE` for the single-quote
   rule):** `find_code_region`, `detect_heredoc_open`, and the multiline
   scanners agree byte-for-byte on shell quote tracking — backslash inside
   `'…'` is LITERAL for shell files (the frozen helper previously treated
   it as an escape; that divergence manufactured round-1 P-blocker 2, and
   the exact repro now traces incoming states `[false, false, true,
   true]` — A19/P19). Python/C/SQL/YAML single-quote handling is
   unchanged (P15). Backtick spans honor backslash escapes in BOTH
   `find_code_region` and the scanners (this also fixes a shipped latent
   same-line class where `` \` `` misclosed a backtick span and a genuine
   in-substitution hit was stripped as a comment tail).
3. **Conservative residuals (all fail toward counting).** A never-closed
   proven quote keeps the rest of the file counted. Sticky `ambiguous_open`
   deliberately overcounts from its trigger through EOF — including
   comment-shaped lines after a would-be close (documented trade-off,
   pinned by P13). A comment-only match on a CLOSING line (which starts
   inside a string) is emitted whole — conservative overcount, consistent
   with emitting matched physical lines, not sub-line spans (§6.1 note).

### 4.2 Component 2 — `examples/grep-code-only-comment-aware-fixture.sh` (MODIFY)

Add the 21 `[i150]` end-to-end cases of §6.1 to the existing throwaway-repo
harness (existing `assert` helper; PASS label prefix `[i150]`). Existing
cases stay byte-identical.

### 4.3 Component 3 — `examples/strip-comments-invariant-fixture.py` (MODIFY)

Add the 21 `[i150]` direct-import pins of §6.2. The YAML routing pin is
REWRITTEN (the existing pin asserts `.yaml` routes to the same object as
`.sh`, which the config split invalidates by design). Every other existing
pin stays byte-identical.

### 4.4 Component 4 — issue-187 fixture (MODIFY, full rewrite)

Unchanged from v1.0 §4.4 (backend selection, existence pre-check,
self-tests before live sweep, preserved pattern family via `nine="9"`
interpolation, preserved three-way exit contract, function-parameter test
seams only, truthful rg-conditional SKIPs) with one inventory extension
and one added self-test (§4.5, §6.3 S11).

### 4.5 Exact active-doc inventory (issue #207)

Included (live/active surfaces — scanned):

| Inventory entry | Why |
|---|---|
| `manifest` `docs/specs` `scripts` `examples` `framework.md` `playbook.md` `templates` | existing live roots, preserved |
| **`manifests`** | live per-deliverable manifests (six at base, including this slice's); round-1 codex P-major — stale wording introduced there must fire (S11) |
| `README.md`, `ROADMAP.md` | issue-187's proven miss class (W4) |
| `docs/trackers/*.md` MINUS `docs/trackers/v1-10-0-antigravity-cli-migration*.md` | current live trackers; the six archived v1-10-0 migration trackers are immutable history and one holds a truthful stale-era record |
| `docs/v2/trackers/*.md` | the live v2 slice/status trackers |

The tracker globs are expanded by bash once and the identical file list is
passed to whichever backend runs; an empty glob expansion reaches the
backend as a literal unmatched pattern and fails as an operational error.

Excluded (immutable historical/evidence records — never scanned; verified
at base to hold truthful stale-era wording where noted):

| Excluded | Category (kickoff) | Truthful matches at base |
|---|---|---|
| `CHANGELOG.md` | historical release doctrine | yes (2) |
| `docs/handoffs/**` | historical handoffs | yes (May 2026) |
| `docs/v2/handoffs/**` | historical handoffs + wave closure reports + this slice's kickoff | yes (4 + kickoff) |
| `docs/logs/**` | logs | yes |
| `docs/reviews/**` | reviews | (category excluded) |
| `docs/retros/**` | retros | yes |
| `docs/v2/specs/**` and every other non-tracker `docs/v2/**` path | wave-era design/execution history incl. the Wave-0 registration record | yes |
| `docs/trackers/v1-10-0-antigravity-cli-migration*.md` | archived migration trackers | yes (1) |
| `review-board/**` | evidence trees | yes (many) |
| other `docs/` subtrees not named in the inventory | outside the deterministic active set | n/a |

A naive all-docs sweep remains invalid at this base; the excluded rows are
truthful history that must never be rewritten. This spec, the slice
tracker, and the fixture itself live INSIDE the sweep, so none of them may
spell the pattern family literally (this spec uses `<N>`; the fixture
keeps `nine="9"`).

## 5. Open Questions

None open. Resolved during v1.0 authoring (Q1–Q4, preserved at `9195a1bd`)
and during this revision:

5. Nested/unsupported grammar handling — RESOLVED: sticky `ambiguous_open`
   (maintainer-directed), never grammar emulation.
6. Single-quote alignment scope — RESOLVED: constrained to `_BASH_LIKE`;
   Python/C/SQL/YAML retain shipped escape behavior (P15).
7. Sticky trigger set for shell — RESOLVED: `$(` and unescaped backtick
   inside open `"`; `$(` inside open `` ` ``; `${` excluded (supported
   parameter expansion; residual R5).
8. Count/seed divergence surface — RESOLVED: exactly one (the
   unterminated-block ambiguous tail); pinned by P21.

## 6. Test Strategy

### 6.1 End-to-end cases (comment-aware fixture; PASS label prefix `[i150]`; count 21)

| # | Label (suffix after `[i150] `) | Input shape | Expected |
|---|---|---|---|
| A1 | `shell multi-line double-quote body # octokit is string content (counts)` | `msg="first` ⏎ `# octokit …` ⏎ `"` | rc0; line 2 emitted |
| A2 | `shell comment on the line after the double-quote closer is NOT counted` | dq closes on its own line, then `# octokit …` | rc1 |
| A3 | `shell multi-line single-quote body counts; backslash stays literal` | `msg='first \` ⏎ `# octokit …` ⏎ `'` | rc0; line 2 emitted |
| A4 | `shell comment on the line after the single-quote closer is NOT counted` | sq closes, then `# octokit …` | rc1 |
| A5 | `shell multi-line backtick body # octokit counts` | `` x=`cmd `` ⏎ `# octokit …` ⏎ `` ` `` | rc0; line 2 emitted |
| A6 | `shell escaped double-quote preserves state then closes deterministically` | `msg="a \" still open` ⏎ body ⏎ `"` ⏎ real comment | rc0; body emitted; post-close-line comment NOT emitted |
| A7 | `JS template literal body // octokit is string content (counts)` | ``const msg = ` `` ⏎ `// octokit …` ⏎ `` `; `` | rc0; line 2 emitted |
| A8 | `JS comment on the line after the template closer is NOT counted` | template closes, then `// octokit …` | rc1 |
| A9 | `JS escaped backtick preserves state then closes deterministically` | `` `a \` still open `` ⏎ body ⏎ `` `; `` ⏎ real comment | rc0; body emitted; post-close-line comment NOT emitted |
| A10 | `quote-like text in a real shell comment does not seed state` | `echo hi # don't seed "…` ⏎ `# octokit …` | rc1 |
| A11 | `quote-like text in a real JS comment does not seed state` | ``call(); // don't seed ` …`` ⏎ `// octokit …` | rc1 |
| A12 | `comment-seeded triple fragment cannot invert a later real docstring (counts)` | `# note: """ fragment` ⏎ `DOC = """` ⏎ `# octokit …` ⏎ `"""` | rc0; line 3 emitted (fails on main) |
| A13 | `heredoc-like text in a real shell comment does not seed heredoc state` | `echo hi # <<EOF` ⏎ `# octokit …` ⏎ `EOF` | rc1 |
| A14 | `yaml keeps hash comments without shell quote state` | `key: "opens` ⏎ `# octokit …` | rc1 |
| A15 | `yaml does not inherit shell heredoc state` | `run: <<EOF` ⏎ `# octokit …` | rc1 (rc0 on main — mandated boundary change) |
| A16 | `yaml real value hit still counts (dangerous-direction control)` | `token: octokit # note` | rc0 |
| A17 | `shell opener line with code hit still counts (control)` | `msg="octokit opener` ⏎ … | rc0; line 1 emitted |
| A18 | `JS unsupported interpolation goes sticky; genuine template body line counts` | ``const s = `outer ${ `inner` } text`` ⏎ `// octokit inside template body` ⏎ `` `; `` | rc0; line 2 emitted (fails on main AND under any non-sticky nesting shortcut) |
| A19 | `aligned shell single-quote semantics: the codex reproduction counts` | `echo 'x\' # real comment contains "` ⏎ `msg="real` ⏎ `# octokit is real string content` ⏎ `"` | rc0; line 3 emitted; incoming states `[F,F,T,T]` (fails on main; fails under the round-1 misaligned design) |
| A20 | `python triple close-tail comment fragment cannot reopen phantom state` | `DOC = """` ⏎ `body` ⏎ `""" # note: """ fragment` ⏎ `X = """` ⏎ `# octokit real docstring body` ⏎ `"""` | rc0; line 5 emitted (fails on main) |
| A21 | `unsupported embedded shell grammar goes sticky; genuine string line counts` | ``msg="before `inner " quote` middle`` ⏎ `# octokit inside the double-quoted string` | rc0; line 2 emitted (fails on main; fails under naive pairing) |

Note (audit clarification): A2/A4/A8 drop a comment on the physical line
AFTER the closer. A comment-only match on the closing line itself is
emitted whole — the tool emits matched physical lines, and a line that
STARTS inside a string counts; this is a documented conservative
overcount, not a defect.

A1/A7 are mutation targets for M-A/M-B; A18 for M-C; A19 for M-D (§6.4).

### 6.2 Direct-import pins (invariant fixture; PASS label prefix `[i150]`; count 21)

| # | Pin |
|---|---|
| P1 | shell config carries exactly the three delimiters `' " \`` in `multiline_quotes` |
| P2 | `.js`/`.ts` route to a config whose `multiline_quotes` is exactly the backtick |
| P3 | `.go`/`.java`/`.rs` keep C-like configs with empty `multiline_quotes` |
| P4 | `.yaml` keeps `shell_hash` True with `heredoc` False, empty `multiline_quotes`, `shebang_aware` True |
| P5 | `detect_open_multiline_quote` opens on `"` and stays open at EOL |
| P6 | escaped `\"` (dq) and `` \` `` (backtick) do not close their regions |
| P7 | shell single-quote region is literal: backslash does not escape; next `'` closes |
| P8 | a `"` inside a proven comment tail does not seed state (next line not in-string) |
| P9 | a real unclosed `msg="` opener does seed state (next line in-string) |
| P10 | comment triple fragment cannot invert (A12 shape; docstring body line in-string) |
| P11 | `# <<EOF` in a comment does not seed heredoc state |
| P12 | `scan_multiline_quote_close` returns the exact tail index past the closer |
| P13 | JS `${` inside an open template yields sticky `ambiguous_open`; a later backtick does NOT clear it; all later lines are in-string |
| P14 | `_BASH_LIKE` `find_code_region` treats `\` inside `'…'` as literal (the comment after `echo 'x\'` is stripped) |
| P15 | the single-quote alignment is constrained: Python and YAML `find_code_region` behavior on `\'` is unchanged |
| P16 | heredoc detection agrees with the literal single-quote rule (`<<EOF` after a closed `'x\'` seeds; `<<EOF` inside `'…'` does not) |
| P17 | shell dq sticky triggers: unescaped `` ` `` and `$(` enter `ambiguous_open`; `\$(` and `` \` `` do not |
| P18 | shell backtick-region sticky trigger: `$(` enters `ambiguous_open` |
| P19 | precompute on the exact codex repro file yields incoming states `[False, False, True, True]` |
| P20 | precompute on the A20 file: the close-tail comment fragment does not reopen; the real docstring body line is in-string |
| P21 | count/seed split: on an unterminated `/*` line whose tail holds a `"`, the count region KEEPS the tail (row still counts) while no quote state is seeded (next line not in-string; block state carried) |

### 6.3 Issue-187 fixture self-tests (PASS label prefix `[i150-187]`; count 11 on rg hosts)

S1–S10 unchanged from v1.0 (clean pass; stale README / ROADMAP / live
tracker each fail; excluded historical categories stay clean; rg/grep
agreement on stale and clean inputs — truthful SKIP without rg; rg-less
PATH selects and executes grep; grep and rg operational errors fail closed
with backend diagnostics), plus:

| # | Label (suffix after `[i150-187] `) | Proof |
|---|---|---|
| S11 | `stale manifests root fails` | stale wording only in a temp `manifests/<slice>.yaml` → match detected |

### 6.4 Mutation matrix (Phase C evidence; each mutation independently kills its positive)

| Mutation | Applied to | Expected |
|---|---|---|
| M-A: empty the shell `multiline_quotes` set | `_BASH_LIKE` | A1 (and the A3/A5 family) FAILS; A7 still PASSES; restore → all green |
| M-B: empty the JS `multiline_quotes` set | `_JS_LIKE` | A7 FAILS; A1 still PASSES; restore → all green |
| M-C (ambiguity poisoning): disable the sticky transition (JS `${` trigger) | scanner sticky branch | A18 FAILS; A7 still PASSES; restore → all green |
| M-D (shell quote alignment): revert `_BASH_LIKE` single-quote literalness (`sq_literal` off) | config/scanner | A19 FAILS; A1 still PASSES; restore → all green |

Procedure: deterministic in-place `python3` edit of the one config/branch
line, run the comment-aware fixture capturing the targeted FAIL lines and
exit 1, `git checkout -- scripts/_lib/strip_comments.py`, rerun green.
Output and exits preserved in
`review-board/i150-token/phase-c-mutation-evidence.md`.

### 6.5 Manual / integration steps

Kickoff §7 validation commands after Phase C and after every D.4 change:
the three fixtures, `scripts/verify-grep-gates.sh`,
`scripts/verify-fix-summary-regressions.sh --manifest manifests/i150-token.yaml`,
`python3 -m py_compile scripts/_lib/strip_comments.py`, `git diff --check`,
full `bash scripts/verify-all.sh`, and the emitted
`scripts/llm-dev strict-p3-commands manifests/i150-token.yaml` block
(strict-D.6 execution itself is maintainer-held for this cycle).

## 7. Migration / Compatibility

- No interface, flag, exit-code, or engine change on
  `scripts/grep-code-only.sh`; legacy (non `--code-only`) mode untouched.
- `strip_comments.py`: `find_code_region`'s public signature and count
  semantics are preserved byte-compatibly EXCEPT the two pinned alignment
  boundaries for shell/backtick escape handling (§4.1.4(2c); A19, P14–P16)
  and the seeding boundaries of §4.1.4(1) — every change direction is
  fail-toward-counting and every boundary carries a deterministic
  regression. All existing fixture cases must pass byte-identically.
- The issue-187 fixture keeps its path, single EH-15-A registration row
  (expected exit 0), pattern family, and three-way exit contract. Hosts
  without rg change from hard exit 127 (W3) to a working grep-backend
  sweep — the fix.
- Rollback: revert the four governed paths; no other surface depends on
  the new behavior.

## 8. Risk Assessment

| # | Risk | Direction | Mitigation |
|---|---|---|---|
| R1 | New carried state drops a real hit | dangerous | carried/sticky state only ever FORCES counting; per-line stripper count semantics unchanged; A16/A17 controls; watch-item re-attestation at every lens |
| R2 | Seeding/alignment changes silently alter existing opener detection | both | deterministic boundary regressions A10–A13, A19–A21, P8–P11, P14–P21; A12/A19/A20/A21 prove shipped or round-1 dangerous defects are FIXED, not introduced |
| R3 | Sticky overcount: after any sticky trigger, later comment-only lines count through EOF | convenience (overcount) | deliberate, pinned (P13/P17/P18); the invariant only forbids suppression |
| R4 | #207 inventory misses a live surface or flags truthful history | convenience/false-fire | explicit reviewable inventory incl. `manifests` (§4.5); S2–S5 + S11 prove both directions |
| R5 | `${…}` inside an open shell dq is treated as inert: paired inner quotes re-sync, but an odd inner-quote expansion (e.g. `${v:-"x}` shapes) can desync same-line state | mixed, rare | documented residual; embedded SUBSTITUTION (the audit-named class) is sticky; expansion-with-quotes remains a disclosed conservative gap for D.2 to weigh |
| R6 | Backend divergence (rg ignore semantics vs grep -r) | convenience (grep broader) | documented; S6/S7 agreement on controlled trees |
| R7 | Self-test seams leak into live behavior | integrity | seams are function arguments only; S8 exercises real selection |
| R8 | This slice's own lifecycle docs trip the widened sweep | operational | indirection discipline (§4.5); live sweep runs inside verify-all |

## 9. Exclusion List

Unchanged from v1.0: no `scripts/grep-code-only.sh` change; no read-only
surface edits (a reproduced registration defect is a scope-violation halt
for Meta); never weaken "ambiguity counts"; no AST/parser dependency and
no grammar emulation (sticky ambiguity is the ONLY unsupported-grammar
mechanism); no historical rewrites; no second registration or ambient
bypass seam; no WIP import beyond the three permitted paths' re-derived
behavior; no schema/runtime/provider/receipt/redaction/lifecycle/
strict_p3_core change. Additionally: no D.6/falsification/Phase-E
execution, no push/PR/merge/closure/tag/release, and no GitHub contact in
this authority envelope.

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
        +-----------------------------------------------------------+
        | per matched file                                          |
        |   precompute_line_states(path, lang)    <- reads real file|
        |     carried regions:                                      |
        |       triple-string  heredoc  block-comment    [existing] |
        |       shell ' " ` quotes       [NEW _BASH_LIKE]           |
        |       JS/TS ` template         [NEW _JS_LIKE]             |
        |       STICKY ambiguous_open    [NEW: unsupported grammar  |
        |         — never clears; counts through EOF]               |
        |       (none for YAML-like)     [NEW _HASH_LIKE split]     |
        |     one line scan -> count_region + seed_region [NEW]     |
        |     openers seeded ONLY from seed_region        [NEW]     |
        |     close-tails (quote AND triple) re-enter code [NEW]    |
        |   per matched line:                                       |
        |     in_string_region (incl. ambiguous)? -> COUNT (emit)   |
        |     else find_code_region count semantics [aligned shell  |
        |          sq-literal + backtick escapes]                   |
        |          -> re-test via external `grep -E`  [as-is] ------+--> ext: /usr/bin/grep
        |     any error/ambiguity -> COUNT (fail toward firing)     |
        +-----------------------------------------------------------+
                          |
              exit 0 (>=1 surviving row) / 1 / >=2

        issue-187 fixture (MODIFY)                    [EH-15-A row in
        +-------------------------------------------+  verify-all.sh:
        | select_backend: command -v rg ? rg        |  read-only]
        |                 : grep -rnE  (portable)   |
        | inventory: existing roots + manifests     |
        |   + README.md + ROADMAP.md + live trackers|
        |   (archived migration trackers, handoffs, |
        |    logs, reviews, retros, v2 history,     |
        |    review-board, CHANGELOG excluded)      |
        | existence pre-check -> error, not clean   |
        | self-tests S1..S11 (mktemp trees)         |
        | live sweep -> match:1 / clean:0 / err>=2  |
        +-------------------------------------------+
                   |                      |
              ext: rg (optional)     ext: grep -rnE
```

### 10.2 State Machine (per-file line-state; error paths included)

```text
                +---------------------- CODE -----------------------+
                | one scan -> count_region + seed_region;           |
                | openers seeded from seed_region ONLY              |
                +--+--------+-----------+-----------+---------+-----+
       opener:     |        |           |           |         |
       ''' / """   |     <<TERM        ' " `      ` (JS)    /* (no close)
                   v        v           v           v         v
              IN_TRIPLE  IN_HEREDOC  IN_SHELL_Q  IN_TEMPLATE IN_BLOCK
              (COUNTS)   (COUNTS)    (COUNTS)    (COUNTS)    (strippable)
                   |        |           |           |         |
       closer:  same '''  exact TERM  matching    unescaped  */
                on line   line        unescaped   ` closes
                          (strip==)   delim; \x
                                      inert in '
                   |        |           |           |         |
                   +--------+-----+-----+-----------+---------+
                                  v
                     tail after close -> re-enters CODE
                     (quote AND triple close-tails run through
                      the comment stripper before seeding)

       sticky transitions (NEVER clear; terminal counting sink):
         IN_TEMPLATE --${-->  AMBIGUOUS_OPEN
         IN_SHELL_Q(")-- ` or $( --> AMBIGUOUS_OPEN
         IN_SHELL_Q(`)-- $( -->      AMBIGUOUS_OPEN
                     AMBIGUOUS_OPEN: in_string_region = true
                     for every later line through EOF (COUNTS)

   error / ambiguity paths (ALL terminate in COUNT):
     unreadable file -> no state map -> line-local heuristic -> COUNT bias
     unterminated proven quote at EOF -> remaining lines COUNT
     unterminated /* tail -> row counts; tail NEVER seeds (seed_region)
     grep -E re-test failure/missing -> COUNT
     unknown extension -> whole line is code -> COUNT
```

## 11. Contract enumeration checklist (v1.2+)

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §4.1.1 configs | `_BASH_LIKE` `{' " \`}` + `sq_literal` + `embedded_sticky` | `_BASH_LIKE` dict + P1/P14/P17 | schema-field |
| §4.1.1 configs | `_JS_LIKE` backtick + `template_interpolation_sticky` | `_JS_LIKE` dict + P2/P13 | schema-field |
| §4.1.1 configs | `_HASH_LIKE` (no heredoc/quotes/sq-rule) | `_HASH_LIKE` dict + P4/P15 | schema-field |
| §4.1.1 configs | `_PY_LIKE/_C_LIKE/_SQL_LIKE` empty quote set | config dicts + P3 | schema-field |
| §4.1.2a regions | `count_region` vs `seed_region` | internal line scan + P21 | function |
| §4.1.2b sticky | `ambiguous_open` entry table (3 triggers) | scanner sticky branches + P13/P17/P18 | function |
| §4.1.2c scanners | forward scanner | `detect_open_multiline_quote` + P5–P7 | function |
| §4.1.2c scanners | quote close-scan with tail | `scan_multiline_quote_close` + P12 | function |
| §4.1.2c scanners | triple close-scan with tail | `scan_triple_close` + P20 | function |
| §4.1.3 states | in-string incl. ambiguous | `precompute_line_states` + P9/P13 | function |
| §4.1.3 states | seed-region-only opener seeding | `precompute_line_states` step 3 + P8/P10/P11/P21 | function |
| §4.1.4(2c) alignment | shell sq-literal + backtick escapes across all three parsers | `find_code_region`/`detect_heredoc_open`/scanners + A19/P14/P16/P19 | function |
| §6.1 cases | A1–A21 | comment-aware fixture `[i150]` asserts | test |
| §6.2 pins | P1–P21 | invariant fixture `[i150]` checks | test |
| §6.3 self-tests | S1–S11 | issue-187 fixture `[i150-187]` self-tests | test |
| §6.4 mutations | M-A, M-B, M-C, M-D | `review-board/i150-token/phase-c-mutation-evidence.md` | test |
| §4.4 backend | `select_backend` rg-or-grep | fixture function + S8 | function |
| §4.4 exit contract | match→1 / clean→0 / error→status≥2 | fixture main scan block + S9/S10 | function |
| §4.5 inventory | include/exclude table incl. `manifests` | fixture inventory array + S2–S5, S11 | schema-field |

## 12. Helper-divergence disclosure (v1.3+)

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---------------------------|-------------------------|-------------------|-------------|-----------|
| `find_code_region(content, lang, in_block)` | matched-line comment stripping (count) | count semantics preserved; internal scan additionally yields `seed_region`; shell sq-literal + backtick-escape alignment | **Extend internally** (public signature and count contract unchanged; two pinned alignment boundaries) | single comment-boundary authority; the round-1 phantom class is closed by consuming its proven seed output |
| `detect_open_triple(content, open_delim)` | full-line seeding | seed from `seed_region`; close-tail via `scan_triple_close` | **Extend call-site input** (signature unchanged) | §4.1.4(1)/(2b); A12/A20, P10/P20 |
| `detect_heredoc_open(content)` | full-line seeding; internal `\'` escape | seed from `seed_region`; literal single-quote tracking (shell-only helper) | **Extend call-site input + align internal quote rule** | §4.1.4(2c); A13/P11/P16 |
| shipped issue-187 `rg` invocation | hard-coded `rg -n` | backend-neutral `scan` | **Diverge (rewrite within the same fixture)** | the hard dependency IS the defect (W3); pattern + exit contract preserved |

## A.5 Self-review

| Item | Result | Evidence |
|---|---|---|
| No TBD/placeholder content | yes | direct-run: full-text pass over this file |
| Implementable without follow-up questions | yes | §4.1 names every config key, sentinel, trigger token, scanner, and region; §6 pins exact counts (21/21/11) and 4 mutations |
| Both diagrams present, components match prose, error paths shown | yes | §10.1/§10.2 carry the count/seed split, the AMBIGUOUS_OPEN sink with its three transitions, and every §8 error path |
| Every open question has a recommendation | yes | §5 — Q1–Q8 all resolved with decisions |
| Every referenced path exists (or is CREATE) | yes | direct-run: §3.1 paths verified at `8e3b9e64`; CREATE surfaces are lifecycle artifacts declared in the manifest |
| Honest risk rating defensible under adversarial review | yes | §8 discloses the sticky overcount trade-off (R3) and the `${…}`-quoting residual (R5) with directions, instead of claiming a parser |
