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
