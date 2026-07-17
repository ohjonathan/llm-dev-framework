---
id: i150-token-spec
deliverable_id: i150-token
role: spec-author
family: claude
version: 1.8
status: ready
original_status: maintainer-authorized-for-phase-c-after-r4
---

# Spec v1.8 — i150-token

> **POST-D.5 NOTICE (2026-07-17):** v1.8 and its 49/49 matrix remain the
> immutable contract reviewed and implemented at Phase-C target `0bc87a5d`.
> The current PR head contains a later uncertified correction for Claude's
> reproduced SQL multiline-string regression: `_SQL_LIKE.multiline_quotes`
> now carries the single-quote delimiter. See
> `docs/reviews/i150-token-post-D.5-claude-falsification-response.md`.
> This notice does not retrofit the correction into the frozen target or
> upgrade any B/D evidence; certification remains held.

> **STATUS: READY — prepared for freeze as the maintainer-authorized Phase-C
> target; NOT YET FROZEN.** Authored under the committed **Q14-B scope
> authority at `9fb05e9e`** and the post-round-4 transition authority at
> `a4c0e716`. Q14 remains resolved by maintainer selection of path B
> (bounded scope expansion). This revision closes the two
> previously in-scope criticals (**B-C1**, **B-C2**) and, under the new
> bounded allowance, the **two formerly out-of-scope CRITICAL classes**
> (§0.1): C/C++ preprocessing header-names and SQL client lines. Every
> claim below is reproduced first-hand on this host.
>
> **This candidate becomes the Phase-C target only once the commit carrying
> the final audited v1.8 bytes exists.** No target SHA is stated, invented,
> or placeholdered here. Under `a4c0e716`, no new B.1 or B.3 occurs; Phase C
> opens directly after that target commit validates and freezes these bytes.
> The scope halt committed at `acad1a45` remains
> truthful historical evidence of the round-4 Phase-A conflict, and its
> adjudication is immutable, but it **no longer blocks this bounded
> revision**. Round 4 remains the absolute ceiling for D.2 and D.5; there is
> no round 5. Routes, roles, and trust tiers are unchanged; no cross-round
> stitching, silent substitution, fallback, or evidence upgrade is allowed.
> Certification remains explicitly held because B.1 round 4 was incomplete;
> reaching D.5 is not strict-P3 certification.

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

**v1.8 (THIS revision)** — authorized by the post-round-4 transition record
at `a4c0e716`. It preserves the failed/incomplete v1.7 B.1 round-4 board as
immutable history and corrects all seven Codex findings against that target:
**B4-CX-01**, **B4-CX-02**, **B4-MJ-01**, **B4-MJ-02**, **B4-MJ-03**,
**B4-MN-01**, and **B4-MN-02**. The bounded Q14-B behavior and the matrix stay
at **49 E2E / 49 pins / 12 self-tests / 8 mutations**. No new B.1 or B.3 is
authorized; once the subsequent commit carrying these final audited bytes
exists and validates, Phase C opens directly. D.2, D.3, critical-only D.4 if
needed, and D.5 remain authorized at round 4, the absolute ceiling. Strict P3
and certification remain held; no SHA is invented inside this revision.

**v1.7** (`5e95a598`; FALSIFIED by the incomplete B.1 round-4 attempt and
superseded by v1.8) — authored under the committed **Q14-B scope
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
The round-4 Codex seat returned two critical, three major, and two minor
findings; all seven are corrected in v1.8. The failed board, its evidence,
and its terminal adjudication remain immutable and are not upgraded.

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
`precompute_line_states` call sites) so, in the v1.6 matrix, it kills
A30/P21 **and** A36/P36, A37/P37, and A38/P38 — every divergence that
existed in that historical revision. v1.8 extends M-E for the third SQL
divergence. **M-F is not expanded**: M-F remains exclusively the Python-triple-aware revert and kills only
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

This is the **second of exactly three named count-vs-seed divergences**. The
third is the executable SQL client-line return of §4.1.2(a5): the full line
counts while its seed is empty (A45-A47/P45-P47). The first remains A30's
unterminated-block ambiguity tail. Any "sole divergence", "two divergences",
or "identical-except-one" framing is removed.

Codex findings **B4-MN-01** and **B4-MN-02** are addressed in v1.8: the E2E
fixture's assertion helper reports each failed dimension (exit status,
missing required output, and present forbidden output), and §3/§10.1/§6.4
name `shasum -a 256` as the required mutation-restoration hash tool.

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
- Governing authority for THIS revision: the committed post-round-4
  transition record at `a4c0e716`, read together with Q14-B `9fb05e9e` and
  the round ceiling at `7557989a`. All seven Codex findings are authorized
  for correction. No new B.1/B.3 occurs; Phase C opens after the v1.8 target
  is validated and frozen. D.2, D.3, critical-only D.4 if required, and D.5
  run at round 4, the absolute ceiling; no round 5 exists. Routes remain
  frozen (codex, gemini through AGY, attested NeuralWatt/OpenCode GLM), and
  certification remains explicitly held.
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
    rejection;
  - the **falsified v1.7 target `5e95a598`**, the incomplete 2/3 round-4
    board, Codex Reject, Gemini Approve, failed GLM route, receipts, and
    terminal adjudication. None carries into or certifies v1.8.
- WIP parts bin (read-only): `414d85dc…`, three permitted #150 paths only.
- Host tools: bash, git, python3, POSIX `grep -E`, `shasum -a 256` for
  mutation baseline/restoration proofs, optionally `rg`, and (authoring-time
  only) `node --check` for JS repro verification.
- **Phase-C target freeze is the SUBSEQUENT step.** §5 Q14 is RESOLVED
  (Q14-B at `9fb05e9e`), but this candidate becomes the Phase-C target only
  once the commit carrying its final audited v1.8 bytes exists. No target SHA
  is stated, invented, or placeholdered here. Under `a4c0e716`, no new B.1
  intent/prompt/dispatch and no B.3 occurs. Round 4 remains the absolute D
  ceiling, routes/roles/trust tiers are unchanged, and no cross-round
  stitching, fallback, or evidence upgrade is permitted.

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
| `_PY_LIKE` | `multiline_quotes: set()` | no carried quote state; Python triple state remains governed separately by `py_triple` |
| `_C_LIKE` | `multiline_quotes: set()` | no carried quote state on `.go/.java/.rs` |
| `_SQL_LIKE` | `multiline_quotes: set()` | no carried quote state on `.sql`; independent from `sql_client_lines` |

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
for future-state seeding. It has **exactly three named divergences** from
`count_region` (there is no "sole" or "two-divergence" framing): (i) the unterminated-block
ambiguity tail is EXCLUDED (A30/P21); (ii) a recognized shebang directive
contributes **no** seed bytes at all per (a3) (A36/P36, A37/P37, A38/P38);
and (iii) an executable SQL client line counts in full while contributing no
seed bytes per (a5) (A45/P45, A46/P46, A47/P47). The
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
`_scan_cpp_header_name(text, i) -> ("closed", end_index) |
("ambiguous", len(text)) | None`, is integrated into the existing single
scan — **no AST, no parser, no second lexical lane**. `i` is exactly the
string index of the first character of a recognized preprocessing
introducer (`#`, `%:`, or `??=`) on the physical line.

The return protocol is exhaustive and tagged. `None` means no recognized
directive/header operand begins at `i`, so the caller advances through the
ordinary scanner with no shielding. `("closed", end_index)` means a
recognized angle operand closed on the physical line; `end_index` is the
index immediately after its `>`, and ordinary scanning resumes at that
index. `("ambiguous", len(text))` means a recognized angle operand began but
did not close before physical-line end, or uses an unsupported splice; the
caller retains/counts the row through `AMBIGUOUS_OPEN`, returns no block-open
state, and does not continue ordinary comment recognition on that row.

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

Add the 49 `[i150]` end-to-end cases of §6.1. Extend the existing `assert`
helper without changing its pass labels: on failure it MUST report every
failed dimension separately — `exit status` with expected/actual values,
`required output missing` with the missing literal/row, and `forbidden
output present` with the unexpected literal/row. Multiple failed dimensions
on one case are all reported; a generic case-only failure is forbidden.
Existing cases otherwise remain byte-identical. Every multi-line JS/shell/python input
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
A30+A36+A37+A38+A45+A46+A47→M-E (primary); A34+P34+A35+P35→M-F (primary). M-A primaries are A1/A3/A5/P1 against controls A7/A17/A23/A25/P23; M-B primaries are A7/P2 against control A1; M-D primaries are A19/P19/P14 against controls A1/A7/P16. A37/P37 is a required disclosed overlap of M-A and A38/P38 of M-B — each MUST also fail. Per §6.4 each mutation is scored on exactly two assertions — every named primary target failed, and every named non-dependent control stayed green — with no global "all else green" expectation and no predicted total failure vector; collateral beyond the named sets is recorded in Phase-C evidence but unscored. **Only M-E and M-F carry a disjointness claim, and they are disjoint in their primaries**: M-E attacks WHICH TEXT reaches seeding (count vs seed) and its primaries cover all three channel divergences (A30/P21, A36/P36, A37/P37, A38/P38, A45/A46/A47); P45/P46/P47 are controls because M-E changes the consumer, not the producer. M-F attacks HOW the one scan lexes Python triples and its primaries are the cases where both channels agree but retained text would be unfaithful without (a2) (A34/A35/P34/P35). Neither kills the other's primaries. No disjointness is claimed for M-A/M-B: M-A and M-B remove the carried state A37/A38 depend on, so those overlaps are disclosed and required rather than denied.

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
| M-E (count-as-seed consumer poisoning; ALL THREE text-seeding divergences): seed from `count_region` instead of `seed_region` at the `precompute_line_states` call sites | seeding call sites | **Primaries (MUST fail):** A30/P21, A36/P36, A37/P37, A38/P38, and A45/A46/A47 — the block tail leaks into seeding, each retained shebang's triple/quote/template bytes seed phantom state, and each executable SQL client line's literal `/*` poisons the following SELECT. **Controls (MUST stay green):** A34, A35, P34, P35 (their two channels agree) and P45/P46/P47 (these pins prove the producer still returns full-count/empty-seed; M-E mutates only the consumer). Further collateral recorded, unscored |
| M-F (revert Python-triple-aware scanning, the B-C1 regression; NOT expanded): disable ONLY the §4.1.2(a2) branch | the (a2) branch only | **Primaries (MUST fail):** A34, A35, P34, P35. **Controls (MUST stay green):** A30/P21, A36/P36, A37/P37, A38/P38 (all fixed by (a3), independent of (a2)). Further collateral recorded, unscored |
| M-G (Q14-B; C/C++ header-name shielding OFF): disable ONLY `_scan_cpp_header_name` — the (a4) branch — leaving configuration, block authority, ordinary scanning, and (a5) untouched | the (a4) helper only | **Primaries (MUST fail):** A39, A40, A41, A42, A43 and pins P41, P43 — every named target depends on successful helper recognition or its tagged ambiguous result. **Controls (MUST stay green):** P39 (routing/config), P40 (negative non-recognition), P42 (pre-existing block authority), A44/P44 (ordinary scan resumes after a closed operand and a real following `/*` opens), and the whole SQL set A45–A49/P45–P49 (different config/helper). Additional dependent collateral is expected — recorded verbatim in evidence, unscored and not enumerated here |
| M-H (Q14-B; SQL client-line classification OFF): disable ONLY `_classify_sql_client_line` — the (a5) branch — leaving every other rule, including (a4), untouched | the (a5) branch only | **Primaries (MUST fail):** A45, A46, A47, A48 and pins P45, P46, P47, P48. **Controls (MUST stay green):** A49/P49 (the SQL preservation control — ordinary `--` / `/* … */` behavior is untouched by (a5)) and the whole C set A39–A44/P39–P44 (a different config and a different helper). Additional dependent collateral is expected — recorded verbatim in evidence, unscored and not enumerated here |

Restoration protocol (mutations run against the UNCOMMITTED Phase-C tree):
before the first of the EIGHT mutations, copy the pristine Phase-C
`scripts/_lib/strip_comments.py` to a temp location and record its sha256
with `shasum -a 256`; after EACH mutation run, restore byte-for-byte from
that copy and verify with `shasum -a 256` that the hash matches; never use a
git checkout for restoration. All commands,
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
        |  after each run, verified via [ext:shasum -a 256]; evidence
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
             |      _scan_cpp_header_name -> tagged closed(end) /         |
             |        ambiguous(len) / None result                         |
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
| §4.1.1 | `_PY_LIKE.multiline_quotes = set()` | `_PY_LIKE` dict literal | schema-field |
| §4.1.1 | `_C_LIKE.multiline_quotes = set()` | `_C_LIKE` dict literal | schema-field |
| §4.1.1 | `_SQL_LIKE.multiline_quotes = set()` | `_SQL_LIKE` dict literal | schema-field |
| §4.1.1 | `_CPP_LIKE.cpp_header_names = True` on **exactly** the five extensions `.c .h .cc .cpp .hpp` | `_CPP_LIKE["cpp_header_names"]` + the five `_EXT_LANG` entries routing to `_CPP_LIKE` | schema-field |
| §4.1.1 | `_C_LIKE.cpp_header_names` absent/False — the `.go .java .rs` split: they stay on the NON-header-name C-like route and (a4) never fires for them | `_C_LIKE` dict literal + the `.go/.java/.rs` `_EXT_LANG` entries | schema-field |
| §4.1.1 | `_SQL_LIKE.sql_client_lines = True` (`.sql` only; `multiline_quotes` and the `--` / `/* */` rules unchanged) | `_SQL_LIKE["sql_client_lines"]` | schema-field |
| §4.1.2a4 | C/C++ preprocessing header-name shielding branch (Q14-B; closes class 1) | `_scan_code_regions` `cpp_header_names` branch | function |
| §4.1.2a4 | bounded operand lexer; `i` is the first character of `#`/`%:`/`??=`; returns `("closed", end_index)` / `("ambiguous", len(text))` / `None` with the exhaustive caller semantics in §4.1.2(a4) | `_scan_cpp_header_name(text, i)` | function |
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
| `_scan_cpp_header_name(text, i)` (NEW; private) | none — no shipped helper recognizes preprocessing header-names, which IS the class-1 defect | bounded recognition of §4.1.2(a4); `i` indexes the introducer's first character and the tagged return distinguishes closed, ambiguous, and non-recognized outcomes | **New helper (add; no existing name reused or retired)** | Reachable ONLY from `_CPP_LIKE` (`cpp_header_names` True) and ONLY when `in_block` is False. `("closed", end_index)` resumes immediately after `>`; `("ambiguous", len(text))` force-counts with no block state; `None` leaves ordinary scanning unchanged. **Disclosed divergence from a real preprocessor:** it shields recognized operands regardless of `#if` liveness, because this scanner cannot evaluate conditionals (§0.1.1 finding 1, host-proven: `#if 0` + `#include <a/*>` is clang rc=1 `unterminated conditional directive`, while the same operand under an active `__has_include` is rc=0). In a skipped group this OVERCOUNTS where a compiler would see a comment — the watch-item-safe direction, never a suppression. Pinned: A39–A44, P39–P44 |
| `_classify_sql_client_line(text)` (NEW; private) | none — shipped `_SQL_LIKE` treats a client line as SQL, which IS the class-2 defect | bounded column-zero classification into `executable` / `client-comment` / None per §4.1.2(a5) | **New helper (add; no existing name reused or retired)** | Reachable ONLY from `_SQL_LIKE` (`sql_client_lines` True) and ONLY when `in_block` is False, so a real open block comment stays authoritative. Divergence from shipped is intentional and host-backed in both directions: an executable client line's `/*` no longer seeds state (sqlite3 rc=0 prints both `/*` and `octokit`), and a column-zero `#` client comment no longer counts (sqlite3 prints only the SELECT output). Ordinary `--` and `/* … */` behavior is byte-identical to shipped. Pinned: A45–A49, P45–P49 |

## A.5 Self-review

> **OVERALL RESULT: PASS — prepared for freeze, subject to the standing
> limits below.** §5 Q14 is RESOLVED (Q14-B at `9fb05e9e`); both formerly
> out-of-scope CRITICAL classes are now IN scope and CLOSED by §4.1.2(a4)
> and (a5), each reproduced first-hand on this host; **no knowing dangerous
> residual is claimed to remain** (see the qualification below). This remains
> the Claude-family contract artifact; the v1.8 corrections were applied by
> the local lifecycle orchestrator under explicit maintainer authority after
> the external author handoff was unavailable. That application is not a
> review seat and proves nothing about board acceptance. B.1 round 4 remains
> an immutable incomplete failed board and is not rerun; this self-review does
> not certify strict P3.
>
> Standing limits recorded honestly rather than waived: **(1)** every
> fixture, pin, mutation, and cardinality gate in §6 is a **future Phase-C
> obligation** — none is claimed to pass, because no product byte changes in
> Phase A; **(2)** all seven Codex round-4 findings are corrected in v1.8,
> including assertion-dimension diagnostics and the `shasum -a 256` host-tool
> requirement; **(3)** A46/A47 are **static contract shapes** — psql cannot run
> on this host and mysql is absent (§0.1.1 finding 3); **(4)** (a4)
> knowingly **overcounts** in skipped preprocessor groups (§0.1.1 finding 1)
> — disclosed, watch-item-safe, never a suppression; **(5)** this candidate
> becomes the Phase-C target only once the commit carrying its final audited
> bytes exists; no new B.1/B.3 occurs, and certification remains held.

| Item | Result | Evidence |
|---|---|---|
| No TBD/placeholder content | yes | direct-run: full-text pass |
| Implementable without follow-up questions | **yes** | §4.1 names every constant, predicate, signature, trigger token, queue rule, and region, including the two Q14-B additions: `_scan_cpp_header_name` (recognition set, resume-after-`>` rule, ambiguity fallback, block-authority rule) and `_classify_sql_client_line` (column-zero forms, the two return triples, block-authority rule); §6 pins exact counts (49/49/12) and 8 mutations under the executable primary+control oracle. **§5 Q14 is RESOLVED (Q14-B at `9fb05e9e`), so no question blocks Phase C** |
| Both diagrams present, components match prose, error paths shown | yes | §10.1 carries both fixture components, the mutation/validation flow with the `shasum -a 256` restore step, distinctly labeled `[ext:*]` host dependencies (git, python3, node authoring-time, bash, filesystem, grep, optional rg, shasum), and every error-to-count path; §10.2 carries the AMBIGUOUS_OPEN sink with `_sticky_trigger`, the trigger-line rule, the heredoc queue, ANSI state, and parity closers |
| Every open question has a recommendation | **yes — vacuously; no question is open** | §5 — Q1–Q13 resolved at v1.0–v1.2; **Q14 RESOLVED at v1.7 by the maintainer's Q14-B selection at `9fb05e9e`** (this session recommended nothing and inferred nothing; it implemented the recorded choice). No new question is opened |
| Every referenced path exists (or is CREATE) | yes | direct-run: §3.1 paths verified at `8e3b9e64`; every §6.1 multi-line shape host-parser verified; A24/A31/A32/A33 additionally reproduced at the shipped entry point (rc=1) before freezing; A34 reproduced at the frozen target (py-compile rc=0; shipped code-only rc=0 emitting line 3; complete-line CLOSED vs count-region OPEN; shipped incoming trace F,F,T,T); A35 reproduced at the frozen target (py-compile rc=0; shipped code-only rc=1 with the token lost; legacy rc=0 shows it); A36/A37 reproduced at the frozen target (py-compile rc=0 / bash -n rc=0; shipped code-only rc=1 with the genuine body hit lost; legacy rc=0 shows each; shipped count_region equals the full directive; A36's shipped trace is the poisoned F,T,F,F); A38 verified node --check rc=0 with shipped code-only rc=1 / legacy rc=0 (shipped cause W2, not shebang poisoning)) |
| Honest risk rating defensible under adversarial review | **yes — with the residual claim scoped to a fresh audit** | §8 discloses the in-scope overcount trade-offs (R3) with pins. The two classes that falsified v1.6's residual claim are now IN scope and CLOSED — (a4) for C/C++ preprocessing header-names (A39–A43/P39–P43), (a5) for SQL client lines (A45–A48/P45–P48) — each reproduced first-hand on this host, with dedicated preservation controls A44/P44 and A49/P49 proving normal C/SQL block comments survive. **Scope of the no-knowing-dangerous-residual claim:** it is asserted **only** for the classes this contract has actually examined and for the fresh targeted audit behind §0.1/§0.1.1 — it is NOT a claim of exhaustive tokenizer safety across all languages, and any newly reproduced dangerous class falsifies it again and blocks under the round-4 critical-only rule. Two disclosed, watch-item-SAFE divergences remain and are not residuals in the dangerous direction: the (a4) skipped-group overcount (§0.1.1 finding 1) and the pre-existing ambiguity/force-count overcounts (R3) |
