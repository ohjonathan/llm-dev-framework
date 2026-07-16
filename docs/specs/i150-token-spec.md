---
id: i150-token-spec
deliverable_id: i150-token
role: spec-author
family: claude
version: 1.2
status: draft-for-review
---

# Spec v1.2 — i150-token

## 0. Revision record

**v1.0** (frozen `9195a1bd`) was reviewed by the preserved, failed B.1
round 1 (2/3 countable; codex Request changes with three findings;
adjudicated in `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`).

**v1.1** (`2d4675be`) closed those findings and the first maintainer audit
but was **pre-dispatch-falsified by the maintainer's consolidated
replacement audit before any round-2 seat ran**; it is preserved immutably
and superseded by this revision. No round-2 dispatch occurred against it.

**v1.2 (this revision)** corrects every consolidated-audit blocker:

1. **Trigger-line force-count.** One exact ambiguity representation — the
   module constant `AMBIGUOUS_OPEN` — is both a sticky through-EOF state
   AND a current-line force-count: a sticky trigger found in proven code
   overwrites the CURRENT line's recorded state to counting, so a genuine
   comment-shaped hit on the trigger's own physical line can no longer be
   stripped by the line-local scanner (§4.1.2b, A24/P22). A trigger inside
   a stripped comment tail seeds nothing (unchanged).
2. **Named internal scan helper.**
   `_scan_code_regions(content, lang, in_block) -> (count_region,
   seed_region, block_open)`; `find_code_region(content, lang, in_block)
   -> (count_region, block_open)` remains as the byte-compatibility
   wrapper. Every shipped-compatibility claim is qualified by the two
   pinned helper corrections: shell single-quote literalness and
   escaped-backtick handling (§4.1.4(2c), P14/P31/P32).
3. **Non-vacuous sticky cases.** A18 and A21 rebuilt as host-parser-valid
   shapes a flat non-sticky one-bit scanner provably suppresses
   (node --check / bash -n verified; §6.1); a same-trigger-line case and
   pin added (A24/P22).
4. **Shell parameter expansion inside an open double quote is sticky.**
   The prior mixed-direction residual (v1.1 R5) contradicted the watch
   item and is REMOVED: unescaped `${` inside an open double-quote region
   enters the same current-line + sticky ambiguity (A22/P17), with
   escaped-form negative coverage (A23).
5. **ANSI-C quoting modeled.** `$'…'` opens a distinct escape-honoring
   quote state in BOTH the scanners and the comment stripper (`\'` does
   not close it; plain `'…'` stays literal) (A25/P23).
6. **Triple-close backslash parity.** `scan_triple_close` counts the
   consecutive backslashes immediately before a candidate delimiter:
   odd → escaped, not a close; even → close (A-coverage in A20's file
   family, P24).
7. **Heredoc correctness and fallback.** Openers carry
   `(terminator, strip_tabs)`: `<<EOF` closes only on a line exactly equal
   to the terminator at column zero; `<<-EOF` additionally permits leading
   TABS only. Multiple recognized heredocs queue in order. Any other
   unquoted `<<` form in proven code (digit-led, `$`-led, or otherwise
   outside the identifier-only grammar) enters sticky ambiguity instead of
   silently yielding no state; `<<<` here-strings remain excluded
   (A26/A27/A28, P25–P27).
8. **Unavailable state lookup counts.** For a carried-state-capable
   language, an unreadable file, nonnumeric line number, or absent
   state entry force-counts the matched row (the shipped line-local
   suppression fallback is removed for these cases) (P28–P30).
9. **Escaped-backtick correction pinned same-line.** `find_code_region`
   honors backslash-escaped backticks, proven on a one-line template
   (A29/P31). Truthful statement: this alignment applies to the comment
   stripper and the multiline scanners; heredoc detection does not consume
   backticks and is not extended.
10. **Count/seed separation proven with a carried delimiter.** The pin
    uses a JS backtick inside an unterminated block-comment tail: the row
    still counts, the backtick seeds nothing, the block carries, and a
    post-close ordinary comment drops (A30/P21); a dedicated
    count-as-seed poisoning mutation kills it (M-E).
11. **Mutations rebuilt to genuinely kill** (§6.4): common sticky-effect
    disable (M-C kills the JS AND shell sticky positives), one-sided
    single-quote divergence recreated in the comment stripper only (M-D
    kills the codex repro), count-as-seed poisoning (M-E), plus the two
    carried-state removals (M-A/M-B). Restoration is byte-exact from a
    pristine temp copy with hash verification — never a checkout of
    uncommitted Phase-C work.
12. **Inventory includes active v2 specs.** `docs/v2/specs/*.md` minus
    exactly the three historical registration notes
    `docs/v2/specs/v2-wave0-board-*-verifier-registration.md` (only the
    Board-A note holds the stale pattern at base), with a dedicated
    stale-active-v2-spec self-test (S12).
13. **Portable self-test cardinality.** The fixture emits exactly one
    PASS-or-SKIP outcome line per self-test on every host (SKIP only for
    the three rg-dependent tests on rg-less hosts); the manifest counts
    PASS+SKIP outcomes exactly and separately requires the always-run
    rg-less grep-path PASS and fixture exit 0.
14. **Frozen kickoff mechanically forbidden.** The kickoff moves from the
    manifest's allowed paths to its forbidden paths; it remains frozen
    input.
15. **Regression guards bind full families** via exact-count commands
    (`test "$(… | grep -cE …)" -eq N`), never one-of-N alternation.
16. **Acceptance criteria + diagrams.** Observable-behavior §2.1 added
    (the authoring gate now scans a nonzero section count); diagrams show
    both fixture components, the validation/mutation flow, distinctly
    labeled host externals, trigger-line force-count, and every
    fallback/error-to-count path.
17. **Exact enumeration anchors** for the scan helper, sticky constant,
    trigger predicate, heredoc scanner, and ANSI state (§11).
18. **Tracker/target binding.** The Phase-A tracker row now records this
    replacement revision; `2d4675be` is recorded pre-dispatch-falsified
    and superseded with no seat run; every round-2 intent/prompt is
    regenerated against the replacement target only. Recalculated counts:
    **30 end-to-end cases, 32 direct pins, 12 self-tests, 5 mutations.**

## 1. Overview

Close the two remaining verifier-correctness gaps (issues #150 and #207)
without weakening any existing gate. First, the code-only tokenizer behind
`scripts/grep-code-only.sh --code-only` must retain a real gate hit whose
matched line sits inside a multiline shell string or a JavaScript/TypeScript
template literal. Second, the issue-187 stale-field-count regression fixture
must run without ripgrep (`rg`-or-`grep` backend selection) and must sweep
README.md, ROADMAP.md, and a deterministic active-doc set while excluding
immutable historical/evidence records. Risk level: **medium** (verifier
behavior; wrong in the dangerous direction masks real gate hits, wrong in
the convenience direction false-fires the release gate).

One-sentence summary: carry shell-quote, ANSI-C-quote, heredoc-queue, and
JS-template state across physical lines with proven-code seeding, a
current-line-and-sticky ambiguity fallback for unsupported grammar, and a
portable, active-doc-complete issue-187 sweep — all proven by deterministic
fixtures and five mutations.

**Watch item (verbatim invariant; every board lens re-attests it):**
Comment or prose can never suppress a genuine code-only gate hit: ambiguous
tokenization counts the row; a matched line starting inside an open
multiline shell string or JS/TS template literal counts as code; and the
issue-187 sweep fails toward firing — a missing path or backend error is
never a clean scan.

## 2. Scope

In scope:

- [x] `scripts/_lib/strip_comments.py` — carried multiline state (shell
      quotes, ANSI-C quotes, heredoc queue, JS templates); count/seed
      split; current-line + sticky `AMBIGUOUS_OPEN`; shell single-quote and
      escaped-backtick alignment; triple-close parity; heredoc terminator
      exactness and unsupported-form fallback; unavailable-state
      force-count; YAML config split.
- [x] `examples/grep-code-only-comment-aware-fixture.sh` — 30 new
      deterministic end-to-end cases (labels `[i150]`, §6.1).
- [x] `examples/strip-comments-invariant-fixture.py` — 32 new direct-import
      pins (labels `[i150]`, §6.2).
- [x] `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`
      — full rewrite: backend selection, deterministic active-doc inventory
      (including `manifest`, `manifests`, and active `docs/v2/specs`),
      twelve self-tests (labels `[i150-187]`, §6.3), preserved three-way
      exit contract.

### 2.1 Acceptance criteria

Observable behavior only; each criterion is realized by the named cases:

1. A gate token on a physical line inside an open multiline shell string,
   ANSI-C string, heredoc body, or JS/TS template literal is reported by
   code-only mode with its file and line, exactly as legacy mode reports
   it (A1, A3, A5, A7, A17, A25, A26, A27).
2. A gate token in an ordinary comment on the physical line after a string
   region closes is not reported (A2, A4, A8; the same-closing-line
   overcount is documented, not reported as a defect).
3. Where the tokenizer meets grammar it does not support — template
   interpolation, embedded command substitution or parameter expansion
   inside an open double quote, substitution inside an open backtick, or
   an unrecognized heredoc introducer — the trigger's own line and every
   later line of that file are reported when matched (A18, A21, A22, A24,
   A28), and escaped forms of those triggers change nothing (A23).
4. Text that only ever appeared inside a proven comment cannot create,
   invert, or reopen string state on any later line (A10–A13, A20, A30).
5. The issue-187 sweep exits one when stale wording exists on any live
   surface including the readme, roadmap, either manifest root, live
   trackers, or an active v2 spec (S2–S4, S11, S12); exits zero on a clean
   tree whose excluded historical records still hold truthful stale-era
   wording (S1, S5); and exits with the backend's own nonzero status plus
   a backend-naming diagnostic when the backend or a listed path fails
   (S9, S10) — on any host, with or without ripgrep installed (S6–S8).

Out of scope (rationale in §9):

- `scripts/grep-code-only.sh` and every read-only verifier/registration
  surface (interface, exit semantics, ERE engine, legacy mode unchanged).
- Any AST/parser dependency or grammar emulation — unsupported grammar is
  handled by the ambiguity state, never parsed.
- Rewriting any historical document to make the #207 sweep pass.
- `scripts/verify-all.sh` (single existing EH-15-A registration retained;
  the fixture self-tests internally).

## 3. Dependencies

- Kickoff (frozen Meta input, mechanically forbidden to change):
  `docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`
  (blob `01ac73ae29628d0c8ad9279e60f32a3f84af24a9`).
- Maintainer authority of record: the 2026-07-16 continuous-through-D.5
  directive, its two interim audit messages, and the consolidated
  replacement audit (`/tmp/i150-phasea-replacement-audit.md`, read in
  full), all recorded in `docs/trackers/i150-token.md` and
  `docs/logs/2026-07-14_i150-token.md`. Post-board falsification, D.6,
  Phase E, push, PR, merge, closure, tags, releases, Move 4+, and all
  GitHub contact are HELD.
- Manifest: `manifests/i150-token.yaml` (2.1.0; recalibrated by this
  revision).
- Effective changed-path base: `8e3b9e645a54039b1c4003f7b2925641d3ca8f0a`.
- Preserved immutable prior attempts: round-1 board evidence
  (`fd76bde2`, `35e9e41c`, `349e8fbd`) and the falsified v1.1 target
  (`2d4675be`).
- WIP parts bin (read-only): `414d85dc…`, three permitted #150 paths only.
- Host tools: bash, git, python3, POSIX `grep -E`, optionally `rg`, and
  (authoring-time only) `node --check` for JS repro verification.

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

All eight blobs remain byte-identical to base `8e3b9e64`. The B.1 round-2
review target is the commit carrying THIS v1.2 revision; its SHA is
recorded in the tracker and bound into every round-2 intent/prompt after
the corrective commit.

## 4. Technical Design

### 4.0 Baseline defect witnesses (first-hand, shipped entry points)

Unchanged from v1.0 and independently reproduced by the round-1 codex seat
at the v1.0 target (full commands preserved at `9195a1bd` and in the codex
round-1 verdict copy): **W1** shell multiline-string body drop (rc=1;
legacy and heredoc controls rc=0); **W2** JS template body drop (rc=1);
**W3** rg-less hard failure (exit 127, command-not-found); **W4**
README/ROADMAP/active-tracker miss (rc=0) with covered-root control
(rc=1). Additional latent dangerous-direction defects in shipped code are
witnessed by new deterministic cases that each FAIL on current main:
comment-seeded triple inversion (A12), triple close-tail reopen (A20),
flat-scanner suppression around unsupported grammar (A18, A21, A22, A24),
escaped-backtick same-line misclose (A29), heredoc leading-space
false-terminator (A26), and ANSI-C misclose (A25).

### 4.1 Component 1 — `scripts/_lib/strip_comments.py` (MODIFY)

Shipped defect: `find_code_region` resets quote state per physical line
and `precompute_line_states` carries only triple/heredoc/block state, so a
matched line beginning inside an open shell quote or JS template is
dropped (W1/W2); its heredoc terminator match strips whitespace; its quote
tracking diverges from real shell on single quotes, ANSI-C strings, and
escaped backticks.

#### 4.1.1 Language-config changes

| Config | Change | Semantics |
|---|---|---|
| `_BASH_LIKE` (`.sh .bash .zsh .ksh`) | `multiline_quotes: {"'", '"', "`"}`; `sq_literal: True`; `ansi_c_quotes: True`; `embedded_sticky: True` | carry `'`, `"`, `` ` ``, and `$'` state across lines; plain single-quote backslash LITERAL in every parser; `$'…'` escape-honoring in every parser; unsupported embedded grammar inside open `"`/`` ` `` goes sticky |
| `_JS_LIKE` (new; `.js .mjs .cjs .ts .tsx .jsx`) | `{**_C_LIKE, multiline_quotes: {"`"}, template_interpolation_sticky: True}` | carry template state; `${` while a template is open goes sticky |
| `_HASH_LIKE` (new; `.yaml .yml .toml .cfg .ini .conf`) | `line ["#"], block [], shebang_aware True, shell_hash True, heredoc False, multiline_quotes set()` | boundary-aware hash comments retained; NO heredoc, quotes, sq-literal, or ANSI rules |
| `_PY_LIKE`, `_C_LIKE`, `_SQL_LIKE` | `multiline_quotes: set()` | no carried quote state; `.go .java .rs …` keep `_C_LIKE` |

#### 4.1.2 Scanning model

**(a) One scan, two regions, one wrapper.** The private helper

```
_scan_code_regions(content, lang, in_block)
    -> (count_region, seed_region, block_open)
```

produces: `count_region` — the conservative comment-strip result used for
matched-row counting, byte-compatible with shipped behavior EXCEPT the two
pinned alignment corrections (shell single-quote literalness incl. ANSI-C
awareness, and escaped-backtick handling); and `seed_region` — the
proven-code subset used exclusively for future-state seeding: identical to
`count_region` except text kept only under the unterminated-block
ambiguity safe-rule is EXCLUDED (the sole count/seed divergence, P21).
`find_code_region(content, lang, in_block) -> (count_region, block_open)`
remains as the compatibility wrapper over the same scan (P32).

**(b) One ambiguity representation: `AMBIGUOUS_OPEN`.** A single module
constant (an impossible-delimiter sentinel string). Semantics: when any
scan yields `AMBIGUOUS_OPEN`, (i) the CURRENT physical line's recorded
state is overwritten to force-count (a trigger found in proven code
protects its own line), and (ii) every later line of the file
force-counts; the state never clears through EOF. A trigger that only
exists inside a stripped comment tail never reaches a scan and seeds
nothing. `precompute_line_states` returns `{lineno: (force_count,
in_block)}` — the first boolean MEANS force-count (started inside any
string region, ANSI region, heredoc body, or ambiguity; or trigger on this
line), not merely "started inside a string".

Sticky trigger table (evaluated by the private predicate
`_sticky_trigger` inside both quote scanners, on proven code only):

| Context | Unescaped trigger |
|---|---|
| JS-family, template literal open | `${` |
| shell, double-quote region open | `` ` `` , `$(` , `${` |
| shell, backtick region open | `$(` |
| shell, proven code (heredoc scan) | any unquoted `<<` introducer outside the recognized grammar of §4.1.2(d) |

Escaped forms (`\$…`, `` \` ``) never trigger (A23). Direction: sticky and
force-count only ever ADD counted rows.

**(c) Quote scanners.**

- `detect_open_multiline_quote(content, open_quote, lang) -> state`:
  advances `""` / a delimiter / `"$'"` (ANSI) / `AMBIGUOUS_OPEN` across
  one line from code context. Escapes: backslash escapes the next char
  inside `"`, `` ` ``, and `$'` regions and outside any region; inside
  plain `'` it is literal for `_BASH_LIKE`. `$` immediately followed by
  `'` in proven shell code opens the ANSI-C state (P23).
- `scan_multiline_quote_close(content, open_quote, lang) ->
  (state, tail_start)`: for a line STARTING inside an open quote/ANSI
  region; same escape and sticky rules; on close returns the index just
  past the closer.
- `scan_triple_close(content, delim) -> (still_open, tail_start)`: for a
  line starting inside an open Python triple string; a candidate delimiter
  preceded by an ODD number of consecutive backslashes is escaped and does
  not close; even (including zero) closes (P24).

**(d) Heredoc model.** `_scan_heredoc_openers(text) -> (openers,
ambiguous)`: recognizes, in proven code, `<<` / `<<-` followed by an
optionally quoted identifier (`[A-Za-z_][A-Za-z0-9_]*`, quotes matching),
yielding an ordered list of `(terminator, strip_tabs)` pairs; `<<<`
here-strings are skipped; ANY other unquoted `<<` form (digit-led,
`$`-led, punctuation, unmatched quote) sets `ambiguous`
(→ `AMBIGUOUS_OPEN`). Multiple openers queue FIFO; the body of the first
runs to ITS terminator, then the next. Terminator match: for `<<`, the
physical line must equal the terminator exactly (column zero, no leading
or trailing whitespace); for `<<-`, leading TABS only are stripped before
the exact match (P25–P27; A26–A28).

#### 4.1.3 `precompute_line_states` restructure

Per physical line:

1. `force_count := ambiguous or bool(triple_open) or heredoc_queue
   nonempty or bool(quote_open)`; record `states[idx] = (force_count,
   block_open and not force_count)`. Once ambiguous, every remaining line
   records force-count.
2. Advance state:
   - `AMBIGUOUS_OPEN` → terminal; next line.
   - open triple → `scan_triple_close` (parity-aware); still open → next
     line; closed → the tail past the closer falls through to step 3
     (close-tail hardening, A20/P20).
   - heredoc queue nonempty → exact terminator check per §4.1.2(d) for the
     HEAD terminator; on close, pop and continue with the next queued body
     from the FOLLOWING line; next line.
   - open quote/ANSI → `scan_multiline_quote_close`; sticky trigger →
     `AMBIGUOUS_OPEN` (this line already force-counts); still open → next
     line; closed → tail falls through to step 3.
   - otherwise the whole line falls through.
3. Code context: `_scan_code_regions` yields `(count_region, seed_region,
   block_open)`; seed every opener FROM `seed_region` ONLY —
   `detect_open_triple(seed_region, …)`,
   `_scan_heredoc_openers(seed_region)`,
   `detect_open_multiline_quote(seed_region, "", lang)`. If any yields
   `AMBIGUOUS_OPEN`, set it AND overwrite `states[idx]` to force-count
   (trigger-line rule, P22).

`main()` consumes `(force_count, in_block)`: force-count → emit verbatim.
**Unavailable-state rule (replaces the shipped line-local fallback):** for
a carried-state-capable language (any of triple/heredoc/quotes/block
wanted), if the state map is unavailable (unreadable/missing file) or the
row's line number is nonnumeric or absent from the map, the row
force-counts (P28–P30). Languages with no carried-state features
(`_HASH_LIKE`, unknown extensions) keep their existing line-local paths.

#### 4.1.4 Deliberate behavior boundaries

1. **Opener seeding from `seed_region` only** (A10–A13, A30, P8–P11, P21);
   fixes the shipped comment-seeded triple inversion (A12).
2. **Re-derivation deviations, each pinned:** (a) YAML `shebang_aware`
   retained; (b) close-tails (quote AND triple) re-enter code context
   through the comment stripper before seeding (A20); (c) **alignment
   corrections to the shipped comment stripper** — these are the ONLY
   departures from shipped byte-compatibility in count semantics, and each
   exists because the shipped rule diverges from real shell and
   manufactured the round-1 phantom class or a same-line suppression:
   shell plain single quotes are literal (`sq_literal`, A19/P14; scoped to
   `_BASH_LIKE` — Python/C/SQL/YAML unchanged, P15); `$'…'` is
   escape-honoring (A25/P23); backslash-escaped backticks do not close a
   backtick span (A29/P31). Heredoc detection consumes single-quote
   context only — it is NOT a backtick consumer and is not extended
   (P16).
3. **Conservative residuals (all fail toward counting).** A never-closed
   proven region keeps the rest of the file counted. `AMBIGUOUS_OPEN`
   deliberately overcounts from its trigger line through EOF (P13). A
   comment-only match on a CLOSING line (which starts inside a string) is
   emitted whole — the tool emits matched physical lines, a documented
   conservative overcount (§6.1 note). Unrecognized heredoc introducers
   overcount through EOF rather than risk suppression (A28).

### 4.2 Component 2 — `examples/grep-code-only-comment-aware-fixture.sh` (MODIFY)

Add the 30 `[i150]` end-to-end cases of §6.1 (existing `assert` helper;
existing cases byte-identical). Every multi-line JS/shell/python input
shape in §6.1 was verified with `node --check`, `bash -n`, or a Python
compile at authoring time.

### 4.3 Component 3 — `examples/strip-comments-invariant-fixture.py` (MODIFY)

Add the 32 `[i150]` direct-import pins of §6.2. The YAML routing pin is
REWRITTEN (the config split invalidates the shared-object assertion by
design). P28–P30 drive the module as a subprocess over crafted stdin rows.
Every other existing pin stays byte-identical.

### 4.4 Component 4 — issue-187 fixture (MODIFY, full rewrite)

As v1.0/v1.1 (backend selection by `command -v rg` else recursive
line-numbered extended-regex grep; identical explicit path list to both
backends; existence pre-check → operational failure; self-tests in
`mktemp` trees BEFORE the live sweep; pattern family byte-identical via
`nine="9"` interpolation; three-way exit contract preserved;
function-parameter seams only; rg-conditional self-tests emit exactly one
truthful `SKIP [i150-187] …` line on rg-less hosts so every host emits
exactly twelve PASS-or-SKIP outcome lines), with the §4.5 inventory and
twelve self-tests of §6.3.

### 4.5 Exact active-doc inventory (issue #207)

Included (live/active surfaces — scanned):

| Inventory entry | Why |
|---|---|
| `manifest` `docs/specs` `scripts` `examples` `framework.md` `playbook.md` `templates` | existing live roots, preserved |
| `manifests` | live per-deliverable manifests (S11) |
| `README.md`, `ROADMAP.md` | the proven W4 miss class |
| `docs/trackers/*.md` MINUS `docs/trackers/v1-10-0-antigravity-cli-migration*.md` | live trackers; the six archived migration trackers are immutable history (one truthful stale-era record) |
| `docs/v2/trackers/*.md` | live v2 trackers |
| `docs/v2/specs/*.md` MINUS `docs/v2/specs/v2-wave0-board-*-verifier-registration.md` | ACTIVE v2 specs (fifteen at base); the three excluded wave-0 registration notes are historical records and the Board-A note holds a truthful stale-era match (S12) |

Globs are expanded by bash once; the identical file list goes to whichever
backend runs; an empty expansion reaches the backend as an unmatched
literal and fails as an operational error.

Excluded (immutable historical/evidence records): `CHANGELOG.md`
(historical release doctrine); `docs/handoffs/**`; `docs/v2/handoffs/**`
(incl. four wave closure reports and this slice's kickoff); `docs/logs/**`;
`docs/reviews/**`; `docs/retros/**`; the three wave-0 registration notes
above and every other non-tracker non-spec `docs/v2/**` path;
`docs/trackers/v1-10-0-antigravity-cli-migration*.md`; `review-board/**`;
other `docs/` subtrees not named in the inventory. All verified truthful
at base. This spec, the slice tracker, and the fixture itself live INSIDE
the sweep and never spell the pattern family literally.

## 5. Open Questions

None open. Q1–Q4 resolved at v1.0 (`9195a1bd`); Q5–Q8 at v1.1
(`2d4675be`); this revision resolves:

9. Trigger-line protection — RESOLVED: force-count overwrite on the
   trigger's own line (§4.1.2b), pinned A24/P22.
10. Parameter expansion in dq — RESOLVED: sticky (the R5 residual is
    removed; the watch item admits no knowing dangerous residual).
11. ANSI-C quoting — RESOLVED: modeled as a distinct escape-honoring
    state in all parsers (not sticky), pinned A25/P23.
12. Heredoc fallback — RESOLVED: exact-terminator queue for the
    recognized grammar; sticky for everything else; here-strings excluded.
13. Unavailable-state fallback — RESOLVED: force-count for carried-state
    languages (line-local suppression removed there).

## 6. Test Strategy

### 6.1 End-to-end cases (comment-aware fixture; PASS label prefix `[i150]`; count 30)

| # | Label (suffix after `[i150] `) | Input shape (host-parser verified) | Expected |
|---|---|---|---|
| A1 | `shell multi-line double-quote body # octokit is string content (counts)` | `msg="first` ⏎ `# octokit …` ⏎ `"` | rc0; line 2 emitted |
| A2 | `shell comment on the line after the double-quote closer is NOT counted` | dq closes on its own line, then `# octokit …` | rc1 |
| A3 | `shell multi-line single-quote body counts; backslash stays literal` | `msg='first \` ⏎ `# octokit …` ⏎ `'` | rc0; line 2 emitted |
| A4 | `shell comment on the line after the single-quote closer is NOT counted` | sq closes, then `# octokit …` | rc1 |
| A5 | `shell multi-line backtick body # octokit counts` | `` x=`cmd `` ⏎ `# octokit …` ⏎ `` ` `` | rc0; line 2 emitted |
| A6 | `shell escaped double-quote preserves state then closes deterministically` | `msg="a \" still open` ⏎ body ⏎ `"` ⏎ real comment | rc0; body emitted; post-close-line comment NOT emitted |
| A7 | `JS template literal body // octokit is string content (counts)` | ``const msg = ` `` ⏎ `// octokit …` ⏎ `` `; `` | rc0; line 2 emitted |
| A8 | `JS comment on the line after the template closer is NOT counted` | template closes, then `// octokit …` | rc1 |
| A9 | `JS escaped backtick preserves carried state then closes deterministically` | `` `a \` still open `` ⏎ body ⏎ `` `; `` ⏎ real comment | rc0; body emitted; post-close-line comment NOT emitted |
| A10 | `quote-like text in a real shell comment does not seed state` | `echo hi # don't seed "…` ⏎ `# octokit …` | rc1 |
| A11 | `quote-like text in a real JS comment does not seed state` | ``call(); // don't seed ` …`` ⏎ `// octokit …` | rc1 |
| A12 | `comment-seeded triple fragment cannot invert a later real docstring (counts)` | `# note: """ fragment` ⏎ `DOC = """` ⏎ `# octokit …` ⏎ `"""` | rc0; line 3 emitted (fails on main) |
| A13 | `heredoc-like text in a real shell comment does not seed heredoc state` | `echo hi # <<EOF` ⏎ `# octokit …` ⏎ `EOF` | rc1 |
| A14 | `yaml keeps hash comments without shell quote state` | `key: "opens` ⏎ `# octokit …` | rc1 |
| A15 | `yaml does not inherit shell heredoc state` | `run: <<EOF` ⏎ `# octokit …` | rc1 (rc0 on main — mandated boundary change) |
| A16 | `yaml real value hit still counts (dangerous-direction control)` | `token: octokit # note` | rc0 |
| A17 | `shell opener line with code hit still counts (control)` | `msg="octokit opener` ⏎ … | rc0; line 1 emitted |
| A18 | `JS nested template interpolation goes sticky; inner-open body line counts` | ``const s = `outer ${ `inner`` ⏎ `// octokit genuine template content` ⏎ `` ` } outer end`; `` (node-checked) | rc0; line 2 emitted (a flat non-sticky toggle ends line 1 CLOSED and suppresses it; fails on main) |
| A19 | `aligned shell single-quote semantics: the codex reproduction counts` | `echo 'x\' # real comment contains "` ⏎ `msg="real` ⏎ `# octokit is real string content` ⏎ `"` (bash-checked) | rc0; line 3 emitted; incoming force-count trace `[F,F,T,T]` (fails on main and under the misaligned design) |
| A20 | `python triple close-tail comment fragment cannot reopen phantom state` | `DOC = """` ⏎ `body` ⏎ `""" # note: """ fragment` ⏎ `X = """` ⏎ `# octokit real docstring body` ⏎ `"""` (py-checked) | rc0; line 5 emitted (fails on main) |
| A21 | `embedded command substitution in an open double quote goes sticky` | `msg="before $(printf "%s` ⏎ `# octokit` ⏎ `" inner) tail"` (bash-checked) | rc0; line 2 emitted (a flat scanner closes at the nested quote and suppresses it; fails on main) |
| A22 | `parameter expansion in an open double quote goes sticky` | `msg="${v:-"x` ⏎ `# octokit` ⏎ `"}"` (bash-checked) | rc0; line 2 emitted (fails on main; closes the removed R5 residual) |
| A23 | `escaped sticky-trigger forms do not enter ambiguity` | `msg="pre \${v} \$(c) \` mid` ⏎ `end"` ⏎ `# octokit ordinary comment after close` (bash-checked) | rc1 (the post-close comment drops; a wrong sticky would count it) |
| A24 | `sticky trigger force-counts its own physical line` | ``const s = `a ${ `b` } // octokit inside template`;`` (one line, node-checked) | rc0; line 1 emitted (the flat line-local scanner strips the tail as a comment; fails on main) |
| A25 | `ANSI-C quoting honors escapes across lines` | `msg=$'first \'` ⏎ `# octokit is string content` ⏎ `'` (bash-checked) | rc0; line 2 emitted (fails on main) |
| A26 | `heredoc terminator requires column-zero exact match` | `cat <<EOF` ⏎ `body` ⏎ ` EOF` (leading space) ⏎ `# octokit still inside heredoc` ⏎ `EOF` (bash-checked) | rc0; line 4 emitted (main strips whitespace and closes early; fails on main) |
| A27 | `dash-heredoc strips leading tabs only` | `cat <<-EOF` ⏎ tab+`# octokit inside tab-heredoc body` ⏎ tab+`EOF` ⏎ `# octokit comment after tab-close` (bash-checked) | rc0; line 2 emitted; line 4 NOT emitted (tab-terminator genuinely closes) |
| A28 | `unrecognized heredoc introducer goes sticky` | `cat <<$T` ⏎ `# octokit` ⏎ `$T` (bash-checked) | rc0; line 2 emitted (no silent no-state) |
| A29 | `escaped backtick on one line keeps the template open past a slash-comment shape` | ``const s = `prefix \` // octokit still template`;`` (one line, node-checked) | rc0; line 1 emitted (fails on main — shipped same-line misclose) |
| A30 | `unterminated block tail counts but never seeds` | `const a = 1; /* octokit opens ` + backtick + ` here` ⏎ `still comment` ⏎ `*/ code();` ⏎ `// octokit only a real comment now` (js) | rc0; line 1 emitted; line 4 NOT emitted (a count-as-seed leak would emit it) |

Note (audit clarification): A2/A4/A8 drop a comment on the physical line
AFTER the closer. A comment-only match on the closing line itself is
emitted whole — the tool emits matched physical lines, and a line that
starts inside a string force-counts; this is a documented conservative
overcount, not a defect.

Mutation targets: A1→M-A; A7→M-B; A18+A21+A22+A24→M-C; A19→M-D; A30→M-E.

### 6.2 Direct-import pins (invariant fixture; PASS label prefix `[i150]`; count 32)

| # | Pin |
|---|---|
| P1 | shell config carries exactly `' " \`` in `multiline_quotes` |
| P2 | `.js`/`.ts` route to a config whose `multiline_quotes` is exactly the backtick |
| P3 | `.go`/`.java`/`.rs` keep C-like configs with empty `multiline_quotes` |
| P4 | `.yaml` keeps `shell_hash` True with `heredoc` False, empty `multiline_quotes`, `shebang_aware` True |
| P5 | `detect_open_multiline_quote` opens on `"` and stays open at EOL |
| P6 | escaped `\"` (dq) and `` \` `` (backtick) do not close their regions |
| P7 | shell plain single-quote region is literal: backslash does not escape; next `'` closes |
| P8 | a `"` inside a proven comment tail does not seed state |
| P9 | a real unclosed `msg="` opener does seed state |
| P10 | comment triple fragment cannot invert (A12 shape) |
| P11 | `# <<EOF` in a comment does not seed heredoc state |
| P12 | `scan_multiline_quote_close` returns the exact tail index past the closer |
| P13 | JS `${` inside an open template yields `AMBIGUOUS_OPEN`; a later backtick does NOT clear it; all later lines force-count |
| P14 | `_BASH_LIKE` `find_code_region` treats `\` inside plain `'…'` as literal (the comment after `echo 'x\'` is stripped) |
| P15 | the single-quote alignment is constrained: Python and YAML `find_code_region` behavior on `\'` is unchanged |
| P16 | heredoc detection agrees with the literal single-quote rule (`<<EOF` after a closed `'x\'` seeds; `<<EOF` inside `'…'` does not); it consumes no backtick context |
| P17 | dq sticky triggers: unescaped `` ` ``, `$(`, AND `${` each yield `AMBIGUOUS_OPEN`; escaped `` \` ``, `\$(`, `\${` do not |
| P18 | backtick-region sticky trigger: `$(` yields `AMBIGUOUS_OPEN` |
| P19 | precompute on the exact codex repro file yields force-count trace `[False, False, True, True]` |
| P20 | precompute on the A20 file: the close-tail fragment does not reopen; the real docstring body line force-counts |
| P21 | count/seed split with a carried delimiter: on `/* … \`` (unterminated block tail holding a backtick), the count region KEEPS the tail while NO backtick state is seeded — following lines are block-only until `*/`, and a post-close `// octokit` line does not force-count |
| P22 | trigger-line force-count: precompute on the A24 one-liner records `force_count == True` for line 1 |
| P23 | ANSI-C: `$'` opens an escape-honoring state in the scanners AND `find_code_region` (`\'` does not close; `'` closes) |
| P24 | triple-close parity: `\"""` (odd backslashes) does not close; `\\"""` (even) closes |
| P25 | heredoc exact terminator: ` EOF` (leading space) does NOT close `<<EOF`; `EOF` does; tab+`EOF` closes `<<-EOF` only, and space+`EOF` does not |
| P26 | heredoc queue: `cat <<A <<B` queues both terminators and closes them in order |
| P27 | unrecognized heredoc forms (`<<$v`, `<<2`) yield `AMBIGUOUS_OPEN`; `<<<` here-strings yield no state |
| P28 | unavailable state (missing file path) force-counts the matched row (subprocess over stdin) |
| P29 | nonnumeric line number force-counts the matched row (subprocess) |
| P30 | out-of-range line number force-counts the matched row (subprocess) |
| P31 | `find_code_region` same-line escaped backtick: the slash-comment shape inside the still-open template is NOT stripped (A29 text) |
| P32 | `find_code_region(content, lang, in_block)` equals the `(count_region, block_open)` projection of `_scan_code_regions` (wrapper compatibility) |

### 6.3 Issue-187 fixture self-tests (label prefix `[i150-187]`; 12 outcome lines on every host)

S1–S10 as v1.0/v1.1 (clean live-shaped tree passes; stale README /
ROADMAP / live tracker each fail; excluded historical categories stay
clean; rg/grep agreement on stale and clean inputs — truthful `SKIP` line
without rg; rg-less PATH selects and executes grep — always a PASS;
grep and rg operational errors fail closed with backend diagnostics — the
rg one SKIPs without rg), plus:

| # | Label (suffix after `[i150-187] `) | Proof |
|---|---|---|
| S11 | `stale manifests root fails` | stale wording only in a temp `manifests/<slice>.yaml` → match detected |
| S12 | `stale active v2 spec fails` | stale wording only in a temp `docs/v2/specs/<name>-spec.md` → match detected, while the same wording in a temp `docs/v2/specs/v2-wave0-board-a-verifier-registration.md` stays excluded |

Every self-test emits exactly one `PASS [i150-187] …` or `SKIP [i150-187]
…` line; SKIP occurs only for S6/S7/S10 on rg-less hosts.

### 6.4 Mutation matrix (Phase C evidence; each mutation independently kills its targets)

| Mutation | Applied to | Expected kills (all else green) |
|---|---|---|
| M-A: empty the shell `multiline_quotes` set | `_BASH_LIKE` | A1 (family A3/A5) FAILS; A7 passes |
| M-B: empty the JS `multiline_quotes` set | `_JS_LIKE` | A7 FAILS; A1 passes |
| M-C (ambiguity poisoning): make the shared `_sticky_trigger` predicate return false | one predicate | A18, A21, A22, A24 (and A28's heredoc-ambiguity path via its shared constant) FAIL; A1/A7 pass |
| M-D (one-sided divergence): revert ONLY `find_code_region`'s shell single-quote branch to escape handling, leaving the multiline scanner literal | comment stripper only | A19 FAILS (phantom seeding returns); A1 passes |
| M-E (count-as-seed poisoning): seed from the count region instead of the seed region | seeding call site | A30 FAILS (post-close comment emitted); P21's E2E shape breaks |

Restoration protocol (mutations run against the UNCOMMITTED Phase-C tree):
before the first mutation, copy the pristine Phase-C
`scripts/_lib/strip_comments.py` to a temp location and record its sha256;
after EACH mutation run, restore byte-for-byte from that copy and verify
the hash matches; never use a git checkout for restoration. All commands,
exits, targeted FAIL lines, and hash verifications are preserved in
`review-board/i150-token/phase-c-mutation-evidence.md`.

### 6.5 Manual / integration steps

Kickoff §7 validation commands after Phase C and after every D.4 change:
the three fixtures, `scripts/verify-grep-gates.sh`,
`scripts/verify-fix-summary-regressions.sh --manifest manifests/i150-token.yaml`,
`python3 -m py_compile scripts/_lib/strip_comments.py`, `git diff --check`,
full `bash scripts/verify-all.sh`, and the emitted
`scripts/llm-dev strict-p3-commands manifests/i150-token.yaml` block
(strict-D.6 execution itself is maintainer-held this cycle).

## 7. Migration / Compatibility

- No interface, flag, exit-code, or engine change on
  `scripts/grep-code-only.sh`; legacy mode untouched.
- `strip_comments.py`: `find_code_region`'s public signature is preserved
  and its count semantics are byte-compatible with shipped behavior
  EXCEPT the pinned alignment corrections (shell plain-single-quote
  literalness, ANSI-C awareness, escaped-backtick handling — A19, A25,
  A29, P14–P16, P23, P31) and the removed unavailable-state suppression
  (P28–P30); every exception is a deterministic pinned boundary whose
  direction is fail-toward-counting. All existing fixture cases must pass
  byte-identically.
- The issue-187 fixture keeps its path, single EH-15-A registration row
  (expected exit 0), pattern family, and three-way exit contract; rg-less
  hosts change from hard exit 127 to a working grep sweep.
- Rollback: revert the four governed paths.

## 8. Risk Assessment

| # | Risk | Direction | Mitigation |
|---|---|---|---|
| R1 | New carried/sticky state drops a real hit | dangerous | carried, ANSI, heredoc-queue, ambiguity, and unavailable-state paths only ever FORCE counting; count semantics elsewhere unchanged; A16/A17 controls; per-lens watch-item re-attestation |
| R2 | Alignment/seeding changes silently alter existing detection | both | every changed boundary is a pinned deterministic regression (A12, A18–A30, P8–P32); the pinned cases that FAIL on main prove the direction of each fix |
| R3 | Sticky/force-count overcount (trigger line through EOF; unrecognized heredocs; comment-only closing lines) | convenience (overcount) | deliberate and pinned (P13/P17/P18/P22/P27; §6.1 note); the invariant forbids suppression, not overcounting |
| R4 | #207 inventory misses a live surface or flags truthful history | convenience/false-fire | explicit reviewable inventory incl. `manifests` and active v2 specs (§4.5); S2–S5, S11, S12 prove both directions |
| R5 | Backend divergence (rg ignore semantics vs grep -r) | convenience (grep broader) | documented; S6/S7 agreement on controlled trees |
| R6 | Self-test seams leak into live behavior | integrity | function-argument seams only; S8 exercises real selection |
| R7 | This slice's own lifecycle docs trip the widened sweep | operational | indirection discipline (§4.5); the sweep runs inside verify-all |

## 9. Exclusion List

As v1.0/v1.1: no `scripts/grep-code-only.sh` change; no read-only surface
edits (a reproduced registration defect is a scope-violation halt for
Meta); never weaken "ambiguity counts"; no AST/parser dependency and no
grammar emulation (the ambiguity state is the ONLY unsupported-grammar
mechanism); no historical rewrites; no second registration or ambient
bypass seam; no WIP import beyond re-derived behavior at the three
permitted paths; no schema/runtime/provider/receipt/redaction/lifecycle/
strict-p3-core change. The frozen kickoff is now mechanically forbidden in
the manifest. No D.6/falsification/Phase-E execution, no push/PR/merge/
closure/tag/release, and no GitHub contact in this authority envelope.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
              gate pattern (POSIX ERE)
                     |
        scripts/grep-code-only.sh --code-only              [read-only]
                     |
          [ext] git grep -nE  ->  path:line:content rows
                     |
                     v
   scripts/_lib/strip_comments.py (MODIFY)
   +--------------------------------------------------------------+
   | per matched file                                             |
   |   precompute_line_states(path, lang) -> {line:(force_count, |
   |     in_block)}                     <- reads real file [ext:  |
   |     host filesystem]                                         |
   |     carried: triple  heredoc-QUEUE(term,strip_tabs)  block   |
   |              shell ' " ` quotes   ANSI $'...'   JS ` template|
   |     STICKY AMBIGUOUS_OPEN: trigger line force-counts AND all |
   |       later lines force-count, never clears                 |
   |     _scan_code_regions -> count_region + seed_region        |
   |     openers seeded from seed_region ONLY                    |
   |     close-tails (quote AND triple) re-enter code context    |
   |   per matched row:                                          |
   |     state unavailable / bad line for carried-state lang ----+--> COUNT
   |     force_count? ------------------------------------------ +--> COUNT (emit)
   |     else find_code_region (wrapper over the same scan;      |
   |          aligned shell sq / ANSI / escaped-backtick rules)  |
   |          -> re-test count_region via [ext] grep -E ---------+--> keep / drop
   |     any error or ambiguity anywhere -----------------------+--> COUNT
   +--------------------------------------------------------------+
                     |
         exit 0 (>=1 surviving row) / 1 / >=2

   fixture components (MODIFY; run by [read-only] verify-all + grep-gates)
   +----------------------------------+  +-----------------------------------+
   | comment-aware E2E fixture        |  | direct-import invariant fixture   |
   | throwaway repo via [ext] git;    |  | imports the module; drives        |
   | 30 [i150] cases incl. every     |  | scanners, precompute, and a       |
   | fails-on-main witness case      |  | subprocess for unavailable-state  |
   +----------------------------------+  | rows; 32 [i150] pins             |
              ^                          +-----------------------------------+
              | mutation runs M-A..M-E (Phase C: pristine-copy restore
              |  + sha256 verify; evidence committed under review-board)
   issue-187 fixture (MODIFY)                       [EH-15-A row: read-only]
   +-----------------------------------------------+
   | select_backend: command -v rg ? [ext] rg      |
   |                 : [ext] grep -rnE  (portable) |
   | inventory: manifest + manifests + README +    |
   |   ROADMAP + docs/specs + live trackers +      |
   |   active docs/v2/specs (minus 3 wave-0 notes) |
   | existence pre-check -> error, never clean     |
   | self-tests S1..S12 (mktemp trees; PASS or     |
   |   truthful SKIP; 12 outcome lines every host) |
   | live sweep -> match:1 / clean:0 / err>=2      |
   +-----------------------------------------------+
```

### 10.2 State Machine (per-file line-state; error paths included)

```text
             +---------------------------- CODE ---------------------------+
             | _scan_code_regions -> count_region + seed_region;           |
             | openers seeded from seed_region ONLY                        |
             +--+--------+------------+------------+-----------+------+----+
    opener:     |        |            |            |           |      |
    ''' / """   |   <<ID / <<-ID     ' " `        $'         ` (JS)  /* (no close on line)
                v        v            v            v           v      v
           IN_TRIPLE  HEREDOC_Q    IN_SHELL_Q   IN_ANSI    IN_TEMPLATE IN_BLOCK
           (COUNTS)   (COUNTS)     (COUNTS)     (COUNTS)   (COUNTS)   (strippable;
                |        |            |            |           |       tail counts,
    closer:  parity   exact col-0   matching    unescaped   unescaped  never seeds)
             """      term; <<- =   unescaped   ' (\' inert) ` (\` inert)  |
             (odd \   tabs-only     delim; \x                          */ |
             = inert) strip; queue  inert in '                            |
                |     pops in order   |            |           |          |
                +--------+-----+------+------------+-----------+----------+
                                v
                   tail after close -> re-enters CODE
                   (quote AND triple close-tails run through the
                    comment stripper before seeding)

    sticky transitions (terminal counting sink; trigger LINE force-counts too):
      IN_TEMPLATE --${-->                          AMBIGUOUS_OPEN
      IN_SHELL_Q(")-- ` or $( or ${ -->            AMBIGUOUS_OPEN
      IN_SHELL_Q(`)-- $( -->                       AMBIGUOUS_OPEN
      CODE -- unrecognized << introducer -->       AMBIGUOUS_OPEN
                AMBIGUOUS_OPEN: force_count = true for THIS line and
                every later line through EOF (COUNTS; never clears)

    error / unavailable paths (ALL terminate in COUNT for carried-state langs):
      unreadable or missing file       -> row COUNTS
      nonnumeric matched line number   -> row COUNTS
      line absent from the state map   -> row COUNTS
      unterminated proven region @ EOF -> remaining lines COUNT
      grep -E re-test failure/missing  -> row COUNTS
      unknown extension (no lang)      -> whole line is code -> COUNTS
```

## 11. Contract enumeration checklist (v1.2+)

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §4.1.1 configs | `_BASH_LIKE` quotes + `sq_literal` + `ansi_c_quotes` + `embedded_sticky` | `_BASH_LIKE` dict; P1/P7/P14/P17/P23 | schema-field |
| §4.1.1 configs | `_JS_LIKE` backtick + `template_interpolation_sticky` | `_JS_LIKE` dict; P2/P13 | schema-field |
| §4.1.1 configs | `_HASH_LIKE` (no heredoc/quotes/sq/ANSI) | `_HASH_LIKE` dict; P4/P15 | schema-field |
| §4.1.1 configs | `_PY_LIKE/_C_LIKE/_SQL_LIKE` empty quote set | config dicts; P3 | schema-field |
| §4.1.2a regions | count vs seed regions | `_scan_code_regions(content, lang, in_block)`; P21/P32 | function |
| §4.1.2a wrapper | shipped-shape compatibility | `find_code_region(content, lang, in_block)`; P32 | function |
| §4.1.2b ambiguity | single representation | module constant `AMBIGUOUS_OPEN`; P13 | schema-field |
| §4.1.2b ambiguity | trigger predicate (4-row table) | `_sticky_trigger(...)` consulted by both quote scanners + the heredoc scanner's fallback; P13/P17/P18/P27 | function |
| §4.1.2b ambiguity | trigger-line force-count overwrite | `precompute_line_states` step-3 overwrite; A24/P22 | function |
| §4.1.2c scanners | forward scanner incl. ANSI open | `detect_open_multiline_quote(content, open_quote, lang)`; P5–P7/P23 | function |
| §4.1.2c scanners | close-scan with tail | `scan_multiline_quote_close(content, open_quote, lang)`; P12 | function |
| §4.1.2c scanners | triple close parity | `scan_triple_close(content, delim)`; P24 | function |
| §4.1.2d heredoc | opener queue `(terminator, strip_tabs)` + ambiguity fallback | `_scan_heredoc_openers(text)`; P25–P27 | function |
| §4.1.3 states | force-count first tuple element | `precompute_line_states` return contract; P19/P20/P22 | function |
| §4.1.3 main | unavailable-state force-count | matched-row loop in `main()`; P28–P30 | function |
| §4.1.4(2c) alignment | shell sq / ANSI / escaped-backtick corrections | `find_code_region` + scanners; A19/A25/A29, P14–P16/P23/P31 | function |
| §6.1 cases | A1–A30 | comment-aware fixture `[i150]` asserts | test |
| §6.2 pins | P1–P32 | invariant fixture `[i150]` checks | test |
| §6.3 self-tests | S1–S12 | issue-187 fixture `[i150-187]` outcomes | test |
| §6.4 mutations | M-A…M-E | `review-board/i150-token/phase-c-mutation-evidence.md` | test |
| §4.4 backend | rg-or-grep selection | fixture `select_backend` + S8 | function |
| §4.4 exit contract | match→1 / clean→0 / error→status≥2 | fixture main scan block + S9/S10 | function |
| §4.5 inventory | include/exclude rows incl. `manifests` + active v2 specs | fixture inventory array + S2–S5/S11/S12 | schema-field |

## 12. Helper-divergence disclosure (v1.3+)

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---------------------------|-------------------------|-------------------|-------------|-----------|
| `find_code_region(content, lang, in_block)` | matched-line comment stripping (count) | wrapper over `_scan_code_regions`; count semantics byte-compatible EXCEPT the pinned shell sq/ANSI/escaped-backtick corrections | **Extend internally** (public signature unchanged; exceptions pinned A19/A25/A29, P14/P23/P31/P32) | single comment-boundary authority; the phantom class is closed by proven-seed consumption |
| `detect_open_triple(content, open_delim)` | full-line seeding | seed from `seed_region`; close side handled by parity-aware `scan_triple_close` | **Extend call-site input** (signature unchanged) | A12/A20, P10/P20/P24 |
| `detect_heredoc_open(content)` | single-terminator detection, whitespace-stripped close, `\'` escape | REPLACED by `_scan_heredoc_openers` queue + ambiguity fallback + literal-sq context; exact col-0 / tabs-only terminator match at close | **Diverge (new helper, old name retired at its call sites)** | the shipped close rule accepts a leading-space fake terminator (A26) and the single-slot model cannot express queues or ambiguity (P25–P27); no backtick context consumed (truthful boundary) |
| shipped issue-187 `rg` invocation | hard-coded `rg -n` | backend-neutral `scan` | **Diverge (rewrite within the same fixture)** | the hard dependency IS the defect (W3); pattern + exit contract preserved |

## A.5 Self-review

| Item | Result | Evidence |
|---|---|---|
| No TBD/placeholder content | yes | direct-run: full-text pass |
| Implementable without follow-up questions | yes | §4.1 names every constant, predicate, signature, trigger token, queue rule, and region; §6 pins exact counts (30/32/12) and 5 mutations |
| Both diagrams present, components match prose, error paths shown | yes | §10.1 carries both fixture components, the mutation/validation flow, labeled `[ext]` host dependencies, and every error-to-count path; §10.2 carries the AMBIGUOUS_OPEN sink incl. the trigger-line rule, the heredoc queue, ANSI state, and parity closers |
| Every open question has a recommendation | yes | §5 Q1–Q13 all resolved |
| Every referenced path exists (or is CREATE) | yes | direct-run: §3.1 paths verified at `8e3b9e64`; every §6.1 multi-line shape host-parser verified (node --check / bash -n / py-compile) at authoring time |
| Honest risk rating defensible under adversarial review | yes | §8 discloses the overcount trade-offs (R3) with pins instead of a parser claim; no knowing dangerous residual remains (the v1.1 R5 residual is REMOVED via A22) |
