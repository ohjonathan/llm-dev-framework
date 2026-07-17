## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

An earlier dispatch of a sibling deliverable FAILED because two narration lines ("I will …")
preceded an otherwise-valid document; shape validation reads the first bytes and the artifact was
discarded. **There is no preamble stripping and no same-round retry.** Emit no preamble, plan,
narration, commentary, or code fence around your document. Your entire response is one
verdict-shaped Markdown document: YAML frontmatter, then a single H1 title line, then the required
sections. Your artifact's frontmatter must declare `status: completed` — that key is shape-gated;
if you judge the evidence insufficient, the verdict word (not the status field) carries it.

You are the Gemini alignment reviewer for `i150-token` at phase B.1, **round 3** — one fresh whole
coordinated strict three-seat design board, routed through AGY, under explicit post-halt
maintainer authority (round 3 is the absolute ceiling round). Round 1 is preserved failed
evidence. Round 2 was dispatched after green preflights and destroyed by an orchestrator
process-lifetime failure with ZERO seats completed (0/3 countable; adjudicated in packet 4). No
earlier-round seat verdict, finding, or substantive review evidence counts or carries over;
preserved lifecycle records are chronology only. Round 3 runs under explicit post-halt maintainer
authority and is the ABSOLUTE CEILING round. Four later contract revisions were each
pre-dispatch-falsified with no round-2 seat run; you review **v1.5** fresh. Your lens is compliance:
does the contract match the frozen charter, with every deviation cited and every limit honest?

## Review inputs — SELF-CONTAINED COMMIT-BOUND STATIC PACKET

You need no tools, no shell, no git, and no repository access, and you must not attempt any. This
prompt embeds, between unambiguous BEGIN/END markers below, the COMPLETE and EXACT bytes of five documents. Packets 1-3 are the design target inputs
as they exist at the frozen target commit
`6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1` (each marker line states the repository path and that
path's git blob identifier at the target — an operational binding, not a review conclusion):

1. the Phase-A contract, spec v1.5 (packet 1 of 5);
2. the frozen kickoff charter (packet 2 of 5);
3. the recalibrated deliverable manifest (packet 3 of 5).

Packets 4-5 are post-freeze lifecycle context from later immutable commits: the round-2
orchestrator-kill adjudication (packet 4 of 5) and the tracker carrying the explicit round-3
authority and ceiling (packet 5 of 5). They make the temporal scope evidence-backed and
self-contained; they are lifecycle context, not design bytes under review.

All five embedded sections ARE your review evidence. Packets 1-3 are the design evidence;
packets 4-5 are post-freeze lifecycle context. Every section is reproduced verbatim — nothing in them has
been summarized, paraphrased, or annotated by the orchestrator, and no orchestrator sentence
outside the markers is evidence about their content. Inspect the embedded bytes directly and use
`static-inspection` evidence only. In your frontmatter, `reference_documents_consulted` may list a
path ONLY if you actually inspected that path's complete embedded section. **If any embedded
section appears unreadable, truncated (a missing END marker), or internally inconsistent, do NOT
approve: emit your completed verdict artifact with the bare verdict word `Request changes` or
`Reject`, state the exact evidence limitation in the body, and list only what you actually
inspected.**

## Temporal scope of target assertions (operational rule)

The design contract temporal statements, including that no round-2 seat had run and that only a
subsequently generated round-2 packet could dispatch, are judged AS OF the frozen target commit,
where they were true snapshot facts. The later round-2 launch and orchestrator kill with 0/3
countable seats and the new round-3 authority are POST-TARGET lifecycle context in packets 4-5.
They do not retroactively falsify, contradict, or alter the target design bytes and must not be
treated as internal inconsistency of the contract under review. Judge design correctness against
the target snapshot and lifecycle chronology against the later immutable records.

## Redaction rules (body only)

These prohibitions apply to the artifact BODY OUTSIDE the required YAML frontmatter block; the
required frontmatter is mandatory and must be emitted exactly.

- In the body, never begin a line, bullet, or table cell with a word followed by a colon and a
  value; write sentences.
- Do not emit absolute filesystem paths, environment values, or full hash values in the body.
- Never write the digit nine immediately before "field" or "fields" — use `<N>-field` /
  `<N> fields`.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i150-token/B.1-gemini-alignment.r3.md`.

## Alignment questions (derive every answer from the embedded bytes)

1. Does spec v1.5 stay strictly inside the kickoff charter — the four governed implementation
   paths, the read-only verifier surfaces untouched, no parser/AST dependency, no historical
   rewrites — with nothing the charter requires missing?
2. Are the tokenizer contract's ambiguity, seeding, alignment, triple-parity, heredoc, and
   unavailable-state rules each realized as fail-toward-firing (counting) mechanisms, with the
   contract's own declared watch item never contradicted by any stated residual?
3. Is the issue-187 sweep contract faithful to the charter: portable backend selection, one
   identical path set, a deterministic active-doc inventory whose exclusions are truthful
   immutable history, a preserved three-way exit contract, and honest conditional self-test
   semantics?
4. Are the contract's counts and tables internally consistent everywhere they appear in the
   embedded documents (revision record, scope, test tables, enumeration rows, diagram labels,
   manifest assertions and guards), with no superseded total or superseded revision presented as
   current?
5. Are lifecycle-truth statements internally consistent within their temporal scopes: the spec
   revision record as of the frozen target in packets 1-3, and the later round-2 kill plus round-3
   authority in packets 4-5? Expected post-target chronology is not an internal contradiction of
   the target design bytes.
6. Does anything in the embedded documents conflict with the recorded authority holds (no
   dispatch before audit; no retry/substitution/fallback; held terminal phases) or with the
   author-exclusion rule (the author family absent from every counted seat; same-family
   consolidations pre-declared)?

## Required frontmatter

---
id: i150-token-B.1-gemini-alignment-r3
deliverable_id: i150-token
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: []   # list ONLY the embedded documents you actually inspected
status: completed
---

# B.1 Gemini Alignment Review (Round 3)

Use exactly these sections, in order (Template 04 fixed scaffolding, plus the slice's watch-item
section):

## 1. Architecture compliance
Constraint violations against the kickoff charter's governed-surface and read-only rules, citing
the exact embedded locations.

## 2. Diagram-architecture cross-reference
Do the spec's diagrams match its prose and the charter's boundaries? Mismatches are blocking.

## 3. Roadmap alignment
Does the contract implement what issues #150/#207 and the kickoff planned — nothing more, nothing
less?

## 4. Constraint verification
A table with columns for the constraint, its source, whether it is verified, and the evidence,
covering each charter constraint you checked against the embedded bytes.

## 5. Backward compatibility
Interface, exit-code, registration, and legacy-mode preservation claims — flagged if any breakage
is unacknowledged.

## 6. Consistency check
Conflicts with prior decisions or records visible in the embedded documents, including the
revision-chain and count-consistency questions above.

## 7. Deviation report
A table with columns for each divergence, whether authority is cited, the authority source, and
severity. A deviation with cited authority is should-fix; without authority it is blocking.

## 8. Issues found
Three severity subsections, each a table with columns for the finding id, description, authority
violated, artifact location, evidence label, and suggested action:
### Blocking
### Should-fix
### Minor

## Watch-item re-attestation
Locate the `watch_item` value inside the embedded manifest bytes yourself, quote it verbatim, and
adjudicate it against everything you reviewed — this prompt deliberately does not state its
content. Then give one table row `| gemini Alignment | CLEAN or BREACHED | <invariants breached,
or none> |`.

## Verdict
The first nonblank line under this heading must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur` — no punctuation or commentary on that line; reasoning on later lines.

## Notes
Anything that does not fit above (may be empty).

----- BEGIN EMBEDDED PACKET 1/5 | repository path docs/specs/i150-token-spec.md | git blob at target bd54367eef3d1c9eb36173a202bb07c22358eb7d -----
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
----- END EMBEDDED PACKET 1/5 | repository path docs/specs/i150-token-spec.md -----

----- BEGIN EMBEDDED PACKET 2/5 | repository path docs/v2/handoffs/2026-07-14_i150-token-kickoff.md | git blob at target 01ac73ae29628d0c8ad9279e60f32a3f84af24a9 -----
# I150 Tokenizer and Issue-187 Fixture Portability — Kickoff

You are one fresh Claude-family implementation-orchestrator session. Own the
i150-token slice end to end, from Phase 0 through Phase E, in the dedicated
worktree named below. Activate Ontos first. Do not resume, modify, dispatch,
push, or merge the terminal i205, gem-retire, i127, i198-readj,
i198-remediation, or grandfather worktrees. Do not start any Move 4, 5, or 6
slice.

This is the sole active slice under the maintainer's strict-sequential ruling.
The author family is Claude. Every counted B.1, D.2, or D.5 seat therefore
excludes Claude and requires exactly Codex/GPT through the OpenAI Codex CLI,
Gemini through AGY, and attested GLM through OpenCode/NeuralWatt. Do not count
the implementation session as a reviewer or verifier.

The linked worktree does not initially contain the root checkout's untracked
Ontos configuration/context files. Before reading project context, stay in the
dedicated worktree and run:

~~~bash
test -f .ontos.toml || cp /Users/jonathanoh/Developer/workspaces/llm-dev-framework/.ontos.toml .ontos.toml
test -f AGENTS.md || cp /Users/jonathanoh/Developer/workspaces/llm-dev-framework/AGENTS.md AGENTS.md
ontos activate || python3 -m ontos activate
ontos map --sync-agents || python3 -m ontos map --sync-agents
~~~

If activation reports usable_with_warnings, continue and directly read every
task-critical document. Treat copied/generated .ontos.toml, AGENTS.md, and
Ontos_Context_Map.md as local session infrastructure; do not stage them.

The controlling authority is the Post-v2.0.2 backlog-close plan, the
maintainer's 2026-07-12 strict-sequential ruling, the maintainer's 2026-07-14
authorization to mark grandfather maintainer-deferred and advance
sequentially, and shared-control commit
806efef5604856bf5570a0cb7d71c0cebb04a3f3. Because this slice starts from
origin/main, read the authoritative tracker directly from the shared control
checkout:

/Users/jonathanoh/Developer/workspaces/llm-dev-framework/docs/trackers/post-v2.0.1-sequencing-roadmap.md

That tracker records grandfather as maintainer_deferred and names i150-token
as the only next slice. No second slice, design lane, or review board may
overlap this one.

After activation, read these inputs in order:

1. AGENTS.md, Ontos_Context_Map.md, and this kickoff.
2. The authoritative shared-control tracker above, especially the
   strict-sequential ruling, the #150 and #207 rows, and the Move-3 execution
   ledger.
3. docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md.
4. GitHub issues #150 and #207.
5. The shipped tokenizer and its existing fixtures:
   scripts/grep-code-only.sh, scripts/_lib/strip_comments.py,
   examples/grep-code-only-comment-aware-fixture.sh, and
   examples/strip-comments-invariant-fixture.py.
6. The issue-187 regression fixture and its existing ordered registration:
   examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh
   and the EH-15-A table in scripts/verify-all.sh.
7. The parts-only comparison at exact read-only WIP ref
   414d85dcefd3d3fcdc369d2698b068b71d68b8a7.
8. docs/review-board-archival-policy.md and templates 00, 02, 03, 04, 05,
   06, 07, 08, 12, 13, 14, and 15.

The WIP branch is a parts bin, not an integration base. Inspect only the
three #150 path diffs named below and manually re-derive the needed behavior.
Never merge or rebase the WIP branch, never cherry-pick its commits wholesale,
and never import its unrelated Move-4/5/6 work.

The Meta Orchestrator lints this handoff with:

~~~bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-14_i150-token-kickoff.md
~~~

## Worktree Isolation

Shared/root checkout:
`/Users/jonathanoh/Developer/workspaces/llm-dev-framework` — meta/control-plane
only. Do not implement, dispatch a board, rebase, push, or run lifecycle
verification there. Preserve its unrelated modified and untracked files.

Dedicated slice worktree:
`/Users/jonathanoh/Developer/workspaces/wt-i150-token` on branch
`codex/i150-token`. The branch is created from exact `origin/main`
`5bdace4daf36ddb510cca20c65209dafc80f41fd`; the route message supplies the
exact kickoff-only branch commit. The exact changed-path base is
`5bdace4daf36ddb510cca20c65209dafc80f41fd`.

If the worktree is missing and the branch does not yet exist, run from the
shared/root checkout only:

~~~bash
slice_worktree=/Users/jonathanoh/Developer/workspaces/wt-i150-token
slice_branch=codex/i150-token
slice_base=5bdace4daf36ddb510cca20c65209dafc80f41fd
git worktree add "$slice_worktree" -b "$slice_branch" "$slice_base"
~~~

If the branch exists but the worktree is missing, attach that exact branch
with `git worktree add`; never repurpose another slice worktree. Do not run
`git checkout` or `git switch` in the shared/root checkout. Those
operations are forbidden there.

Before any long-running board dispatch, provider-limited fallback, rebase,
push, or lifecycle verification, run `git status --short --branch` in the
dedicated worktree, then execute the full checkpoint:

~~~bash
git status --short --branch
test "$(git branch --show-current)" = "codex/i150-to""ken"
git merge-base --is-ancestor origin/main HEAD
~~~

Confirm the expected branch and HEAD before proceeding. Before push, fetch and
repeat the ancestry/status checks. If origin/main advances after a review
target is frozen, do not rebase or merge blindly: first determine whether a
governed blob changed. Any governed-surface drift invalidates target-bound
concurrence. Never force-push without new explicit authority. Lock files are
secondary coordination aids; the dedicated worktree is the concurrency
boundary.

## 1. Deliverable id

deliverable_id: i150-token

Create manifests/i150-token.yaml with manifest_version: "2.1.0". Record
Claude as the deliverable author family and implementation-orchestrator
family. Record Codex/GPT, Gemini through AGY, and attested GLM as the only
counted non-author families.

## 2. User goal

Close the two remaining verifier-correctness gaps without weakening any
existing gate. First, make the code-only tokenizer retain a real gate hit
inside a multiline shell string or JavaScript/TypeScript template literal.
Second, make the issue-187 stale-field-count regression portable when ripgrep
is absent and expand it to README, ROADMAP, and active documentation while
excluding immutable historical/evidence records. Preserve the absolute
fail-toward-firing invariant, legacy behavior, existing registrations, and
all historical bytes. Complete the full strict-P3 verifier lifecycle and
return a draft PR with exact machine status so the maintainer can decide the
merge and later closure of #150 and #207.

## Phase 0 fresh-scope charter

### Baseline defect witnesses

Before editing, create deterministic temporary inputs and preserve first-hand
baseline results in the Phase-A spec or slice tracker:

1. A shell file whose quoted string opens on one physical line and whose next
   line begins with # followed by the gate token. Current main incorrectly
   treats that body line as a shell comment and drops the real string/code
   hit.
2. A JavaScript file whose template literal opens on one physical line and
   whose next line begins with // followed by the gate token. Current main
   incorrectly treats that body line as a JavaScript comment and drops the
   real string/code hit.
3. The issue-187 fixture with ripgrep hidden from PATH. Current main must
   demonstrate the unguarded rg dependency rather than silently treating the
   environment as clean.
4. A temporary active-doc surface containing stale 9-field wording in
   README.md, ROADMAP.md, and an active doc. Current main's narrow root list
   misses at least the omitted surfaces.

Do not cite only the issue body or the WIP diff. Execute the shipped production
entry points and record commands, exits, and salient output. Keep temporary
baseline data outside the committed tree.

### #150 tokenizer correction

The public entry point remains scripts/grep-code-only.sh --code-only (alias
--strip-comments). It runs git grep with POSIX ERE, then sends matched
path:line:content rows to scripts/_lib/strip_comments.py. The defect is that
find_code_region initializes quote state for every physical line while
precompute_line_states currently carries only Python triple-string, shell
heredoc, and C/SQL block-comment state.

Re-derive the narrow stateful correction from the three permitted WIP paths:

- scripts/_lib/strip_comments.py
- examples/grep-code-only-comment-aware-fixture.sh
- examples/strip-comments-invariant-fixture.py

Required behavior:

- Bash/sh/zsh/ksh carry single-quote, double-quote, and backtick state across
  physical lines.
- JS/MJS/CJS/TS/TSX/JSX carry backtick template-literal state across physical
  lines.
- YAML/YML/TOML/CFG/INI/CONF retain their present boundary-aware hash-comment
  behavior but do not inherit shell heredoc or multiline-quote semantics.
- A matched line which starts inside one of the authorized open string
  regions is string/code and must count.
- Quote state is opened only from a proven code region. Quote-like text inside
  an ordinary comment must not seed state for later lines.
- Escaped delimiters in double-quoted shell strings and backtick regions do
  not close state; shell single-quote behavior remains literal.
- Closing state restores ordinary comment recognition on later lines.
- Existing Python triple strings, shell heredocs, C/SQL block comments,
  parameter expansion, shebang, inline-string, POSIX-ERE parity, file-read
  fallback, exit-code, and legacy non-code-only behavior remain green.

This is conservative gate tokenization, not a complete shell or JavaScript
parser. When grammar is ambiguous, count the row. Do not claim complete
nested-template or interpolation parsing. If the re-derived implementation
changes how existing triple-string or heredoc openers are detected, add a
deterministic regression for that exact boundary; otherwise preserve the
existing behavior byte-for-behavior.

Mandatory non-vacuous end-to-end cases:

- multiline shell string body containing # TOKEN counts and emits the line;
- a real # TOKEN comment after the shell string closes does not count;
- multiline JS template body containing // TOKEN counts and emits the line;
- a real // TOKEN comment after the template closes does not count;
- quote-like text inside a real comment cannot cause a later comment to count;
- escaped delimiters preserve then close state deterministically; and
- mutation removal of the new carried shell state and the new carried
  template state independently makes the corresponding positive fail.

The direct-import invariant fixture must bind representative language routing:
shell enables its three delimiters, JS/TS enables template backticks only, and
YAML-like files retain hash comments without shell state.

### #207 portable active-doc sweep

Modify only:

examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh

Preserve its stale wording pattern family and three-way exit contract:
search match means fixture failure, search no-match means clean success, and
an operational search error propagates as failure.

Required behavior:

- Select rg when command -v rg succeeds; otherwise select a recursive,
  line-numbered extended-regex grep path.
- Both backends evaluate the same pattern and the exact same path set.
- Scan the existing live roots plus README.md, ROADMAP.md, and a deterministic
  active-doc set.
- Active docs must include current specs and current live trackers. Historical
  handoffs, closure reports, logs, reviews, retros, archived migration
  trackers, and review-board/evidence trees are excluded. CHANGELOG.md remains
  outside this sweep because its matching text is historical release
  doctrine.
- Do not fix this by rewriting truthful historical 9-field records.
- Do not let a missing path or backend error masquerade as a clean scan.

At the routed base, a naive all-docs sweep is invalid because historically
accurate matches remain in May handoffs, Wave closure reports, a Wave-0
registration record, and an old migration tracker. Use one explicit,
reviewable active-doc inventory or equally deterministic include/exclude
rules. The spec and fixture comments must state that boundary truthfully.

Keep the existing single EH-15-A shell registration in scripts/verify-all.sh.
Make the existing fixture execute deterministic self-tests before its live
tree scan so no second shared registration is needed. The self-tests must
prove:

- clean live surfaces pass;
- stale wording in README.md, ROADMAP.md, and one active doc each fails;
- the same wording in every excluded historical/evidence category does not
  fail;
- forced rg and forced grep modes agree on matching and clean inputs;
- an environment without rg actually executes the grep path; and
- an operational grep error greater than 1 fails closed with a backend-specific
  diagnostic.

Test seams may be local to this fixture and must not create an ambient bypass
for the normal live-tree invocation.

### Exact governed implementation surface

- scripts/_lib/strip_comments.py
- examples/grep-code-only-comment-aware-fixture.sh
- examples/strip-comments-invariant-fixture.py
- examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh

Read-only regression and registration surfaces:

- scripts/grep-code-only.sh
- scripts/verify-grep-gates.sh
- scripts/verify-all.sh
- scripts/verify-fix-summary-regressions.sh

No scripts/verify-all.sh edit is authorized: all four governed paths already
run through existing sequential registrations. If a concrete registration
defect is reproduced, stop as scope-violation and present it to Meta rather
than editing the shared verifier.

### Exact lifecycle write surface

- docs/v2/handoffs/2026-07-14_i150-token-kickoff.md, frozen Meta input
- manifests/i150-token.yaml
- docs/specs/i150-token-spec.md
- docs/trackers/i150-token.md
- docs/reviews/i150-token-*.md
- docs/retros/i150-token-retro.md
- docs/logs/2026-07-14_i150-token.md
- review-board/i150-token/**
- review-board/.prompts/i150-token-*
- review-board/.raw/i150-token-*
- review-board/.route-attestation/i150-token-*

The manifest allowlist must cover only those lifecycle paths and the exact
governed implementation surface. Nonempty scope.allowed_path_patterns and
scope.cleanliness are mandatory.

### Explicit exclusions

Do not change scripts/grep-code-only.sh's interface, git-grep scope, ERE
engine, exit semantics, or legacy mode. Do not weaken the absolute rule that
ambiguity counts. Do not add an AST/parser dependency or unrelated language
grammar. Do not change schemas, runtime/provider behavior, receipt formats,
route redaction, lifecycle verification, strict_p3_core, provider
equivalence, or historical evidence. Do not import any WIP artifact-library,
permission, timeout, raw-SQLite, route-state, telemetry, receipt, or other
backlog work.

Do not edit ROADMAP.md, README.md, CHANGELOG.md, the global sequencing
tracker, release metadata, issue state, or PR state from the slice session.
Those are scan inputs or Meta-owned control-plane surfaces, not implementation
outputs.

## Phase order and evidence discipline

Execute the complete lifecycle in order:

1. Phase 0: create and commit the 2.1.0 manifest and slice tracker.
2. Phase A: reproduce both defects, write and commit the exact
   spec/acceptance contract, define the active-doc inventory, and freeze the
   target and governed blobs.
3. B.1: run read-only readiness preflights for all three counted providers,
   then one fresh coordinated three-family design wave. Verify it
   mechanically, commit every wrapper-owned evidence file promptly, and
   produce canonical B.3.
4. Phase C: only after B.1 permits implementation, manually re-derive the
   authorized tokenizer correction and implement #207. Run focused fixtures
   and mutation checks, then commit.
5. D.2: run one fresh coordinated three-family code wave against the committed
   Phase-C target. Commit evidence and produce canonical D.3. For preserved
   blockers, execute D.4, write the Template-14 fix summary with Regression
   Coverage, and rerun the required fresh scope.
6. D.5: run one fresh coordinated three-family verifier wave against the
   final frozen target and commit evidence.
7. Run post-board falsification after board concurrence and before D.6;
   adjudicate every reproduced blocker and return through D.4 plus required
   fresh review if any blocker is live.
8. Run strict D.6 only after all counted seats, receipts, targeted checks,
   mutations, full verification, and falsification are green. Then write
   Phase E retro, tracker closeout, and Ontos session log.
9. Push the branch and open or update one draft PR, then return it to Meta for
   adjudication. Do not merge or close #150/#207.

Do not dispatch a partial wave after a failed readiness preflight. Do not
stitch seats across targets, phases, dates, or batches. Do not substitute an
advisory family. A provider-only failure does not authorize a same-round
retry; preserve it and return to Meta for a maintainer ruling. Finding-driven
reruns after committed D.4 changes follow the framework's normal whole-scope
rules.

Because the implementation-orchestrator is Claude, any same-family Claude
B.3 or D.3 artifact must declare self_review: true, and the manifest must
carry the matching phase-specific self_review_caveats entry before dispatch.
F34 failure is mechanical failure; never patch or restamp a captured artifact.

## 3. Exact artifact list through Phase E

- Phase 0: manifests/i150-token.yaml and docs/trackers/i150-token.md.
- Phase A: docs/specs/i150-token-spec.md with direct baseline witnesses,
  exact active-doc inventory, conservative tokenizer contract, scope lock,
  fixture/mutation matrix, and frozen target/blob hashes.
- B.1: fresh target-bound Codex/GPT peer, Gemini/AGY alignment, and attested
  GLM adversarial verdicts; their prompts, intents, results, raw captures,
  receipts, S6a sidecars, and canonical B.3.
- Phase C: the four governed implementation paths and focused/mutation
  evidence.
- D.2: fresh three-family code verdicts against the committed Phase-C target.
- D.3/D.4: canonical consolidation, reproduced-finding adjudication,
  conditional fixes, and Template-14 fix summary with Regression Coverage.
- D.5: fresh three-family verifier reports against the final frozen target.
- Post-board falsification: one fresh manifest-2.1.0 request and orchestrator
  adjudication after board concurrence and before D.6.
- D.6: docs/reviews/i150-token-final-approval.md with strict-P3 gate evidence
  only after every real blocker is closed.
- Phase E: docs/retros/i150-token-retro.md,
  docs/logs/2026-07-14_i150-token.md, Ontos archive, and terminal slice
  tracker row. Meta separately owns the shared tracker, ROADMAP, CHANGELOG,
  merge, and issue reconciliation.

Commit every wrapper-produced prompt, intent, result, artifact, receipt, raw
capture, and route-attestation sidecar promptly before a later phase. Failed
rows are evidence and are never deleted or overwritten.

## 4. Strict-provider path

This is the only currently authorized certifying path. Use one fresh
coordinated wave per phase and frozen target. The counted roster is exactly:

- Codex/GPT through the OpenAI Codex CLI;
- Gemini through AGY; and
- GLM through OpenCode/NeuralWatt, literal model glm-5.2, trust tier
  attested-third-party, route-attestation profile S6a.

Claude is the author family and cannot count. Qwen and any other family are
advisory only. No family, provider, target, phase, or round stitching.

For every dispatch:

- dispatch --lens must equal intent.role;
- run with --adopter-root "$PWD" from the dedicated worktree;
- freeze the exact target commit before creating prompts;
- use bounded target-bound direct checks and require truthful artifacts;
- keep fallback_models empty unless a later maintainer ruling says otherwise;
- run family verification with --require-complete and the manifest; and
- preserve wrapper-owned raw files and receipts exactly.

Every counted dispatch command must also pass:

~~~text
--append-receipt review-board/i150-token/lifecycle-receipts.yaml
--phase B.1|D.2|D.5
--template-id <the role's canonical template id>
--template-version <that template's canonical version>
~~~

Do not hand-author a result or receipt. The wrapper owns every append and
supersession field. Validate each intent before transmission and each
result/receipt immediately after capture.

For GLM, the dispatch command must include the exact flags
`--family glm --model glm-5.2 --expected-cli opencode`. Its intent row must
contain all of these exact fields:

~~~yaml
family: glm
expected_cli: opencode
expected_model: glm-5.2
advisory_only: false
evidence_trust_tier: attested-third-party
route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1
~~~

Before transmission, use the production
scripts/_lib/route_redaction.py `scan_text_for_secrets` function to scan both
the exact GLM dispatch/board ID and the full prompt bytes. Any finding is a
hard stop. Then use the wrapper's fresh per-dispatch XDG data/state homes,
literal glm-5.2, the global mutex /tmp/llm-dev-glm-dispatch.lock, and the
same-capture S6a attestation sidecar. Do not reuse an ambient OpenCode process
or a stale sidecar. A mutex, readiness, attestation, capture, redaction, or
provider failure makes the seat incomplete.

After D.5 concurrence, generate and complete the post-board falsification
artifacts before D.6:

~~~bash
scripts/llm-dev falsification request post-board --manifest manifests/i150-token.yaml --out review-board/i150-token/post-board-falsification-request.md
scripts/llm-dev falsification adjudication --manifest manifests/i150-token.yaml --stage post_board --out review-board/i150-token/post-board-falsification-adjudication.md
bash scripts/verify-falsification-loop.sh --manifest manifests/i150-token.yaml --stage post_board
~~~

Run one fresh non-author falsifier against the request as advisory,
non-receipted evidence; reproduce each claimed blocker first-hand before
finalizing the adjudication. Any live blocker returns through D.4 and the
required fresh affected board. The D.6 table must include the row
`Advisory falsification blockers resolved` with evidence class
`command-exit-0`, bound to the exact verify-falsification-loop command above.

Strict success requires three mechanically complete, countable non-author
families at B.1, D.2, and D.5; canonical consolidations; no live blocker;
green post-board falsification; and strict D.6. The only success string is:

strict_p3_review_complete

## 5. Provider-limited fallback path

Provider-limited fallback is not authorized by this kickoff. If a counted
family is unavailable or a wave is incomplete, preserve the failure and stop
for a fresh maintainer ruling. Do not silently reduce the roster, substitute
a provider, or claim strict completion.

Only if the maintainer later supplies explicit slice-specific fallback
authority may the lifecycle operator follow the framework's provider-limited
path and emit its canonical terminal string:

provider_limited_fallback_complete

That status never equals strict-P3, never authorizes D.6 strict certification,
and never authorizes issue closure. Until such a ruling exists, an incomplete
provider wave is a halt, not fallback completion.

## 6. Stop-only path

Stop, preserve evidence, and return to Meta when any of these occurs:

- a required work prerequisite is missing or cannot be proven;
- a required provider readiness preflight fails before a wave;
- a dispatched row is missing, failed, mechanically invalid, untruthful,
  wrong-target, wrong-role, wrong-family, or non-countable;
- the GLM mutex, fresh-XDG, literal-model, capture, or S6a binding fails;
- a scope change outside the four governed implementation paths is required;
- the WIP would need to be merged/rebased/cherry-picked wholesale;
- a historical/evidence document would need rewriting to make #207 green;
- a mutation fails to prove either new production boundary;
- a B.1, D.2, D.5, falsification, strict-P3, or full-verification blocker
  remains; or
- origin/main changes a governed blob after target freeze.

CLI unavailability is not permission to fabricate evidence or self-approve.
Do not delete a failed row, repair model-authored bytes, restamp a receipt, or
start another slice. Return the exact failing machine status and request a
maintainer decision.

## 7. Validation commands

Run focused checks after the implementation and after every D.4 change:

~~~bash
bash examples/grep-code-only-comment-aware-fixture.sh
python3 examples/strip-comments-invariant-fixture.py
bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh
bash scripts/verify-grep-gates.sh
bash scripts/verify-fix-summary-regressions.sh --manifest manifests/i150-token.yaml
python3 -m py_compile scripts/_lib/strip_comments.py
git diff --check
bash scripts/verify-all.sh
scripts/llm-dev strict-p3-commands manifests/i150-token.yaml
~~~

Execute the emitted strict-p3-commands block as well; merely printing it is
not validation. Verify each phase with the manifest-aware family-dispatch
checker using --require-complete. Run strict D.6 only at the proper point:

~~~bash
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/i150-token.yaml docs/reviews/i150-token-final-approval.md
~~~

Before handback also run:

~~~bash
git status --short --branch
git diff --check
git diff --name-status 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD
~~~

The tree must contain no untracked lifecycle evidence other than explicitly
ignored local Ontos infrastructure. A normal opt-in live probe skip is not a
failure; every non-opt-in verifier must pass.

## 8. Commit / tag / push / merge / issue-closure policy

Release-action split:

| Action | Authority |
|---|---|
| Commit bounded Phase 0-E artifacts and evidence on codex/i150-token | Session-authorized; commit implementation and each board wave promptly |
| Push that branch and open or update one draft PR | Session-authorized by the standing cycle plan after fetch, ancestry, and cleanliness checks |
| Mark the PR ready or merge | Maintainer-deferred; requires the exact recorded merge authorization |
| Close #150, #207, or any other issue | Maintainer-deferred; propose closure only after strict success and merge adjudication |
| Create or push a tag, or publish a release | Maintainer-deferred and forbidden now |
| Force-push, rewrite evidence, or edit another slice/worktree | Forbidden without new explicit authority |

No merge, issue closure, tag, or release is authorized by this kickoff.

## 9. Final response status language

Report the exact branch HEAD, changed-path base, frozen review target, focused
fixture and mutation exits, family-board mechanical counts, falsification
result, full verify-all result, strict D.6 result, draft PR URL, and lifecycle
phase table.

On strict success, emit exactly:

strict_p3_review_complete

If any required provider seat, mechanical board check, fixture, mutation,
falsification gate, or D.6 gate fails, do not paraphrase success. Emit the
exact failing machine status plus:

i150-token: halted; strict P3 not certified; #150 and #207 remain open; maintainer decision required

Never emit provider_limited_fallback_complete without fresh explicit
maintainer authority.

## 10. Lifecycle ownership / role split

The Meta Orchestrator remains control-plane unless this kickoff explicitly
delegates a named execution role.

The implementation-orchestrator owns the slice lifecycle end-to-end within
the delegated worktree and authority below.

- Meta Orchestrator: owns this kickoff, strict-sequential routing,
  freeze/merge gates, global tracker/ROADMAP/CHANGELOG reconciliation,
  maintainer decisions, and final PR adjudication. It does not implement the
  slice in the shared/root checkout.
- Lifecycle dispatcher/operator and implementation-orchestrator: this one
  fresh Claude-family session owns Phase 0/A, provider preflights, external
  board dispatch, evidence/receipt collection, Phase C, finding fixes,
  required redispatch, post-board falsification, D.6 execution, Phase E,
  branch push, and draft PR.
- Implementation author / fix-author: Claude writes only the bounded
  tokenizer and fixture corrections plus any in-scope D.4 fixes.
- External review / verifier / final-approval seats: fresh Codex/GPT, Gemini
  through AGY, and attested GLM occupy B.1, D.2, and D.5. D.6 is mechanical
  and runs only after their receipts and post-board falsification are green;
  no model self-certifies it.
- Own-family guard: the implementation-orchestrator must not count its own
  family in any review/verifier seat. Claude is absent from every counted
  B.1/D.2/D.5 seat. Reviewer/author overlap is a hard failure. Codex and GPT
  share provider openai and never count as two families/providers.

The implementation-orchestrator may run external board dispatches as
dispatcher, but must not count its own family as a review/verifier seat.

When the draft PR is ready or the slice halts, stop and return it to Meta. Do
not begin any later slice before the maintainer resolves this one.
----- END EMBEDDED PACKET 2/5 | repository path docs/v2/handoffs/2026-07-14_i150-token-kickoff.md -----

----- BEGIN EMBEDDED PACKET 3/5 | repository path manifests/i150-token.yaml | git blob at target ee6780ada90967d089f8633eaeeaea9ee5a37931 -----
manifest_version: "2.1.0"
id: i150-token
slug: i150-token
summary: "Carry multiline shell-string and JS/TS template-literal state across physical lines in the code-only tokenizer (issue #150) and make the issue-187 stale-field-count regression fixture portable (rg-or-grep) with a deterministic active-doc sweep covering README/ROADMAP/live trackers while excluding immutable historical records (issue #207)."
lifecycle_mode: "framework lifecycle"

# Route/authority context (Move 3, strict-sequential ruling 2026-07-12):
# - Kickoff (frozen Meta input): docs/v2/handoffs/2026-07-14_i150-token-kickoff.md
# - Original routed base: origin/main@5bdace4daf36ddb510cca20c65209dafc80f41fd
# - Effective changed-path base after the maintainer-directed 2026-07-16
#   re-anchor to current origin/main (PRs #225/#226 advanced control/design
#   docs only; kickoff blob and all governed implementation plus read-only
#   verifier/registration blobs verified byte-identical):
#   8e3b9e645a54039b1c4003f7b2925641d3ca8f0a
# - Author family and implementation-orchestrator family: claude
# - Counted non-author review families: codex (OpenAI Codex CLI),
#   gemini (through AGY), glm (attested third-party via OpenCode/NeuralWatt,
#   literal model glm-5.2, profile neuralwatt-opencode-glm-5-2-v1).
#   Qwen and every other family are advisory-only and never counted.

merge_authority:
  mode: recommendation_only

owners:
  - "Jonathan Oh"

scope:
  allowed_paths:
    # Exact governed implementation surface (kickoff Phase 0 charter).
    - scripts/_lib/strip_comments.py
    - examples/grep-code-only-comment-aware-fixture.sh
    - examples/strip-comments-invariant-fixture.py
    - examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh
    # Exact lifecycle write surface (kickoff).
    - manifests/i150-token.yaml
    - docs/specs/i150-token-spec.md
    - docs/trackers/i150-token.md
    - docs/retros/i150-token-retro.md
    - docs/logs/2026-07-14_i150-token.md
    - review-board/i150-token/
  allowed_path_patterns:
    - review-board/i150-token/**
    - docs/reviews/i150-token-*.md
    - review-board/.prompts/i150-token-*
    - review-board/.raw/i150-token-*
    - review-board/.route-attestation/i150-token-*
  forbidden_paths:
    # Read-only regression and registration surfaces (kickoff): no edit
    # is authorized; a reproduced registration defect is a scope-violation
    # halt for Meta, not a shared-verifier edit.
    - scripts/grep-code-only.sh
    - scripts/verify-grep-gates.sh
    - scripts/verify-all.sh
    - scripts/verify-fix-summary-regressions.sh
    # Frozen Meta input — mechanically forbidden (pre-dispatch audit item 14).
    - docs/v2/handoffs/2026-07-14_i150-token-kickoff.md
    # Explicit kickoff exclusions.
    - scripts/_lib/strict_p3_core.py
    - scripts/_lib/route_redaction.py
    - scripts/_lib/route_attestation.py
    - README.md
    - ROADMAP.md
    - CHANGELOG.md
    - docs/trackers/post-v2.0.1-sequencing-roadmap.md
    - .github/
  forbidden_symbols:
    # Kickoff: no AST/parser dependency in the conservative tokenizer.
    - "\\bast\\.parse\\("
    - "\\btree_sitter\\b"
  cleanliness:
    pathspecs:
      - scripts/_lib/strip_comments.py
      - examples/grep-code-only-comment-aware-fixture.sh
      - examples/strip-comments-invariant-fixture.py
      - examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh
      - manifests/i150-token.yaml
      - docs/specs/i150-token-spec.md
      - docs/trackers/i150-token.md
      - docs/retros/i150-token-retro.md
      - ":(glob)docs/logs/*i150-token*.md"
      - ":(glob)docs/reviews/i150-token-*.md"
      - review-board
    exclude_pathspecs:
      - review-board/.external/
  cardinality_assertions:
    - name: "tokenizer: i150 end-to-end fixture cases all pass (multiline shell/ANSI/heredoc/JS bodies count; next-line post-close comments drop; comment-seeded state cannot invert, reopen, or leak; ambiguity force-counts its trigger line and sticks through EOF for unsupported JS interpolation, embedded shell substitution/expansion, and unrecognized heredoc introducers; aligned shell single-quote, ANSI-C, and escaped-backtick semantics; python triple close-tail hardening and escaped-delimiter parity on both opener and carried lines; exact heredoc terminators and FIFO queues; count/seed split; YAML keeps hash comments without shell state)"
      command: "bash examples/grep-code-only-comment-aware-fixture.sh 2>&1 | grep -c 'PASS \\[i150\\]'"
      expect: "eq:33"
    - name: "tokenizer: comment-aware fixture fully green (legacy + i150 cases)"
      command: "bash examples/grep-code-only-comment-aware-fixture.sh"
      expect: "exit-0"
    - name: "tokenizer: direct-import invariant fixture green with i150 language-routing pins (shell three delimiters; JS/TS backtick only; YAML-like hash comments without shell state)"
      command: "python3 examples/strip-comments-invariant-fixture.py"
      expect: "exit-0"
    - name: "tokenizer: invariant fixture carries exactly the i150 routing/escape/seeding/sticky/alignment/heredoc/ANSI/opener-and-carried-parity/unavailable-state pins"
      command: "python3 examples/strip-comments-invariant-fixture.py 2>&1 | grep -c 'PASS \\[i150\\]'"
      expect: "eq:33"
    - name: "issue-187 fixture: deterministic self-tests pass and live sweep is clean"
      command: "bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh"
      expect: "exit-0"
    - name: "issue-187 fixture: every host emits exactly twelve self-test outcome lines (PASS, or truthful SKIP for the three rg-dependent tests on rg-less hosts): clean-pass, stale README/ROADMAP/live-tracker/manifests-root/active-v2-spec, excluded categories, rg/grep agreement x2, rg-less grep path, two operational-error fail-closed cases"
      command: "bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh 2>&1 | grep -cE '(PASS|SKIP) \\[i150-187\\]'"
      expect: "eq:12"
    - name: "issue-187 fixture: the rg-less grep-path self-test PASSES unconditionally on every host"
      command: "bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh 2>&1 | grep -c 'PASS \\[i150-187\\] rg-less PATH'"
      expect: "eq:1"
    - name: "tokenizer: strip_comments compiles"
      command: "python3 -m py_compile scripts/_lib/strip_comments.py"
      expect: "exit-0"
    - name: "i150-token scope gate against the effective changed-path base"
      command: "bash scripts/verify-changed-path-scope.sh --manifest manifests/i150-token.yaml --base 8e3b9e645a54039b1c4003f7b2925641d3ca8f0a"
      expect: "exit-0"

artifacts:
  spec: "docs/specs/i150-token-spec.md"
  family_verdict: "docs/reviews/i150-token-<phase>-<family>-<role>.md"
  canonical_verdict: "docs/reviews/i150-token-<phase>-canonical-verdict.md"
  fix_summary: "docs/reviews/i150-token-D.4-fix-summary.md"
  verification: "docs/reviews/i150-token-D.5-<family>-verifier.md"
  final_approval: "docs/reviews/i150-token-final-approval.md"
  retro: "docs/retros/i150-token-retro.md"

advisory_falsification:
  post_board:
    required: true
    request_path: "review-board/i150-token/post-board-falsification-request.md"
    adjudication_path: "review-board/i150-token/post-board-falsification-adjudication.md"

lifecycle_receipt_inventory_path: "review-board/i150-token/lifecycle-receipts.yaml"

authorship:
  deliverable_author_family: claude
  deliverable_author_families:
    - claude

model_assignments:
  - phase: "A"
    assignments:
      claude: spec-author
  - phase: "B.1"
    assignments:
      codex: peer
      gemini: alignment
      glm: adversarial
  - phase: "B.3"
    assignments:
      claude: meta-consolidator
  - phase: "C"
    assignments:
      claude: implementation-author
  - phase: "D.2"
    assignments:
      codex: adversarial
      gemini: peer
      glm: alignment
  - phase: "D.3"
    assignments:
      claude: meta-consolidator
  - phase: "D.4"
    assignments:
      claude: fix-author
  - phase: "D.5"
    assignments:
      codex: verifier
      gemini: verifier
      glm: verifier
  - phase: "D.6"
    assignments:
      claude: final-approval

cli_capability_matrix:
  claude:
    shell: true
    git: true
    test_runner: true
    doc_index: true
  codex:
    shell: true
    git: true
    test_runner: true
    doc_index: true
  gemini:
    shell: false
    git: false
    test_runner: false
    doc_index: true
    evidence_cap: static-inspection
  glm:
    shell: true
    git: true
    test_runner: true
    doc_index: true
    execution_clis:
      opencode: {}

smoke_checks:
  - phase: "C"
    checks:
      - name: "shell syntax of governed fixtures"
        command: "bash -n examples/grep-code-only-comment-aware-fixture.sh examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh"
        expect: "exit-0"
      - name: "strip_comments compiles"
        command: "python3 -m py_compile scripts/_lib/strip_comments.py"
        expect: "exit-0"
      - name: "comment-aware end-to-end fixture"
        command: "bash examples/grep-code-only-comment-aware-fixture.sh"
        expect: "exit-0"
      - name: "direct-import invariant fixture"
        command: "python3 examples/strip-comments-invariant-fixture.py"
        expect: "exit-0"
      - name: "issue-187 portable active-doc regression fixture"
        command: "bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh"
        expect: "exit-0"
  - phase: "D.6"
    checks:
      - name: "post-board falsification verifier"
        command: "bash scripts/verify-falsification-loop.sh --manifest manifests/i150-token.yaml --stage post_board"
        expect: "exit-0"

regression_guards:
  # Every guard binds each named label EXACTLY ONCE (v1.3; a duplicate
  # label or a missing member fails the guard — no aggregate alternation).
  - name: "Do not drop a matched line starting inside any open carried region: each of the four multiline body families counts exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] shell multi-line double-quote body # octokit is string content (counts)' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] shell multi-line single-quote body counts; backslash stays literal' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] shell multi-line backtick body # octokit counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] JS template literal body // octokit is string content (counts)' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not count an ordinary comment on the line after a closer: each next-line convenience drop holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] shell comment on the line after the double-quote closer is NOT counted' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] shell comment on the line after the single-quote closer is NOT counted' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] JS comment on the line after the template closer is NOT counted' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not seed state from proven comment text: each seeding negative holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] quote-like text in a real shell comment does not seed state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] quote-like text in a real JS comment does not seed state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] comment-seeded triple fragment cannot invert a later real docstring (counts)' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] heredoc-like text in a real shell comment does not seed heredoc state' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not let unsupported grammar suppress: each sticky positive, the unrecognized-heredoc fallback, and the escaped-form negative hold exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] JS nested template interpolation goes sticky; inner-open body line counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] embedded command substitution in an open double quote goes sticky' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] parameter expansion in an open double quote goes sticky' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] sticky trigger force-counts its own physical line' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] unrecognized heredoc introducer goes sticky' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped sticky-trigger forms do not enter ambiguity' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not regress the alignment corrections: the codex single-quote reproduction, ANSI-C escapes, and the same-line escaped backtick each count exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] aligned shell single-quote semantics: the codex reproduction counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] ANSI-C quoting honors escapes across lines' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped backtick on one line keeps the template open past a slash-comment shape' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not regress close-tail, opener-or-carried parity, terminator, or queue discipline: each proof holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] python triple close-tail comment fragment cannot reopen phantom state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped triple delimiter does not close; the later body hit counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] heredoc terminator requires column-zero exact match' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] dash-heredoc strips leading tabs only' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] queued heredocs close in order; the second body still counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped triple delimiter on the opener line stays open; the body hit counts' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not leak counted-but-unproven text into seeding: the block-tail proof holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] unterminated block tail counts but never seeds' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not give YAML-like files shell semantics: each YAML row holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] yaml keeps hash comments without shell quote state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] yaml does not inherit shell heredoc state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] yaml real value hit still counts (dangerous-direction control)' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not regress the dangerous-direction controls: the opener-line control and both escaped-carried-delimiter proofs hold exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] shell opener line with code hit still counts (control)' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] shell escaped double-quote preserves state then closes deterministically' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] JS escaped backtick preserves carried state then closes deterministically' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not let the issue-187 sweep depend on rg: the rg-less grep-path self-test passes exactly once on every host."
    command: "out=$(bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh 2>&1) && test \"$(grep -cF 'PASS [i150-187] rg-less PATH selects and executes the grep backend' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not drop the live manifests root or the active v2 specs: each inventory self-test fires exactly once."
    command: "out=$(bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh 2>&1) && test \"$(grep -cF 'PASS [i150-187] stale manifests root fails' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150-187] stale active v2 spec fails' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not let a grep operational error masquerade as clean: the grep fail-closed self-test passes exactly once on every host."
    command: "out=$(bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh 2>&1) && test \"$(grep -cF 'PASS [i150-187] grep operational error fails closed with a backend diagnostic' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not let an rg operational error masquerade as clean: the rg fail-closed self-test resolves exactly once (PASS with rg; truthful SKIP without)."
    command: "out=$(bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh 2>&1) && test \"$(grep -cE '(PASS|SKIP) \\[i150-187\\] rg\\ operational\\ error\\ fails\\ closed\\ with\\ a\\ backend\\ diagnostic' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not flag truthful historical records: the excluded-category self-test passes exactly once."
    command: "out=$(bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh 2>&1) && test \"$(grep -cF 'PASS [i150-187] excluded historical categories stay clean' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
sibling_deliverable_ids: []
self_review_caveats:
  - family: claude
    phases: ["B.3"]
    rationale: "Claude is the deliverable author family and the implementation-orchestrator; the B.3 canonical consolidation is same-family and therefore declares self_review: true in its frontmatter per P13/F34. The three counted B.1 seats are exclusively non-author families (codex, gemini via AGY, attested glm); the consolidation adjudicates their verdicts and never counts as a review seat."
  - family: claude
    phases: ["D.3"]
    rationale: "Claude is the deliverable author family and the implementation-orchestrator; the D.3 canonical consolidation is same-family and therefore declares self_review: true in its frontmatter per P13/F34. The three counted D.2 seats are exclusively non-author families (codex, gemini via AGY, attested glm); the consolidation adjudicates their verdicts and never counts as a review seat."
consolidation_mode: external

gate_prerequisites:
  - id: G-test-1
    category: test
    description: "Comment-aware end-to-end fixture passes with the i150 multiline shell/JS/YAML cases."
    verification:
      command: "bash examples/grep-code-only-comment-aware-fixture.sh"
      expect: "exit-0"
  - id: G-test-2
    category: test
    description: "Direct-import invariant fixture passes with the i150 language-routing, escape, and code-region-seeding pins."
    verification:
      command: "python3 examples/strip-comments-invariant-fixture.py"
      expect: "exit-0"
  - id: G-test-3
    category: test
    description: "Issue-187 portable active-doc regression fixture passes: deterministic self-tests then a clean live-tree sweep."
    verification:
      command: "bash examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh"
      expect: "exit-0"
  - id: G-test-4
    category: test
    description: "Governed sources compile / parse."
    verification:
      command: "python3 -m py_compile scripts/_lib/strip_comments.py && bash -n examples/grep-code-only-comment-aware-fixture.sh examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh"
      expect: "exit-0"
  - id: G-schema-1
    category: test
    description: "i150-token manifest validates at manifest_version 2.1.0 with advisory falsification fields."
    verification:
      command: "bash scripts/verify-schema.sh --manifest manifests/i150-token.yaml"
      expect: "exit-0"
  - id: G-falsification-1
    category: blocker-closure
    description: "Advisory falsification blockers resolved: post-board falsification is adjudicated with no live reproduced blocker."
    verification:
      command: "bash scripts/verify-falsification-loop.sh --manifest manifests/i150-token.yaml --stage post_board"
      expect: "exit-0"
  - id: G-scope-1
    category: scope
    description: "No changed path since the effective changed-path base escapes the i150-token Phase 0 scope lock."
    verification:
      command: "bash scripts/verify-changed-path-scope.sh --manifest manifests/i150-token.yaml --base 8e3b9e645a54039b1c4003f7b2925641d3ca8f0a"
      expect: "exit-0"
  - id: G-cardinality-1
    category: cardinality
    description: "All three counted non-author families (codex, gemini via AGY, attested glm) hold completed B.1, D.2, and D.5 seats with canonical consolidations present; Claude is absent from every counted seat."
    verification:
      command: "test -f docs/reviews/i150-token-B.1-codex-peer.md && test -f docs/reviews/i150-token-B.1-gemini-alignment.md && test -f docs/reviews/i150-token-B.1-glm-adversarial.md && test -f docs/reviews/i150-token-D.2-codex-adversarial.md && test -f docs/reviews/i150-token-D.2-gemini-peer.md && test -f docs/reviews/i150-token-D.2-glm-alignment.md && test -f docs/reviews/i150-token-D.5-codex-verifier.md && test -f docs/reviews/i150-token-D.5-gemini-verifier.md && test -f docs/reviews/i150-token-D.5-glm-verifier.md"
      expect: "exit-0"
  - id: G-cardinality-2
    category: cardinality
    description: "Watch-item wording present in the spec (silent spec edits that drop the invariant fail this gate)."
    verification:
      command: "grep -c 'never suppress a genuine code-only gate hit' docs/specs/i150-token-spec.md"
      expect: "gte:1"
  - id: G-verdict-1
    category: verdict-presence
    description: "Canonical B.3/D.3 verdicts, D.6 final approval, and post-board falsification artifacts exist."
    verification:
      command: "test -f docs/reviews/i150-token-B.3-canonical-verdict.md && test -f docs/reviews/i150-token-D.3-canonical-verdict.md && test -f docs/reviews/i150-token-final-approval.md && test -f review-board/i150-token/post-board-falsification-request.md && test -f review-board/i150-token/post-board-falsification-adjudication.md"
      expect: "exit-0"
  - id: G-branch-1
    category: branch
    description: "Deliverable-scoped clean tree on the dedicated slice branch."
    verification:
      command: "bash scripts/clean-tree-scoped.sh --manifest manifests/i150-token.yaml"
      expect: "exit-0"

tracker:
  path: "docs/trackers/i150-token.md"
  columns: [phase, owner, status, artifact, evidence, timestamp]

branch_map:
  default: main

watch_item: "Comment or prose can never suppress a genuine code-only gate hit: ambiguous tokenization counts the row; a matched line starting inside an open multiline shell string or JS/TS template literal counts as code; and the issue-187 sweep fails toward firing — a missing path or backend error is never a clean scan."
----- END EMBEDDED PACKET 3/5 | repository path manifests/i150-token.yaml -----

----- BEGIN EMBEDDED PACKET 4/5 | repository path docs/reviews/i150-token-B.1-r2-orchestrator-kill-adjudication.md | git blob at source commit 5a92a9a6fcc3 1f5bdc840c1070f462e0647e1f099a03115c96f3 | post-freeze lifecycle context: round-2 halt evidence -----
---
id: i150-token-B.1-r2-orchestrator-kill-adjudication
deliverable_id: i150-token
phase: B.1
role: meta-consolidator
family: claude
self_review: true
status: completed
---

# B.1 Round 2 — Orchestrator-Kill Adjudication (immutable)

**Round 2 did not reach a countable strict-P3 board: 0/3 countable.** The
one authorized fresh whole coordinated three-seat wave WAS attempted and
was destroyed by an orchestration/host-lifetime failure, not by any
provider, reviewer, or route. **No same-round retry is permitted; B.3,
Phase C, D.2, D.3, D.4, and D.5 are closed for this attempt.** Strict P3
is not certified. Maintainer authority is required for any future new
attempt. No provider-limited fallback is claimed, requested, or
authorized.

Review target (frozen, unchanged): `6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1`
(Phase-A spec v1.5 + recalibrated manifest). Dispatch HEAD at launch:
`d85aef2f368aa1d28025cd21fa644bfc1f5c6881`.

## What happened

1. **Preflights were green immediately before launch** (recorded in the
   dispatching turn): whole-lifecycle feasibility (three distinct
   non-author families/providers per counted phase; Claude excluded);
   cli-probe exit 0; codex authenticated; AGY healthy; both NeuralWatt
   variables present (values never printed); atomic mkdir lock
   acquire/release; target/spec/kickoff/manifest blob binding to the
   frozen target; clean scoped tree; ancestry; intent valid with 0
   complete / 3 pending; no pre-existing round-2 result, artifact,
   receipt, or capture; REQUIRED production scans of the exact GLM
   dispatch id and the full final GLM prompt bytes both CLEAN.
2. **One coordinated concurrent wave was launched** — three sibling
   wrapper invocations against the same frozen target, same round 2,
   within a ~6-second window (wrapper capture ids, UTC):
   glm `…T232144Z`, codex `…T232147Z`, gemini `…T232150Z`. The GLM
   wrapper ran inside an atomic mkdir-lock scoped subshell with an
   EXIT trap.
3. **The hosting tool killed every background task at the turn boundary**
   (explicit killed-status task notifications for all three dispatch
   tasks; the dispatching turn ended before any wrapper completed). No
   `dispatch-family-review`, `codex exec`, `agy --print`, or
   `opencode run` process belonging to this slice survived. (One
   unrelated `--test-mode` fixture wrapper from a different
   static-packet checkout was observed running and was left untouched.)
4. **No seat completed.** The result file
   `review-board/i150-token/B.1.r2-dispatch-result.yaml` was never
   written; the receipt inventory holds ZERO round-2 rows (its two
   preserved round-1 rows are untouched); no round-2 verdict artifact
   and no S6a route-attestation sidecar exists.

## Mechanical evidence (verifier output, preserved verbatim)

`review-board/i150-token/B.1-r2-require-complete.txt` captures:

```
FAIL pending:          i150-token-b1-codex-peer — no matching result entry
FAIL pending:          i150-token-b1-gemini-align — no matching result entry
FAIL pending:          i150-token-b1-glm-adv — no matching result entry
verify-family-dispatch: FAILED — 3 violation(s) across 3 dispatches
```

with `--require-complete` exit status 1 and the result path recorded as
not present (0 completed, 3 pending).

## Preserved wrapper partials (committed exactly as produced; never edited)

Canonical prompt snapshots (wrapper-owned, complete):

| Capture id | Bytes | sha256 (first 16) |
|---|---|---|
| `i150-token-b1-codex-peer.r2.c20260716T232147Z.20152.664f13d6ba9c6a4a13ec70c3fd3ebcea` | 9,175 | `31f8d69f70c85e56` |
| `i150-token-b1-gemini-align.r2.c20260716T232150Z.20663.52fd1eef36085e1af3cb1a1f86a54ccb` | 130,458 | `ddd6ecec297c7c07` |
| `i150-token-b1-glm-adv.r2.c20260716T232144Z.19923.a1adeaffae9c26c90c4102d261a96808` | 8,557 | `f604af038f408560` |

Partial raw captures at kill time (wrapper-owned):

| File | Bytes | Note |
|---|---|---|
| codex `….raw.txt` | 0 | zero-byte stdout snapshot (kill preceded any output promotion) |
| codex `….stderr.txt` | 68,440 | partial stderr snapshot |
| gemini `….raw.txt` | 0 | zero-byte stdout snapshot |
| gemini `….agy.log` | 29,886 | partial AGY log |
| gemini `….stderr.txt` | 36 | partial stderr snapshot |
| glm | (none) | the GLM wrapper refused BEFORE capture persistence |

The GLM wrapper's safe terminal diagnostic (from the dispatch log):
it refused because the OpenCode capture did not reach capture-stable
(latched signal TERM); no classification, sanitization, or
capture-derived persistence occurred; best-effort residue may remain.

## Stale mutex cleanup (operational, recorded; not a retry or recovery)

`/tmp/llm-dev-glm-dispatch.lock` remained as kill residue (directory,
mode drwxr-xr-x, owner jonathanoh, created at the wave's launch minute;
the subshell's EXIT trap never ran because the task was killed). After
re-confirming no owning process existed (no slice wrapper process; no
holder of the directory), the empty stale lock directory was removed as
operational cleanup and confirmed absent. This cleanup is bookkeeping
only.

## Root-cause classification

An **orchestrator process-lifetime failure**: the dispatching session
backgrounded the three wrapper commands and ended its turn; the hosting
tool kills background tasks at turn exit, so all three wrappers died
mid-flight. This is NOT a provider availability failure, NOT a reviewer
verdict, NOT a batch-id defect (the omitted explicit batch flag is
irrelevant — the wrapper auto-fills successful receipts as
`auto-i150-token-B.1-round-2`, and no receipt reached append), NOT a
spec/contract defect, and NOT a route substitution or integrity event.
The board is simply incomplete and non-countable: 0/3.

## Adjudication

- The wave is preserved exactly: intent, the three wrapper prompt
  snapshots, the partial raw/stderr/log files, the require-complete
  capture, and the two untouched round-1 receipt rows. Nothing is
  hand-authored, restamped, sanitized, or deleted; no result, receipt,
  or attestation row is fabricated.
- Under the governed hard-halt conditions (incomplete/non-countable
  board; no same-round retry; no substitution; no fallback; no evidence
  stitching), the slice HALTS at B.1 round 2 with 0/3 countable seats.
- Nothing from this killed round carries into any future round. Any
  future attempt is a NEW round under fresh maintainer authority.

Exact machine status:

```
verify-family-dispatch: FAILED — 3 violation(s) across 3 dispatches
i150-token: halted at B.1 round 2; 0/3 countable; strict P3 not certified; #150 and #207 remain open; maintainer authority required for any future new attempt.
```
----- END EMBEDDED PACKET 4/5 | repository path docs/reviews/i150-token-B.1-r2-orchestrator-kill-adjudication.md -----

----- BEGIN EMBEDDED PACKET 5/5 | repository path docs/trackers/i150-token.md | git blob at source commit 01cc4a811ff8 add298ab4b40f3ae29fa88ecd9febff0b5dcb80c | post-freeze lifecycle context: round-3 authority record -----
# Tracker — i150-token (issues #150 + #207)

Slice charter: `docs/v2/handoffs/2026-07-14_i150-token-kickoff.md` (frozen
Meta input). Mode label: **framework lifecycle**. Implementation-orchestrator
family: **claude** (this dedicated fresh session; preserved session
`4e751947-34a9-4c77-9b9a-50365fb4cfc4`, resumed 2026-07-16 after the
maintainer confirmed the account usage reset had occurred and explicitly
instructed this preserved session to continue).

## Route and base record

| Fact | Value |
|---|---|
| Dedicated worktree | `/Users/jonathanoh/Developer/workspaces/wt-i150-token` |
| Branch | `codex/i150-token` |
| Original routed base | `origin/main@5bdace4daf36ddb510cca20c65209dafc80f41fd` (kickoff-only route commit `dbdee055`) |
| Re-anchor (maintainer-directed, 2026-07-16) | branch reset to `origin/main@8e3b9e645a54039b1c4003f7b2925641d3ca8f0a` after first-hand verification: kickoff blob `01ac73ae` byte-identical in origin/main; all 4 governed implementation blobs and all 4 read-only verifier/registration blobs byte-identical between the two bases; PRs #225/#226 advanced control/design docs only |
| **Effective changed-path base** | `8e3b9e645a54039b1c4003f7b2925641d3ca8f0a` |
| Counted board roster | codex (OpenAI Codex CLI), gemini (AGY), glm (attested OpenCode/NeuralWatt, literal `glm-5.2`, profile `neuralwatt-opencode-glm-5-2-v1`) |
| Author family (never counted) | claude |

## Review-seat preview (Template 00, recorded before Phase A)

`scripts/llm-dev review-seats manifests/i150-token.yaml` (direct-run,
2026-07-16):

| phase | required seats | assigned |
|---|---|---|
| B.1 | peer + alignment + adversarial | codex:peer, gemini:alignment, glm:adversarial |
| B.3 | meta-consolidator | claude:meta-consolidator (self_review declared; non-counted) |
| D.2 | peer + alignment + adversarial | codex:adversarial, gemini:peer, glm:alignment |
| D.3 | meta-consolidator | claude:meta-consolidator (self_review declared; non-counted) |
| D.5 | ≥3 verifier families | codex:verifier, gemini:verifier (evidence_cap static-inspection → advisory-only at the D.6 participation count), glm:verifier |

user_facing: false → no Product seat. Total reviewer/verifier worker
sessions: 11. The D.5 gemini seat still produces a required strict-P3
receipt; D.6 verifier participation is carried by the codex and glm
direct-run verifiers (Template 15 evidence rule).

## Phase rows

| phase | owner | status | artifact | evidence | timestamp |
|---|---|---|---|---|---|
| 0 | orchestrator | complete | `manifests/i150-token.yaml` + this tracker | direct-run: `verify-schema.sh --manifest` OK; `llm-dev verify` 4/4; `verify-grep-gates.sh --manifest` OK (4 gates); `grep-forbidden-symbols.sh --manifest` OK; `llm-dev review-seats` table above; branch re-anchor ancestry check `git merge-base --is-ancestor origin/main HEAD` pass | 2026-07-16 |
| A | spec-author:claude | complete (v1.5 replacement; v1.0 board-falsified by round 1; v1.1 `2d4675be`, v1.2 `a0f2e2c1`, v1.3 `9b68dba4`, and v1.4 `d6c8558c` each pre-dispatch-falsified with NO round-2 seat run — all preserved immutably) | `docs/specs/i150-token-spec.md` v1.5 | direct-run: v1.0 witnesses W1–W4 stand (reproduced first-hand and independently by the round-1 codex seat); every repro shape host-parser verified; the corrected A24, new A31 (escaped-triple parity), and new A32 (heredoc queue) additionally reproduced at the SHIPPED entry point (parser rc=0, code-only rc=1, legacy control shows each hit) before freezing; recalculated matrix 33 e2e / 33 pins / 12 self-tests / 5 mutations (A33/P33 opener-line triple parity added at v1.4; its shipped rc=1 reproduced before freezing); per-label exact-once guards (A33 label bound); row-level §11 enumeration; spec pattern-family scan clean; shipped issue-187 fixture rc=0 post-authoring; ac-impl-detail scans §2.1 (nonzero) clean; watch-item grep ≥1; kickoff in manifest forbidden_paths; stale v1.1-era prep files removed from the tree (history preserves them); frozen round-2 target = the commit carrying this row; board prep follows AS A SUBSEQUENT STEP in a distinct B.1 r2 row | 2026-07-16 |
| B.1 | orchestrator (dispatcher) | **halted (round 1 incomplete, 2/3 countable)** | `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`; verdict copies `…-B.1-codex-peer.r1.md` (Request changes, watch-item BREACHED, 2 blockers + 1 major) and `…-B.1-gemini-alignment.r1.md` (Approve, CLEAN); full wave evidence under `review-board/i150-token/` | direct-run: preflights green (cli-probe 5/5; codex logged in; NeuralWatt vars present; GLM mutex free; GLM id+prompt secret-scan clean); frozen target `9195a1bd` in intent; glm seat failed `malformed-output` (zero-byte stdout after its two permitted reads; no receipt; no S6a); `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches` (captured at `review-board/i150-token/B.1-r1-require-complete.txt`) | 2026-07-16 |
| B.3 | meta-consolidator:claude (self_review) | not authored (consolidation halt: missing family verdict) | failed-gate adjudication stands in as the round record | see B.1 row | 2026-07-16 |
| B.1 r2 (prep) | orchestrator (dispatcher) | **HALTED — round 2 INCOMPLETE, 0/3 countable (orchestrator process-lifetime kill). All audits had CLEARED and every required preflight was green; the one authorized wave WAS dispatched concurrently (round 2, same frozen target), then the hosting tool killed all three background wrapper tasks at the dispatching turn's exit before any seat completed. No result file, no round-2 receipt, no verdict, no S6a. Same-round retry forbidden; B.3/C/D.2/D.3/D.4/D.5 closed for this attempt; maintainer authority required for any future new round. Adjudication: docs/reviews/i150-token-B.1-r2-orchestrator-kill-adjudication.md** | fresh whole packet bound ONLY to the v1.5 replacement target `6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1`: `review-board/i150-token/B.1.r2-dispatch-intent.yaml` (route/trust/model fields unchanged) + corrected `review-board/i150-token/prompts/B.1-codex-peer.r2.prompt.md`, `…/B.1-gemini-alignment.r2.prompt.md` (self-contained commit-bound static packet), `…/B.1-glm-adversarial.r2.prompt.md` | direct-run, exact chronology: the FIRST prompt correction removed the authored gemini summary in favor of a target-bound `git show` read plan — the second independent audit found that plan INFEASIBLE under the frozen gemini capability row (`shell:false`, `git:false`, static-inspection only; the AGY wrapper transmits only the canonical prompt bytes), so its "ALL corrected / full canonical scaffold" claim was PREMATURE. The SECOND correction (this commit) replaces the read plan with a self-contained static packet embedding the COMPLETE EXACT bytes of the spec, kickoff, and manifest at the target between delimited markers carrying per-path blob ids — mechanically re-proven byte-identical to `git show` (sha256) with marker blob ids matching the target — and no shell/git/tool requirement remains; the invalid halted-status alternative was removed (F35 requires a completed status; an unreadable packet yields a completed artifact with a bare `Request changes`/`Reject` and the stated limitation); the GLM watch-item instruction no longer states the invariant (the reviewer must locate, quote, and adjudicate the manifest's `watch_item` value itself) and the GLM issues scaffold carries the canonical `### Blocking (Critical)` seven-column table plus `### Should-fix (Major)` / `### Minor`. SCAN TRUTH (current packet, per the kickoff's scan scope): the REQUIRED production scans — the exact GLM board/dispatch id and the full final GLM prompt bytes — are CLEAN (and must be rerun immediately before actual transmission); OPTIONAL supplemental scans were also run: codex prompt CLEAN; the full gemini prompt returned ONE high-entropy finding localized entirely to the byte-exact frozen embedded input bytes (spec §11 anchor identifiers; the kickoff's own worktree-path and base-SHA assignment lines; a long manifest assertion name) — adjudicated a benign false-positive and NON-GATING under the frozen kickoff scope (lines 434-454 scope the outbound-prompt scan to GLM; lines 411-419 add no all-family requirement); the scanner is UNCHANGED, no allowance/suppression was added, and the embedded bytes remain exact. `git diff --check` is CLEAN after removing one trailing blank line at gemini-prompt EOF (outside the embedded bytes; extraction equality re-proven afterward). Dispatch remains gated on the standing audit protocol. | 2026-07-16 |
| C | implementation-author:claude | pending | 4 governed paths | — | — |
| D.2 | orchestrator (dispatcher) | pending | `docs/reviews/i150-token-D.2-*.md` | — | — |
| D.3 | meta-consolidator:claude (self_review) | pending | `docs/reviews/i150-token-D.3-canonical-verdict.md` | — | — |
| D.4 | fix-author:claude | pending (conditional) | `docs/reviews/i150-token-D.4-fix-summary.md` | — | — |
| D.5 | orchestrator (dispatcher) | pending | `docs/reviews/i150-token-D.5-*-verifier.md` | — | — |
| post-board falsification | orchestrator | pending | `review-board/i150-token/post-board-falsification-*.md` | — | — |
| D.6 | final-approval (mechanical) | pending | `docs/reviews/i150-token-final-approval.md` | — | — |
| E | orchestrator | pending | retro + log + Ontos archive + draft PR | — | — |

## Working notes (append-only)

- 2026-07-16 (Phase 0): Branch reconciled from the blocked 2026-07-14 route
  to current `origin/main@8e3b9e64` (see Route and base record). The frozen
  kickoff was not modified; its historical route language (base `5bdace4d`)
  stays as written, and every new lifecycle record uses the effective
  changed-path base `8e3b9e64`. Local Ontos infrastructure (`.ontos.toml`,
  `AGENTS.md`, `Ontos_Context_Map.md`) is session-local, covered by the
  shared checkout's `info/exclude`, and never staged.
- Substrate risk carried from the Move-2/Move-3 ledgers: codex quota was
  recorded exhausted until ~2026-07-19 on 2026-07-13, but codex completed a
  countable grandfather seat on 2026-07-14; the mandatory B.1 read-only
  readiness preflights decide, and a failed preflight is a stop (kickoff §6),
  not a dispatch.
- 2026-07-16 (B.1 halt): all preflights passed and the one authorized fresh
  coordinated three-family wave dispatched concurrently against frozen
  target `9195a1bd`. codex completed (Request changes; independently
  reproduced all four witnesses; two dangerous-direction contract blockers —
  the nested-template residual vs the watch item, and phantom quote-state
  seeding via single-quote semantics divergence with the frozen helper —
  plus the live `manifests/` inventory omission). gemini/AGY completed
  (Approve, CLEAN). The attested GLM seat ran 9.5 min, performed its two
  permitted reads, then ended with ZERO stdout bytes → wrapper class
  `malformed-output`, no artifact/receipt/S6a; route mechanics (mutex,
  fresh-XDG, literal model, capture, redaction) all healthy. Wave therefore
  mechanically incomplete (2/3): kickoff §5/§6 forbid same-round retry,
  self-authorized round 2, substitution, and fallback → slice halted for a
  maintainer ruling with all evidence preserved and committed. Exact status:
  `verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches`;
  `i150-token: halted; strict P3 not certified; #150 and #207 remain open;
  maintainer decision required`. Note for the future authorized round: the
  two codex blockers require a Phase-A spec revision (and a re-frozen
  target) regardless of the GLM seat outcome.
- 2026-07-16 (halt closeout, per the maintainer's interrupt instruction):
  final full `bash scripts/verify-all.sh` on the halted branch **PASSED**
  (exit 0; sole skip is the opt-in NeuralWatt live probe, a normal opt-in
  skip). Per explicit maintainer instruction the branch is **not pushed and
  no PR is opened** after the failed B.1 wave; the clean local branch is
  preserved as the evidence carrier, and the slice stops here awaiting
  maintainer authority.
- 2026-07-16 (new maintainer authority — continuous through D.5): the
  maintainer directed this preserved session to continue from clean HEAD
  `349e8fbd`: revise the Phase-A spec to v1.1 for all three preserved codex
  findings; incorporate the maintainer's independent pre-board audit
  (count/seed region split; sticky `ambiguous_open` counting state for
  unsupported JS interpolation AND embedded shell substitution inside open
  dq/backtick regions; shell single-quote alignment constrained to
  BASH_LIKE with the codex repro tracing states F,F,T,T; proven close-tail
  handling generalized to Python triple strings; A2/A4/A8 clarified as
  next-line-after-closer with same-closing-line matches documented as
  conservative overcount; both `manifest` and `manifests` swept with a
  dedicated stale-manifests self-test; ambiguity-poisoning and
  quote-alignment mutations; all dependent counts RECALCULATED rather than
  held — 21 end-to-end / 21 pins / 11 self-tests / 4 mutations); commit and
  freeze a new target; run one fresh whole B.1 round 2 on unchanged routes
  (codex peer, gemini/AGY alignment, attested literal glm-5.2 adversarial);
  and only if B.1 round 2 is complete and B.3 permits, continue C → D.2 →
  D.3 → in-scope D.4 with fresh affected review → one fresh D.5 wave, then
  STOP at D.5 (pass or fail) with evidence and tracker committed. Prior
  attempts stay immutable; new attempts are new immutable rows. Hard-halt
  conditions: incomplete/non-countable board, remaining B.1 blocker,
  route-integrity failure, scope escape, unresolved test failure, governed
  drift. Explicitly HELD: post-board falsification, D.6, Phase E, git push,
  PR, merge, issue closure, tag, release, Move 4+, and ALL GitHub contact.
  #150/#207 stay open; strict P3 is NOT claimable (D.6 + falsification
  held).
- 2026-07-16 (pre-dispatch falsification of v1.1 and consolidated
  replacement audit): before any round-2 seat ran, the maintainer's
  read-only audits falsified the v1.1 target `2d4675be` (A18's
  three-backtick line 1 left a flat non-sticky scanner open, so A18 and
  the ambiguity mutation were vacuous; incoming-state recording protected
  only LATER lines, leaving a trigger's own physical line strippable; the
  R5 parameter-expansion residual knowingly retained a dangerous
  direction contrary to the watch item), then delivered the consolidated
  18-item replacement audit at `/tmp/i150-phasea-replacement-audit.md`
  (read in full; every item incorporated). `2d4675be` and the draft
  round-2 intent/prompts written against it are preserved immutably as
  pre-dispatch history; spec v1.2 is the replacement contract with
  honestly recalculated counts (30 e2e / 32 pins / 12 self-tests / 5
  mutations — not a mechanical hold of prior numbers), trigger-line
  force-count semantics, ANSI-C modeling, heredoc queue/exactness/sticky
  fallback, unavailable-state force-count, a count/seed proof on a
  carried delimiter, one-sided-divergence and count-as-seed mutations,
  `manifest`+`manifests`+active-v2-specs inventory, portable PASS+SKIP
  self-test cardinality, a mechanically forbidden kickoff, and
  exact-count family guards. [Corrected 2026-07-16, v1.4 blocker 2: v1.2
  INTENDED round-2 regeneration but its tree still carried the stale
  v1.1-bound intent plus the v1.1-bound codex and gemini prompts and
  lacked the GLM prompt entirely; this was found before any dispatch and
  the stale files were removed by v1.3. Git history preserves the
  original false present-tense claim at `a0f2e2c1`.]
- 2026-07-16 (pre-dispatch falsification of v1.2 → v1.3 replacement): four
  independent read-only audits falsified `a0f2e2c1` before any round-2
  seat ran. Reproduced blockers, all corrected in v1.3: (1) A24 was
  VACUOUS — its flat-toggle state was open at the slash-comment hit, so
  the shipped entry point already returned rc=0 and the M-C kill claim
  was false; replaced with a Node-valid inner-template-open one-liner
  whose shipped rc=1 was reproduced before freezing, with P22/M-C
  re-bound. (2) Triple-close parity (P24) had no E2E witness — new A31
  (escaped triple delimiter; shipped rc=1 reproduced). (3) The heredoc
  queue (P26) had no E2E witness — new A32 (`cat <<A <<B`; shipped rc=1
  reproduced). (4) Counts recalculated everywhere: 32/32/12/5. (5) Guards
  rebuilt to bind EACH label exactly once (duplicate-label satisfaction
  eliminated). (6) §6.3 restored to a self-contained S1–S12 table with
  the active-v2 exclusions named in S5. (7) M-C retargeted to the shared
  sticky-trigger predicate (consulted by both quote scanners AND the
  heredoc fallback); M-D re-anchored to the scan-helper comment-stripper
  single-quote branch (the public wrapper is projection-only); P21
  reworded as A30's direct pin. (8) Truthfulness: the stale v1.1-era
  round-2 intent + codex/gemini prompts still live in `a0f2e2c1`'s tree
  are REMOVED in the v1.3 commit (immutable in history); board prep is
  now explicitly a SUBSEQUENT step bound to the v1.3 SHA with its own
  distinct tracker row. (9–13) Revision chain recorded; full validation
  battery re-run; §11 expanded to row-level (every A/P/S/M value and
  every inventory row has its own anchor); diagrams label every host
  dependency (bash, python3, authoring-time node, git/git-grep,
  filesystem, grep, optional rg, sha256) and show the mutation flow.
- 2026-07-16 (pre-dispatch falsification of v1.3 → v1.4 replacement):
  three independent read-only audits falsified `9b68dba4` before any
  round-2 seat ran, with exactly two reproduced blockers (everything else
  was clear): (1) DANGEROUS opener-line triple-parity gap — v1.3 made
  only the carried-line scanner parity-aware while code-context seeding
  still called the parity-blind opener helper, so a valid opener line
  holding an escaped triple delimiter ended CLOSED and the next genuine
  body line was dropped (reproduced: py-compile rc=0, shipped code-only
  rc=1, legacy control shows the hit). v1.4 unifies the odd/even
  consecutive-backslash rule across BOTH triple scanners, adds E2E A33
  (the exact three-line shape) and pin P33, re-counts to 33/33/12/5, and
  binds A33's exact label into the parity guard. (2) The tracker/log
  v1.2-era notes still made the false present-tense regeneration claim
  that audit item 8 was meant to remove; both sentences now state
  accurately that v1.2 carried stale v1.1-bound intent/codex/gemini
  prompts and lacked the GLM prompt, found before dispatch and removed by
  v1.3 (original preserved in history). The untracked v1.3-bound round-2
  intent was removed BEFORE this commit; the fresh round-2 packet is
  generated only after the v1.4 SHA exists, in a distinct board-prep
  commit, and no seat dispatches until the independent target+packet
  audit completes.
- 2026-07-16 (pre-dispatch falsification of v1.4 → v1.5 replacement):
  three independent read-only audits falsified `d6c8558c` before any
  round-2 seat ran, on exactly two PROPAGATION defects (nothing else
  survived): the active §3/§3.1 text still named v1.3 as the pending-prep
  and review-target revision, and the §10.1 validation-flow diagram still
  carried the superseded thirty-two-case/thirty-two-pin labels. v1.5
  corrects both in place (the §3 bullet and §3.1 paragraph now bind to
  the v1.5 revision and state that no pre-v1.5 round-2 preparation
  artifact remains in the target tree; the diagram now reads 33 cases
  incl. A33 and 33 pins incl. P33), retains the 33/33/12/5 matrix
  unchanged, and removes the four uncommitted v1.4-bound prep files
  before the commit. The fresh round-2 packet is generated only after
  the v1.5 SHA exists, in a distinct board-prep commit, and no seat
  dispatches until the independent target+packet audit clears.
- 2026-07-16 (B.1 round-2 HARD HALT — orchestrator kill): with every audit
  clear and all required preflights green (feasibility, cli-probe, codex
  auth, AGY health, NeuralWatt presence, atomic mkdir lock
  acquire/release, target/spec/kickoff/manifest binding, clean tree,
  ancestry, 0/3-pending intent validation, no pre-existing r2 outputs,
  REQUIRED GLM id+prompt scans clean), the one authorized fresh whole
  coordinated round-2 wave launched all three wrappers within ~6 seconds
  (capture ids at 23:21:44/47/50 UTC; GLM inside the atomic mkdir-lock
  subshell with an EXIT trap). The dispatching turn then ended with the
  wrappers backgrounded, and the hosting tool KILLED all three background
  tasks at turn exit — an orchestrator process-lifetime failure, not a
  provider, verdict, batch-id, spec, or route event. Outcome: 0/3
  countable; `B.1.r2-dispatch-result.yaml` never written; zero round-2
  receipt rows (both round-1 rows preserved untouched); no verdict; no
  attestation. The GLM wrapper's own latch refused persistence (latched
  signal TERM; nothing classified/sanitized/persisted). Wrapper partials
  preserved exactly and committed (three complete canonical prompt
  snapshots; codex/gemini zero-byte stdout snapshots; codex 68,440-byte
  partial stderr; gemini 29,886-byte partial AGY log + 36-byte stderr;
  GLM none — pre-capture refusal). `verify-family-dispatch
  --require-complete` exit 1, `FAILED — 3 violation(s) across 3
  dispatches`, captured at `review-board/i150-token/B.1-r2-require-complete.txt`.
  The stale `/tmp/llm-dev-glm-dispatch.lock` directory (kill residue; no
  owner) was recorded, then removed as operational cleanup and confirmed
  absent — cleanup, not retry or route recovery. No same-round retry, no
  substitution, no fallback, no evidence carryover; strict P3 not
  certified; #150/#207 remain open; any future round requires fresh
  maintainer authority.
- 2026-07-17 (NEW post-halt maintainer authority — B.1 ROUND 3, ceiling):
  after the immutable round-2 orchestrator-kill hard halt, the maintainer
  explicitly authorized ONE new B.1 round 3 and continuous execution to
  D.5, with round 3 the ABSOLUTE CEILING for every B or D review. Frozen
  v1.5 target `6fa28e02` unchanged; board plan/routes unchanged (codex
  peer, gemini/AGY alignment, attested glm-5.2 adversarial); all round-1
  and round-2 evidence preserved exactly. This session prepares the fresh
  round-3 packet (r3 intent + three r3 prompts, r3-only artifact/result
  paths so nothing overwrites prior attempts) and validates it; the OUTER
  orchestrator launches the three wrappers under a persistent FOREGROUND
  supervisor so no turn boundary can kill them. Held: falsification, D.6,
  Phase E, Ontos session-end, push/PR/GitHub, substitution of any
  family/provider/model/trust tier.
----- END EMBEDDED PACKET 5/5 | repository path docs/trackers/i150-token.md -----
