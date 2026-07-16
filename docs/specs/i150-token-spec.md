---
id: i150-token-spec
deliverable_id: i150-token
role: spec-author
family: claude
version: 1.5
status: draft-for-review
---

# Spec v1.5 — i150-token

## 0. Revision record

**v1.4** (`d6c8558c`) — pre-dispatch-falsified by three independent
read-only audits before any round-2 seat ran, on exactly two PROPAGATION
defects (no other blocker or major survived; all algorithm semantics,
A33/P33 non-vacuity, §6/§11 row counts, manifest cardinalities/guards,
lifecycle chronology, scope, and mechanical gates were clear). **v1.5
(this revision)** fixes both: (1) the active §3 board-prep bullet and the
§3.1 closing paragraph still named the superseded v1.3 revision as the
pending-prep/review target — they now bind to THIS v1.5 revision, state
that no pre-v1.5 round-2 preparation artifact remains in the target tree,
and state that only a subsequent board-prep commit may bind a fresh whole
packet to the exact v1.5 SHA; (2) the §10.1 validation-flow diagram still
labeled the superseded thirty-two-case/thirty-two-pin totals — it now
reads 33 cases (A1–A33, including the A33 opener-parity case) and 33 pins
(P1–P33, including P33). The four uncommitted v1.4-bound prep files
(intent + codex/gemini/GLM prompts) were removed before this commit.
Current counts remain **33/33/12/5**. All prior revisions are immutable
history; NO round-2 seat has ever run.

### Prior revision record (v1.4 and earlier)

**v1.3** (`9b68dba4`) — pre-dispatch-falsified by three independent
read-only audits before any round-2 seat ran (no other blocker or major
survived those audits; manifest/inventory, the rest of the algorithm,
enumeration, diagrams, scope, and mechanical gates were clear). **v1.4
(this revision)** corrects the two reproduced blockers:

1. **Opener-line triple-parity gap (dangerous direction).** v1.3 made
   `scan_triple_close` parity-aware only for lines STARTING inside an open
   triple; code-context seeding still called the parity-blind
   `detect_open_triple`, so a valid opener line containing an escaped
   delimiter (`DOC = """prefix \""" still inside`) ended CLOSED and the
   next genuine body line was dropped — reproduced at the shipped entry
   point (py-compile rc=0; code-only rc=1; legacy control shows the hit).
   v1.4 unifies triple scanning: while a triple is open — whether opened
   earlier OR on the current line — every close candidate uses the same
   odd/even consecutive-backslash parity rule (`detect_open_triple` is
   extended; §4.1.2(c), §4.1.3, §12). New end-to-end case **A33** (the
   exact three-line shape) and direct pin **P33** (the opener-line helper
   remains OPEN after line 1 and the body line force-counts); A31/P24
   remain the distinct carried-line close proofs.
2. **Current-document lifecycle truth contradiction.** The tracker's
   v1.2-era working note and the log's v1.2 section still asserted in
   present tense that all round-2 intent/prompts were regenerated against
   v1.2 — never true (at `a0f2e2c1` the intent and the extant
   codex/gemini prompts still bound the v1.1 SHA and the GLM prompt was
   absent; found before dispatch and removed by v1.3). Both current
   documents now state that accurately; git history preserves the
   original false revision.

Recalculated current counts: **33 end-to-end cases (A1–A33), 33 direct
pins (P1–P33), 12 self-tests (S1–S12), 5 mutations (M-A–M-E)**; A33's
exact PASS label joins a per-label exactly-once guard. The untracked
v1.3-bound round-2 intent was removed before this commit; the fresh
round-2 packet is generated only after this v1.4 target exists, in a
distinct board-prep commit. NO round-2 seat has run against any falsified
target.

### Prior revision record (v1.3 and earlier)

**v1.0** (`9195a1bd`) — board-falsified by the preserved, failed B.1
round 1 (codex Request changes, three findings; GLM seat failed;
adjudicated in `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`).

**v1.1** (`2d4675be`) — pre-dispatch-falsified by the maintainer's
consolidated 18-item replacement audit before any round-2 seat ran.

**v1.2** (`a0f2e2c1`) — pre-dispatch-falsified by four independent
read-only audits before any round-2 seat ran. All three prior revisions
are immutable history. Reproduced v1.2 blockers corrected here:

1. **A24 was vacuous** (its flat-toggle state was OPEN at the
   slash-comment hit, so the shipped entry point already returned rc=0 and
   the M-C kill claim was false). A24 is REPLACED by a Node-valid one-line
   shape whose inner template is open at the hit — reproduced at the
   shipped entry point as rc=1 before freezing (§6.1 A24); P22 and M-C are
   re-bound to it.
2. **Triple-close parity had no end-to-end witness.** New case A31 (a
   Python-valid escaped triple delimiter inside an open docstring,
   shipped rc=1 reproduced) proves the escaped delimiter does not close
   and the later body hit counts; A20 keeps its separate close-tail proof.
3. **The heredoc queue had no end-to-end witness.** New case A32
   (`cat <<A <<B`, bash-valid, shipped rc=1 reproduced) proves FIFO
   queueing continues into the second body after the first terminator.
4. **Counts recalculated everywhere:** 32 end-to-end cases (A1–A32),
   32 direct pins (P1–P32), 12 self-tests (S1–S12), 5 mutations
   (M-A–M-E). No current-contract surface still claims the superseded
   totals.
5. **Guards bind per-label, exactly once each.** Aggregate alternation
   totals (satisfiable by duplicate labels) are replaced by per-label
   exact-once clauses inside every family guard.
6. **§6.3 is self-contained:** S1–S12 each enumerated with label and
   proof (v1.2 compressed S1–S10 into prose); S5 names the deterministic
   active-v2 registration exclusions.
7. **M-C wording corrected** to the truthful shared `_sticky_trigger`
   predicate (which the heredoc fallback is REQUIRED to consult), and
   **M-D's anchor corrected** to the `_scan_code_regions`
   comment-stripper single-quote handling (the public wrapper is a
   projection with no branch of its own); **P21 wording corrected** (A30
   is the E2E shape; P21 is its direct pin).
8. **Target/prep truthfulness:** the stale v1.1-era round-2 intent and
   prompts that were still live in `a0f2e2c1`'s tree are REMOVED in this
   commit (they remain in immutable history). Board preparation is a
   SUBSEQUENT step: only after this v1.3 target commit exists will a
   fresh whole B.1.r2 intent plus all three prompts (codex, gemini, GLM)
   be generated, bound to this commit's exact SHA, recorded in a distinct
   B.1 round-2 tracker row, and independently audited before dispatch.
9. This revision-chain record itself (v1.2 falsified pre-dispatch, no
   seat run, blockers listed) with tracker/log updated accordingly.
10. The full validation battery, host-parser checks, and shipped
    fails-on-main reproductions for the corrected/added cases were re-run
    at authoring time (A24/A31/A32: parser rc=0; shipped code-only rc=1;
    legacy control shows each hit).
11. **§11 satisfies Template 12's row-level rule:** every enum value from
    §1–§10 — including each sticky trigger, each inventory row, and A1–A32,
    P1–P32, S1–S12, M-A–M-E individually — has its own anchor row.
12. **Diagram hardening completed:** every host dependency the contract
    uses (bash, python3, authoring-time node, git/git-grep, the
    filesystem, grep, optional rg, and the mutation-protocol sha256
    operation) is labeled distinctly; both fixture components, the
    validation/mutation flow, trigger-line force-count, and all
    error/fallback-to-count paths remain shown.
13. The subsequent board-prep commit adds a DISTINCT B.1 round-2 tracker
    row (the immutable round-1 halted row is never reused).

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
- [x] `examples/grep-code-only-comment-aware-fixture.sh` — 33 new
      deterministic end-to-end cases (labels `[i150]`, §6.1).
- [x] `examples/strip-comments-invariant-fixture.py` — 33 new direct-import
      pins (labels `[i150]`, §6.2).
- [x] `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`
      — full rewrite: backend selection, deterministic active-doc inventory
      (including `manifest`, `manifests`, and active `docs/v2/specs`),
      twelve self-tests (labels `[i150-187]`, §6.3), preserved three-way
      exit contract.

### 2.1 Acceptance criteria

Observable behavior only; each criterion is realized by the named cases:

1. A gate token on a physical line inside an open multiline shell string,
   ANSI-C string, heredoc body (including the second of two queued
   heredocs), triple string containing an escaped delimiter, or JS/TS
   template literal is reported by code-only mode with its file and line,
   exactly as legacy mode reports it (A1, A3, A5, A7, A17, A25, A26, A27,
   A31, A32, A33).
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

- Kickoff (frozen Meta input, mechanically forbidden in the manifest):
  `docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`
  (blob `01ac73ae29628d0c8ad9279e60f32a3f84af24a9`).
- Maintainer authority of record: the 2026-07-16 continuous-through-D.5
  directive, its interim audits, the consolidated replacement audit
  (`/tmp/i150-phasea-replacement-audit.md`), and the v1.2 pre-dispatch
  falsification notice, all recorded in `docs/trackers/i150-token.md` and
  `docs/logs/2026-07-14_i150-token.md`. Post-board falsification, D.6,
  Phase E, push, PR, merge, closure, tags, releases, Move 4+, and all
  GitHub contact are HELD.
- Manifest: `manifests/i150-token.yaml` (2.1.0; recalibrated by this
  revision).
- Effective changed-path base: `8e3b9e645a54039b1c4003f7b2925641d3ca8f0a`.
- Preserved immutable prior attempts: round-1 board evidence
  (`fd76bde2`, `35e9e41c`, `349e8fbd`) and the falsified targets
  `2d4675be` (v1.1), `a0f2e2c1` (v1.2, including its draft prep files),
  `9b68dba4` (v1.3), and `d6c8558c` (v1.4).
- WIP parts bin (read-only): `414d85dc…`, three permitted #150 paths only.
- Host tools: bash, git, python3, POSIX `grep -E`, optionally `rg`, and
  (authoring-time only) `node --check` for JS repro verification.
- **Board preparation is a subsequent step.** Only after this v1.5 target
  commit exists may a subsequent board-prep commit bind a fresh whole
  B.1.r2 packet — one intent plus all three seat prompts — to its exact
  SHA, recorded in a distinct B.1 round-2 tracker row and independently
  audited before any dispatch. No pre-v1.5 round-2 preparation artifact
  remains in the target tree.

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
review target is the commit carrying THIS v1.5 revision; its SHA will be
recorded in the tracker's distinct round-2 row and bound into the freshly
generated round-2 intent/prompts by the subsequent board-prep commit —
and only that packet, generated after this commit, may be dispatched.

## 4. Technical Design

### 4.0 Baseline defect witnesses (first-hand, shipped entry points)

Unchanged from v1.0 and independently reproduced by the round-1 codex seat
at the v1.0 target (full commands preserved at `9195a1bd` and in the codex
round-1 verdict copy): **W1** shell multiline-string body drop (rc=1;
legacy and heredoc controls rc=0); **W2** JS template body drop (rc=1);
**W3** rg-less hard failure (exit 127, command-not-found); **W4**
README/ROADMAP/active-tracker miss (rc=0) with covered-root control
(rc=1). Additional latent dangerous-direction defects in shipped code are
witnessed by new deterministic cases that each FAIL on current main
(shipped rc=1 with the genuine hit dropped; host parser accepts each
input; legacy mode shows each hit — all reproduced first-hand at
authoring time): comment-seeded triple inversion (A12), triple close-tail
reopen (A20), flat-scanner suppression around unsupported grammar (A18,
A21, A22, A24), escaped-backtick same-line misclose (A29), heredoc
leading-space false-terminator (A26), heredoc queue truncation (A32),
escaped-triple false close on a carried line (A31), escaped-triple false close on the opener line itself (A33), and ANSI-C misclose (A25).

### 4.1 Component 1 — `scripts/_lib/strip_comments.py` (MODIFY)

Shipped defect: `find_code_region` resets quote state per physical line
and `precompute_line_states` carries only triple/heredoc/block state, so a
matched line beginning inside an open shell quote or JS template is
dropped (W1/W2); its heredoc terminator match strips whitespace and knows
only one pending heredoc; its quote tracking diverges from real shell on
single quotes, ANSI-C strings, and escaped backticks; its triple-string
close ignores escape parity.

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
matched-row counting, byte-compatible with shipped behavior EXCEPT the
pinned alignment corrections (shell plain-single-quote literalness,
ANSI-C awareness, and escaped-backtick handling); and `seed_region` — the
proven-code subset used exclusively for future-state seeding: identical to
`count_region` except text kept only under the unterminated-block
ambiguity safe-rule is EXCLUDED (the sole count/seed divergence — E2E
shape A30, direct pin P21). The public
`find_code_region(content, lang, in_block) -> (count_region, block_open)`
is a projection-only compatibility wrapper over the same scan (P32); it
has no logic of its own.

**(b) One ambiguity representation: `AMBIGUOUS_OPEN`.** A single module
constant (an impossible-delimiter sentinel string). Semantics: when any
scan yields `AMBIGUOUS_OPEN`, (i) the CURRENT physical line's recorded
state is overwritten to force-count (a trigger found in proven code
protects its own line — A24/P22), and (ii) every later line of the file
force-counts; the state never clears through EOF. A trigger that only
exists inside a stripped comment tail never reaches a scan and seeds
nothing. `precompute_line_states` returns `{lineno: (force_count,
in_block)}` — the first boolean MEANS force-count.

Sticky trigger table, evaluated by the single private predicate
`_sticky_trigger` — consulted by `detect_open_multiline_quote`,
`scan_multiline_quote_close`, AND the `_scan_heredoc_openers` fallback —
on proven code only:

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
- **Unified triple parity (v1.4).** While a triple string is open —
  whether it opened on an EARLIER line or on the CURRENT line — every
  close candidate obeys the same rule: a candidate delimiter preceded by
  an ODD number of consecutive backslashes is escaped and does not close;
  even (including zero) closes. Realized in BOTH triple scanners:
  `scan_triple_close(content, delim) -> (still_open, tail_start)` for
  lines starting inside an open triple (A31/P24), and the EXTENDED
  `detect_open_triple(content, open_delim)` for code-context/opener-line
  scanning, so an opener line containing an escaped delimiter stays OPEN
  (A33/P33). Opener candidates while NO triple is open are unaffected by
  preceding backslashes (a stray backslash in code context is not string
  text).

**(d) Heredoc model.** `_scan_heredoc_openers(text) -> (openers,
ambiguous)`: recognizes, in proven code, `<<` / `<<-` followed by an
optionally quoted identifier (`[A-Za-z_][A-Za-z0-9_]*`, quotes matching),
yielding an ordered list of `(terminator, strip_tabs)` pairs; `<<<`
here-strings are skipped; ANY other unquoted `<<` form (digit-led,
`$`-led, punctuation, unmatched quote) reports ambiguity through
`_sticky_trigger`'s fallback row (→ `AMBIGUOUS_OPEN`). Multiple openers
queue FIFO; the body of the first runs to ITS terminator, then the next
(A32/P26). Terminator match: for `<<`, the physical line must equal the
terminator exactly (column zero, no leading or trailing whitespace); for
`<<-`, leading TABS only are stripped before the exact match (A26/A27,
P25).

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
   the parity-aware `detect_open_triple(seed_region, …)` (an opener line
   whose escaped delimiter would fool a parity-blind toggle stays OPEN —
   A33/P33), `_scan_heredoc_openers(seed_region)`,
   `detect_open_multiline_quote(seed_region, "", lang)`. If any yields
   `AMBIGUOUS_OPEN`, set it AND overwrite `states[idx]` to force-count
   (trigger-line rule, A24/P22).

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
   corrections to the shipped comment stripper** — the ONLY departures
   from shipped byte-compatibility in count semantics, each pinned:
   shell plain single quotes literal (`sq_literal`, A19/P14; scoped to
   `_BASH_LIKE` — Python/C/SQL/YAML unchanged, P15); `$'…'`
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

Add the 33 `[i150]` end-to-end cases of §6.1 (existing `assert` helper;
existing cases byte-identical). Every multi-line JS/shell/python input
shape in §6.1 was verified with `node --check`, `bash -n`, or a Python
compile at authoring time, and every fails-on-main case was reproduced at
the shipped entry point (rc=1) before freezing.

### 4.3 Component 3 — `examples/strip-comments-invariant-fixture.py` (MODIFY)

Add the 33 `[i150]` direct-import pins of §6.2. The YAML routing pin is
REWRITTEN (the config split invalidates the shared-object assertion by
design). P28–P30 drive the module as a subprocess over crafted stdin rows.
Every other existing pin stays byte-identical.

### 4.4 Component 4 — issue-187 fixture (MODIFY, full rewrite)

As v1.0–v1.2 (backend selection by `command -v rg` else recursive
line-numbered extended-regex grep; identical explicit path list to both
backends; existence pre-check → operational failure; self-tests in
`mktemp` trees BEFORE the live sweep; pattern family byte-identical via
`nine="9"` interpolation; three-way exit contract preserved;
function-parameter seams only; rg-conditional self-tests emit exactly one
truthful `SKIP [i150-187] …` line on rg-less hosts so every host emits
exactly twelve outcome lines), with the §4.5 inventory and the twelve
self-tests enumerated in §6.3.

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

None open. Q1–Q4 resolved at v1.0; Q5–Q8 at v1.1; Q9–Q13 at v1.2 (all
preserved in the immutable history of those revisions). No new questions
were opened by the v1.3 corrections — every v1.2 falsification item had a
uniquely determined fix.

## 6. Test Strategy

### 6.1 End-to-end cases (comment-aware fixture; PASS label prefix `[i150]`; count 33)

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
| A22 | `parameter expansion in an open double quote goes sticky` | `msg="${v:-"x` ⏎ `# octokit` ⏎ `"}"` (bash-checked) | rc0; line 2 emitted (fails on main) |
| A23 | `escaped sticky-trigger forms do not enter ambiguity` | `msg="pre \${v} \$(c) \` mid` ⏎ `end"` ⏎ `# octokit ordinary comment after close` (bash-checked) | rc1 (the post-close comment drops; a wrong sticky would count it) |
| A24 | `sticky trigger force-counts its own physical line` | ``const s = `a ${ `b // octokit inside inner template` }`;`` (one line, node-checked; the INNER template is open at the slash-comment shape) | rc0; line 1 emitted (**shipped rc=1 reproduced**: flat toggling is CLOSED at the hit and strips it; the current-line force-count is the observable fix) |
| A25 | `ANSI-C quoting honors escapes across lines` | `msg=$'first \'` ⏎ `# octokit is string content` ⏎ `'` (bash-checked) | rc0; line 2 emitted (fails on main) |
| A26 | `heredoc terminator requires column-zero exact match` | `cat <<EOF` ⏎ `body` ⏎ ` EOF` (leading space) ⏎ `# octokit still inside heredoc` ⏎ `EOF` (bash-checked) | rc0; line 4 emitted (main strips whitespace and closes early; fails on main) |
| A27 | `dash-heredoc strips leading tabs only` | `cat <<-EOF` ⏎ tab+`# octokit inside tab-heredoc body` ⏎ tab+`EOF` ⏎ `# octokit comment after tab-close` (bash-checked) | rc0; line 2 emitted; line 4 NOT emitted (tab-terminator genuinely closes) |
| A28 | `unrecognized heredoc introducer goes sticky` | `cat <<$T` ⏎ `# octokit` ⏎ `$T` (bash-checked) | rc0; line 2 emitted (no silent no-state) |
| A29 | `escaped backtick on one line keeps the template open past a slash-comment shape` | ``const s = `prefix \` // octokit still template`;`` (one line, node-checked) | rc0; line 1 emitted (fails on main — shipped same-line misclose) |
| A30 | `unterminated block tail counts but never seeds` | `const a = 1; /* octokit opens ` + backtick + ` here` ⏎ `still comment` ⏎ `*/ code();` ⏎ `// octokit only a real comment now` (js) | rc0; line 1 emitted; line 4 NOT emitted (a count-as-seed leak would emit it) |
| A31 | `escaped triple delimiter does not close; the later body hit counts` | `DOC = """` ⏎ `prefix \""" still inside` ⏎ `# octokit genuine triple body` ⏎ `"""` (py-checked) | rc0; line 3 emitted (**shipped rc=1 reproduced**: the parity-blind close at the escaped delimiter drops it) |
| A32 | `queued heredocs close in order; the second body still counts` | `cat <<A <<B` ⏎ `body A` ⏎ `A` ⏎ `# octokit inside B` ⏎ `B` (bash-checked) | rc0; line 4 emitted (**shipped rc=1 reproduced**: the single-slot model ends all heredoc state at the first terminator) |
| A33 | `escaped triple delimiter on the opener line stays open; the body hit counts` | `DOC = """prefix \""" still inside` ⏎ `# octokit genuine triple body` ⏎ `"""` (py-checked) | rc0; line 2 emitted (**shipped rc=1 reproduced**: the parity-blind opener-line toggle closes at the escaped delimiter and drops it) |

Note (audit clarification): A2/A4/A8 drop a comment on the physical line
AFTER the closer. A comment-only match on the closing line itself is
emitted whole — the tool emits matched physical lines, and a line that
starts inside a string force-counts; this is a documented conservative
overcount, not a defect.

Mutation targets: A1→M-A; A7→M-B; A18+A21+A22+A24+A28→M-C; A19→M-D;
A30→M-E.

### 6.2 Direct-import pins (invariant fixture; PASS label prefix `[i150]`; count 33)

| # | Pin |
|---|---|
| P1 | shell config carries exactly the three delimiters `' " \`` in `multiline_quotes` |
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
| P14 | `_BASH_LIKE` comment-strip output treats `\` inside plain `'…'` as literal (the comment after `echo 'x\'` is stripped) |
| P15 | the single-quote alignment is constrained: Python and YAML comment-strip behavior on `\'` is unchanged |
| P16 | heredoc detection agrees with the literal single-quote rule (`<<EOF` after a closed `'x\'` seeds; `<<EOF` inside `'…'` does not); it consumes no backtick context |
| P17 | dq sticky triggers: unescaped `` ` ``, `$(`, AND `${` each yield `AMBIGUOUS_OPEN`; escaped `` \` ``, `\$(`, `\${` do not |
| P18 | backtick-region sticky trigger: `$(` yields `AMBIGUOUS_OPEN` |
| P19 | precompute on the exact codex repro file yields force-count trace `[False, False, True, True]` |
| P20 | precompute on the A20 file: the close-tail fragment does not reopen; the real docstring body line force-counts |
| P21 | direct pin of the A30 E2E shape: on a `/* …` line whose kept tail holds a backtick, the count region KEEPS the tail while NO backtick state is seeded — following lines are block-only until `*/`, and the post-close `// octokit` line does not force-count |
| P22 | trigger-line force-count: precompute on the corrected A24 one-liner (inner template OPEN at the slash-comment shape) records `force_count == True` for line 1 |
| P23 | ANSI-C: `$'` opens an escape-honoring state in the scanners AND the comment stripper (`\'` does not close; `'` closes) |
| P24 | triple-close parity: `\"""` (odd backslashes) does not close; `\\"""` (even) closes |
| P25 | heredoc exact terminator: ` EOF` (leading space) does NOT close `<<EOF`; `EOF` does; tab+`EOF` closes `<<-EOF` only, and space+`EOF` does not |
| P26 | heredoc queue: `cat <<A <<B` queues both terminators and closes them in order |
| P27 | unrecognized heredoc forms (`<<$v`, `<<2`) yield `AMBIGUOUS_OPEN`; `<<<` here-strings yield no state |
| P28 | unavailable state (missing file path) force-counts the matched row (subprocess over stdin) |
| P29 | nonnumeric line number force-counts the matched row (subprocess) |
| P30 | out-of-range line number force-counts the matched row (subprocess) |
| P31 | comment-strip same-line escaped backtick: the slash-comment shape inside the still-open template is NOT stripped (A29 text) |
| P32 | `find_code_region(content, lang, in_block)` equals the `(count_region, block_open)` projection of `_scan_code_regions` (wrapper compatibility) |
| P33 | opener-line triple parity: `detect_open_triple` on the A33 opener line returns still-OPEN, and precompute records the following body line as force-count |

### 6.3 Issue-187 fixture self-tests (label prefix `[i150-187]`; 12 outcome lines on every host)

| # | Label (suffix after `[i150-187] `) | Proof |
|---|---|---|
| S1 | `clean live-shaped tree passes` | temp tree mirroring the full inventory (including `manifests` and an active v2 spec), clean content → selected backend reports no match → exit-0 path |
| S2 | `stale README.md fails` | stale wording only in the temp tree's README.md → match detected |
| S3 | `stale ROADMAP.md fails` | stale wording only in the temp tree's ROADMAP.md → match detected |
| S4 | `stale active doc fails` | stale wording only in a temp live tracker (docs/trackers/) → match detected |
| S5 | `excluded historical categories stay clean` | stale wording planted in CHANGELOG.md, docs/handoffs, docs/v2/handoffs (closure report), docs/logs, docs/reviews, docs/retros, all three docs/v2/specs wave-0 board registration notes, docs/trackers/v1-10-0-antigravity-cli-migration.md, and review-board → scan stays clean |
| S6 | `rg and grep backends agree on stale input` | forced-rg vs forced-grep on the S2 tree: both match (truthful SKIP line on rg-less hosts) |
| S7 | `rg and grep backends agree on clean input` | forced-rg vs forced-grep on the S1 tree: both clean (truthful SKIP line on rg-less hosts) |
| S8 | `rg-less PATH selects and executes the grep backend` | PATH filtered of every rg-bearing dir → backend selection returns grep AND a real grep scan runs clean on the S1 tree (PASS on every host) |
| S9 | `grep operational error fails closed with a backend diagnostic` | forced-grep scan of a nonexistent path → status ≥ 2 propagates, diagnostic names grep + status |
| S10 | `rg operational error fails closed with a backend diagnostic` | forced-rg scan of a nonexistent path → status ≥ 2 propagates, diagnostic names rg + status (truthful SKIP line on rg-less hosts) |
| S11 | `stale manifests root fails` | stale wording only in a temp `manifests/<slice>.yaml` → match detected |
| S12 | `stale active v2 spec fails` | stale wording only in a temp `docs/v2/specs/<name>-spec.md` → match detected, while the same wording in a temp `docs/v2/specs/v2-wave0-board-a-verifier-registration.md` stays excluded |

Every self-test emits exactly one `PASS [i150-187] …` or `SKIP [i150-187]
…` line; SKIP occurs only for S6/S7/S10 on rg-less hosts (12 outcome
lines on every host).

### 6.4 Mutation matrix (Phase C evidence; each mutation independently kills its targets)

| Mutation | Applied to | Expected kills (all else green) |
|---|---|---|
| M-A: empty the shell `multiline_quotes` set | `_BASH_LIKE` | A1 (family A3/A5) FAILS; A7 passes |
| M-B: empty the JS `multiline_quotes` set | `_JS_LIKE` | A7 FAILS; A1 passes |
| M-C (ambiguity poisoning): make the single shared `_sticky_trigger` predicate return false — the one predicate consulted by both quote scanners AND the heredoc-opener fallback | `_sticky_trigger` | A18, A21, A22, A24, and A28 ALL FAIL; A1/A7 pass |
| M-D (one-sided divergence): revert ONLY the `_scan_code_regions` comment-stripper shell single-quote handling to escaped behavior, leaving `detect_open_multiline_quote` and `scan_multiline_quote_close` literal (the public wrapper is a projection and has no branch of its own) | `_scan_code_regions` sq branch | A19 FAILS (phantom seeding returns); A1 passes |
| M-E (count-as-seed poisoning): seed from the count region instead of the seed region | seeding call site in `precompute_line_states` | A30 FAILS (post-close comment emitted); P21 breaks |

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
| R2 | Alignment/seeding changes silently alter existing detection | both | every changed boundary is a pinned deterministic regression (A12, A18–A33, P8–P33); the cases that FAIL on main (A12, A18–A22, A24–A26, A29, A31–A33) prove the direction of each fix first-hand |
| R3 | Sticky/force-count overcount (trigger line through EOF; unrecognized heredocs; comment-only closing lines) | convenience (overcount) | deliberate and pinned (P13/P17/P18/P22/P27; §6.1 note); the invariant forbids suppression, not overcounting |
| R4 | #207 inventory misses a live surface or flags truthful history | convenience/false-fire | explicit reviewable inventory incl. `manifests` and active v2 specs (§4.5); S2–S5, S11, S12 prove both directions |
| R5 | Backend divergence (rg ignore semantics vs grep -r) | convenience (grep broader) | documented; S6/S7 agreement on controlled trees |
| R6 | Self-test seams leak into live behavior | integrity | function-argument seams only; S8 exercises real selection |
| R7 | This slice's own lifecycle docs trip the widened sweep | operational | indirection discipline (§4.5); the sweep runs inside verify-all |

## 9. Exclusion List

As v1.0–v1.2: no `scripts/grep-code-only.sh` change; no read-only surface
edits (a reproduced registration defect is a scope-violation halt for
Meta); never weaken "ambiguity counts"; no AST/parser dependency and no
grammar emulation (the ambiguity state is the ONLY unsupported-grammar
mechanism); no historical rewrites; no second registration or ambient
bypass seam; no WIP import beyond re-derived behavior at the three
permitted paths; no schema/runtime/provider/receipt/redaction/lifecycle/
strict-p3-core change. The frozen kickoff is mechanically forbidden in
the manifest. No D.6/falsification/Phase-E execution, no push/PR/merge/
closure/tag/release, and no GitHub contact in this authority envelope.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
            gate pattern (POSIX ERE)
                   |
      scripts/grep-code-only.sh --code-only                [read-only]
                   |
        [ext:git] git grep -nE  ->  path:line:content rows
                   |
                   v
 scripts/_lib/strip_comments.py (MODIFY)          runs under [ext:python3]
 +--------------------------------------------------------------+
 | per matched file                                             |
 |   precompute_line_states(path, lang) -> {line:(force_count,  |
 |     in_block)}          <- reads real file [ext:filesystem]  |
 |     carried: triple(parity)  heredoc-QUEUE(term,strip_tabs)  |
 |              block   shell ' " ` quotes   ANSI $'...'        |
 |              JS ` template                                   |
 |     STICKY AMBIGUOUS_OPEN via _sticky_trigger: the trigger   |
 |       LINE force-counts AND all later lines force-count;     |
 |       never clears                                           |
 |     _scan_code_regions -> count_region + seed_region         |
 |     openers seeded from seed_region ONLY                     |
 |     close-tails (quote AND triple) re-enter code context     |
 |   per matched row:                                           |
 |     state unavailable / bad or missing line number for a     |
 |       carried-state lang ---------------------------------- +--> COUNT
 |     force_count? ------------------------------------------ +--> COUNT (emit)
 |     else find_code_region (projection wrapper; aligned shell |
 |          sq / ANSI / escaped-backtick rules)                 |
 |          -> re-test count_region via [ext:grep] grep -E ---- +--> keep / drop
 |     any error or ambiguity anywhere ----------------------- +--> COUNT
 +--------------------------------------------------------------+
                   |
       exit 0 (>=1 surviving row) / 1 / >=2

 validation & mutation flow (Phase C, runs under [ext:bash])
 +----------------------------------+  +-----------------------------------+
 | comment-aware E2E fixture        |  | direct-import invariant fixture   |
 | throwaway repo via [ext:git];    |  | imports the module [ext:python3]; |
 | 33 [i150] cases (A1-A33) incl.   |  | drives scanners/precompute and a  |
 | every fails-on-main witness and  |  | subprocess for unavailable-state  |
 | the A33 opener-parity case;      |  | rows; 33 [i150] pins (P1-P33      |
 | JS shapes verified at authoring  |  | incl. the P33 opener-parity pin)  |
 | time with [ext:node] --check     |  +-----------------------------------+
 +----------------------------------+       ^
        ^                                   |
        |  mutations M-A..M-E: pristine copy saved first, byte-restored
        |  after each run, verified via [ext:shasum] sha256; evidence
        |  committed under review-board/ (never a git checkout restore)
        |
 issue-187 fixture (MODIFY)                         [EH-15-A row: read-only]
 +------------------------------------------------+
 | select_backend: command -v rg ? [ext:rg (opt)] |
 |                 : [ext:grep] grep -rnE         |
 | inventory: manifest + manifests + README +     |
 |   ROADMAP + docs/specs + live trackers +       |
 |   active docs/v2/specs (minus 3 wave-0 notes)  |
 | existence pre-check -> error, never clean      |
 | self-tests S1..S12 (mktemp trees               |
 |   [ext:filesystem]; PASS or truthful SKIP;     |
 |   12 outcome lines on every host)              |
 | live sweep -> match:1 / clean:0 / err>=2       |
 +------------------------------------------------+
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

    sticky transitions via _sticky_trigger (terminal counting sink;
    the trigger LINE force-counts too):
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

## 11. Contract enumeration checklist (v1.2+; row-level per Template 12)

Configs, constants, helpers, and states:

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §4.1.1 | `_BASH_LIKE.multiline_quotes = {' " \`}` | `_BASH_LIKE["multiline_quotes"]` | schema-field |
| §4.1.1 | `_BASH_LIKE.sq_literal = True` | `_BASH_LIKE["sq_literal"]` | schema-field |
| §4.1.1 | `_BASH_LIKE.ansi_c_quotes = True` | `_BASH_LIKE["ansi_c_quotes"]` | schema-field |
| §4.1.1 | `_BASH_LIKE.embedded_sticky = True` | `_BASH_LIKE["embedded_sticky"]` | schema-field |
| §4.1.1 | `_JS_LIKE.multiline_quotes = {\`}` | `_JS_LIKE["multiline_quotes"]` | schema-field |
| §4.1.1 | `_JS_LIKE.template_interpolation_sticky = True` | `_JS_LIKE["template_interpolation_sticky"]` | schema-field |
| §4.1.1 | `_HASH_LIKE` (no heredoc/quotes/sq/ANSI) | `_HASH_LIKE` dict literal | schema-field |
| §4.1.1 | `_PY_LIKE/_C_LIKE/_SQL_LIKE.multiline_quotes = set()` | the three dict literals | schema-field |
| §4.1.2a | count region | `_scan_code_regions(...)[0]` | function |
| §4.1.2a | seed region | `_scan_code_regions(...)[1]` | function |
| §4.1.2a | wrapper projection | `find_code_region(content, lang, in_block)` | function |
| §4.1.2b | ambiguity sentinel | module constant `AMBIGUOUS_OPEN` | schema-field |
| §4.1.2b | trigger predicate | `_sticky_trigger(...)` | function |
| §4.1.2b | trigger: JS `${` in open template | `_sticky_trigger` JS-template branch | function |
| §4.1.2b | trigger: `` ` `` / `$(` / `${` in open shell dq | `_sticky_trigger` shell-dq branch | function |
| §4.1.2b | trigger: `$(` in open shell backtick | `_sticky_trigger` shell-backtick branch | function |
| §4.1.2b | trigger: unrecognized `<<` introducer | `_scan_heredoc_openers` fallback consulting `_sticky_trigger` | function |
| §4.1.2b | trigger-line force-count overwrite | `precompute_line_states` step-3 overwrite | function |
| §4.1.2c | forward scanner incl. ANSI open | `detect_open_multiline_quote(content, open_quote, lang)` | function |
| §4.1.2c | close-scan with tail index | `scan_multiline_quote_close(content, open_quote, lang)` | function |
| §4.1.2c | triple close with parity (carried lines) | `scan_triple_close(content, delim)` | function |
| §4.1.2c | opener-line triple parity (unified rule) | extended `detect_open_triple(content, open_delim)` | function |
| §4.1.2d | heredoc opener queue `(terminator, strip_tabs)` | `_scan_heredoc_openers(text)` | function |
| §4.1.3 | force-count tuple contract | `precompute_line_states` return value | function |
| §4.1.3 | unavailable-state force-count | matched-row loop in `main()` | function |
| §4.4 | backend selection rg-else-grep | fixture `select_backend` | function |
| §4.4 | exit contract match→1 / clean→0 / error→status≥2 | fixture live-sweep block | function |

Active-inventory rows (§4.5, included):

| Inventory row | Implementation anchor | Anchor type |
|---|---|---|
| `manifest` | fixture inventory array entry | schema-field |
| `manifests` | fixture inventory array entry + S11 | schema-field |
| `docs/specs` | fixture inventory array entry | schema-field |
| `scripts` | fixture inventory array entry | schema-field |
| `examples` | fixture inventory array entry | schema-field |
| `framework.md` | fixture inventory array entry | schema-field |
| `playbook.md` | fixture inventory array entry | schema-field |
| `templates` | fixture inventory array entry | schema-field |
| `README.md` | fixture inventory array entry | schema-field |
| `ROADMAP.md` | fixture inventory array entry | schema-field |
| `docs/trackers/*.md` minus migration family | fixture tracker-glob expansion | schema-field |
| `docs/v2/trackers/*.md` | fixture tracker-glob expansion | schema-field |
| `docs/v2/specs/*.md` minus 3 wave-0 notes | fixture v2-spec-glob expansion + S12 | schema-field |

Exclusion rows (§4.5, never scanned; each realized by the inventory
construction and proven by S5/S12):

| Exclusion row | Implementation anchor | Anchor type |
|---|---|---|
| `CHANGELOG.md` | absent from inventory array; S5 plant | test |
| `docs/handoffs/**` | absent from inventory array; S5 plant | test |
| `docs/v2/handoffs/**` | absent from inventory array; S5 plant | test |
| `docs/logs/**` | absent from inventory array; S5 plant | test |
| `docs/reviews/**` | absent from inventory array; S5 plant | test |
| `docs/retros/**` | absent from inventory array; S5 plant | test |
| three `docs/v2/specs` wave-0 registration notes | v2-spec glob subtraction; S5 + S12 plants | test |
| `docs/trackers/v1-10-0-antigravity-cli-migration*.md` | tracker glob subtraction; S5 plant | test |
| `review-board/**` | absent from inventory array; S5 plant | test |
| other unnamed `docs/` subtrees | absent from inventory array | schema-field |

End-to-end cases (§6.1; anchor type `test`; each anchor is the
comment-aware fixture's assert with the exact `[i150]` label):

| Case | Anchor |
|---|---|
| A1 | assert `[i150] shell multi-line double-quote body # octokit is string content (counts)` |
| A2 | assert `[i150] shell comment on the line after the double-quote closer is NOT counted` |
| A3 | assert `[i150] shell multi-line single-quote body counts; backslash stays literal` |
| A4 | assert `[i150] shell comment on the line after the single-quote closer is NOT counted` |
| A5 | assert `[i150] shell multi-line backtick body # octokit counts` |
| A6 | assert `[i150] shell escaped double-quote preserves state then closes deterministically` |
| A7 | assert `[i150] JS template literal body // octokit is string content (counts)` |
| A8 | assert `[i150] JS comment on the line after the template closer is NOT counted` |
| A9 | assert `[i150] JS escaped backtick preserves carried state then closes deterministically` |
| A10 | assert `[i150] quote-like text in a real shell comment does not seed state` |
| A11 | assert `[i150] quote-like text in a real JS comment does not seed state` |
| A12 | assert `[i150] comment-seeded triple fragment cannot invert a later real docstring (counts)` |
| A13 | assert `[i150] heredoc-like text in a real shell comment does not seed heredoc state` |
| A14 | assert `[i150] yaml keeps hash comments without shell quote state` |
| A15 | assert `[i150] yaml does not inherit shell heredoc state` |
| A16 | assert `[i150] yaml real value hit still counts (dangerous-direction control)` |
| A17 | assert `[i150] shell opener line with code hit still counts (control)` |
| A18 | assert `[i150] JS nested template interpolation goes sticky; inner-open body line counts` |
| A19 | assert `[i150] aligned shell single-quote semantics: the codex reproduction counts` |
| A20 | assert `[i150] python triple close-tail comment fragment cannot reopen phantom state` |
| A21 | assert `[i150] embedded command substitution in an open double quote goes sticky` |
| A22 | assert `[i150] parameter expansion in an open double quote goes sticky` |
| A23 | assert `[i150] escaped sticky-trigger forms do not enter ambiguity` |
| A24 | assert `[i150] sticky trigger force-counts its own physical line` |
| A25 | assert `[i150] ANSI-C quoting honors escapes across lines` |
| A26 | assert `[i150] heredoc terminator requires column-zero exact match` |
| A27 | assert `[i150] dash-heredoc strips leading tabs only` |
| A28 | assert `[i150] unrecognized heredoc introducer goes sticky` |
| A29 | assert `[i150] escaped backtick on one line keeps the template open past a slash-comment shape` |
| A30 | assert `[i150] unterminated block tail counts but never seeds` |
| A31 | assert `[i150] escaped triple delimiter does not close; the later body hit counts` |
| A32 | assert `[i150] queued heredocs close in order; the second body still counts` |
| A33 | assert `[i150] escaped triple delimiter on the opener line stays open; the body hit counts` |

Direct pins (§6.2; anchor type `test`; each anchor is the invariant
fixture's check with the exact `[i150]` label):

| Pin | Anchor |
|---|---|
| P1 | check `[i150] P1 shell config carries the three delimiters` |
| P2 | check `[i150] P2 js/ts route to backtick-only config` |
| P3 | check `[i150] P3 go/java/rs keep empty quote sets` |
| P4 | check `[i150] P4 yaml flags (hash rule; no heredoc/quotes; shebang aware)` |
| P5 | check `[i150] P5 dq opens and persists at EOL` |
| P6 | check `[i150] P6 escaped dq/backtick delimiters do not close` |
| P7 | check `[i150] P7 shell plain single-quote is literal` |
| P8 | check `[i150] P8 comment-tail quote does not seed` |
| P9 | check `[i150] P9 real unclosed opener seeds` |
| P10 | check `[i150] P10 comment triple fragment cannot invert` |
| P11 | check `[i150] P11 comment heredoc text does not seed` |
| P12 | check `[i150] P12 close-scan returns exact tail index` |
| P13 | check `[i150] P13 JS interpolation yields sticky state that never clears` |
| P14 | check `[i150] P14 bash comment-strip treats backslash in single quotes as literal` |
| P15 | check `[i150] P15 python/yaml single-quote behavior unchanged` |
| P16 | check `[i150] P16 heredoc detection follows the literal single-quote rule; no backtick context` |
| P17 | check `[i150] P17 dq sticky triggers fire unescaped and stay inert escaped` |
| P18 | check `[i150] P18 backtick-region substitution trigger fires` |
| P19 | check `[i150] P19 codex repro force-count trace F,F,T,T` |
| P20 | check `[i150] P20 close-tail fragment does not reopen; body line force-counts` |
| P21 | check `[i150] P21 block-tail backtick counts but never seeds (A30 direct pin)` |
| P22 | check `[i150] P22 corrected trigger-line one-liner force-counts line 1` |
| P23 | check `[i150] P23 ANSI-C state opens and honors escapes in scanners and stripper` |
| P24 | check `[i150] P24 triple-close backslash parity (odd inert, even closes)` |
| P25 | check `[i150] P25 heredoc terminator exactness (col-0; tabs-only for dash form)` |
| P26 | check `[i150] P26 heredoc queue closes in order` |
| P27 | check `[i150] P27 unrecognized heredoc forms sticky; here-strings excluded` |
| P28 | check `[i150] P28 missing file force-counts (subprocess)` |
| P29 | check `[i150] P29 nonnumeric line number force-counts (subprocess)` |
| P30 | check `[i150] P30 out-of-range line number force-counts (subprocess)` |
| P31 | check `[i150] P31 same-line escaped backtick not stripped by comment-strip` |
| P32 | check `[i150] P32 wrapper equals the scan projection` |
| P33 | check `[i150] P33 opener-line escaped triple stays open; body line force-counts` |

Self-tests (§6.3; anchor type `test`; each anchor is the issue-187
fixture's self-test emitting the exact `[i150-187]` label):

| Self-test | Anchor |
|---|---|
| S1 | outcome `[i150-187] clean live-shaped tree passes` |
| S2 | outcome `[i150-187] stale README.md fails` |
| S3 | outcome `[i150-187] stale ROADMAP.md fails` |
| S4 | outcome `[i150-187] stale active doc fails` |
| S5 | outcome `[i150-187] excluded historical categories stay clean` |
| S6 | outcome `[i150-187] rg and grep backends agree on stale input` |
| S7 | outcome `[i150-187] rg and grep backends agree on clean input` |
| S8 | outcome `[i150-187] rg-less PATH selects and executes the grep backend` |
| S9 | outcome `[i150-187] grep operational error fails closed with a backend diagnostic` |
| S10 | outcome `[i150-187] rg operational error fails closed with a backend diagnostic` |
| S11 | outcome `[i150-187] stale manifests root fails` |
| S12 | outcome `[i150-187] stale active v2 spec fails` |

Mutations (§6.4; anchor type `test`; each anchor is a section of
`review-board/i150-token/phase-c-mutation-evidence.md`):

| Mutation | Anchor |
|---|---|
| M-A | evidence section "M-A shell carried-state removal" |
| M-B | evidence section "M-B JS carried-state removal" |
| M-C | evidence section "M-C sticky-predicate disable" |
| M-D | evidence section "M-D one-sided single-quote divergence" |
| M-E | evidence section "M-E count-as-seed poisoning" |

## 12. Helper-divergence disclosure (v1.3+)

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---------------------------|-------------------------|-------------------|-------------|-----------|
| `find_code_region(content, lang, in_block)` | matched-line comment stripping (count) | projection-only wrapper over `_scan_code_regions`; count semantics byte-compatible EXCEPT the pinned shell sq/ANSI/escaped-backtick corrections | **Extend internally** (public signature unchanged; exceptions pinned A19/A25/A29, P14/P23/P31/P32) | single comment-boundary authority; the phantom class is closed by proven-seed consumption |
| `detect_open_triple(content, open_delim)` | full-line seeding; parity-blind toggling | seed from `seed_region` AND parity-aware close candidates while a triple is open on the same line | **Extend semantics + call-site input** (signature unchanged; the shipped parity-blind close is a pinned dangerous-direction defect) | A12/A20/A31/A33, P10/P20/P24/P33 |
| `detect_heredoc_open(content)` | single-terminator detection, whitespace-stripped close, `\'` escape | REPLACED by `_scan_heredoc_openers` queue + ambiguity fallback + literal-sq context; exact col-0 / tabs-only terminator match at close | **Diverge (new helper; old name retired at its call sites)** | the shipped close rule accepts a leading-space fake terminator (A26), truncates queues (A32), and cannot express ambiguity (P25–P27); no backtick context consumed (truthful boundary) |
| shipped issue-187 `rg` invocation | hard-coded `rg -n` | backend-neutral `scan` | **Diverge (rewrite within the same fixture)** | the hard dependency IS the defect (W3); pattern + exit contract preserved |

## A.5 Self-review

| Item | Result | Evidence |
|---|---|---|
| No TBD/placeholder content | yes | direct-run: full-text pass |
| Implementable without follow-up questions | yes | §4.1 names every constant, predicate, signature, trigger token, queue rule, and region; §6 pins exact counts (33/33/12) and 5 mutations |
| Both diagrams present, components match prose, error paths shown | yes | §10.1 carries both fixture components, the mutation/validation flow with the sha256 restore step, distinctly labeled `[ext:*]` host dependencies (git, python3, node authoring-time, bash, filesystem, grep, optional rg, shasum), and every error-to-count path; §10.2 carries the AMBIGUOUS_OPEN sink with `_sticky_trigger`, the trigger-line rule, the heredoc queue, ANSI state, and parity closers |
| Every open question has a recommendation | yes | §5 — Q1–Q13 resolved; no new questions opened |
| Every referenced path exists (or is CREATE) | yes | direct-run: §3.1 paths verified at `8e3b9e64`; every §6.1 multi-line shape host-parser verified; A24/A31/A32/A33 additionally reproduced at the shipped entry point (rc=1) before freezing |
| Honest risk rating defensible under adversarial review | yes | §8 discloses the overcount trade-offs (R3) with pins; no knowing dangerous residual remains; the target tree carries no stale board-prep artifact (§0 item 8, §3) |
