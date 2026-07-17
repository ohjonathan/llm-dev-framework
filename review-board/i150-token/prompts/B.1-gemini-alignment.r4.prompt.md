## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

An earlier dispatch of a sibling deliverable FAILED because two narration lines ("I will …")
preceded an otherwise-valid document; shape validation reads the first bytes and the artifact was
discarded. **There is no preamble stripping and no same-round retry.** Emit no preamble, plan,
narration, commentary, or code fence around your document. Your entire response is one
verdict-shaped Markdown document: YAML frontmatter, then a single H1 title line, then the required
sections. Your artifact's frontmatter must declare `status: completed` — that key is shape-gated;
if you judge the evidence insufficient, the verdict word (not the status field) carries it.

You are the Gemini alignment reviewer for `i150-token` at phase B.1, **round 4** — one fresh whole
coordinated strict three-seat design board, routed through AGY, under explicit maintainer
authority. **Round 4 is the ABSOLUTE CEILING round** for any B or D review on this slice: there is
no round 5, no same-round retry, no substitution, and no fallback. Rounds 1 through 3 are preserved
immutable evidence and carry NOTHING into this round — no earlier-round seat verdict, finding,
receipt, or attestation counts, transfers, settles anything, or may be stitched into your review.
Preserved lifecycle records are chronology only.

Operational chronology (mechanical facts only, no substantive conclusion): round 1 was a preserved
failed board; round 2 was destroyed by an orchestrator process-lifetime kill with zero seats
completed; round 3 dispatched one wave and was mechanically INCOMPLETE at 2/3 countable, so no
complete board and no canonical verdict exist for it, and the superseded contract revision it
attempted against was independently falsified. A later candidate revision was authored, never
frozen, and never a review target. You review the revision frozen at the target commit, fresh.
Your lens is compliance: does the contract match the frozen charter and the recorded authorities,
with every deviation cited and every limit honest?

## Blocking rule for this round (maintainer authority of record)

Round 4 is **critical-only**. **Only CRITICAL findings block.** Record should-fix/major and minor
findings fully and honestly in their own sections — they are carried, not executed — unless their
evidence proves critical impact. Do not inflate a finding to force a block, and do not suppress one
to avoid a block.

## Review inputs — SELF-CONTAINED COMMIT-BOUND STATIC PACKET

You need no tools, no shell, no git, and no repository access, and **you must not attempt any**.
Do not call a tool, request a file, or state that you would need one: everything you may review is
already below. This prompt embeds, between unambiguous BEGIN/END markers, the COMPLETE and EXACT
bytes of five documents, **all five reproduced from the single frozen target commit**

```
5e95a59875f44b074d4a1abc9df6cc7030e6814e
```

Each marker line states the repository path and that path's git blob identifier at the target — an
operational binding, not a review conclusion:

1. the Phase-A design contract, spec v1.7 (packet 1 of 5);
2. the frozen kickoff charter (packet 2 of 5);
3. the recalibrated deliverable manifest (packet 3 of 5);
4. the durable Phase-A round-4 scope-halt adjudication (packet 4 of 5);
5. the deliverable tracker carrying the recorded authorities and the round chronology (packet 5
   of 5).

Packets 1-3 are the design bytes under review. Packets 4-5 are the recorded lifecycle and
authority context that make this packet self-contained: packet 4 is the immutable halt record of
the round-4 Phase-A scope conflict, and packet 5 records the round-4 ceiling authority, the Q14-B
bounded scope authority, and the prior-round chronology. They are context for judging alignment,
not design bytes to be reviewed as if they were the contract.

All five embedded sections ARE your review evidence. Every section is reproduced verbatim — nothing
in them has been summarized, paraphrased, or annotated by the orchestrator, and no orchestrator
sentence outside the markers is evidence about their content. Inspect the embedded bytes directly
and use `static-inspection` evidence only. In your frontmatter,
`reference_documents_consulted` may list a path ONLY if you actually inspected that path's complete
embedded section. **If any embedded section appears unreadable, truncated (a missing END marker),
or internally inconsistent, do NOT approve: emit your completed verdict artifact with the bare
verdict word `Request changes` or `Reject`, state the exact evidence limitation in the body, and
list only what you actually inspected.**

## Temporal scope of target assertions (operational rule — read carefully before judging)

Several embedded rows and paragraphs describe the contract as **prepared for freeze**, **not yet a
review target**, **uncommitted**, or state that it **becomes a review target only once the
subsequent commit carrying its final audited bytes exists**, and that **no target SHA is stated,
invented, or placeholdered**. These are **authoring-time snapshot statements**: they were true at
the moment they were written, before any commit existed.

**The target commit above IS that subsequent commit** — it is the commit carrying the contract's
final audited bytes, and every packet below is reproduced from it. The condition those rows name is
therefore **fulfilled by the very commit you are reviewing**. Two consequences, both operational:

- A document cannot state the identifier of the commit that contains it. The absence of a
  self-referential SHA in the embedded bytes is a consequence of how commits work, not a defect,
  not an omission, and not an internal inconsistency.
- Board preparation described there as a SUBSEQUENT step is satisfied: this dispatch is that
  subsequent step, and it binds to the target commit's exact SHA.

So do **not** report "the spec says it is not yet a target, yet it is being reviewed" or "no SHA is
stated" as a design contradiction — that is expected authoring chronology, correctly and honestly
recorded. This rule governs temporal framing ONLY. It does not excuse any other inconsistency: a
superseded total presented as current, a stale binding in an active statement, a claim stronger
than its stated evidence, or an authority overrun all remain fully reportable, and you should judge
them strictly.

## Redaction rules (body only)

These prohibitions apply to the artifact BODY OUTSIDE the required YAML frontmatter block; the
required frontmatter is mandatory and must be emitted exactly.

- In the body, never begin a line, bullet, or table cell with a word followed by a colon and a
  value; write sentences.
- Do not emit absolute filesystem paths, environment values, or full hash values in the body.
- Never write the digit nine immediately before "field" or "fields" — use `<N>-field` /
  `<N> fields`.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i150-token/B.1-gemini-alignment.r4.md`.

## Alignment questions (derive every answer from the embedded bytes)

1. Does the contract stay strictly inside the kickoff charter as the recorded authorities amend it
   — the four governed implementation paths, the read-only verifier and registration surfaces
   untouched, no AST/parser dependency, no historical rewrites — with nothing the charter requires
   missing?
2. The embedded tracker and halt record carry a bounded scope authority resolving the contract's
   open question by expanding implementation scope for bounded C/C++ preprocessing header-name and
   SQL-client handling. Locate its exact recorded bounds yourself and judge whether the contract's
   two additions stay inside them — in particular whether they live within the existing governed
   paths and existing fixture surfaces, and whether anything the authority explicitly withholds
   (an AST/parser dependency, broad or unrelated language grammar, dialect grammar beyond the exact
   named forms, raw-SQLite work, client execution or runtime integration, conditional-liveness
   evaluation, new schema/runtime/provider/receipt behavior, or any new implementation path) has
   been taken anyway. An authority overrun is a scope escape.
3. Is the recorded round-4 authority honored as stated — absolute B/D ceiling, critical-only
   blocking, frozen routes/roles/providers/trust tiers, no cross-round stitching — and does the
   contract's own framing of the round agree with the authority bytes rather than exceeding them?
4. Are the tokenizer contract's ambiguity, seeding, alignment, triple-parity, shebang, heredoc,
   unavailable-state, and both new bounded rules each realized as fail-toward-firing (counting)
   mechanisms, with the contract's own declared watch item never contradicted by any stated
   residual, and with each disclosed divergence disclosed in the safe direction rather than
   quietly narrowing the invariant?
5. Is the issue-187 sweep contract faithful to the charter: portable backend selection, one
   identical path set, a deterministic active-doc inventory whose exclusions are truthful immutable
   history, a preserved three-way exit contract, and honest conditional self-test semantics?
6. Are the contract's counts and tables internally consistent everywhere they appear in the
   embedded documents (revision record, scope, acceptance criteria, test tables, mutation matrix,
   enumeration rows, diagram labels, manifest assertions and guards), with no superseded total or
   superseded revision presented as current?
7. Are the limits stated honestly rather than waived — the future-Phase-C status of every fixture,
   pin, mutation, and cardinality gate; the findings carried unfixed; the shapes claimed as static
   contract shapes with no execution claimed; and the knowingly disclosed overcount — and is any
   claim anywhere stronger than the evidence the documents themselves record for it?
8. Are lifecycle-truth statements internally consistent within their temporal scopes, applying the
   operational rule above: the design bytes as of the frozen target, and the round chronology and
   authorities as the embedded records state them? Expected authoring chronology is not an internal
   contradiction of the target design bytes.
9. Does anything in the embedded documents conflict with the recorded holds (no dispatch before
   audit; no retry/substitution/fallback; held terminal phases and GitHub contact) or with the
   author-exclusion rule (the author family absent from every counted seat; same-family
   consolidations pre-declared)?

## Required frontmatter

---
id: i150-token-B.1-gemini-alignment-r4
deliverable_id: i150-token
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: []   # list ONLY the embedded documents you actually inspected
status: completed
---

# B.1 Gemini Alignment Review (Round 4)

Use exactly these sections, in order (Template 04 fixed scaffolding, plus the slice's watch-item
section):

## 1. Architecture compliance
Constraint violations against the kickoff charter's governed-surface and read-only rules as the
recorded authorities amend them, citing the exact embedded locations.

## 2. Diagram-architecture cross-reference
Do the spec's diagrams match its prose and the charter's boundaries? Mismatches are blocking.

## 3. Roadmap alignment
Does the contract implement what issues #150/#207, the kickoff, and the recorded authorities
planned — nothing more, nothing less?

## 4. Constraint verification
A table with columns for the constraint, its source, whether it is verified, and the evidence,
covering each charter and authority constraint you checked against the embedded bytes.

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
Under this round's critical-only authority, ONLY findings you place here block.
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

----- BEGIN EMBEDDED PACKET 1/5 | repository path docs/specs/i150-token-spec.md | git blob at target 7615f9c81a729bfb1ea2271eba9036b734e7c246 -----
---
id: i150-token-spec
deliverable_id: i150-token
role: spec-author
family: claude
version: 1.7
status: ready
original_status: frozen-for-B.1-round-4
---

# Spec v1.7 — i150-token

> **STATUS: READY — prepared for freeze as the B.1 round-4 Phase-A target;
> NOT YET DISPATCHED.** Authored under the committed **Q14-B scope
> authority at `9fb05e9e`**, which resolved §5 Q14 by maintainer selection
> of path B (bounded scope expansion). This revision closes the two
> previously in-scope criticals (**B-C1**, **B-C2**) and, under the new
> bounded allowance, the **two formerly out-of-scope CRITICAL classes**
> (§0.1): C/C++ preprocessing header-names and SQL client lines. Every
> claim below is reproduced first-hand on this host.
>
> **This candidate becomes a review target only once the commit carrying
> the final audited v1.7 bytes exists.** No target SHA is stated, invented,
> or placeholdered here; B.1 round-4 board preparation is a SUBSEQUENT step
> after that target commit. The scope halt committed at `acad1a45` remains
> truthful historical evidence of the round-4 Phase-A conflict, and its
> adjudication is immutable, but it **no longer blocks this bounded
> revision**. Round 4 remains the absolute ceiling for any B or D review;
> critical findings block; routes, roles, and trust tiers are unchanged;
> no cross-round stitching.

## 0.1 Q14-B bounded scope expansion — the two classes are now IN SCOPE and CLOSED

Under the Q14-B authority at `9fb05e9e` the maintainer expanded implementation
scope for **bounded C/C++ header-name handling** and **bounded SQL-client
handling**. The two classes below were reproduced first-hand at the v1.5
target `6fa28e02` and re-reproduced first-hand for THIS revision on this host
(Apple clang 21.0.0; sqlite3 3.51.0). They are **pre-existing shipped
defects**, never v1.6/v1.7 regressions, and §4.1.2(a4)/(a5) close them.

**(1) C/C++ preprocessing header-name.** Accepted by Clang in C11 mode;
valid C23/C++17 preprocessing (`__has_include` is standard from C23/C++17
and a long-standing Clang extension in C11 mode — not claimed as strictly
ISO C11): `#if __has_include(<stddef.h/*>)` / `#endif` /
`const char *s = "octokit";` — `clang -fsyntax-only -std=c11` **rc=0**
(observed). Shipped code-only **rc=1 with the hit lost**; legacy rc=0 emits
`a39.c:3:const char *s = "octokit";`; incoming `(in_string_region, in_block)`
trace `[(F,F), (F,T), (F,T)]` — the `/*` inside the header-name is treated as
a block opener. Inside a preprocessing header-name, `/*` is NOT a comment.
The class also covers `//` inside angle header names (A40/A43), the `%:`
digraph introducer (A41), and the legacy `??=` trigraph introducer (A42).

**(2) SQL client lines.** `.print /*` / `SELECT 'octokit';` — the SQLite CLI
accepts it **rc=0 and prints both `/*` and `octokit`** (observed). Shipped
code-only **rc=1 with the hit lost**; legacy rc=0 emits
`a45.sql:2:SELECT 'octokit';`; incoming trace `[(F,F), (F,T)]`. A `.print`
dot-command's argument is literal client text, not SQL, so its `/*` opens no
comment. The psql backslash and MySQL `DELIMITER` families extend the class;
a **column-zero `#` SQLite client comment** (A48) is the mirror defect —
shipped counts the comment line AND loses the following genuine `SELECT`.

### 0.1.1 Host-evidence findings that CONSTRAIN this design

Three findings from the first-hand reproductions bound §4.1.2(a4)/(a5) and
are recorded because they falsify simpler designs:

1. **Header-names are recognized only in ACTIVE directive contexts.** Inside
   a skipped `#if 0` group Clang does NOT form a header-name pp-token, so a
   `/*` there opens a real comment. Observed: `#if 0` / `#include <a/*>` /
   `#endif` / `int x;` → `clang -fsyntax-only -std=c11` **rc=1**,
   `error: unterminated conditional directive`. The same operand under an
   ACTIVE `#if __has_include(<a/*>)` is **rc=0**. This scanner is not a
   preprocessor and cannot evaluate `#if` liveness, so (a4) shields
   recognized operands regardless of conditional liveness. Where that
   diverges from a skipped-group compiler reading it diverges **toward
   counting** (an overcount at worst), never toward suppression — the
   watch-item-safe direction, and consistent with the pre-existing
   ambiguity rule. **A43 therefore uses a `//` operand, not `/*`**, because
   `#if 0` + `#include <x/*>` is host-INVALID (rc=1) and cannot serve as a
   host-valid witness.
2. **Trigraph mode is exact, and is NOT the compiler default.** `??=if
   __has_include(<stddef.h/*>)` is **rc=0 under `-std=c11`** (strict-ISO
   mode enables trigraphs by default; Clang emits
   `warning: trigraph converted to '#' character [-Wtrigraphs]`) and
   **rc=1 under `-std=gnu11`** (the default; `warning: trigraph ignored`).
   `-std=gnu11 -trigraphs` is rc=0. A42 is therefore a **legacy
   trigraph-mode** case, pinned to the exact mode observed, and is NOT
   claimed to hold under the default `gnu11` mode.
3. **psql and MySQL were NOT executed.** `psql` is installed at
   `/opt/homebrew/bin/psql` but cannot run here — it requires a server and
   fails at connection (`FATAL: database "jonathanoh" does not exist`).
   `mysql` is **absent** from this host. A46/A47 are therefore **exact
   static contract/fixture shapes** with primary-doc grammar rationale
   (already preserved in the halt record); **no psql or MySQL execution is
   claimed**. Their SHIPPED behavior *is* executed and observed (both
   rc=1, hit lost), because that runs this repo's own scanner.

## 0. Revision record

**v1.7 (THIS revision)** — authored under the committed **Q14-B scope
authority at `9fb05e9e`**. Q14 is **RESOLVED** by maintainer selection of
path B (bounded scope expansion), so the Phase-A scope halt committed at
`acad1a45` no longer blocks this bounded revision; that halt and its
adjudication remain **truthful, immutable historical evidence** of the
round-4 Phase-A conflict. v1.7 keeps every v1.6 in-scope closure (B-C1 via
(a2), B-C2 via (a3)) byte-for-byte in contract terms and ADDS the two
bounded closures the authority permits: **(a4)** C/C++ preprocessing
header-name shielding, confined to `.c/.h/.cc/.cpp/.hpp`, and **(a5)** SQL
client-line classification, confined to `.sql`. Matrix recalculated to
**49 E2E / 49 pins / 12 self-tests / 8 mutations** (A39–A49, P39–P49, M-G,
M-H added; A1–A38/P1–P38 and M-A–M-F preserved intact and unchanged).
**B-M1 and B-M2 remain CARRIED noncritical findings — not fixed.** This
revision becomes a review target only once the commit carrying its final
audited bytes exists; no SHA is stated or placeholdered, and board
preparation is a subsequent step after that target commit.

**v1.6** (never frozen; never a review target; preserved only as the halted
candidate committed in the `acad1a45` halt package) — closed the in-scope
criticals B-C1 and B-C2, but was **PRE-FREEZE FALSIFIED** by an independent
Phase-A audit that reproduced two CRITICAL classes then lying OUTSIDE the
slice's authorized scope. Its §5 Q14 was OPEN and BLOCKING, its A.5
self-review was FAILED/HELD, and it carried a no-target/default-deny halt.
Those facts are **historical only**: Q14-B resolved the question, and v1.7
closes both classes within the bounded allowance. Durable record of the
halt: `docs/reviews/i150-token-A-r4-scope-halt-adjudication.md`.


**v1.5** (`6fa28e02`) — reviewed by B.1 round 3; the codex peer seat returned
**Reject** with one CRITICAL blocker, **B-C1**, independently
reproduced (adjudicated in
`docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md`; reproduction
preserved at `review-board/i150-token/B.1-r3-blocker-reproduction.txt`).
**v1.6 (SUPERSEDED by v1.7; never frozen, never a review target — historical detail retained below)** closed the critical **B-C1** — returned by the countable codex peer seat in the mechanically INCOMPLETE round-3 board (2/3) and independently reproduced by this orchestrator — and the
pre-freeze, independently reproduced critical **B-C2** (§0 below), and no
non-critical finding, under the maintainer's round-4 critical-only authority (round 4 is the absolute ceiling for any B
or D review; critical findings block, should-fix/major and minor findings
are carried unless executed evidence proves critical impact).

**B-C1 (CRITICAL, closed here).** v1.5 derived future Python triple state by
re-scanning `seed_region`, a subset of the shipped-compatible `count_region`
text. The shipped comment stripper is NOT triple-aware, so on a line whose
triple content contains a hash it truncates valid string content at that
hash. Reproduced first-hand at the frozen target on the valid four-line
fixture `DOC = """text " # inside"""` / `X = """` /
`# octokit real docstring body` / `"""`: py-compile rc=0; shipped code-only
rc=0 correctly emits line 3; but complete-line triple detection is **CLOSED**
while detection over the retained region `DOC = """text " ` is **OPEN**.
Seeding from that region opens phantom triple state, the next real opener is
consumed as a closer, and the genuine body hit is stripped — the specified
flow traces `[False, True, False, False]` where the shipped scanner traces
`[False, False, True, True]`. That breaches the watch item.

**The B-C1 closure is one precise count-semantic alignment correction, not a
new architecture.** v1.5's helper signature and BOTH text channels are
PRESERVED unchanged:
`_scan_code_regions(content, lang, in_block) -> (count_region, seed_region,
block_open)`. Quote/ANSI/JS and heredoc opener derivation still read
`seed_region`; A30's count-vs-seed block-tail divergence is preserved; P16's
deliberate heredoc non-backtick-consumer behavior is preserved. Its single
change (§4.1.2(a2)) makes `_scan_code_regions` **Python-triple-aware**, only
when `lang.py_triple` is true and only when the scan enters from code
context, so valid triple content is RETAINED in both channels. Because the
retained text is then faithful, `detect_open_triple(seed_region, …)` yields
CLOSED on the B-C1 line by itself — no new state channel, no second lexical
lane.

B-C1 also has a **same-line dangerous-direction witness**, reproduced
first-hand: for valid `DOC = """text " # octokit inside"""`, shipped
code-only returns **rc=1 and loses the genuine token** (legacy mode rc=0
shows it) because the count region truncates before it. Triple-aware
scanning retains the token and the row counts.

New coverage: **A34/P34** (the exact original four-line reproduction; P34
pins complete-line CLOSED vs shipped-region OPEN and the intended incoming
trace `[False, False, True, True]`, against the defective
`[False, True, False, False]`), **A35/P35** (the same-line token-loss
witness), exact-label guards, and mutation **M-F**, which reverts ONLY the
new Python-triple-aware scan behavior and is killed by A34/P34 and A35/P35.
Counts **as of v1.6** (superseded — see the v1.7 entry above and §6 for the
current 49/49/12/8): **38 end-to-end cases (A1–A38), 38 direct pins
(P1–P38), 12 self-tests (S1–S12), 6 mutations (M-A–M-F)**.
**M-E is expanded** (seed from `count_region` instead of `seed_region` at the
`precompute_line_states` call sites) so it kills A30/P21 **and** A36/P36 and
A37/P37, and A38/P38 — every count-vs-seed divergence. **M-F is not expanded**: M-F remains exclusively the Python-triple-aware revert and kills only
A34/A35/P34/P35. The two are **disjoint in their primary targets**: M-E attacks WHICH TEXT is
fed to seeding (count vs seed) and its primaries are the cases whose two channels
legitimately differ (A30/P21, A36/P36, A37/P37, A38/P38); M-F attacks HOW the single scan lexes Python triples and
its primaries are cases where both channels agree but the retained text would
be unfaithful without (a2). Per §6.4 every mutation is scored on exactly two
assertions — every named primary target failed, and every named non-dependent
control stayed green. No global "all else green" expectation is imposed
anywhere and no total failure vector is predicted; M-A takes primaries A1/A3/A5/P1
with the required disclosed overlap A37/P37 also failing, against controls
A7/A17/A23/A25/P23; M-B takes primaries A7/P2 with the required disclosed
overlap A38/P38 also failing, against control A1; and any further collateral
is recorded in Phase-C evidence but unscored and not enumerated.

**B-C2 (CRITICAL, found pre-freeze by independent audit, closed here).** The
`shebang_aware` rule retains the ENTIRE `#!` directive in `seed_region`, so
quote/triple bytes inside that directive seed phantom carried state.
Reproduced first-hand at the frozen target:

- Python-valid `#!/usr/bin/env python """` / `DOC = """` /
  `# octokit genuine docstring body` / `"""` — py-compile rc=0; shipped
  code-only **rc=1 with the genuine body hit LOST**; legacy rc=0 shows it;
  shipped `count_region` for line 1 is the full directive
  `#!/usr/bin/env python """` and the shipped incoming trace is the poisoned
  `[False, True, False, False]`.
- Bash-valid `#!/usr/bin/env bash "` / `msg="` /
  `# octokit genuine string body` / `"` — bash -n rc=0; shipped code-only
  **rc=1 with the genuine body hit LOST**; legacy rc=0 shows it; shipped
  `count_region` for line 1 is the full directive `#!/usr/bin/env bash "`.
  (Shipped shell carries no multiline-quote state at all, so its trace is
  all-False; under v1.6's carried shell quotes the retained directive quote
  would seed the same poisoned `[False, True, False, False]`.)

The two fixtures have DIFFERENT causal status and the contract does not
conflate them:

- **A36 (Python) is a LIVE shipped defect.** Shipped `py_triple` detection
  runs over the retained directive, so the directive's `"""` seeds phantom
  triple state, the real opener on line 2 is consumed as a closer, line 3 is
  not force-counted, and the hit is stripped — the shipped trace is the
  poisoned `[False, True, False, False]`.
- **A37 (Bash) fails on shipped code for a DIFFERENT reason**: shipped
  `_BASH_LIKE` carries no multiline-quote state at all (its trace is
  all-False), so line 3 is stripped by ordinary line-local comment
  handling, NOT by shebang-seeded state. A37's role is PROSPECTIVE: v1.6
  introduces carried shell quote state, and WITHOUT (a3) that new state
  would newly turn the retained shebang quote into phantom
  `[False, True, False, False]` state. A37 together with M-E proves and
  protects against that prospective regression.
- **A38 (Node/JS) is likewise a PROSPECTIVE witness, not a live shebang
  defect.** Shipped code-only rc=1 with the hit lost (legacy rc=0), but the
  shipped cause is W2 — shipped JS carries no template state at all. Shipped
  `_JS_LIKE` also inherits `shebang_aware: False` from `_C_LIKE`; v1.6 sets
  it True explicitly so (a3) governs Node hashbangs. Without that, v1.6's
  carried template state would let the retained hashbang's trailing template
  delimiter seed phantom state (poison `[F,T,F,F]` vs correct
  `[F,F,T,T]`).

Correct trace for all three of A36, A37, and A38 under v1.6 is
`[False, False, True, True]`. The
dangerous direction is the same as B-C1 — a genuine later hit suppressed —
but reached via retained shebang prose rather than truncated triple content,
which is why the no-seed rule must be generic rather than Python-only.

**The B-C2 closure (§4.1.2(a3)) is minimal.** The shebang-recognition
predicate is preserved EXACTLY. When `shebang_aware` is set and the scan
reaches the recognized `#!` case from non-block/code context,
`_scan_code_regions` returns `count_region` = the FULL original content,
`seed_region` = `""` (no opener-capable bytes), `block_open` = `False`.
The public wrapper still counts every directive byte, so counting is
unchanged. It applies generically to every shebang-aware route; YAML-like
files are behaviorally inert because they carry no state. Stated plainly:
**shebang directives are countable but are never a source of triple, quote,
or heredoc state.** New coverage **A36/P36** (Python), **A37/P37** (Bash), and **A38/P38**
(Node/JS).

This is the **second named count-vs-seed divergence**, alongside A30's
unterminated-block ambiguity tail. Any "sole divergence" or
"identical-except-one" framing is REMOVED.

Codex's non-critical findings **B-M1** (end-to-end failure messages do not
name which assertion dimension failed) and **B-M2** (`shasum` absent from the
§3 host-tool list) are **NOT addressed in this critical-only repair**; they
are carried per the round-4 authority and remain open.

### Prior revision record (v1.5 and earlier)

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
JS-template state across physical lines with proven-code seeding — made
faithful for Python by the triple-aware count+seed correction of §4.1.2(a2)
(B-C1) and kept free of directive-seeded phantom state by §4.1.2(a3)
(B-C2) — add the two bounded Q14-B closures, C/C++ preprocessing
header-name shielding on `.c/.h/.cc/.cpp/.hpp` only (§4.1.2(a4)) and SQL
client-line classification on `.sql` only (§4.1.2(a5)), each preserving
ordinary C/SQL block comments — plus a current-line-and-sticky ambiguity
fallback for unsupported grammar and a portable, active-doc-complete
issue-187 sweep, all proven by deterministic fixtures and eight mutations.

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
      split with **Python-triple-aware count+seed scanning** (§4.1.2(a2),
      the B-C1 correction: valid triple content is retained in both
      channels so seed-region opener detection is faithful);
      shebang directives countable but never state-bearing across the
      BASH/PY/HASH routes plus explicitly shebang-aware JS (§4.1.2(a3), the
      B-C2 correction); current-line + sticky `AMBIGUOUS_OPEN`; shell single-quote and
      escaped-backtick alignment; triple-close parity; heredoc terminator
      exactness and unsupported-form fallback; unavailable-state
      force-count; YAML config split; **and the two Q14-B bounded
      additions — C/C++ preprocessing header-name shielding confined to
      `.c/.h/.cc/.cpp/.hpp` (§4.1.2(a4)) and SQL client-line classification
      confined to `.sql` (§4.1.2(a5))**, both integrated into the existing
      single scan as bounded helpers.
- [x] `examples/grep-code-only-comment-aware-fixture.sh` — 49 new
      deterministic end-to-end cases (labels `[i150]`, §6.1).
- [x] `examples/strip-comments-invariant-fixture.py` — 49 new direct-import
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
   heredocs), triple string (including one whose content holds an escaped
   delimiter), or JS/TS template literal is reported by code-only mode with
   its file and line, exactly as legacy mode reports it (A1, A3, A5, A7,
   A17, A25, A26, A27, A31, A32, A33). Two further Python-triple cases are
   required by B-C1: (a) a later real triple-body hit is still reported when
   an EARLIER physical line closed a triple whose own content contained a
   hash (A34); and (b) a token appearing inside valid triple content AFTER a
   hash on the same physical line is retained and reported rather than
   truncated away (A35). A gate token on a later line inside a genuine triple or quoted string is likewise reported when the file begins with a shebang directive whose own bytes contain a triple, quote, or template delimiter (A36, A37, A38).
2. A gate token in an ordinary comment on the physical line after a string
   region closes is not reported (A2, A4, A8; the same-closing-line
   overcount is documented, not reported as a defect).
3. Where the tokenizer meets grammar it does not support — template
   interpolation, embedded command substitution or parameter expansion
   inside an open double quote, substitution inside an open backtick, or
   an unrecognized heredoc introducer — the trigger's own line and every
   later line of that file are reported when matched (A18, A21, A22, A24,
   A28), and escaped forms of those triggers change nothing (A23).
4. Text that only ever appeared inside a proven comment — or inside a
   recognized shebang directive, which is counted but never state-bearing —
   cannot create, invert, or reopen string state on any later line
   (A10–A13, A20, A30, **A36, A37, A38**) — including a directive that carries a triple, quote, or template delimiter.
5. The issue-187 sweep exits one when stale wording exists on any live
   surface including the readme, roadmap, either manifest root, live
   trackers, or an active v2 spec (S2–S4, S11, S12); exits zero on a clean
   tree whose excluded historical records still hold truthful stale-era
   wording (S1, S5); and exits with the backend's own nonzero status plus
   a backend-naming diagnostic when the backend or a listed path fails
   (S9, S10) — on any host, with or without ripgrep installed (S6–S8).

6. **(Q14-B, C/C++.)** In a `.c`, `.h`, `.cc`, `.cpp`, or `.hpp` file, a
   `/*` or `//` appearing inside a recognized preprocessing header-name
   operand — an include-style directive operand or a header-probe
   expression operand, reached through one of the recognized preprocessing
   introducers (`#`, `%:`, or the legacy trigraph form); the exact
   recognized set is fixed in §4.1.2(a4) — does not introduce a comment:
   those bytes are still reported when matched, no comment state opens, and
   a later genuine code hit is still reported (A39, A40, A41, A42, A43).
   Ordinary comment behavior resumes immediately after the operand's
   closing `>`, so a real block comment later on that same line still
   opens, suppresses its own body, and releases at its close (**A44**, the
   C preservation control). An arbitrary `<…>` outside those recognized
   contexts behaves exactly as it does today (P40); an operand that never
   closes on its physical line is reported rather than dropped, and opens
   no comment state (P41); a line that begins inside an already-open block
   comment keeps today's behavior, the open comment remaining authoritative
   until its own close (P42); and `.go`, `.java`, and `.rs` files are
   unaffected (P39).
7. **(Q14-B, SQL.)** In a `.sql` file, on a line that does not begin inside
   an open block comment, a column-zero SQLite dot command, psql backslash
   meta-command, or MySQL `delimiter` keyword is client text rather than
   SQL: its literal `/*` or `//` argument is still reported when matched on
   that line, but it cannot affect any later line, so a following genuine
   `SELECT` hit is still reported (A45, A46, A47). A column-zero SQLite `#`
   client comment is treated as the comment it is: its own token is not
   reported, and it cannot affect the SQL that follows, so the following
   `SELECT` hit is reported (A48). Ordinary `--` comments and real
   multiline `/* … */` blocks behave exactly as before (**A49**, the SQL
   preservation control), and a line that begins inside an open block
   comment is never treated as client text (P49).

Out of scope (rationale in §9):

- `scripts/grep-code-only.sh` and every read-only verifier/registration
  surface (interface, exit semantics, ERE engine, legacy mode unchanged).
- Any AST/parser dependency or grammar emulation — unsupported grammar is
  handled by the ambiguity state, never parsed. The two Q14-B allowances
  are bounded RECOGNITION only: they add no evaluation semantics, no `#if`
  liveness analysis, and no dialect grammar beyond the exact forms named in
  §4.1.2(a4)/(a5).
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
- Governing authority for THIS revision: the committed **round-4
  critical-only authority record at `7557989a`** (recorded append-only in
  `docs/trackers/i150-token.md` and `docs/logs/2026-07-14_i150-token.md`):
  B.1 round 4 is authorized and is the ABSOLUTE CEILING for any B or D
  review; critical findings block, while should-fix/major and minor
  findings are carried unless their executed evidence proves critical
  impact. Routes remain frozen (codex peer, gemini alignment through AGY,
  attested NeuralWatt/OpenCode GLM adversarial).
- Preserved immutable prior attempts and evidence, none of which carries
  into round 4:
  - round-1 board evidence (`fd76bde2`, `35e9e41c`, `349e8fbd`);
  - the **round-2 orchestrator-kill attempt** — one coordinated wave was
    dispatched after green preflights and all three wrappers were killed at
    a host turn boundary before any seat completed (0/3 countable; no
    result, receipt, verdict, or attestation), preserved with its wrapper
    partials and adjudicated in
    `docs/reviews/i150-token-B.1-r2-orchestrator-kill-adjudication.md`;
  - the **round-3 coordinated attempt batch and its evidence** — one dispatched
    wave that was mechanically **INCOMPLETE: 2/3 countable**. The codex peer
    seat completed and returned **Reject** on critical **B-C1** (plus two
    minor findings); the gemini/AGY alignment seat completed and returned
    **Approve**; the attested GLM adversarial seat **failed**
    (`malformed-output`: exit 0 with zero stdout bytes, no verdict artifact,
    no receipt, no S6a attestation) and is **uncountable**. **No complete
    board and no canonical verdict exist for round 3.** The orchestrator
    independently reproduced B-C1 first-hand; the reproduction is preserved
    at `review-board/i150-token/B.1-r3-blocker-reproduction.txt` and the
    failed-gate record at
    `docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md`;
  - the falsified targets `2d4675be` (v1.1), `a0f2e2c1` (v1.2, including its
    draft prep files), `9b68dba4` (v1.3), `d6c8558c` (v1.4), and the
    **falsified v1.5 target `6fa28e02`** — falsified by the countable codex
    peer seat's executed critical B-C1 (independently reproduced) together
    with the mechanically incomplete 2/3 board, NOT by any whole-board
    rejection. THIS v1.7 revision replaces it as the Phase-A contract once
    the commit carrying v1.7's final audited bytes exists; until that commit
    exists there is no round-4 target to bind.
- WIP parts bin (read-only): `414d85dc…`, three permitted #150 paths only.
- Host tools: bash, git, python3, POSIX `grep -E`, optionally `rg`, and
  (authoring-time only) `node --check` for JS repro verification.
- **Board preparation is a SUBSEQUENT step.** §5 Q14 is RESOLVED (Q14-B at
  `9fb05e9e`), so this contract is preparable for freeze — but it becomes a
  **review target only once the commit carrying its final audited v1.7 bytes
  exists**. No target SHA is stated, invented, or placeholdered here. No B.1
  round-4 intent or prompt packet may be generated, and no seat dispatched,
  until that target commit exists; the packet then binds to that commit's
  SHA. Round 4 remains the absolute ceiling for any B or D review, critical
  findings block, routes/roles/trust tiers are unchanged, and no cross-round
  stitching is permitted.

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

All eight blobs remain byte-identical to base `8e3b9e64` — this Phase-A
revision changes **no product byte**. **The B.1 round-4 review target does
not exist yet**: it is the commit that will carry v1.7's final audited
bytes, and no SHA of it is stated or placeholdered here. The superseded v1.5
target `6fa28e02` is the commit B.1 round 3 attempted against; that round was
mechanically incomplete (2/3 countable) and the target was FALSIFIED by the
countable codex peer seat's executed critical B-C1, not by a whole-board
rejection. It is preserved immutably and is not the round-4 target. Phase C
may change only the four governed paths above; (a4) and (a5) are integrated
into `scripts/_lib/strip_comments.py` and exercised through the existing
fixture surfaces — **no new implementation path is added**.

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
escaped-triple false close on a carried line (A31), escaped-triple false close on the opener line itself (A33), and ANSI-C misclose (A25). A34 is the B-C1 four-line reproduction: shipped code-only ALREADY emits its line 3 (rc=0), so A34 pins that v1.6 preserves that correct behavior where v1.5's region-derived seeding would have regressed it. A35 is the same-line dangerous-direction witness that DOES fail on main: shipped code-only rc=1 loses the genuine token (legacy rc=0 shows it) because the non-triple-aware stripper truncates before it. The B-C2 witnesses differ in causal status and §4.0 does not conflate them. **A36 (Python) is a LIVE shipped defect**: it is py-compile-valid, shipped code-only rc=1 with the genuine hit lost while legacy rc=0 shows it, and the retained directive really does poison state on shipped code via phantom triple state (trace `[F,T,F,F]`). **A37 (Bash) and A38 (Node/JS) are shipped-fail W1/W2 controls**: they also fail on shipped code (rc=1, legacy rc=0) but for the ORIGINAL missing-carried-state reason (shipped Bash carries no multiline quotes; shipped JS carries no templates), NOT shebang poisoning; they are PROSPECTIVE witnesses that v1.6's new carried state would newly poison without (a3), and M-E protects that boundary.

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
| `_JS_LIKE` (new; `.js .mjs .cjs .ts .tsx .jsx`) | `{**_C_LIKE, multiline_quotes: {"`"}, template_interpolation_sticky: True, shebang_aware: True}` | carry template state; `${` while a template is open goes sticky; **`shebang_aware` is set explicitly** (it is NOT inherited from `_C_LIKE`, which is False) so (a3) governs Node hashbangs — A38/P38 |
| `_HASH_LIKE` (new; `.yaml .yml .toml .cfg .ini .conf`) | `line ["#"], block [], shebang_aware True, shell_hash True, heredoc False, multiline_quotes set()` | boundary-aware hash comments retained; NO heredoc, quotes, sq-literal, or ANSI rules |
| `_CPP_LIKE` (new; **exactly** `.c .h .cc .cpp .hpp`) | `{**_C_LIKE, cpp_header_names: True}` | **split out of `_C_LIKE` by this revision.** ONLY these five extensions enable the §4.1.2(a4) preprocessing header-name capability. Nothing else about `_C_LIKE` changes for them |
| `_C_LIKE` (`.go .java .rs`) | unchanged; `cpp_header_names` absent/False | `.go/.java/.rs` stay on the existing NON-header-name C-like route — they have no preprocessing header-name grammar, so (a4) must never fire for them (P39 pins the routing split). **No broad grammar is added to any route** |
| `_SQL_LIKE` (`.sql`) | `sql_client_lines: True` | enables the §4.1.2(a5) bounded SQL client-line classifier. `multiline_quotes: set()` and the ordinary `--` / `/* … */` rules are UNCHANGED |
| `_PY_LIKE`, `_C_LIKE`, `_SQL_LIKE` | `multiline_quotes: set()` | no carried quote state |

#### 4.1.2 Scanning model

**(a) One scan, two text channels, one wrapper.** The private helper

```
_scan_code_regions(content, lang, in_block)
    -> (count_region, seed_region, block_open)
```

produces: `count_region` — the conservative comment-strip result used for
matched-row counting, byte-compatible with shipped behavior EXCEPT the
pinned alignment corrections (shell plain-single-quote literalness, ANSI-C
awareness, escaped-backtick handling, and the Python-triple awareness of
(a2)); and `seed_region` — the proven-code, opener-capable subset used exclusively
for future-state seeding. It has **two named divergences** from
`count_region` (there is no "sole divergence"): (i) the unterminated-block
ambiguity tail is EXCLUDED (A30/P21); and (ii) a recognized shebang
directive contributes **no** seed bytes at all per (a3) (A36/P36, A37/P37,
A38/P38). The
public `find_code_region(content, lang, in_block) -> (count_region,
block_open)` is a projection-only compatibility wrapper over the same scan
(P32); it has no logic of its own.

Every opener continues to be derived from `seed_region` text —
`detect_open_triple(seed_region, …)`, `_scan_heredoc_openers(seed_region)`,
`detect_open_multiline_quote(seed_region, "", lang)`. There is no second lexical lane and no separate event channel. Seeding is
sound because of TWO complementary rules working together: **(a2) retains
faithful Python-triple text** so what is scanned is what the line really
says, and **(a3) excludes recognized directive prose and its state** so
non-code header bytes never seed anything. Neither alone suffices — (a2)
without (a3) leaves directive prose seeding (A36–A38); (a3) without (a2)
leaves truncated triple text seeding (A34/A35).

**(a2) Python-triple-aware scanning (the B-C1 alignment correction).**
Active ONLY when `lang.py_triple` is true (i.e. `_PY_LIKE`) and ONLY when
the scan enters a position from code context. Rules, in order:

1. A `'''` or `"""` delimiter is recognized BEFORE ordinary single/double
   quote handling, so `"""` opens a triple region rather than an empty
   `""` plus a stray `"`.
2. While a triple region is open, every comment leader, every block-comment
   opener, and every ordinary quote delimiter is **inert** — none can
   truncate the line or open a nested span.
3. Only the MATCHING triple delimiter closes the region, and a close
   candidate is ignored when preceded by an ODD number of consecutive
   backslashes; even (including zero) closes (the same parity rule
   `scan_triple_close` applies on carried lines — A31/P24, A33/P33).
4. Opener candidates encountered while NO triple is open are NOT
   parity-gated.
5. After a close, the same scan continues in ordinary code context, so a
   later real `#` comment on that physical line truncates normally.
6. Valid triple content is RETAINED in BOTH `count_region` and
   `seed_region`.

This is a count-semantic alignment correction of exactly the kind already
pinned in §4.1.4(2c), scoped to Python-family files. Consequences: the B-C1
line's hash is inert triple content, so the line retains its full valid text
in both channels; `detect_open_triple(seed_region, …)` on that text is
CLOSED, matching complete-line truth; the genuine later opener is not
consumed and the body hit force-counts (A34/P34). The same-line token
`# octokit inside` inside the triple is retained rather than stripped, so
the row counts (A35/P35). Proven comment exclusion is unaffected: a triple
fragment that appears inside a real comment is never scanned from code
context, because rule 5's continuation stops at the proven leader — A12 and
A20 keep their exact behavior.

**(a3) Shebang directives are countable but never state-bearing (the B-C2
correction).** The existing shebang-recognition predicate is preserved
EXACTLY — no change to which lines are recognized.

When `lang.shebang_aware` is true and the scan reaches the recognized `#!`
case from non-block (code) context, `_scan_code_regions` returns:

| output | value |
|---|---|
| `count_region` | the FULL original `content`, unchanged (every directive byte counts) |
| `seed_region` | `""` — no opener-capable bytes are contributed |
| `block_open` | `False` |

`find_code_region`'s projection is therefore byte-identical to shipped
behavior for shebang lines: counting is untouched and a gate token in the
directive still matches. Only seeding changes. The rule applies **generically to every shebang-aware route** — the existing
`_BASH_LIKE`, `_PY_LIKE`, and `_HASH_LIKE`, plus `_JS_LIKE`, which v1.6 makes
explicitly shebang-aware; YAML-like files are behaviorally inert because they
carry no state at all.
Stated explicitly: **a shebang directive is countable but is never a source
of triple-string, quote, ANSI, or heredoc state.** Direction: withholding
seed bytes can only ever FAIL TOWARD COUNTING — it cannot open a region that
suppresses a later row.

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

**(a4) C/C++ preprocessing header-name shielding (Q14-B; closes class 1).**
Active **only** when `lang.cpp_header_names` is True (`_CPP_LIKE`:
`.c .h .cc .cpp .hpp`) and **only** when the line is entered from
non-block/code context (`in_block` False). One bounded helper,
`_scan_cpp_header_name(text, i) -> end_index | None`, is integrated into the
existing single scan — **no AST, no parser, no second lexical lane**.

*Recognition (exhaustive; nothing else is shielded).* Before ordinary `//`
and `/*` recognition, the scan lexes an angle operand **only** in these
contexts:

1. a **direct** `#include`, `#include_next`, or `#embed` directive operand;
2. an `__has_include`, `__has_include_next`, or `__has_embed` operand
   appearing in a preprocessing-directive expression;
3. reached through a recognized preprocessing introducer at the start of the
   directive: `#`, the `%:` digraph, or the legacy `??=` trigraph form
   (A41/A42; the trigraph form is legacy — see §0.1.1 finding 2).

*Behavior inside a recognized `<…>` span.* `//` and `/*` are **inert**: they
introduce nothing. The entire span's bytes remain in **both**
`count_region` and `seed_region` (A39/A40/A41/A42/A43). Ordinary comment
scanning **resumes immediately after the closing `>`**, so a real block
comment later on the same line still opens and carries normally — the
dedicated C preservation control **A44/P44** pins exactly this.

*Non-recognition.* An arbitrary `<…>` outside those exact directive
contexts is **never** shielded — a less-than operator, a C++ template
argument list, or a stray angle pair keeps shipped behavior verbatim
(P40 pins the negative).

*Unterminated / spliced operands.* If a recognized angle header name does
not close on the physical line, or is line-spliced beyond the supported
physical-line grammar, the scan **fails toward counting** via the existing
`AMBIGUOUS_OPEN` sticky mechanism (`_sticky_trigger`): the row counts, and
**no phantom block state is opened and no later hit is suppressed**
(P41 pins this; the sticky sentinel is reused, not re-invented).

*Block authority is unchanged.* Recognition applies only when entering from
non-block/code context; a genuinely open C block comment stays authoritative
until its own close (A44 second half; P42).

*Disclosed conservative divergence.* Per §0.1.1 finding 1, a real
preprocessor forms header-name tokens only in ACTIVE directive contexts,
while this scanner cannot evaluate `#if` liveness. (a4) therefore shields
recognized operands regardless of conditional liveness. In a skipped group
this counts bytes a compiler would treat as a comment — an **overcount**,
the watch-item-safe direction, never a suppression. This is disclosed here
and in §12, not hidden.

**(a5) SQL client-line classification (Q14-B; closes class 2).** Active
**only** when `lang.sql_client_lines` is True (`_SQL_LIKE`: `.sql`) and
**only** when the physical line is entered with `in_block` **False**. One
bounded helper, `_classify_sql_client_line(text) -> kind | None`, integrated
into the same single scan.

*Recognition at column zero only* (nothing indented is a client line):

| Form | Example | Kind |
|---|---|---|
| SQLite dot command | `.print /*` | executable |
| psql backslash meta-command | `\echo /*` | executable |
| MySQL `delimiter` keyword, ASCII-case-insensitive, followed by whitespace or EOL | `delimiter /*` | executable |
| SQLite column-zero `#` client comment | `# octokit /*` | client-comment |

The MySQL `\d` command alias is covered by the backslash rule above; no
other dialect grammar is added.

*Executable client-command lines* return `count_region` = **the full
original line**, `seed_region` = `""`, `block_open` = **False**. Their
literal `//` or `/*` arguments therefore **count on that line** but can
never seed or carry language state (A45/A46/A47, P45–P47).

*SQLite column-zero `#` client comments* return `count_region` = `""`,
`seed_region` = `""`, `block_open` = **False**: a token inside the client
comment does **not** count, and its text cannot poison the SQL that follows
(A48/P48). Host-confirmed: `sqlite3` prints only the `SELECT` output for
that fixture, so the `#` line is genuinely a comment — dropping it is not a
suppression of code.

*Block authority is unchanged.* If `in_block` is True the line is **not**
classified at all; a real open SQL block comment stays authoritative
(P49 second half).

*Preservation.* Ordinary SQL `--` comments and multiline `/* … */` behavior
are **exactly** preserved; the dedicated SQL preservation control
**A49/P49** pins it. **No raw-SQLite work, no client execution or runtime
integration, and no unrelated dialect grammar** is added (§9).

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
   block_open)`; seed every opener FROM `seed_region` ONLY — the
   parity-aware `detect_open_triple(seed_region, …)` (faithful because of
   §4.1.2(a2): valid triple content is retained, so an opener line whose
   triple holds a hash reads CLOSED — A34/P34 — and an escaped delimiter
   keeps it OPEN — A33/P33), `_scan_heredoc_openers(seed_region)`, and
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

1. **Opener seeding from `seed_region` only** (which contributes nothing for
   a recognized shebang directive — (a3)/A36/A37/A38) (A10–A13, A30, P8–P11,
   P21, P36–P38);
   fixes the shipped comment-seeded triple inversion (A12).
2. **Re-derivation deviations, each pinned:** (a) YAML `shebang_aware`
   retained; (b) close-tails (quote AND triple) re-enter code context
   through the comment stripper before seeding (A20); (c) **alignment
   corrections to the shipped comment stripper** — the ONLY departures
   from shipped byte-compatibility in count semantics, each pinned:
   shell plain single quotes literal (`sq_literal`, A19/P14; scoped to
   `_BASH_LIKE` — Python/C/SQL/YAML unchanged, P15); `$'…'`
   escape-honoring (A25/P23); backslash-escaped backticks do not close a
   backtick span (A29/P31); and Python-triple-aware scanning per §4.1.2(a2)
   (A34/P34, A35/P35 — the B-C1 correction); and the (a3) directive rule, countable-but-never-state-bearing across BASH/PY/HASH plus explicitly shebang-aware JS (A36–A38, P36–P38 — the B-C2 correction). Heredoc detection consumes single-quote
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

Add the 49 `[i150]` end-to-end cases of §6.1 (existing `assert` helper;
existing cases byte-identical). Every multi-line JS/shell/python input
shape in §6.1 was verified with `node --check`, `bash -n`, or a Python
compile at authoring time; the Q14-B C shapes (A39–A44) were verified with
`clang -fsyntax-only` and the SQL shapes (A45, A48, A49) with `sqlite3`
(A46/A47 are static contract shapes — psql/mysql are not executable on this
host, §0.1.1 finding 3). Every fails-on-main case was reproduced at the
shipped entry point (rc=1, or rc=0 with the wrong rows for A48) before
freezing; the two preservation controls A44 and A49 already pass on shipped
and must stay green.

### 4.3 Component 3 — `examples/strip-comments-invariant-fixture.py` (MODIFY)

Add the 49 `[i150]` direct-import pins of §6.2. The YAML routing pin is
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

Q1–Q4 resolved at v1.0; Q5–Q8 at v1.1; Q9–Q13 at v1.2, and **Q14 at v1.7**
(all preserved in the immutable history of those revisions). **No question
is open; none is blocking.**

**Q14 — RESOLVED by Q14-B at `9fb05e9e`.** The question asked whether to
narrow the invariant/backlog the two reproduced CRITICAL classes (path A) or
to expand scope with new bounded implementation authority (path B). The
maintainer explicitly **authorized path B: expand implementation scope for
bounded C/C++ header-name and SQL-client handling.**

Resolution as implemented by this revision:

- The allowance is an **explicit grammar/scope allowance WITHIN the existing
  four governed implementation paths and their existing fixture surfaces**
  (§3.1, §9). It does **not** authorize an AST/parser dependency, broad
  unrelated language grammar, raw-SQLite backlog work, new
  schema/runtime/provider/receipt behavior, or any new implementation path.
- Both reproduced dangerous-direction classes are **closed** — §4.1.2(a4)
  for C/C++ preprocessing header-names, §4.1.2(a5) for SQL client lines —
  and normal multiline C/SQL block comments are **preserved** and pinned by
  the dedicated controls A44/P44 (C) and A49/P49 (SQL).
- The invariant is **not** narrowed: no carve-out was taken, and the
  absolute `watch_item` stands unamended (§8).

The scope halt at `acad1a45` remains truthful historical evidence of the
conflict that produced Q14; it does not block this revision. Durable
record of the halt: `docs/reviews/i150-token-A-r4-scope-halt-adjudication.md`.

## 6. Test Strategy

### 6.1 End-to-end cases (comment-aware fixture; PASS label prefix `[i150]`; count 49)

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
| A34 | `closed same-line triple containing a hash does not seed phantom state; the later real docstring body counts` | `DOC = """text " # inside"""` ⏎ `X = """` ⏎ `# octokit real docstring body` ⏎ `"""` (py-checked) | rc0; line 3 emitted (**B-C1 reproduction; shipped rc=0 is already correct and must be preserved**: triple-aware scanning retains the line's valid content so `detect_open_triple(seed_region, …)` reads CLOSED; v1.5's truncated region read OPEN, seeded phantom state, and stripped the hit) |
| A35 | `same-line triple content holding the token is retained, not truncated at the hash` | `DOC = """text " # octokit inside"""` (one line, py-checked) | rc0; line 1 emitted (**shipped rc=1 reproduced — dangerous direction, token LOST**: the shipped count region truncates before the token while legacy mode rc=0 shows it; triple-aware scanning retains it) |
| A36 | `python shebang directive is counted but seeds no triple state; the real docstring body counts` | `#!/usr/bin/env python """` ⏎ `DOC = """` ⏎ `# octokit genuine docstring body` ⏎ `"""` (py-checked) | rc0; line 3 emitted (**shipped rc=1 reproduced — dangerous direction, hit LOST**: legacy rc=0 shows it; the shipped `count_region` for line 1 is the full directive and the shipped incoming trace is the poisoned `[False, True, False, False]`; with (a3) the directive contributes no seed bytes and the trace is `[False, False, True, True]`) |
| A37 | `shell shebang directive is counted but seeds no quote state; the real string body counts` | `#!/usr/bin/env bash "` ⏎ `msg="` ⏎ `# octokit genuine string body` ⏎ `"` (bash-checked) | rc0; line 3 emitted (**shipped rc=1 reproduced — dangerous direction, hit LOST**: legacy rc=0 shows it; the shipped `count_region` for line 1 is the full directive; shipped shell carries no quote state so its trace is all-False, but under v1.6 carried shell quotes the retained directive quote would seed the poisoned `[False, True, False, False]`; with (a3) the trace is `[False, False, True, True]`) |
| A38 | `node hashbang ending in a template delimiter is counted but seeds no template state; the real template body counts` | `#!/usr/bin/env node `` ⏎ `const x = `;` ⏎ `// octokit genuine template body` ⏎ ``;` (node --check rc=0) | rc0; line 3 emitted (**shipped rc=1 reproduced; legacy rc=0 shows it — but the shipped cause is W2 (shipped JS carries NO template state at all), NOT live shebang poisoning.** A38 is PROSPECTIVE: shipped `_JS_LIKE` inherits `shebang_aware: False` from `_C_LIKE`, so under v1.6 carried template state WITHOUT (a3) the retained hashbang delimiter would seed phantom template state, line 2 would consume it, and line 3 would drop — poison `[F,T,F,F]` vs correct `[F,F,T,T]`) |
| A39 | `c header-name /* does not open a phantom block; later genuine hit counts` | `#if __has_include(<stddef.h/*>)` ⏎ `#endif` ⏎ `const char *s = "octokit";` (clang -std=c11 rc=0) | rc0; line 3 emitted (**shipped rc=1, hit LOST**) |
| A40 | `c header-name // is inert; same-line header-name token is retained and counts` | `#if __has_include(<x//octokit>)` ⏎ `#endif` ⏎ `const char *s = "plain";` (clang -std=c11 rc=0) | rc0; line 1 emitted (**shipped rc=1, hit LOST**) |
| A41 | `%: preprocessing introducer shields the header name identically` | `%:if __has_include(<stddef.h/*>)` ⏎ `%:endif` ⏎ `const char *s = "octokit";` (clang -std=c11 rc=0) | rc0; line 3 emitted (**shipped rc=1, hit LOST**) |
| A42 | `legacy ??= trigraph introducer shields the header name identically` | `??=if __has_include(<stddef.h/*>)` ⏎ `??=endif` ⏎ `const char *s = "octokit";` — **legacy trigraph mode only**: `clang -std=c11` rc=0 (strict-ISO enables trigraphs; warns `trigraph converted`), `clang -std=gnu11` rc=1 (`trigraph ignored`) | rc0; line 3 emitted (**shipped rc=1, hit LOST**) |
| A43 | `direct include-like angle operand is shielded in an inactive group` | `#if 0` ⏎ `#include <x//octokit>` ⏎ `#endif` ⏎ `const char *s = "plain";` (clang -std=c11 rc=0; `//` operand — the `/*` variant is host-INVALID, §0.1.1) | rc0; line 2 emitted (**shipped rc=1, hit LOST**) |
| A44 | `after a recognized > a real /* opens and carries (C PRESERVATION CONTROL)` | `#if __has_include(<stddef.h>) /* opener` ⏎ `octokit_in_comment` ⏎ `*/` ⏎ `#endif` ⏎ `const char *t = "octokit";` (clang -std=c11 rc=0) | rc0; **line 5 only** — body suppressed, post-close counts (**shipped ALREADY passes; must stay green**) |
| A45 | `sqlite .print client command cannot poison the following SELECT` | `.print /*` ⏎ `SELECT 'octokit';` (sqlite3 rc=0, prints `/*` and `octokit`) | rc0; line 2 emitted (**shipped rc=1, hit LOST**) |
| A46 | `psql backslash meta-command cannot poison the following SELECT` | `\echo /*` ⏎ `SELECT 'octokit';` — **static contract shape; no psql execution claimed** (§0.1.1 finding 3) | rc0; line 2 emitted (**shipped rc=1, hit LOST — shipped behavior IS executed**) |
| A47 | `mysql delimiter client command cannot poison the following SELECT` | `delimiter /*` ⏎ `SELECT 'octokit';` — **static contract shape; no mysql execution claimed** (absent from host) | rc0; line 2 emitted (**shipped rc=1, hit LOST — shipped behavior IS executed**) |
| A48 | `sqlite column-zero # client comment is dropped and cannot poison the SELECT` | `# octokit /*` ⏎ `SELECT 'octokit';` (sqlite3 rc=0, prints only `octokit`) | rc0; **line 2 only** — line 1 dropped, line 2 counts (**shipped rc=0 emits line 1 ONLY: counts the comment AND loses the SELECT**) |
| A49 | `ordinary real SQL block comment still suppresses its body (SQL PRESERVATION CONTROL)` | `/* block opens here` ⏎ `octokit_in_body` ⏎ `*/` ⏎ `SELECT 'octokit';` (sqlite3 rc=0, prints only `octokit`) | rc0; **line 4 only** — body suppressed, post-close counts (**shipped ALREADY passes; must stay green**) |

Note (audit clarification): A2/A4/A8 drop a comment on the physical line
AFTER the closer. A comment-only match on the closing line itself is
emitted whole — the tool emits matched physical lines, and a line that
starts inside a string force-counts; this is a documented conservative
overcount, not a defect.

Mutation targets: A1→M-A; A7→M-B; A18+A21+A22+A24+A28→M-C; A19→M-D;
A30+A36+A37+A38→M-E (primary); A34+P34+A35+P35→M-F (primary). M-A primaries are A1/A3/A5/P1 against controls A7/A17/A23/A25/P23; M-B primaries are A7/P2 against control A1; M-D primaries are A19/P19/P14 against controls A1/A7/P16. A37/P37 is a required disclosed overlap of M-A and A38/P38 of M-B — each MUST also fail. Per §6.4 each mutation is scored on exactly two assertions — every named primary target failed, and every named non-dependent control stayed green — with no global "all else green" expectation and no predicted total failure vector; collateral beyond the named sets is recorded in Phase-C evidence but unscored. **Only M-E and M-F carry a disjointness claim, and they are disjoint in their primaries**: M-E attacks WHICH TEXT reaches seeding (count vs seed) and its primaries are the cases whose channels legitimately differ (A30/P21, A36/P36, A37/P37, A38/P38); M-F attacks HOW the one scan lexes Python triples and its primaries are the cases where both channels agree but retained text would be unfaithful without (a2) (A34/A35/P34/P35). Neither kills the other's primaries. No disjointness is claimed for M-A/M-B: M-A and M-B remove the carried state A37/A38 depend on, so those overlaps are disclosed and required rather than denied.

### 6.2 Direct-import pins (invariant fixture; PASS label prefix `[i150]`; count 49)

| # | Pin |
|---|---|
| P1 | shell config carries exactly the three delimiters `' " \`` in `multiline_quotes` |
| P2 | `.js`/`.ts` route to a config whose `multiline_quotes` is exactly the backtick AND whose `shebang_aware` is True (explicitly set, not inherited from `_C_LIKE`) |
| P3 | `.go`/`.java`/`.rs` keep `_C_LIKE` with empty `multiline_quotes` and `shebang_aware` False |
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
| P34 | B-C1 four-line reproduction: with §4.1.2(a2) both `count_region` AND `seed_region` for the A34 opener line equal the COMPLETE original first line byte-for-byte (nothing truncated at the hash), whereas the shipped non-triple-aware region is `DOC = """text " `; `detect_open_triple` on the complete line is CLOSED and on the shipped region is OPEN, while the retained `seed_region` yields CLOSED; and precompute's incoming force-count trace is `[False, False, True, True]` — the body line force-counts (v1.5's region-derived seed traced the defective `[False, True, False, False]`) |
| P35 | same-line retention: `_scan_code_regions` on the A35 line retains the full valid triple content — the token survives in BOTH `count_region` and `seed_region` — where the shipped stripper truncates at `DOC = """text " `; the line's triple state is CLOSED and no state is seeded |
| P36 | B-C2 python shebang: `_scan_code_regions` on the A36 directive line returns `count_region` EQUAL to the full original directive `#!/usr/bin/env python """` byte-for-byte, `seed_region == ""`, and `block_open` False; `find_code_region`'s projection is byte-identical to shipped; precompute's incoming force-count trace over the A36 file is `[False, False, True, True]` (the shipped/poisoned trace is `[False, True, False, False]`) |
| P37 | B-C2 shell shebang: `_scan_code_regions` on the A37 directive line returns `count_region` EQUAL to the full original directive `#!/usr/bin/env bash "` byte-for-byte, `seed_region == ""`, and `block_open` False; precompute's incoming force-count trace over the A37 file is `[False, False, True, True]` (seeding from the retained directive would poison it to `[False, True, False, False]`) |
| P38 | B-C2 node hashbang: `_scan_code_regions` on the A38 directive line returns `count_region` EQUAL to the full original directive byte-for-byte, `seed_region == ""`, `block_open` False; precompute's incoming force-count trace over the A38 file is `[False, False, True, True]` (seeding the retained hashbang delimiter under carried template state would poison it to `[False, True, False, False]`) |
| P39 | (a4) routing split: `.c/.h/.cc/.cpp/.hpp` resolve to a config with `cpp_header_names` True, while `.go/.java/.rs` resolve to a config where it is absent/False — `_scan_cpp_header_name` never fires for the latter |
| P40 | (a4) negative: an arbitrary `<…>` OUTSIDE a recognized directive operand (a less-than operator / template argument list) is NOT shielded — `_scan_code_regions` output is byte-identical to shipped for that line |
| P41 | (a4) unterminated recognized operand on the physical line goes `AMBIGUOUS_OPEN` via `_sticky_trigger`: the row counts, `block_open` is False, and no later hit is suppressed |
| P42 | (a4) block authority: with `in_block` True on entry, `_scan_cpp_header_name` does not fire and the open C block comment stays authoritative until its own close |
| P43 | (a4) `_scan_cpp_header_name` recognizes exactly `#include` / `#include_next` / `#embed` direct operands and `__has_include` / `__has_include_next` / `__has_embed` expression operands, reached through the `#`, `%:`, or `??=` introducer, and nothing else |
| P44 | (a4) resume: after the closing `>` ordinary comment scanning resumes on the SAME line — a following `/*` opens a block and `block_open` is True |
| P45 | (a5) SQLite dot command at column zero → `count_region` == the full original line, `seed_region` == `""`, `block_open` is False |
| P46 | (a5) psql backslash meta-command at column zero → same triple as P45 (full line counts, no seed, no block) |
| P47 | (a5) MySQL `delimiter` keyword, ASCII-case-insensitive, followed by whitespace or EOL, at column zero → same triple as P45; an indented `delimiter` is NOT classified |
| P48 | (a5) SQLite column-zero `#` client comment → `count_region` == `""`, `seed_region` == `""`, `block_open` is False |
| P49 | (a5) block authority + preservation: with `in_block` True no client classification occurs, and ordinary `--` / `/* … */` SQL comment behavior is byte-identical to shipped |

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

### 6.4 Mutation matrix (Phase C evidence; count 8)

**Expected-result rule (executable; there is no global "all else green"
requirement).** Some mutations remove a SHARED carried-state feature, so they
also redden other tests that depend on that feature. Requiring everything
else to stay green would be unsatisfiable, and enumerating the exact total
failure vector in advance would be speculation. The contract is therefore
scored on named sets only:

- **PRIMARY TARGETS — MUST FAIL.** These are what the mutation proves. If any
  primary stays green, the mutation or the implementation is wrong.
- **NON-DEPENDENT CONTROLS — MUST STAY GREEN.** Chosen because they exercise
  a different feature entirely. A red control means the mutation escaped its
  intended blast radius.
- **Dependent collateral — EXPECTED TO EXIST, RECORDED, UNSCORED.** A
  shared-feature mutation will redden additional dependent cases/pins beyond
  its primaries. Phase-C evidence MUST record the full observed failure list
  verbatim for each mutation, but that collateral is **not scored** and this
  contract does **not** enumerate it — no case/pin outside the two named sets
  is asserted to fail or to pass.

Phase-C evidence per mutation = the observed failure list, checked against
exactly two assertions: every primary failed, and every control stayed green.
This oracle governs all EIGHT mutations, including the Q14-B additions M-G
and M-H. **M-G and M-H are disjoint in their primaries and are each other's
controls**: (a4) is reachable only from `_CPP_LIKE` and (a5) only from
`_SQL_LIKE`, so neither can kill the other's cases. No global "all else
green" claim is made for either.

| Mutation | Applied to | PRIMARY TARGETS (MUST fail) / NON-DEPENDENT CONTROLS (MUST stay green) |
|---|---|---|
| M-A: empty the shell `multiline_quotes` set | `_BASH_LIKE` | **Primaries (MUST fail):** A1, A3, A5 and pin P1 — plus the required disclosed overlap **A37/P37, which MUST also fail** (removing carried shell quote state removes what (a3) protects there). **Controls (MUST stay green):** A7 (JS template state, a different config), A17 (its hit is on the opener line itself and is counted without carried state), A23 (escaped forms never enter ambiguity; the trailing line is an ordinary comment either way), A25 and P23 (ANSI-C uses `ansi_c_quotes`, not `multiline_quotes`). Additional dependent collateral is expected — recorded verbatim in evidence, unscored and not enumerated here |
| M-B: empty the JS `multiline_quotes` set | `_JS_LIKE` | **Primaries (MUST fail):** A7 and pin P2 — plus the required disclosed overlap **A38/P38, which MUST also fail** (same reason as M-A/A37, for carried template state). **Control (MUST stay green):** A1 (shell quote state, a different config). Additional dependent collateral is expected — recorded verbatim in evidence, unscored and not enumerated here |
| M-C (ambiguity poisoning): make the single shared `_sticky_trigger` predicate return false — the one predicate consulted by both quote scanners AND the heredoc-opener fallback | `_sticky_trigger` | **Primaries (MUST fail):** A18, A21, A22, A24, A28 and pins P13, P17, P18, P22, P27. **Controls (MUST stay green):** A1, A7. Further collateral recorded, unscored |
| M-D (one-sided divergence): revert ONLY the `_scan_code_regions` comment-stripper shell single-quote handling to escaped behavior, leaving `detect_open_multiline_quote` and `scan_multiline_quote_close` literal (the public wrapper is a projection and has no branch of its own) | `_scan_code_regions` sq branch | **Primaries (MUST fail):** A19 and pins P19, P14 (P14 pins the literal-backslash comment-strip rule this mutation reverts). **Controls (MUST stay green):** A1, A7, and P16 (heredoc detection keeps the literal single-quote rule — the mutation touches only the comment-stripper branch). Additional dependent collateral is expected — recorded verbatim in evidence, unscored and not enumerated here |
| M-E (count-as-seed consumer poisoning; ALL text-seeding divergences): seed from `count_region` instead of `seed_region` at the `precompute_line_states` call sites | seeding call sites | **Primaries (MUST fail):** A30/P21, A36/P36, A37/P37, A38/P38 — the block tail leaks into seeding and each retained directive's triple/quote/template bytes seed phantom state. **Controls (MUST stay green):** A34, A35, P34, P35 (their two channels agree; count-vs-seed is not their divergence). Further collateral recorded, unscored |
| M-F (revert Python-triple-aware scanning, the B-C1 regression; NOT expanded): disable ONLY the §4.1.2(a2) branch | the (a2) branch only | **Primaries (MUST fail):** A34, A35, P34, P35. **Controls (MUST stay green):** A30/P21, A36/P36, A37/P37, A38/P38 (all fixed by (a3), independent of (a2)). Further collateral recorded, unscored |
| M-G (Q14-B; C/C++ header-name shielding OFF): disable ONLY `_scan_cpp_header_name` — the (a4) branch — leaving every other rule, including (a5), untouched | the (a4) branch only | **Primaries (MUST fail):** A39, A40, A41, A42, A43 and pins P39, P40, P41, P42, P43. **Controls (MUST stay green):** A44/P44 (the C preservation control — a real `/*` after a recognized `>` is ordinary scanning, not shielding) and the whole SQL set A45–A49/P45–P49 (a different config and a different helper). Additional dependent collateral is expected — recorded verbatim in evidence, unscored and not enumerated here |
| M-H (Q14-B; SQL client-line classification OFF): disable ONLY `_classify_sql_client_line` — the (a5) branch — leaving every other rule, including (a4), untouched | the (a5) branch only | **Primaries (MUST fail):** A45, A46, A47, A48 and pins P45, P46, P47, P48. **Controls (MUST stay green):** A49/P49 (the SQL preservation control — ordinary `--` / `/* … */` behavior is untouched by (a5)) and the whole C set A39–A44/P39–P44 (a different config and a different helper). Additional dependent collateral is expected — recorded verbatim in evidence, unscored and not enumerated here |

Restoration protocol (mutations run against the UNCOMMITTED Phase-C tree):
before the first of the EIGHT mutations, copy the pristine Phase-C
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
  EXCEPT the pinned alignment corrections — shell plain-single-quote
  literalness, ANSI-C awareness, escaped-backtick handling (A19, A25,
  A29, P14–P16, P23, P31), **and Python-triple-aware count semantics per
  §4.1.2(a2) (the B-C1 correction): for `_PY_LIKE` files entered from code
  context, valid triple content — including a hash and any token after it —
  is RETAINED rather than truncated, in both `count_region` and
  `seed_region` (A34, A35, P34, P35)**; **and the (a3) shebang rule, which
  changes SEEDING ONLY — `count_region` for a recognized directive remains
  the full original bytes, so the wrapper's counting projection is
  byte-identical to shipped, across `_BASH_LIKE`/`_PY_LIKE`/`_HASH_LIKE`/`_JS_LIKE` (A36–A38, P36–P38). `_JS_LIKE` gains an explicit `shebang_aware: True`; no `_C_LIKE` route changes** — plus the removed unavailable-state
  suppression (P28–P30); every exception is a deterministic pinned boundary whose
  direction is fail-toward-counting. All existing fixture cases must pass
  byte-identically.
- The issue-187 fixture keeps its path, single EH-15-A registration row
  (expected exit 0), pattern family, and three-way exit contract; rg-less
  hosts change from hard exit 127 to a working grep sweep.
- **(a4) C/C++ header-names (Q14-B) — additive, config-gated.** The
  capability is reachable only from the new `_CPP_LIKE` config
  (`.c .h .cc .cpp .hpp`); `.go/.java/.rs` keep the existing `_C_LIKE`
  route byte-for-byte, and every other language route is untouched. For
  `_CPP_LIKE` files the ONLY behavior change is inside a recognized
  header-name operand entered from code context: those bytes are now
  retained in both channels instead of being read as a comment
  introducer. Every non-recognized `<…>` is byte-identical to shipped
  (P40), and ordinary comment scanning after the closing `>` is unchanged
  (A44/P44). Direction of every change: fail-toward-counting.
- **(a5) SQL client lines (Q14-B) — additive, config-gated.** Reachable
  only from `_SQL_LIKE` (`.sql`) and only when `in_block` is False.
  Ordinary `--` and multiline `/* … */` behavior is byte-identical to
  shipped (A49/P49). Two intentional, host-backed changes: an executable
  client line's `/*` no longer seeds block state (a SAFETY change —
  shipped loses the following genuine hit), and a column-zero SQLite `#`
  client comment no longer counts (a CORRECTNESS change in the
  reducing direction, justified because sqlite3 proves the line is a
  comment: it emits no output for it). No existing `[i150]` case or pin
  changes meaning; all A1–A38/P1–P38 pass byte-identically.
- Rollback: revert the four governed paths.

## 8. Risk Assessment

| # | Risk | Direction | Mitigation |
|---|---|---|---|
| R1 | New carried/sticky state drops a real hit | dangerous | carried, ANSI, heredoc-queue, ambiguity, and unavailable-state paths only ever FORCE counting; count semantics elsewhere unchanged; A16/A17 controls; per-lens watch-item re-attestation |
| R2 | Alignment/seeding changes silently alter existing detection | both | every changed boundary is a pinned deterministic regression (A12, A18–A38, P8–P38); the cases that FAIL on main (A12, A18–A22, A24–A26, A29, A31–A33, **A35, A36, A37, A38**) prove the direction of each fix first-hand; **A34 is a shipped-PASS preservation case** — shipped code-only already emits its body hit (rc=0), so A34 pins that v1.6 does not regress correct behavior, and it is NOT a fails-on-main witness |
| R2b | Text-derived seeding reads truncated triple content (the B-C1 class) | dangerous | closed by making the ONE scan Python-triple-aware (§4.1.2(a2)) so retained text is faithful; M-F reverts exactly that branch and is killed by A34/P34 and A35/P35 |
| R2c | Retained non-code prose (shebang directives) seeds phantom state (the B-C2 class) | dangerous | closed by (a3): recognized directives contribute zero seed bytes while counting every byte, across the four shebang-aware routes (BASH/PY/HASH plus explicitly shebang-aware JS). **A36 is the live shipped defect; A37 and A38 are shipped-fail W1/W2 controls and prospective pre-(a3) poison witnesses.** M-E re-introduces count-as-seed and is killed by A36/P36, A37/P37, and A38/P38 |
| R2d | A recognized C/C++ preprocessing header-name is read as a comment introducer, so a genuine later hit is suppressed (the Q14-B class-1 defect) | dangerous | **CLOSED by §4.1.2(a4)**, host-reproduced first-hand (clang `-std=c11` rc=0 while shipped code-only rc=1 with the hit lost). Pinned by A39–A43/P39–P43; the C preservation control A44/P44 proves real block comments still work; M-G is the dedicated mutation. Recognition is bounded to an exact operand/introducer set and gated to `_CPP_LIKE`; unterminated operands fail toward counting via `AMBIGUOUS_OPEN` (P41) |
| R2e | A SQL client line is read as SQL, so its literal `/*` seeds phantom block state and the following genuine `SELECT` hit is suppressed (the Q14-B class-2 defect) | dangerous | **CLOSED by §4.1.2(a5)**, host-reproduced first-hand (sqlite3 rc=0 printing both `/*` and `octokit` while shipped code-only rc=1 with the hit lost). Pinned by A45–A48/P45–P48; the SQL preservation control A49/P49 proves ordinary blocks still work; M-H is the dedicated mutation. Classification is column-zero only, `.sql` only, and never applied when `in_block` is True (P49) |
| R2f | (a4) shields a recognized operand inside a SKIPPED preprocessor group, where a real compiler would see a comment | convenience/overcount (NOT dangerous) | Accepted and disclosed (§0.1.1 finding 1, §12). This scanner cannot evaluate `#if` liveness without the excluded parser dependency; the divergence counts extra bytes rather than suppressing any, which is the watch-item-safe direction and consistent with the pre-existing R3 overcounts. A43 pins the host-valid `//` shape; the `/*` variant is host-INVALID and is therefore not claimed as a witness |
| R3 | Sticky/force-count overcount (trigger line through EOF; unrecognized heredocs; comment-only closing lines) | convenience (overcount) | deliberate and pinned (P13/P17/P18/P22/P27; §6.1 note); the invariant forbids suppression, not overcounting |
| R4 | #207 inventory misses a live surface or flags truthful history | convenience/false-fire | explicit reviewable inventory incl. `manifests` and active v2 specs (§4.5); S2–S5, S11, S12 prove both directions |
| R5 | Backend divergence (rg ignore semantics vs grep -r) | convenience (grep broader) | documented; S6/S7 agreement on controlled trees |
| R6 | Self-test seams leak into live behavior | integrity | function-argument seams only; S8 exercises real selection |
| R7 | This slice's own lifecycle docs trip the widened sweep | operational | indirection discipline (§4.5); the sweep runs inside verify-all |

## 9. Exclusion List

As v1.0–v1.2: no `scripts/grep-code-only.sh` change; no read-only surface
edits (a reproduced registration defect is a scope-violation halt for
Meta); never weaken "ambiguity counts"; no AST/parser dependency and no
grammar emulation beyond the two bounded Q14-B allowances, which are
recognition-only and add NO evaluation semantics (the ambiguity state
remains the ONLY unsupported-grammar mechanism); **specifically excluded
under Q14-B: any AST/parser dependency; any broad or unrelated language
grammar — `.go/.java/.rs` stay on the non-header-name C-like route and no
dialect grammar beyond the four column-zero SQL client forms of §4.1.2(a5)
is added; raw-SQLite backlog work; SQL client execution or runtime
integration; `#if` liveness evaluation (§0.1.1 finding 1); and any new
implementation path — (a4)/(a5) live inside the existing four governed
paths and their existing fixture surfaces**; no historical rewrites; no second registration or ambient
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
 |       (Python-triple-aware per 4.1.2(a2): valid triple      |
 |        content retained in BOTH channels — B-C1)            |
 |       ONE scan, no second lane; two bounded branches taken   |
 |       BEFORE ordinary // and /* recognition, CODE-entry only |
 |         [lang.cpp_header_names] .c .h .cc .cpp .hpp only:    |
 |            _scan_cpp_header_name -> recognized <...> span    |
 |              // and /* INERT; bytes kept in BOTH channels;   |
 |              ordinary scanning RESUMES after the closing >;  |
 |              unterminated -> AMBIGUOUS_OPEN (counts);        |
 |              in_block True -> branch not taken (4.1.2(a4))   |
 |         [lang.sql_client_lines] .sql only, column 0 only:    |
 |            _classify_sql_client_line                         |
 |              executable  -> count=FULL line, seed="",        |
 |                             block_open=False                 |
 |              client-# cmt -> count="", seed="",              |
 |                             block_open=False                 |
 |              in_block True -> not classified (4.1.2(a5))     |
 |     openers seeded from seed_region ONLY (empty for a       |
 |       recognized shebang directive — 4.1.2(a3), B-C2)      |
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
 | 49 [i150] cases (A1-A49) incl.   |  | drives scanners/precompute and a  |
 | every fails-on-main witness, the |  | subprocess for unavailable-state  |
 | A33 opener-parity case, and the  |  | rows; 49 [i150] pins (P1-P49      |
 | Q14-B set A39-A49 (C/C++ header- |  | incl. P33 and the Q14-B pins      |
 | names A39-A43 + control A44; SQL |  | P39-P49: routing split, negative  |
 | client lines A45-A48 + control   |  | <...>, ambiguity, block           |
 | A49); JS shapes verified at      |  | authority, resume-after->, and    |
 | authoring time with [ext:node]   |  | the two SQL return triples)       |
 | --check; C shapes with           |  +-----------------------------------+
 | [ext:clang] -fsyntax-only, SQL   |
 | shapes with [ext:sqlite3]        |
 | (psql/mysql NOT run: A46/A47     |
 | are static contract shapes)      |
 +----------------------------------+       ^
        ^                                   |
        |  mutations M-A..M-H (incl. Q14-B M-G: (a4) OFF, M-H: (a5) OFF):
        |  pristine copy saved first, byte-restored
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
             | openers seeded from seed_region ONLY (empty for a shebang   |
             |   directive — (a3): countable, never state-bearing — B-C2)  |
             |                                                             |
             | bounded CODE-entry branches, taken BEFORE ordinary // and   |
             | /* recognition; each RETURNS to CODE on the same line —     |
             | no new state, no second lane:                               |
             |                                                             |
             |  (a4) [cpp_header_names: .c .h .cc .cpp .hpp ONLY]          |
             |    at a recognized include-style / header-probe operand     |
             |    reached via the #, %:, or ??= introducer:                |
             |      _scan_cpp_header_name -> end index of the <...> span   |
             |      inside the span // and /* are INERT; the bytes stay    |
             |        in BOTH count_region and seed_region                 |
             |      RETURN to CODE just past the closing > -- a later /*   |
             |        on the SAME line then opens IN_BLOCK normally (A44)  |
             |      operand never closes on the line -> AMBIGUOUS_OPEN     |
             |      any non-recognized <...> -> no branch; shipped bytes   |
             |    NOT entered when the line begins IN_BLOCK (block         |
             |      authority is preserved: the open /* runs to its */)    |
             |                                                             |
             |  (a5) [sql_client_lines: .sql ONLY, column 0 ONLY]          |
             |    _classify_sql_client_line ->                             |
             |      executable (SQLite dot cmd | psql backslash meta-cmd | |
             |        MySQL delimiter kw + ws/EOL):                        |
             |          count_region = FULL original line                  |
             |          seed_region  = ""        block_open = False        |
             |          -> its literal /* counts here but seeds nothing    |
             |      client comment (column-zero SQLite #):                 |
             |          count_region = ""                                  |
             |          seed_region  = ""        block_open = False        |
             |          -> token not counted; cannot poison later SQL      |
             |      None -> ordinary SQL scanning (-- and /* ... */ keep   |
             |        shipped behavior exactly, A49)                       |
             |    NOT entered when the line begins IN_BLOCK (a real open   |
             |      block comment stays authoritative)                     |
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
| §4.1.1 | `_JS_LIKE.shebang_aware = True` (explicit, not inherited) | `_JS_LIKE["shebang_aware"]` | schema-field |
| §4.1.1 | `_HASH_LIKE` (no heredoc/quotes/sq/ANSI) | `_HASH_LIKE` dict literal | schema-field |
| §4.1.1 | `_PY_LIKE/_C_LIKE/_SQL_LIKE.multiline_quotes = set()` | the three dict literals | schema-field |
| §4.1.1 | `_CPP_LIKE.cpp_header_names = True` on **exactly** the five extensions `.c .h .cc .cpp .hpp` | `_CPP_LIKE["cpp_header_names"]` + the five `_EXT_LANG` entries routing to `_CPP_LIKE` | schema-field |
| §4.1.1 | `_C_LIKE.cpp_header_names` absent/False — the `.go .java .rs` split: they stay on the NON-header-name C-like route and (a4) never fires for them | `_C_LIKE` dict literal + the `.go/.java/.rs` `_EXT_LANG` entries | schema-field |
| §4.1.1 | `_SQL_LIKE.sql_client_lines = True` (`.sql` only; `multiline_quotes` and the `--` / `/* */` rules unchanged) | `_SQL_LIKE["sql_client_lines"]` | schema-field |
| §4.1.2a4 | C/C++ preprocessing header-name shielding branch (Q14-B; closes class 1) | `_scan_code_regions` `cpp_header_names` branch | function |
| §4.1.2a4 | bounded operand lexer returning the end index of a recognized `<…>` span, else None | `_scan_cpp_header_name(text, i)` | function |
| §4.1.2a4 | recognized set: direct `#include` / `#include_next` / `#embed` operands and `__has_include` / `__has_include_next` / `__has_embed` expression operands, reached via the `#`, `%:`, or legacy `??=` introducer — and nothing else | `_scan_cpp_header_name` recognition table | function |
| §4.1.2a4 | inside a recognized span `//` and `/*` are inert; bytes retained in BOTH channels | `_scan_cpp_header_name` span-copy path | function |
| §4.1.2a4 | resume: ordinary comment scanning continues immediately after the closing `>` (a later `/*` on the same line opens normally) | `_scan_code_regions` resume index after `_scan_cpp_header_name` | function |
| §4.1.2a4 | unterminated/spliced recognized operand → `AMBIGUOUS_OPEN` (row counts; no phantom block) | `_scan_cpp_header_name` fallback consulting `_sticky_trigger` | function |
| §4.1.2a4 | block authority: branch not entered when the line begins with `in_block` True | `_scan_code_regions` `cpp_header_names` guard | function |
| §4.1.2a5 | SQL client-line classification branch (Q14-B; closes class 2) | `_scan_code_regions` `sql_client_lines` branch | function |
| §4.1.2a5 | bounded column-zero classifier returning `executable` / `client-comment` / None | `_classify_sql_client_line(text)` | function |
| §4.1.2a5 | recognized forms: SQLite dot command; psql backslash meta-command (covers the MySQL `\d` alias); MySQL `delimiter` keyword, ASCII-case-insensitive, followed by whitespace or EOL; column-zero SQLite `#` client comment — column zero only, nothing else | `_classify_sql_client_line` form table | function |
| §4.1.2a5 | executable return triple: `count_region` = full original line, `seed_region` = `""`, `block_open` = False | `_scan_code_regions` executable-client path | function |
| §4.1.2a5 | client-comment return triple: `count_region` = `""`, `seed_region` = `""`, `block_open` = False | `_scan_code_regions` client-comment path | function |
| §4.1.2a5 | block authority: no classification when the line begins with `in_block` True; ordinary `--` and `/* … */` behavior byte-identical to shipped | `_scan_code_regions` `sql_client_lines` guard | function |
| §4.1.2a | count region | `_scan_code_regions(...)[0]` | function |
| §4.1.2a | seed region | `_scan_code_regions(...)[1]` | function |
| §4.1.2a2 | Python-triple-aware scan branch (B-C1) | `_scan_code_regions` `py_triple` branch | function |
| §4.1.2a3 | shebang: full count_region, empty seed_region (B-C2) | `_scan_code_regions` `shebang_aware` branch | function |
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
| A34 | assert `[i150] closed same-line triple containing a hash does not seed phantom state; the later real docstring body counts` |
| A35 | assert `[i150] same-line triple content holding the token is retained, not truncated at the hash` |
| A36 | assert `[i150] python shebang directive is counted but seeds no triple state; the real docstring body counts` |
| A37 | assert `[i150] shell shebang directive is counted but seeds no quote state; the real string body counts` |
| A38 | assert `[i150] node hashbang ending in a template delimiter is counted but seeds no template state; the real template body counts` |
| A39 | assert `[i150] c header-name /* does not open a phantom block; later genuine hit counts` |
| A40 | assert `[i150] c header-name // is inert; same-line header-name token is retained and counts` |
| A41 | assert `[i150] %: preprocessing introducer shields the header name identically` |
| A42 | assert `[i150] legacy ??= trigraph introducer shields the header name identically` |
| A43 | assert `[i150] direct include-like angle operand is shielded in an inactive group` |
| A44 | assert `[i150] after a recognized > a real /* opens and carries (C PRESERVATION CONTROL)` |
| A45 | assert `[i150] sqlite .print client command cannot poison the following SELECT` |
| A46 | assert `[i150] psql backslash meta-command cannot poison the following SELECT` |
| A47 | assert `[i150] mysql delimiter client command cannot poison the following SELECT` |
| A48 | assert `[i150] sqlite column-zero # client comment is dropped and cannot poison the SELECT` |
| A49 | assert `[i150] ordinary real SQL block comment still suppresses its body (SQL PRESERVATION CONTROL)` |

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
| P34 | check `[i150] P34 B-C1 four-line: both regions equal the complete line; complete-line CLOSED vs shipped-region OPEN; retained seed CLOSED; trace F,F,T,T` |
| P35 | check `[i150] P35 same-line triple content retained in both channels; token survives` |
| P36 | check `[i150] P36 python shebang: count_region==full directive, seed_region empty, trace F,F,T,T` |
| P37 | check `[i150] P37 shell shebang: count_region==full directive, seed_region empty, trace F,F,T,T` |
| P38 | check `[i150] P38 node hashbang: count_region==full directive, seed_region empty, trace F,F,T,T` |
| P39 | check `[i150] P39 (a4) routing split: cpp_header_names True only for .c/.h/.cc/.cpp/.hpp; .go/.java/.rs False` |
| P40 | check `[i150] P40 (a4) arbitrary <...> outside a recognized operand is NOT shielded (byte-identical to shipped)` |
| P41 | check `[i150] P41 (a4) unterminated recognized operand goes AMBIGUOUS_OPEN: row counts, block_open False` |
| P42 | check `[i150] P42 (a4) in_block True on entry: no shielding; open C block stays authoritative` |
| P43 | check `[i150] P43 (a4) recognized set is exactly include/include_next/embed + __has_include/__has_include_next/__has_embed via #, %:, ??=` |
| P44 | check `[i150] P44 (a4) after the closing > ordinary scanning resumes: a following /* opens a block` |
| P45 | check `[i150] P45 (a5) sqlite dot command: count_region==full line, seed_region empty, block_open False` |
| P46 | check `[i150] P46 (a5) psql backslash meta-command: count_region==full line, seed_region empty, block_open False` |
| P47 | check `[i150] P47 (a5) mysql delimiter (ASCII-case-insensitive + ws/EOL): same triple; indented delimiter NOT classified` |
| P48 | check `[i150] P48 (a5) sqlite column-zero # client comment: count_region empty, seed_region empty, block_open False` |
| P49 | check `[i150] P49 (a5) in_block True: no classification; ordinary -- and /* */ SQL behavior byte-identical to shipped` |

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
| M-F | evidence section "M-F revert Python-triple-aware scanning (B-C1)" |
| M-G | evidence section "M-G C/C++ header-name shielding OFF (Q14-B)" |
| M-H | evidence section "M-H SQL client-line classification OFF (Q14-B)" |

## 12. Helper-divergence disclosure (v1.3+)

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---------------------------|-------------------------|-------------------|-------------|-----------|
| `find_code_region(content, lang, in_block)` | matched-line comment stripping (count) | projection-only wrapper over `_scan_code_regions`; count semantics byte-compatible EXCEPT the pinned shell sq/ANSI/escaped-backtick corrections **and the Python-triple count correction of §4.1.2(a2)** | **Extend internally** (public signature unchanged; exceptions pinned A19/A25/A29 and **A34/A35**, P14/P23/P31/P32 and **P34/P35**; the (a3) shebang rule changes seeding/block-state only and leaves this projection byte-identical to shipped — **A36–A38, P36–P38**) | single comment-boundary authority; **this row closes B-C2 as well as B-C1**: (a3) makes a recognized directive contribute no seed bytes on every shebang-aware route (BASH/PY/HASH plus explicitly shebang-aware JS), while its bytes still count. The B-C1 class is closed by making the ONE scan's retained text FAITHFUL for Python triples — valid triple content (hash and any token after it) stays in both `count_region` and `seed_region`, so `detect_open_triple(seed_region, …)` matches complete-line truth and text-derived seeding is sound; no second lexical lane |
| `detect_open_triple(content, open_delim)` | full-line seeding; parity-blind toggling | fed `seed_region` (unchanged call shape) and parity-aware close candidates while a triple is open on the same line; its input is now FAITHFUL because `_scan_code_regions` is Python-triple-aware per §4.1.2(a2) (B-C1) | **Extend semantics + call-site input** (signature unchanged; the shipped parity-blind close and the shipped non-triple-aware truncation are pinned dangerous-direction defects) | A12/A20/A31/A33/A34/A35, P10/P20/P24/P33/P34/P35 |
| `detect_heredoc_open(content)` | single-terminator detection, whitespace-stripped close, `\'` escape | REPLACED by `_scan_heredoc_openers` queue + ambiguity fallback + literal-sq context; exact col-0 / tabs-only terminator match at close | **Diverge (new helper; old name retired at its call sites)** | the shipped close rule accepts a leading-space fake terminator (A26), truncates queues (A32), and cannot express ambiguity (P25–P27); no backtick context consumed (truthful boundary) |
| shipped issue-187 `rg` invocation | hard-coded `rg -n` | backend-neutral `scan` | **Diverge (rewrite within the same fixture)** | the hard dependency IS the defect (W3); pattern + exit contract preserved |
| `_scan_cpp_header_name(text, i)` (NEW; private) | none — no shipped helper recognizes preprocessing header-names, which IS the class-1 defect | bounded recognition of the exact operand set of §4.1.2(a4), returning the end index of a recognized `<…>` span or None | **New helper (add; no existing name reused or retired)** | Reachable ONLY from `_CPP_LIKE` (`cpp_header_names` True) and ONLY when `in_block` is False. **Disclosed divergence from a real preprocessor:** it shields recognized operands regardless of `#if` liveness, because this scanner cannot evaluate conditionals (§0.1.1 finding 1, host-proven: `#if 0` + `#include <a/*>` is clang rc=1 `unterminated conditional directive`, while the same operand under an active `__has_include` is rc=0). In a skipped group this OVERCOUNTS where a compiler would see a comment — the watch-item-safe direction, never a suppression. Pinned: A39–A44, P39–P44 |
| `_classify_sql_client_line(text)` (NEW; private) | none — shipped `_SQL_LIKE` treats a client line as SQL, which IS the class-2 defect | bounded column-zero classification into `executable` / `client-comment` / None per §4.1.2(a5) | **New helper (add; no existing name reused or retired)** | Reachable ONLY from `_SQL_LIKE` (`sql_client_lines` True) and ONLY when `in_block` is False, so a real open block comment stays authoritative. Divergence from shipped is intentional and host-backed in both directions: an executable client line's `/*` no longer seeds state (sqlite3 rc=0 prints both `/*` and `octokit`), and a column-zero `#` client comment no longer counts (sqlite3 prints only the SELECT output). Ordinary `--` and `/* … */` behavior is byte-identical to shipped. Pinned: A45–A49, P45–P49 |

## A.5 Self-review

> **OVERALL RESULT: PASS — prepared for freeze, subject to the standing
> limits below.** §5 Q14 is RESOLVED (Q14-B at `9fb05e9e`); both formerly
> out-of-scope CRITICAL classes are now IN scope and CLOSED by §4.1.2(a4)
> and (a5), each reproduced first-hand on this host; **no knowing dangerous
> residual is claimed to remain** (see the qualification below). This is a
> **self-review by the author family (claude)** and therefore proves
> nothing about board acceptance: it is not a substitute for B.1 round 4,
> and it does not certify strict P3.
>
> Standing limits recorded honestly rather than waived: **(1)** every
> fixture, pin, mutation, and cardinality gate in §6 is a **future Phase-C
> obligation** — none is claimed to pass, because no product byte changes in
> Phase A; **(2)** **B-M1 and B-M2 remain CARRIED noncritical findings, not
> fixed**; **(3)** A46/A47 are **static contract shapes** — psql cannot run
> on this host and mysql is absent (§0.1.1 finding 3); **(4)** (a4)
> knowingly **overcounts** in skipped preprocessor groups (§0.1.1 finding 1)
> — disclosed, watch-item-safe, never a suppression; **(5)** this candidate
> becomes a review target only once the commit carrying its final audited
> bytes exists.

| Item | Result | Evidence |
|---|---|---|
| No TBD/placeholder content | yes | direct-run: full-text pass |
| Implementable without follow-up questions | **yes** | §4.1 names every constant, predicate, signature, trigger token, queue rule, and region, including the two Q14-B additions: `_scan_cpp_header_name` (recognition set, resume-after-`>` rule, ambiguity fallback, block-authority rule) and `_classify_sql_client_line` (column-zero forms, the two return triples, block-authority rule); §6 pins exact counts (49/49/12) and 8 mutations under the executable primary+control oracle. **§5 Q14 is RESOLVED (Q14-B at `9fb05e9e`), so no question blocks Phase C** |
| Both diagrams present, components match prose, error paths shown | yes | §10.1 carries both fixture components, the mutation/validation flow with the sha256 restore step, distinctly labeled `[ext:*]` host dependencies (git, python3, node authoring-time, bash, filesystem, grep, optional rg, shasum), and every error-to-count path; §10.2 carries the AMBIGUOUS_OPEN sink with `_sticky_trigger`, the trigger-line rule, the heredoc queue, ANSI state, and parity closers |
| Every open question has a recommendation | **yes — vacuously; no question is open** | §5 — Q1–Q13 resolved at v1.0–v1.2; **Q14 RESOLVED at v1.7 by the maintainer's Q14-B selection at `9fb05e9e`** (this session recommended nothing and inferred nothing; it implemented the recorded choice). No new question is opened |
| Every referenced path exists (or is CREATE) | yes | direct-run: §3.1 paths verified at `8e3b9e64`; every §6.1 multi-line shape host-parser verified; A24/A31/A32/A33 additionally reproduced at the shipped entry point (rc=1) before freezing; A34 reproduced at the frozen target (py-compile rc=0; shipped code-only rc=0 emitting line 3; complete-line CLOSED vs count-region OPEN; shipped incoming trace F,F,T,T); A35 reproduced at the frozen target (py-compile rc=0; shipped code-only rc=1 with the token lost; legacy rc=0 shows it); A36/A37 reproduced at the frozen target (py-compile rc=0 / bash -n rc=0; shipped code-only rc=1 with the genuine body hit lost; legacy rc=0 shows each; shipped count_region equals the full directive; A36's shipped trace is the poisoned F,T,F,F); A38 verified node --check rc=0 with shipped code-only rc=1 / legacy rc=0 (shipped cause W2, not shebang poisoning)) |
| Honest risk rating defensible under adversarial review | **yes — with the residual claim scoped to a fresh audit** | §8 discloses the in-scope overcount trade-offs (R3) with pins. The two classes that falsified v1.6's residual claim are now IN scope and CLOSED — (a4) for C/C++ preprocessing header-names (A39–A43/P39–P43), (a5) for SQL client lines (A45–A48/P45–P48) — each reproduced first-hand on this host, with dedicated preservation controls A44/P44 and A49/P49 proving normal C/SQL block comments survive. **Scope of the no-knowing-dangerous-residual claim:** it is asserted **only** for the classes this contract has actually examined and for the fresh targeted audit behind §0.1/§0.1.1 — it is NOT a claim of exhaustive tokenizer safety across all languages, and any newly reproduced dangerous class falsifies it again and blocks under the round-4 critical-only rule. Two disclosed, watch-item-SAFE divergences remain and are not residuals in the dangerous direction: the (a4) skipped-group overcount (§0.1.1 finding 1) and the pre-existing ambiguity/force-count overcounts (R3) |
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

----- BEGIN EMBEDDED PACKET 3/5 | repository path manifests/i150-token.yaml | git blob at target 77a96303ac2aac801475e57e61715d19b6174084 -----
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
    - name: "tokenizer: i150 end-to-end fixture cases all pass (multiline shell/ANSI/heredoc/JS bodies count; next-line post-close comments drop; comment-seeded state cannot invert, reopen, or leak; ambiguity force-counts its trigger line and sticks through EOF for unsupported JS interpolation, embedded shell substitution/expansion, and unrecognized heredoc introducers; aligned shell single-quote, ANSI-C, and escaped-backtick semantics; python triple close-tail hardening, escaped-delimiter parity on both opener and carried lines, and Python-triple-aware count+seed scanning that retains valid triple content so seed-region opener detection is faithful (B-C1); shebang directives counted in full but contributing no seed bytes, so they are never a source of triple/quote/template/heredoc state on any shebang-aware route (BASH/PY/HASH plus explicitly shebang-aware JS) (B-C2); exact heredoc terminators and FIFO queues; both named count-vs-seed divergences (the unterminated-block tail and the shebang directive); YAML keeps hash comments without shell state; and the two Q14-B bounded closures — C/C++ preprocessing header-name shielding on .c/.h/.cc/.cpp/.hpp only, where a recognized include/__has_include angle operand's /* and // are inert and ordinary scanning resumes after the closing > (real block comments preserved), and SQL client-line classification on .sql only, where column-zero SQLite dot commands, psql backslash meta-commands, and the MySQL delimiter keyword count in full but seed nothing while column-zero SQLite # client comments count nothing and seed nothing (ordinary -- and /* */ SQL blocks preserved))"
      command: "bash examples/grep-code-only-comment-aware-fixture.sh 2>&1 | grep -c 'PASS \\[i150\\]'"
      expect: "eq:49"
    - name: "tokenizer: comment-aware fixture fully green (legacy + i150 cases)"
      command: "bash examples/grep-code-only-comment-aware-fixture.sh"
      expect: "exit-0"
    - name: "tokenizer: direct-import invariant fixture green with i150 language-routing pins (shell three delimiters; JS/TS backtick only; YAML-like hash comments without shell state)"
      command: "python3 examples/strip-comments-invariant-fixture.py"
      expect: "exit-0"
    - name: "tokenizer: invariant fixture carries exactly the i150 routing/escape/seed-region-seeding/sticky/alignment/heredoc/ANSI/opener-and-carried-parity/triple-awareness/shebang-no-seed-incl-JS/unavailable-state pins"
      command: "python3 examples/strip-comments-invariant-fixture.py 2>&1 | grep -c 'PASS \\[i150\\]'"
      expect: "eq:49"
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
  - name: "Do not seed state from proven comment text or from a retained shebang directive (B-C2): each seeding negative holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] quote-like text in a real shell comment does not seed state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] quote-like text in a real JS comment does not seed state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] comment-seeded triple fragment cannot invert a later real docstring (counts)' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] heredoc-like text in a real shell comment does not seed heredoc state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] python shebang directive is counted but seeds no triple state; the real docstring body counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] shell shebang directive is counted but seeds no quote state; the real string body counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] node hashbang ending in a template delimiter is counted but seeds no template state; the real template body counts' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not let unsupported grammar suppress: each sticky positive, the unrecognized-heredoc fallback, and the escaped-form negative hold exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] JS nested template interpolation goes sticky; inner-open body line counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] embedded command substitution in an open double quote goes sticky' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] parameter expansion in an open double quote goes sticky' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] sticky trigger force-counts its own physical line' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] unrecognized heredoc introducer goes sticky' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped sticky-trigger forms do not enter ambiguity' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not regress the alignment corrections: the codex single-quote reproduction, ANSI-C escapes, and the same-line escaped backtick each count exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] aligned shell single-quote semantics: the codex reproduction counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] ANSI-C quoting honors escapes across lines' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped backtick on one line keeps the template open past a slash-comment shape' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Do not regress close-tail, opener-or-carried parity, B-C1 Python-triple-aware count+seed scanning, terminator, or queue discipline: each proof holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] python triple close-tail comment fragment cannot reopen phantom state' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped triple delimiter does not close; the later body hit counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] heredoc terminator requires column-zero exact match' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] dash-heredoc strips leading tabs only' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] queued heredocs close in order; the second body still counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] escaped triple delimiter on the opener line stays open; the body hit counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] closed same-line triple containing a hash does not seed phantom state; the later real docstring body counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] same-line triple content holding the token is retained, not truncated at the hash' <<<\"$out\")\" -eq 1"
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
  - name: "Q14-B C/C++ header-names: each bounded shielding case and the C preservation control holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] c header-name /* does not open a phantom block; later genuine hit counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] c header-name // is inert; same-line header-name token is retained and counts' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] %: preprocessing introducer shields the header name identically' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] legacy ??= trigraph introducer shields the header name identically' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] direct include-like angle operand is shielded in an inactive group' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] after a recognized > a real /* opens and carries (C PRESERVATION CONTROL)' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Q14-B SQL client lines: each bounded classifier case and the SQL preservation control holds exactly once."
    command: "out=$(bash examples/grep-code-only-comment-aware-fixture.sh 2>&1) && test \"$(grep -cF 'PASS [i150] sqlite .print client command cannot poison the following SELECT' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] psql backslash meta-command cannot poison the following SELECT' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] mysql delimiter client command cannot poison the following SELECT' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] sqlite column-zero # client comment is dropped and cannot poison the SELECT' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] ordinary real SQL block comment still suppresses its body (SQL PRESERVATION CONTROL)' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Q14-B C/C++ header-name pins: each direct-import pin holds exactly once."
    command: "out=$(python3 examples/strip-comments-invariant-fixture.py 2>&1) && test \"$(grep -cF 'PASS [i150] [i150] P39 (a4) routing split: cpp_header_names True only for .c/.h/.cc/.cpp/.hpp; .go/.java/.rs False' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P40 (a4) arbitrary <...> outside a recognized operand is NOT shielded (byte-identical to shipped)' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P41 (a4) unterminated recognized operand goes AMBIGUOUS_OPEN: row counts, block_open False' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P42 (a4) in_block True on entry: no shielding; open C block stays authoritative' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P43 (a4) recognized set is exactly include/include_next/embed + __has_include/__has_include_next/__has_embed via #, %:, ??=' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P44 (a4) after the closing > ordinary scanning resumes: a following /* opens a block' <<<\"$out\")\" -eq 1"
    owns_deliverable_id: i150-token
  - name: "Q14-B SQL client-line pins: each direct-import pin holds exactly once."
    command: "out=$(python3 examples/strip-comments-invariant-fixture.py 2>&1) && test \"$(grep -cF 'PASS [i150] [i150] P45 (a5) sqlite dot command: count_region==full line, seed_region empty, block_open False' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P46 (a5) psql backslash meta-command: count_region==full line, seed_region empty, block_open False' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P47 (a5) mysql delimiter (ASCII-case-insensitive + ws/EOL): same triple; indented delimiter NOT classified' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P48 (a5) sqlite column-zero # client comment: count_region empty, seed_region empty, block_open False' <<<\"$out\")\" -eq 1 && test \"$(grep -cF 'PASS [i150] [i150] P49 (a5) in_block True: no classification; ordinary -- and /* */ SQL behavior byte-identical to shipped' <<<\"$out\")\" -eq 1"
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
    description: "Direct-import invariant fixture passes with the i150 language-routing, escape, seed-region-seeding, Python-triple-aware count+seed (B-C1), shebang-countable-never-state-bearing incl. the JS route (B-C2), sticky, alignment, heredoc, ANSI, parity, and unavailable-state pins."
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

----- BEGIN EMBEDDED PACKET 4/5 | repository path docs/reviews/i150-token-A-r4-scope-halt-adjudication.md | git blob at target 2fb1e91328d4b438cf850f82524af761b1751b57 -----
---
id: i150-token-A-r4-scope-halt-adjudication
deliverable_id: i150-token
phase: A
role: meta-consolidator
family: claude
self_review: true
status: completed
original_status: halted-pre-freeze
---

# Phase-A Round-4 Scope Halt — Adjudication (durable, pre-freeze)

**The i150-token slice is HALTED at Phase A, BEFORE any v1.6 freeze and
BEFORE any B.1 round-4 packet or dispatch.** An independent Phase-A audit
reproduced two CRITICAL tokenizer classes that lie **outside this slice's
authorized scope**. They falsify the contract's absolute `watch_item` and
its no-knowing-dangerous-residual claim, and they cannot be closed with the
kickoff's governed surface. **No authority is inferred; no scope is
self-expanded; nothing is silently backlogged.** Two paths to resume are
identified in §6; they are **not exhaustive and do not constrain maintainer
authority** — deferral, termination, or recharter are equally available.
Default is HALT.

## 1. Authority of record

- Frozen kickoff (Meta input, unmodified):
  `docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`.
- Round-4 authority, committed at **`7557989a`**: B.1 round 4 is authorized
  and is the **absolute ceiling** for any B or D review; **critical findings
  block**, while should-fix/major and minor findings are carried unless
  their executed evidence proves critical impact. Routes/roles/providers/
  trust tiers are frozen (codex peer; gemini alignment through AGY; attested
  NeuralWatt/OpenCode `glm-5.2` adversarial). This authority permits a
  **critical-only Phase-A repair**; it does NOT grant new implementation
  scope, new language grammar, or any provider action.
- Kickoff scope bounds relied on here: the exact governed implementation
  surface is four paths; **unrelated language grammar is excluded**; an
  AST/parser dependency is forbidden; raw-SQLite work is excluded; a
  reproduced defect outside the governed surface is a **scope-violation
  halt for Meta**, not a self-authorized edit.

## 2. What this session did — and did not — do

Did: authored the critical-only Phase-A v1.6 candidate — **not frozen and
not committed as a review target; preserved as a halted candidate in this
halt-package commit** — closing the two **in-scope** criticals; recorded this halt.

**Scope of first-hand reproduction (narrow, not blanket).** Reproduced
first-hand: the two blocking out-of-scope witnesses of §4 (the C/C++
preprocessing header-name input and the SQL `.print` dot-command input, each
with its host-tool observation, shipped `--code-only` rc, legacy rc, and
incoming `in_block` trace), and the in-scope authoring reproductions behind
B-C1 and B-C2 (including the LIVE A36 Python shebang poisoning). **NOT
claimed as executed:** the secondary psql-backslash and MySQL `DELIMITER`
family reinforcements, which are reasoned dialect-class arguments rather
than run witnesses; and every fixture, pin, mutation, and cardinality gate
in §6, which remain future Phase-C obligations. Edited only the spec, the manifest, the tracker, the
log, and this adjudication.

Did **not**: implement any product byte (all four governed implementation
paths are untouched); contact any provider; build a B.1 round-4 intent or
prompt packet; dispatch any seat; retry GLM; **freeze v1.6 or commit it as a
review target** (no target/freeze commit exists or may be created for it —
it is preserved only as a halted candidate in this halt-package commit);
push; touch GitHub; overwrite any prior evidence.

**On the un-retried GLM seat.** The round-3 GLM `malformed-output` seat was
NOT retried **because no lifecycle-eligible target or packet exists to retry
it against** — not because a retry is ruled out or unwanted. The
maintainer's standing instruction to retry the same frozen GLM route remains
**recorded and preserved**, and is **blocked** solely until a future B.1
round-4 wave becomes lifecycle-eligible.

## 3. Preserved in-scope candidate (intact; halted, not a review target)

The v1.6 candidate is **not complete, not freezable, and not a review
target**. Within its authorized scope its design is internally coherent —
including the §6.4 executable mutation contract, which scores named primary
targets and named controls rather than imposing an impossible "all else
green" rule or predicting an exact failure vector. It is preserved as a halted candidate in this
halt-package commit:

- **B-C1 closed** by §4.1.2(a2) Python-triple-aware count+seed scanning —
  triples recognized ahead of ordinary quotes, comment/quote leaders inert
  inside an open triple, parity-valid close only, code-context continuation
  after close, valid triple content retained in BOTH channels.
- **B-C2 closed** by §4.1.2(a3) — a recognized shebang directive returns
  `count_region` = full original content, `seed_region` = `""`,
  `block_open` = False, generically across the existing shebang-aware
  `_BASH_LIKE`/`_PY_LIKE`/`_HASH_LIKE` routes plus `_JS_LIKE`, which v1.6
  makes explicitly shebang-aware; YAML-like is inert. Directives are
  countable but never state-bearing.
- Together: **(a2) retains faithful Python-triple text and (a3) excludes
  directive prose from seeding; therefore seeding is sound.** Neither alone
  suffices.
- Matrix: **38 end-to-end cases (A1–A38), 38 direct pins (P1–P38), 12
  self-tests (S1–S12), 6 mutations (M-A–M-F)**. A34/A35 (B-C1), A36 (LIVE
  shipped Python shebang poisoning), A37/A38 (shipped-fail W1/W2 controls
  and prospective pre-(a3) regression witnesses for Bash and Node/JS).
- Mutation contract (§6.4, executable; no global "all else green" rule and
  no predicted total failure vector): each mutation is scored on exactly two
  assertions — every named **PRIMARY TARGET** failed, and every named
  **NON-DEPENDENT CONTROL** stayed green. Dependent collateral from
  shared-feature mutations is expected to exist and MUST be recorded
  verbatim in Phase-C evidence, but is **unscored and not enumerated by the
  contract**. **M-A** primaries A1/A3/A5/P1 with required disclosed
  overlap A37/P37 also failing, controls A7/A17/A23/A25/P23. **M-B**
  primaries A7/P2 with required disclosed overlap A38/P38 also failing,
  control A1. **M-C** primaries A18/A21/A22/A24/A28 + P13/P17/P18/P22/P27,
  controls A1/A7. **M-D** primaries A19/P19/P14, controls A1/A7/P16. **M-E** primaries A30/P21 + A36/P36 +
  A37/P37 + A38/P38, controls A34/A35/P34/P35. **M-F** primaries
  A34/A35/P34/P35, controls A30/P21 + A36/P36 + A37/P37 + A38/P38.
- **B-M1 and B-M2 remain carried, not fixed.**

None of this is claimed to pass: every fixture, pin, mutation, and
cardinality gate is a **future Phase-C obligation**.

## 4. The two out-of-scope CRITICAL reproductions

Both reproduced first-hand at the frozen v1.5 target `6fa28e02` and both
are **pre-existing shipped defects, not v1.6 regressions**.

### 4.1 C/C++ preprocessing header-name

Input (accepted by Clang in C11 mode; valid C23/C++17 preprocessing —
`__has_include` is standard from C23/C++17 and is a long-standing Clang
extension in C11 mode, so this is not claimed as strictly ISO C11):

```
#if __has_include(<stddef.h/*>)
#endif
const char *s = "octokit";
```

| Check | Result |
|---|---|
| `clang -fsyntax-only -std=c11` | **rc=0** — accepted by Clang in C11 mode (observed) |
| shipped `--code-only 'octokit'` | **rc=1 — genuine hit LOST** |
| shipped legacy | **rc=0** → `c1.c:3:const char *s = "octokit";` |
| shipped physical-line incoming `in_block` trace | `[False, True, True]` — phantom block opened by line 1 |

Inside a preprocessing header-name, `/*` is **not** a comment introducer.
The class also covers `//` inside angle header names and the `%:` digraph
introducer. **Severity: CRITICAL** — a genuine code hit is suppressed
(dangerous direction), breaching the watch item.

### 4.2 SQL client / dialect scripts

Input:

```
.print /*
SELECT 'octokit';
```

| Check | Result |
|---|---|
| `sqlite3 :memory:` | **rc=0**, prints both `/*` and `octokit` |
| shipped `--code-only 'octokit'` | **rc=1 — genuine hit LOST** |
| shipped legacy | **rc=0** → `s1.sql:2:SELECT 'octokit';` |
| shipped physical-line incoming `in_block` trace | `[False, True]` — phantom block opened by line 1 |

A `.print` dot-command's argument is literal client text, not SQL, so its
`/*` opens no comment. The psql backslash-command and MySQL `DELIMITER`
families reinforce the dialect class. **Severity: CRITICAL**, same
dangerous direction.

## 5. Scope conflict — why this halts rather than proceeds

1. **Both breach the absolute invariant.** The `watch_item` admits no
   knowing dangerous residual, and both classes suppress genuine hits. A
   contract that ships with them documented-but-open would contradict its
   own watch item; the round-4 authority makes critical findings blocking.
2. **Both require excluded grammar.** Closing 4.1 needs C/C++ preprocessing
   and header-name grammar; closing 4.2 needs SQL client/dialect grammar
   (and touches the excluded raw-SQLite area). The kickoff forbids
   unrelated language grammar and any AST/parser dependency, and confines
   implementation to four governed paths.
3. **No generic ambiguity fallback rescues them.** Treating an
   unprovable `/*` as ambiguous-and-counting would break the preserved
   multiline C/SQL block-comment behavior the contract must keep green
   (A30/P21 and the existing block cases). The two requirements are
   mutually exclusive without the excluded grammar.
4. Therefore two in-scope contract-repair/resume mechanisms are
   identified — **narrow the invariant** or **widen the authority** — both
   maintainer decisions, neither inferable by this session. They are the
   two mechanisms this session can identify, **not an exhaustive account of
   maintainer options**: deferral, termination, recharter, or any other
   disposition remain authorized.

## 6. Two identified paths to resume (non-exhaustive)

**(A) Narrow the invariant / backlog these pre-existing defects.**
Explicitly amend the watch item (or record an explicit, bounded
carve-out) so the C/C++ header-name and SQL-client classes are
acknowledged, pre-existing, and out of scope for this slice, and file them
as tracked follow-ups. The v1.6 candidate then becomes freezable on its
authorized scope, and B.1 round 4 may be prepared against the resulting
target.

**(B) Explicitly expand scope / grant new implementation authority.**
Authorize bounded C/C++ and SQL-client ambiguity handling — a new governed
surface, new grammar allowance, and the corresponding contract, cases,
pins, and mutations — with the understanding that this is new
implementation scope beyond the frozen kickoff and beyond the round-4
critical-only repair authority.

These are **two identified paths to resume, not an exhaustive list and not a
constraint on maintainer authority.** The maintainer may equally **defer**
the decision, **terminate** the slice, **recharter** it, or direct any other
disposition. **No authority is inferred.** This session takes no option and
makes no recommendation binding on the maintainer. **Default is HALT
(default-deny): absent an explicit recorded disposition, no transition
occurs** and the slice stays halted at Phase A.

## 7. Holds in force

Post-board falsification, D.6, Phase E, Ontos session-end, push, PR,
GitHub contact, merge, issue closure, tag, release, and Move 4+ all remain
HELD. Issues **#150 and #207 remain open**. **Strict P3 is not claimed and
is not claimable** in this envelope. All prior evidence — rounds 1/2/3,
their adjudications, reproductions, receipts, prompts, and the falsified
targets v1.1–v1.5 — remains immutable and unmodified.

## 8. Exact machine status

```
i150-token: halted at Phase A round-4 repair (pre-freeze); v1.6 candidate is NOT a review target; two out-of-scope CRITICAL classes (C/C++ preprocessing header-name; SQL client/dialect) reproduced and preserved; no B.1 round-4 packet, attempt, or provider contact; GLM was not retried; strict P3 not certified; #150 and #207 remain open; maintainer disposition required — identified resume paths are (A) narrow the invariant/backlog or (B) expand scope, while defer/terminate/recharter/other dispositions remain authorized; default is halt.
```
----- END EMBEDDED PACKET 4/5 | repository path docs/reviews/i150-token-A-r4-scope-halt-adjudication.md -----

----- BEGIN EMBEDDED PACKET 5/5 | repository path docs/trackers/i150-token.md | git blob at target faa5e9c57b0148d51548d0dbd136e9dbe9cb589a -----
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
| A (v1.6) | spec-author:claude | **v1.6 candidate PRE-FREEZE FALSIFIED — NOT frozen and NOT committed as a review target; preserved only as a halted candidate in this halt-package commit** | `docs/specs/i150-token-spec.md` v1.6 (+ `manifests/i150-token.yaml`); halt record `docs/reviews/i150-token-A-r4-scope-halt-adjudication.md` | direct-run: the candidate closes its IN-SCOPE criticals — B-C1 via (a2) Python-triple-aware count+seed scanning, B-C2 via (a3) count-full/seed-empty shebang handling across BASH/PY/HASH plus explicitly shebang-aware JS (YAML inert) — with matrix 38 e2e / 38 pins / 12 self-tests / 6 mutations (A34/A35 B-C1; A36 LIVE shipped Python; A37/A38 prospective Bash/JS regressions) and a §6.4 EXECUTABLE mutation contract scored on exactly two assertions per mutation — every named PRIMARY failed and every named NON-DEPENDENT CONTROL stayed green (no "all else green" rule, no predicted total failure vector; additional dependent collateral is expected, recorded verbatim in Phase-C evidence, UNSCORED and not enumerated): M-A primaries A1/A3/A5/P1 plus required overlap A37/P37, controls A7/A17/A23/A25/P23; M-B primaries A7/P2 plus required overlap A38/P38, control A1; M-C primaries A18/A21/A22/A24/A28+P13/P17/P18/P22/P27, controls A1/A7; M-D primaries A19/P19/P14, controls A1/A7/P16; M-E primaries A30/P21+A36/P36+A37/P37+A38/P38, controls A34/A35/P34/P35; M-F primaries A34/A35/P34/P35, controls A30/P21+A36/P36+A37/P37+A38/P38 (M-E/M-F disjoint only in primaries); B-M1/B-M2 carried unfixed. BUT an independent Phase-A audit reproduced TWO further CRITICAL classes OUTSIDE scope — C/C++ preprocessing header-name (`clang -fsyntax-only -std=c11` rc=0; shipped code-only rc=1 hit lost; legacy rc=0; incoming in_block trace [False, True, True]) and SQL client/dialect (`sqlite3` rc=0 printing both; shipped code-only rc=1 hit lost; legacy rc=0; incoming in_block trace [False, True]). Both are PRE-EXISTING shipped defects, not v1.6 regressions, but they falsify the absolute watch_item and the no-knowing-dangerous-residual claim; §5 Q14 is OPEN and BLOCKING and A.5 self-review is FAILED/HELD. No generic ambiguity fallback closes them without breaking preserved C/SQL multiline block behavior; fixes need excluded grammar → scope halt for maintainer authority. Gates green (schema/conformance/grep-gates/forbidden-symbols/scope/ac-impl-detail/diff-check/issue-187/YAML/pattern-clean). No implementation byte, no provider contact, and no target/freeze commit before this halt-package commit | 2026-07-17 |
| B.1 | orchestrator (dispatcher) | **halted (round 1 incomplete, 2/3 countable)** | `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`; verdict copies `…-B.1-codex-peer.r1.md` (Request changes, watch-item BREACHED, 2 blockers + 1 major) and `…-B.1-gemini-alignment.r1.md` (Approve, CLEAN); full wave evidence under `review-board/i150-token/` | direct-run: preflights green (cli-probe 5/5; codex logged in; NeuralWatt vars present; GLM mutex free; GLM id+prompt secret-scan clean); frozen target `9195a1bd` in intent; glm seat failed `malformed-output` (zero-byte stdout after its two permitted reads; no receipt; no S6a); `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches` (captured at `review-board/i150-token/B.1-r1-require-complete.txt`) | 2026-07-16 |
| B.1 r4 (authority/prep) | orchestrator (dispatcher) | **NOT OPENED — no packet, no attempt, no dispatch; blocked by the Phase-A scope halt** | (none — no r4 intent or prompts exist) | direct-run: round 4 is AUTHORIZED (`7557989a`, critical-only, ceiling round) but its Phase-A prerequisite is pre-freeze falsified, so no round-4 target exists to bind a packet to. Round-3 truth stands unchanged — one dispatched attempt batch, mechanically INCOMPLETE at 2/3 countable (codex/peer **Reject** on executed critical B-C1 plus two minors; gemini/AGY **Approve**; attested GLM **failed** `malformed-output`, exit 0, zero stdout, no artifact/receipt/S6a, uncountable); no complete board and no canonical verdict exist for round 3; v1.5 target `6fa28e02` FALSIFIED by the countable codex B-C1 (orchestrator-reproduced) plus the incomplete board, not by whole-board rejection. **GLM was NOT retried.** Routes/roles/providers/trust unchanged; all prior evidence immutable | 2026-07-17 |
| A (Q14-B scope authority) | maintainer → spec-author:claude | **AUTHORITY RECORDED — Q14 RESOLVED by maintainer selection of path B (expand scope). The Phase-A scope halt committed at `acad1a45` is LIFTED, narrowly: the preserved Claude author session may revise the contract for bounded C/C++ preprocessing header-name handling and bounded SQL-client directive/dialect handling. No contract revision, target freeze, packet, dispatch, provider contact, implementation byte, or review exists yet — this row records authority only** | (none — no v1.7 contract, no target, no r4 intent or prompts exist) | direct-run: the allowance is an EXPLICIT grammar/scope allowance CONFINED to the existing four governed implementation paths and their existing fixture surfaces. It does NOT authorize an AST/parser dependency, broad unrelated language grammar, raw-SQLite backlog work, new schema/runtime/provider/receipt behavior, or any new implementation path unless separately authorized. The bounded contract MUST cover both reproduced dangerous-direction classes (C/C++ preprocessing header-name; SQL client/dialect directive) AND preserve normal multiline C/SQL block-comment behavior. The round-4 authority at `7557989a` remains CONTROLLING and unamended: round 4 is the absolute B/D review ceiling, critical-only blocking, same counted roster and routes (codex peer; gemini alignment through AGY; attested NeuralWatt/OpenCode literal `glm-5.2` adversarial), no cross-round stitching. Sequence: freeze a new Phase-A target → prepare and dispatch ONE fresh whole B.1 round-4 wave (the standing instruction to retry the SAME GLM route becomes eligible ONLY in that fresh coordinated wave) → on a COMPLETE board with no critical blocker, drive continuously through B.3, C, D.2, D.3, critical-only D.4 if required, and one fresh D.5 wave, then HALT at D.5. Incomplete board, route-integrity failure, scope escape, unresolved critical, or governed drift remain HARD HALTS. This row supersedes the halt framing of the two rows above ONLY as to Q14 disposition; their recorded evidence, reproductions, and v1.6 falsification stand unchanged and immutable. NO provider contact, packet, implementation, or review occurred in this authority-recording step | 2026-07-17 |
| A (v1.7) | spec-author:claude | **AUTHORED and PREPARED FOR FREEZE — Ontos `status: ready`, `original_status: frozen-for-B.1-round-4`. NOT yet a review target: the target is the SUBSEQUENT commit that will carry v1.7's final audited bytes, and no SHA is stated, invented, or placeholdered** | `docs/specs/i150-token-spec.md` v1.7 (+ `manifests/i150-token.yaml` eq:49 x2 + 4 new exact-label guards binding all 22 new labels) | direct-run under the Q14-B authority at `9fb05e9e`: §5 **Q14 RESOLVED** (path B); the `acad1a45` scope halt is retained as truthful HISTORY only and no longer blocks. Bounded design: **(a4)** C/C++ preprocessing header-name shielding on a NEW `_CPP_LIKE` config (`.c .h .cc .cpp .hpp` ONLY; `.go/.java/.rs` stay on non-header-name `_C_LIKE`), recognizing exactly `#include`/`#include_next`/`#embed` direct operands and `__has_include`/`__has_include_next`/`__has_embed` expression operands via the `#`, `%:`, or legacy `??=` introducer; `/*` and `//` inert inside a recognized `<...>`; bytes retained in BOTH channels; ordinary scanning resumes after the closing `>`; unterminated operands fail toward counting via AMBIGUOUS_OPEN; no shielding when `in_block` is True; no AST/parser. **(a5)** SQL client-line classification on `.sql` ONLY, column-zero ONLY, and ONLY when entering with `in_block` False: SQLite dot commands, psql backslash meta-commands, and the ASCII-case-insensitive MySQL `delimiter` keyword return count_region=FULL LINE / seed_region=EMPTY / block_open=False; column-zero SQLite `#` client comments return EMPTY/EMPTY/False; ordinary `--` and `/* */` preserved. FIRST-HAND HOST EVIDENCE (Apple clang 21.0.0, sqlite3 3.51.0): a39 `#if __has_include(<stddef.h/*>)` clang -std=c11 rc=0 / shipped code-only rc=1 HIT LOST; a40 `<x//octokit>` rc=0 / shipped rc=1; a41 `%:` rc=0 / shipped rc=1; a42 `??=` rc=0 under -std=c11 (trigraphs ON by default; warns `trigraph converted`) but rc=1 under -std=gnu11 (`trigraph ignored`) — LEGACY trigraph mode, pinned exactly; a43 `#if 0` + `#include <x//octokit>` rc=0 / shipped rc=1 (the `/*` variant is host-INVALID: clang rc=1 `unterminated conditional directive`, because header-names are NOT formed in skipped groups — recorded in spec §0.1.1 and disclosed as a conservative OVERCOUNT divergence, never a suppression); a44 C PRESERVATION CONTROL clang rc=0 / shipped ALREADY PASSES rc=0 emitting only line 5; a45 `.print /*` sqlite3 rc=0 printing `/*` and `octokit` / shipped rc=1 HIT LOST; a48 `# octokit /*` sqlite3 rc=0 printing ONLY `octokit` (proving the `#` line is a comment) / shipped rc=0 emitting ONLY line 1 (counts the comment AND loses the SELECT); a49 SQL PRESERVATION CONTROL sqlite3 rc=0 / shipped ALREADY PASSES rc=0 emitting only line 4. **A46/A47 are STATIC contract shapes — psql is installed but cannot run here (no server; `FATAL: database "jonathanoh" does not exist`) and mysql is ABSENT; no psql/mysql execution is claimed** (their SHIPPED behavior IS executed: both rc=1, hit lost). Matrix recalculated to **49 E2E (A1-A49) / 49 pins (P1-P49) / 12 self-tests (S1-S12) / 8 mutations (M-A-M-H)**; A1-A38/P1-P38 and M-A-M-F preserved intact; **M-G** (disable ONLY (a4)) primaries A39-A43/P39-P43, controls A44/P44 + A45-A49/P45-P49; **M-H** (disable ONLY (a5)) primaries A45-A48/P45-P48, controls A49/P49 + A39-A44/P39-P44; primary/control oracle retained with NO global all-else-green claim and collateral recorded unscored. **B-M1/B-M2 remain CARRIED noncritical — not fixed.** A.5 self-review is an honest author-family PASS scoped by five recorded limits (Phase-C obligations unproven; B-M1/B-M2 carried; A46/A47 static; (a4) skipped-group overcount disclosed; target commit does not yet exist). Round 4 remains the ABSOLUTE B/D ceiling, critical-only blocking, routes/roles/trust unchanged, no cross-round stitching. **No product byte changed** (all 8 governed/read-only blobs byte-identical to `8e3b9e64`); no packet, dispatch, or provider contact | 2026-07-17 |
| B.3 | meta-consolidator:claude (self_review) | not authored (consolidation halt: missing family verdict) | failed-gate adjudication stands in as the round record | see B.1 row | 2026-07-16 |
| B.1 r2 (prep) | orchestrator (dispatcher) | **HALTED — round 2 INCOMPLETE, 0/3 countable (orchestrator process-lifetime kill). All audits had CLEARED and every required preflight was green; the one authorized wave WAS dispatched concurrently (round 2, same frozen target), then the hosting tool killed all three background wrapper tasks at the dispatching turn's exit before any seat completed. No result file, no round-2 receipt, no verdict, no S6a. Same-round retry forbidden; B.3/C/D.2/D.3/D.4/D.5 closed for this attempt; maintainer authority required for any future new round. Adjudication: docs/reviews/i150-token-B.1-r2-orchestrator-kill-adjudication.md** | fresh whole packet bound ONLY to the v1.5 replacement target `6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1`: `review-board/i150-token/B.1.r2-dispatch-intent.yaml` (route/trust/model fields unchanged) + corrected `review-board/i150-token/prompts/B.1-codex-peer.r2.prompt.md`, `…/B.1-gemini-alignment.r2.prompt.md` (self-contained commit-bound static packet), `…/B.1-glm-adversarial.r2.prompt.md` | direct-run, exact chronology: the FIRST prompt correction removed the authored gemini summary in favor of a target-bound `git show` read plan — the second independent audit found that plan INFEASIBLE under the frozen gemini capability row (`shell:false`, `git:false`, static-inspection only; the AGY wrapper transmits only the canonical prompt bytes), so its "ALL corrected / full canonical scaffold" claim was PREMATURE. The SECOND correction (this commit) replaces the read plan with a self-contained static packet embedding the COMPLETE EXACT bytes of the spec, kickoff, and manifest at the target between delimited markers carrying per-path blob ids — mechanically re-proven byte-identical to `git show` (sha256) with marker blob ids matching the target — and no shell/git/tool requirement remains; the invalid halted-status alternative was removed (F35 requires a completed status; an unreadable packet yields a completed artifact with a bare `Request changes`/`Reject` and the stated limitation); the GLM watch-item instruction no longer states the invariant (the reviewer must locate, quote, and adjudicate the manifest's `watch_item` value itself) and the GLM issues scaffold carries the canonical `### Blocking (Critical)` seven-column table plus `### Should-fix (Major)` / `### Minor`. SCAN TRUTH (current packet, per the kickoff's scan scope): the REQUIRED production scans — the exact GLM board/dispatch id and the full final GLM prompt bytes — are CLEAN (and must be rerun immediately before actual transmission); OPTIONAL supplemental scans were also run: codex prompt CLEAN; the full gemini prompt returned ONE high-entropy finding localized entirely to the byte-exact frozen embedded input bytes (spec §11 anchor identifiers; the kickoff's own worktree-path and base-SHA assignment lines; a long manifest assertion name) — adjudicated a benign false-positive and NON-GATING under the frozen kickoff scope (lines 434-454 scope the outbound-prompt scan to GLM; lines 411-419 add no all-family requirement); the scanner is UNCHANGED, no allowance/suppression was added, and the embedded bytes remain exact. `git diff --check` is CLEAN after removing one trailing blank line at gemini-prompt EOF (outside the embedded bytes; extraction equality re-proven afterward). Dispatch remains gated on the standing audit protocol. | 2026-07-16 |
| B.1 r3 | orchestrator (dispatcher) | **TERMINAL HARD HALT — round 3 incomplete, 2/3 countable; absolute review-round ceiling reached** | `docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md`; Codex/Gemini verdicts and immutable wave evidence under `review-board/i150-token/` | batch `i150-token-B.1-round-3-20260717T025145Z`; all attempts launched within one second under a persistent foreground supervisor. Codex completed/direct-run and **Reject** with reproduced critical B-C1/watch-item BREACHED; Gemini/AGY completed/static and **Approve**, CLEAN; GLM failed `malformed-output` after one `glm-5.2` attempt (zero-byte stdout; no artifact/receipt/S6a). Exactly 2 r3 receipts. `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches`; no retry/substitution/fallback/round 4. | 2026-07-17 |
| B.3 r3 | meta-consolidator:claude (self_review) | not authored (terminal failed-gate adjudication only; not a canonical B.3 verdict) | `docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md` | incomplete board plus live blocker; no implementation authority | 2026-07-17 |
| C | implementation-author:claude | **not reached — closed by B.1 r3 terminal halt** | 4 governed paths remain byte-identical to the effective base | round ceiling reached; Codex B-C1 requires a new Phase-A contract | 2026-07-17 |
| D.2 | orchestrator (dispatcher) | **not reached — closed by B.1 r3 terminal halt** | none | Phase C never opened | 2026-07-17 |
| D.3 | meta-consolidator:claude (self_review) | **not reached — closed by B.1 r3 terminal halt** | none | D.2 never opened | 2026-07-17 |
| D.4 | fix-author:claude | **not reached — closed by B.1 r3 terminal halt** | none | no implementation or certifying board | 2026-07-17 |
| D.5 | orchestrator (dispatcher) | **not reached — terminal stop occurred at B.1 r3** | none | absolute round ceiling; no certifying wave dispatched | 2026-07-17 |
| post-board falsification | orchestrator | held / not run | none | maintainer-held; no completed board | 2026-07-17 |
| D.6 | final-approval (mechanical) | held / not run | none | maintainer-held; strict P3 not certified | 2026-07-17 |
| E | orchestrator | held / not run | no retro or Ontos session-end | maintainer-held; no push/PR/GitHub action | 2026-07-17 |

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
- 2026-07-17 (B.1 ROUND 3 TERMINAL HARD HALT): after all packet audits,
  whole-lifecycle feasibility checks, route-specific readiness checks, and
  required secret scans cleared, the maintainer explicitly approved
  transmitting the exact packet to OpenAI Codex, Google/AGY Gemini, and
  NeuralWatt/OpenCode GLM. One persistent foreground supervisor launched
  all three immutable attempts within one second under shared batch
  `i150-token-B.1-round-3-20260717T025145Z`; no wrapper was orphaned
  and all locks were released. Codex completed/direct-run on
  `gpt-5.6-sol` and returned **Reject**: critical B-C1 proves
  shipped-compatible `count_region` text can make a closed same-line
  triple string look open, seed phantom triple state, consume the next
  genuine opener, and suppress the later genuine body hit. The orchestrator
  independently reproduced the valid four-line file, shipped emission of
  line 3, full-line CLOSED versus retained-region OPEN state, and specified
  seed trace `[False, True, False, False]`; capture:
  `review-board/i150-token/B.1-r3-blocker-reproduction.txt`.
  Gemini/AGY completed/static and returned **Approve**, CLEAN. GLM made one
  literal `glm-5.2` NeuralWatt attempt, read only the permitted
  spec/manifest, detected no 429, used no fallback, exited provider-side 0,
  but emitted ZERO stdout bytes and no verdict; the wrapper truthfully
  recorded `malformed-output`, no artifact/receipt/S6a. Exactly two r3
  receipts exist. `verify-family-dispatch --require-complete` exited 1:
  `FAILED — 1 violation(s) across 3 dispatches` (captured at
  `review-board/i150-token/B.1-r3-require-complete.txt`). Round 3 is
  the absolute ceiling: no retry, substitution, fallback, evidence upgrade,
  carryover, or round 4; B.3 was not authored; C/D.2/D.3/D.4/D.5 were not
  opened and D.5 was not reached. Exact terminal status:
  `i150-token: halted at B.1 round 3; 2/3 countable; Codex Reject with
  reproduced B-C1; GLM malformed-output; round ceiling reached; D.5 not
  reached; strict P3 not certified; #150 and #207 remain open; maintainer
  authority required.`
  Closeout validation: schema, manifest conformance 4/4, grep gates,
  forbidden-symbol scan, review-seat check, 62-path scope check, and the
  non-raw staged whitespace check all passed. Full
  `bash scripts/verify-all.sh` **PASSED**; the sole skip was the
  operator-opt-in NeuralWatt live probe. Whole-index whitespace findings
  are confined to the immutable, hash-bound Codex raw stderr capture and
  were not normalized.
- 2026-07-17 (NEW maintainer authority — ROUND 4 + critical-only blocking):
  the maintainer explicitly amended the prior round-3 ceiling and authorized
  a fresh B.1 round 4, with round 4 now the ABSOLUTE CEILING for any B or D
  review phase. Critical findings remain blocking and must be repaired before
  advancement; should-fix/major and minor findings are preserved and carried
  without stopping the lifecycle unless their executed evidence establishes
  critical impact. B-C1 is critical, so the preserved Claude author session
  must revise the Phase-A contract, freeze a new target, and then convene one
  fresh whole B.1 round-4 wave. The counted roster, roles, providers, model,
  and trust plan remain unchanged: Codex peer, Gemini/AGY alignment, and the
  same NeuralWatt/OpenCode literal `glm-5.2` adversarial route. No
  cross-round stitching; all three seats receive new immutable attempts,
  result rows, and route resolutions. If B.1 is complete and contains no
  critical blocker, continuous authority resumes through B.3, C, D.2, D.3,
  critical-only D.4 as needed, and one fresh D.5 wave, then HALT at D.5.
  Incomplete boards, route-integrity failure, scope escape, unresolved
  critical findings, or governed drift still hard-halt. Post-board
  falsification, D.6, Phase E, Ontos session-end, push/PR/GitHub, merge,
  issue closure, tag, release, and Move 4+ remain held.

- 2026-07-17 (Phase-A v1.6 critical-only repair — AUTHORING, uncommitted;
  prepared for freeze): under the committed round-4 critical-only authority
  (`7557989a`), this session performed the critical-only Phase-A repair. It
  edited ONLY `docs/specs/i150-token-spec.md` and
  `manifests/i150-token.yaml` (plus these append-only records); no
  implementation byte, no provider contact, no dispatch, no commit.
  - **Round-3 truth (unchanged, restated exactly).** Round 3 was ONE
    dispatched attempt batch and a mechanically **INCOMPLETE board: 2/3
    countable**. codex/peer completed → **Reject** on executed critical
    **B-C1** (plus two minor findings, B-M1/B-M2); gemini/AGY alignment
    completed → **Approve** (watch-item CLEAN); attested GLM adversarial
    **failed** — `malformed-output`, exit 0 with zero stdout bytes, no
    verdict artifact, no receipt, no S6a — and is **uncountable**. **No
    complete board and no canonical verdict exist for round 3.** The v1.5
    target `6fa28e02` is therefore FALSIFIED by the countable codex seat's
    executed B-C1 (independently reproduced first-hand by this
    orchestrator) together with the incomplete board — not by any
    whole-board rejection.
  - **B-C1 provenance** is preserved board evidence (codex r3 verdict +
    `review-board/i150-token/B.1-r3-blocker-reproduction.txt` +
    `docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md`).
    **B-C2 provenance is INTERNAL**: an independent pre-freeze audit of the
    uncommitted draft, orchestrator-reproduced first-hand. **B-C2 is not a
    board result** and no seat has seen the v1.6 contract.
  - **Corrections.** (a2) Python-triple-aware count+seed scanning: for
    `_PY_LIKE` entered from code context, triples are recognized ahead of
    ordinary quotes, comment/quote leaders are inert inside an open triple,
    only a parity-valid (odd-backslash-ignored) matching delimiter closes,
    the scan continues in code context after close, and valid triple content
    is retained in BOTH channels — so `detect_open_triple(seed_region, …)`
    is faithful. (a3) shebang correction: for a recognized `#!` directive
    reached from non-block/code context, `count_region` = the FULL original
    content, `seed_region` = `""`, `block_open` = False — directives are
    countable but never a source of triple/quote/heredoc state, generically
    across shebang-aware routes (YAML-like is inert). The helper signature
    and both text channels are unchanged; there are now **two named
    count-vs-seed divergences** (the unterminated-block tail and the shebang
    directive) and no "sole divergence" claim remains.
  - **Coverage.** A34/P34 (B-C1 four-line), A35/P35 (B-C1 same-line token loss),
    A36/P36 (B-C2 Python — LIVE shipped poisoning, trace `[F,T,F,F]`),
    A37/P37 (B-C2 Bash — shipped-fail W1 control; shipped Bash carries no
    quote state at all, so A37 is a PROSPECTIVE witness against the
    regression v1.6's new carried shell quotes would introduce without
    (a3)), and A38/P38 (B-C2 Node/JS — shipped-fail W2 control and
    prospective witness; `_JS_LIKE` now sets `shebang_aware: True`
    explicitly rather than inheriting `_C_LIKE`'s False). Totals are
    **38 E2E / 38 pins / 12 self-tests / 6 mutations** (A1–A38 / P1–P38 /
    S1–S12 / M-A–M-F). §6.4 carries an EXECUTABLE mutation contract: each
    mutation is scored on exactly two assertions — every named PRIMARY
    TARGET failed, and every named NON-DEPENDENT CONTROL stayed green. There
    is no global "all else green" rule and no predicted total failure
    vector; collateral from shared-feature mutations is expected, recorded
    verbatim in Phase-C evidence, and UNSCORED. Scored sets: **M-A** primaries
    A1/A3/A5/P1 with required overlap A37/P37 also failing, controls
    A7/A17/A23/A25/P23; **M-B** primaries A7/P2 with required overlap
    A38/P38 also failing, control A1; **M-C** primaries
    A18/A21/A22/A24/A28 + P13/P17/P18/P22/P27, controls A1/A7; **M-D**
    primaries A19/P19/P14, controls A1/A7/P16; **M-E expanded** primaries
    A30/P21 + A36/P36 + A37/P37 + A38/P38, controls A34/A35/P34/P35;
    **M-F stays narrow** (revert (a2) only) primaries A34/A35/P34/P35,
    controls A30/P21 + A36/P36 + A37/P37 + A38/P38. The M-A/M-B overlaps
    are disclosed and REQUIRED rather than denied — each removes the carried
    state those cases depend on — and no total collateral is predicted. **Only M-E and M-F carry the disjointness
    claim, and only of their primaries**: M-E attacks which text reaches
    seeding, M-F attacks how the one scan lexes Python triples.
  - **B-M1 and B-M2 are CARRIED, not fixed** — no claim otherwise is
    recorded anywhere.
  - Routes, roles, providers, and trust tiers are UNCHANGED (codex peer,
    gemini through AGY, attested NeuralWatt/OpenCode `glm-5.2` adversarial);
    all earlier evidence — rounds 1/2/3, adjudications, reproductions,
    receipts, prompts, and the falsified targets v1.1–v1.5 — remains
    immutable.
  - **B.1 round-4 packet preparation remains a SUBSEQUENT step** after the
    v1.6 target commit exists; that commit's exact SHA will be recorded in
    the later round-4 prep row (no SHA is invented or placeholdered here).
  - All existing holds remain: post-board falsification, D.6, Phase E, Ontos
    session-end, push/PR/GitHub, merge, issue closure, tag, release, and
    Move 4+. Issues #150/#207 stay open; strict P3 is not claimed.

- 2026-07-17 (PRE-FREEZE AUTHORITY/SCOPE HALT — supersedes the note above
  within this same uncommitted diff): the out-of-scope Rust/BOM expansion
  (`_RUST_LIKE`, A39/P39, the BOM predicate widening, M-G, and all Rust
  host/reference claims) has been REMOVED from the candidate; the in-scope
  matrix is restored to **38 E2E / 38 pins / 12 self-tests / 6 mutations
  (A34–A38 / P34–P38, M-A–M-F)**, with (a3) covering the existing
  shebang-aware BASH/PY/HASH routes plus explicitly shebang-aware JS. An
  independent Phase-A audit then reproduced TWO CRITICAL but OUT-OF-SCOPE
  classes at the frozen target — C/C++ preprocessing header-name
  (`#if __has_include(<stddef.h/*>)`; clang rc=0; shipped code-only rc=1
  with the hit lost; legacy rc=0; incoming in_block trace [False, True, True]; also `//`
  inside angle header names and the `%:` introducer) and SQL client/dialect
  (`.print /*` + `SELECT 'octokit';`; sqlite3 rc=0 printing both; shipped
  code-only rc=1 with the hit lost; legacy rc=0; incoming in_block trace [False, True]; psql backslash and
  MySQL DELIMITER families reinforce it). Both are
  PRE-EXISTING shipped defects rather than v1.6 regressions, but they
  falsify the absolute watch_item and the no-knowing-dangerous-residual
  claim, and no generic ambiguity fallback can close them without breaking
  preserved C/SQL multiline block behavior. Their fixes need grammar the
  kickoff excludes. Therefore **v1.6 is marked PRE-FREEZE FALSIFIED / NOT A REVIEW TARGET**,
  §5 Q14 is OPEN and BLOCKING, A.5 self-review is FAILED/HELD (both the
  "implementable without follow-up questions" and "every open question has a
  recommendation" rows are NO/HELD), and §6.4 now carries an EXECUTABLE
  mutation contract (each mutation scored on exactly two assertions — every
  named primary target failed and every named non-dependent control stayed
  green; no global "all else green" rule, no predicted total failure vector,
  and collateral from shared-feature mutations recorded in Phase-C evidence
  but unscored), the slice HALTS at Phase A, and the durable record is
  `docs/reviews/i150-token-A-r4-scope-halt-adjudication.md`. **No B.1 round-4 packet, attempt, or provider contact occurred; GLM was
  NOT retried — because no lifecycle-eligible target or packet exists to
  retry it against, not because a retry is ruled out; the maintainer's
  standing instruction to retry the same frozen GLM route stays recorded
  and is blocked only until a future B.1 round-4 wave is lifecycle-eligible;
  v1.6 is NOT frozen and NOT committed as a review target —
  it is preserved only as a halted candidate in this halt-package commit,
  and no target/freeze commit exists or may be created for it; no
  authority is inferred and no scope self-expanded.** Maintainer disposition is
  required. Two NON-EXHAUSTIVE resume paths are identified: (A) explicitly
  narrow the invariant / backlog these pre-existing defects, or (B)
  explicitly expand scope with new implementation authority for bounded
  C/C++ and SQL-client ambiguity handling. These do NOT constrain maintainer
  authority — defer, terminate, recharter, or any other disposition remain
  authorized. Default is HALT (default-deny): absent an explicit recorded
  disposition, no transition occurs, and no recommendation here binds. B-M1/B-M2 remain carried. All holds remain (post-board
  falsification, D.6, Phase E, Ontos session-end, push/PR/GitHub, merge,
  issue closure, tag, release, Move 4+); #150/#207 stay open; strict P3 is
  not claimed.

- 2026-07-17 (NEW maintainer authority — Q14 RESOLVED, PATH B: bounded scope
  expansion; supersedes the PRE-FREEZE AUTHORITY/SCOPE HALT recorded above and
  committed at `acad1a45`): the maintainer explicitly authorized **Q14-B —
  expand implementation scope for bounded C/C++ header-name and SQL-client
  handling**. Exact lifecycle truth:
  1. **Q14 is RESOLVED** by maintainer selection of path B. It is no longer an
     open blocking question; the default-deny halt on Q14 is discharged.
  2. The Phase-A scope halt at `acad1a45` is **LIFTED ONLY** so far as to let
     the preserved Claude author session revise the contract for **bounded
     C/C++ preprocessing header-name handling** and **bounded SQL-client
     directive/dialect handling**. Nothing else about the halt is disturbed.
  3. This is an **explicit grammar/scope allowance WITHIN the existing four
     governed implementation paths and their existing fixture surfaces**. It
     does NOT authorize an AST/parser dependency, broad unrelated language
     grammar, raw-SQLite backlog work, new schema/runtime/provider/receipt
     behavior, or any new implementation path unless separately authorized.
  4. The bounded contract **MUST cover both reproduced dangerous-direction
     classes** (C/C++ preprocessing header-name; SQL client/dialect directive)
     **AND preserve normal multiline C/SQL block comments**.
  5. The round-4 authority at `7557989a` **remains CONTROLLING**: round 4 is
     the ABSOLUTE ceiling for any B or D review; critical-only blocking;
     unchanged counted roster and routes (codex peer; gemini alignment through
     AGY; attested NeuralWatt/OpenCode literal `glm-5.2` adversarial); NO
     cross-round stitching.
  6. Once a **new Phase-A target is frozen**, prepare and dispatch **ONE fresh
     whole B.1 round-4 wave**. The standing instruction to retry the **SAME GLM
     route** becomes ELIGIBLE ONLY in that fresh coordinated wave — it is not
     eligible before a frozen target exists.
  7. On a **COMPLETE B.1 with no critical blocker**, drive CONTINUOUSLY through
     B.3, C, D.2, D.3, critical-only D.4 if required, and ONE fresh D.5 wave,
     then **HALT at D.5**.
  8. Incomplete board, route-integrity failure, scope escape, unresolved
     critical, or governed drift **remain HARD HALTS**.
  9. **Still HELD:** post-board falsification, D.6, Phase E / Ontos
     session-end, push/PR/GitHub contact, merge, issue closure, tag, release,
     and Move 4+. Issues #150/#207 remain OPEN; strict P3 is NOT claimed and
     NOT claimable in this envelope.
  10. **NO provider contact, packet, implementation, or review occurred in this
      authority-recording step.** No contract revision and no target freeze
      exist yet; v1.6 remains pre-freeze falsified and NOT a review target, and
      all prior evidence (rounds 1/2/3, adjudications, reproductions, receipts,
      prompts, and the falsified targets v1.1–v1.6) remains immutable.

- 2026-07-17 (Phase-A v1.7 AUTHORED under Q14-B `9fb05e9e` — prepared for
  freeze; uncommitted): the spec is revised to **v1.7** with Ontos
  `status: ready` and `original_status: frozen-for-B.1-round-4`. §5 **Q14 is
  RESOLVED** by the maintainer's Q14-B selection at `9fb05e9e`; the scope
  halt at `acad1a45` and its adjudication are retained as **truthful history
  only** and no longer block. Every active PRE-FREEZE-FALSIFIED / Q14-open /
  no-target / self-review-FAILED statement is removed from live prose and
  preserved in the §0 revision record. **No target SHA exists or is
  invented**: v1.7 becomes a review target only once the SUBSEQUENT commit
  carrying its final audited bytes exists, and B.1 round-4 packet prep
  follows that commit. Bounded Q14-B design added as §4.1.2**(a4)** (C/C++
  preprocessing header-names, `_CPP_LIKE` = `.c .h .cc .cpp .hpp` only) and
  §4.1.2**(a5)** (SQL client lines, `.sql` only, column-zero only,
  `in_block` False only); both are recognition-only bounded helpers inside
  the existing single scan and the existing four governed paths — no
  AST/parser, no broad grammar, no raw-SQLite work, no new implementation
  path. Matrix recalculated to **49/49/12/8** (A39–A49, P39–P49, M-G, M-H
  added; A1–A38/P1–P38 and M-A–M-F intact). Manifest: both cardinality
  assertions `eq:49`, plus four new exact-label guards binding all 22 new
  labels exactly once (verified NON-VACUOUS — they fail today because Phase C
  has not run). **B-M1/B-M2 remain carried noncritical findings, not fixed.**
  Round 4 remains the absolute B/D ceiling with critical-only blocking,
  unchanged routes/roles/trust, and no cross-round stitching. All host
  evidence was reproduced first-hand (Apple clang 21.0.0, sqlite3 3.51.0)
  and is recorded in the phase row above; **A46/A47 are static contract
  shapes — psql cannot run here and mysql is absent, so no psql/mysql
  execution is claimed**. Three findings CONSTRAIN the design and are
  recorded in spec §0.1.1: (1) header-names are not formed inside skipped
  `#if 0` groups (`#if 0` + `#include <a/*>` → clang rc=1
  `unterminated conditional directive`), so (a4) shields regardless of
  conditional liveness and its skipped-group divergence is a disclosed
  OVERCOUNT — watch-item-safe, never a suppression — and A43 therefore uses
  a `//` operand; (2) trigraphs are ON by default under strict-ISO
  `-std=c11` and OFF under `-std=gnu11`, so A42 is pinned to legacy trigraph
  mode exactly; (3) psql/mysql are not executable here. **No product byte
  changed, no packet was built, no seat was dispatched, no provider was
  contacted, and nothing is staged or committed.**
----- END EMBEDDED PACKET 5/5 | repository path docs/trackers/i150-token.md -----
