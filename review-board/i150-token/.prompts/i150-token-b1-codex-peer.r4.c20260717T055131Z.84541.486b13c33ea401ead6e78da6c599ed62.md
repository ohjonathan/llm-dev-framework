You are the Codex peer reviewer for `i150-token` at phase B.1, **round 4** — one fresh whole
coordinated strict three-seat design board under explicit maintainer authority. **Round 4 is the
ABSOLUTE CEILING round** for any B or D review on this slice: there is no round 5, no same-round
retry, no substitution, and no fallback. Rounds 1 through 3 are preserved immutable evidence and
carry NOTHING into this round — no earlier-round seat verdict, finding, reproduction, receipt, or
attestation counts, transfers, settles anything, or may be stitched into your review. Preserved
lifecycle records are chronology only. Judge the contract fresh, first-hand, from the target bytes
and your own execution.

Operational chronology (mechanical facts only, no substantive conclusion): round 1 was a preserved
failed board; round 2 was destroyed by an orchestrator process-lifetime kill with zero seats
completed; round 3 dispatched one wave and was mechanically INCOMPLETE at 2/3 countable (the
attested adversarial seat produced zero output bytes and is uncountable), so no complete board and
no canonical verdict exist for round 3, and the superseded v1.5 contract it attempted against was
independently falsified. A v1.6 candidate was authored, was never frozen, and was never a review
target. You review **v1.7** fresh.

## Blocking rule for this round (maintainer authority of record)

Round 4 is **critical-only**. **Only CRITICAL findings block.** Record should-fix/major and minor
findings fully and honestly in their own sections — they are carried, not executed — unless your
executed evidence proves a finding has critical impact, in which case it belongs in the blocking
section with that evidence. Do not inflate a finding to force a block, and do not suppress one to
avoid a block. Your lens is quality and completeness: is this contract well-designed, complete,
clear, and implementable without follow-up questions? Your job is to find problems; if you find
none, look harder.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
5e95a59875f44b074d4a1abc9df6cc7030e6814e
```

This is the frozen Phase-A contract commit (spec v1.7 + recalibrated manifest). The branch tip may
move. **Review the tree AT that commit** using `git show <target>:<path>` and commit-scoped
`git grep <pattern> <target> -- <path>`. Build any reproduction from a `git archive` of that
commit. Do not use any later worktree state, and do not review a different revision.

## Temporal scope of target assertions (operational rule)

The contract's temporal statements — that v1.7 is prepared for freeze, that it "becomes a review
target only once the commit carrying its final audited bytes exists", and that no target SHA is
stated or placeholdered — are **authoring-time snapshot statements**, judged AS OF the moment they
were written, before any commit existed. **The target commit above IS the commit carrying v1.7's
final audited bytes**: it fulfills the very condition those statements name. A document cannot
state the identifier of the commit that contains it, so the absence of a self-referential SHA is
not a defect and not an internal inconsistency. Board preparation being described there as a
subsequent step is likewise satisfied — this packet is that subsequent step. Judge design
correctness solely against the target snapshot's design bytes; do not treat expected post-authoring
chronology as a contradiction of the contract under review, and do not let it authorize use of
later worktree state.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict artifact on stdout.** The first byte of your output must be `-`; your first line
must be exactly `---`. **No narration, preamble, plan, or commentary before or after; no code
fence.** You may additionally write `review-board/i150-token/B.1-codex-peer.r4.md` with the same
bytes, but stdout alone must be sufficient. Do not write any other file.

## SHELL EXECUTION AND EVIDENCE HONESTY (labels are earned, not declared)

- You are expected to execute repository commands and inspect the frozen tree directly; this
  prompt is a summary, not evidence. Do not approve on the strength of this text, and do not accept
  any claim below or in the contract itself as proved merely because it is written down.
- **Frontmatter rule.** List `evidence_labels_used: [direct-run]` ONLY if you actually executed
  the repository checks you cite. If your shell fails or you only read this prompt, list
  `evidence_labels_used: [static-inspection]`, state that limitation plainly in your artifact,
  and return `Request changes` or `Reject` on evidence grounds. **Never predeclare or claim a
  stronger label than the evidence you actually produced.**
- Before claiming any file, path, or section is absent — or that any search came up empty — run
  and cite the three-command attestation: current branch, commit identity, and whether the path
  is tracked (`git branch --show-current`; `git rev-parse HEAD`; `git ls-files <path>`).

## Redaction rules (body only)

These prohibitions apply to the artifact BODY OUTSIDE the required YAML frontmatter block; the
required frontmatter is mandatory and must be emitted exactly.

- In the body, never begin a line, bullet, or table cell with a word followed by a colon and a
  value (`Signature: …`, `Key: …`, `Token: …`). Write sentences.
- Do not paste API keys, bearer tokens, absolute filesystem paths, or environment values.
- Never write the digit nine immediately before the words "field" or "fields" — use `<N>-field` /
  `<N> fields` as the spec does.

## What v1.7 claims — verify EACH at the target commit, first-hand

Every item is a claim to be tested, not a fact you may rely on.

1. **Sticky `AMBIGUOUS_OPEN` with current-line force-count** (spec §4.1.2b): one module constant;
   a trigger found in proven code force-counts its OWN physical line and every later line, never
   clearing. Trigger table: JS `${` in an open template; unescaped `` ` ``/`$(`/`${` in an open
   shell double quote; `$(` in an open shell backtick; unrecognized `<<` introducers. Escaped
   forms inert (A23). One shared predicate — `_sticky_trigger` — is consulted by both quote
   scanners AND the heredoc fallback, and M-C disables it to kill A18, A21, A22, A24, A28 together.
2. **Count/seed split** (spec §4.1.2a): `_scan_code_regions(content, lang, in_block) ->
   (count_region, seed_region, block_open)`; `find_code_region` is a projection-only wrapper with
   no logic of its own (P32). The contract now claims **exactly two named divergences** and
   explicitly removes any "sole divergence" framing: the unterminated-block ambiguous tail
   (A30/P21) and the (a3) shebang directive (A36–A38/P36–P38). Test whether exactly two is true.
3. **(a2) Python-triple-aware scanning** (§4.1.2a2, the B-C1 correction): active only for
   `lang.py_triple` and only from code context; triples recognized before ordinary quotes;
   comment/quote leaders inert inside an open triple; parity-gated close only; code-context
   continuation after close; valid triple content retained in BOTH channels. Trace A34 and A35
   yourself, including A34's claim that shipped code-only ALREADY returns rc=0 (a preservation
   case, NOT a fails-on-main witness) and A35's claim that shipped rc=1 loses the token.
4. **(a3) Shebang countable-but-never-state-bearing** (§4.1.2a3, the B-C2 correction): recognition
   predicate preserved exactly; `count_region` = full original content, `seed_region` = `""`,
   `block_open` = False; applies across `_BASH_LIKE`/`_PY_LIKE`/`_HASH_LIKE` plus `_JS_LIKE`, which
   is made explicitly shebang-aware rather than inheriting False from `_C_LIKE`. Test the differing
   causal statuses the contract asserts: A36 a LIVE shipped defect, A37 and A38 shipped-fail W1/W2
   controls that are PROSPECTIVE (a3) witnesses. Verify the wrapper projection really is
   byte-identical to shipped for directive lines.
5. **(a4) C/C++ preprocessing header-name shielding** (§4.1.2a4, Q14-B): reachable only from the
   new `_CPP_LIKE` config on **exactly** `.c .h .cc .cpp .hpp`, and only from non-block/code
   context; `_scan_cpp_header_name(text, i) -> end_index | None` inside the existing single scan,
   no AST, no second lane. Test the **exhaustive recognition set** (direct `#include` /
   `#include_next` / `#embed` operands; `__has_include` / `__has_include_next` / `__has_embed`
   expression operands; reached via the `#`, `%:`, or legacy `??=` introducer — and nothing else,
   P43); inertness of `//` and `/*` inside a recognized span with bytes retained in both channels
   (A39–A43); the **resume-after-`>` rule** (A44/P44); the **negative** — an arbitrary `<…>` outside
   a recognized operand is byte-identical to shipped (P40); the **routing split** — `.go/.java/.rs`
   stay on the non-header-name `_C_LIKE` route (P39); and **block authority** (P42).
6. **(a5) SQL client-line classification** (§4.1.2a5, Q14-B): reachable only from `_SQL_LIKE`
   (`.sql`), only at column zero, only when `in_block` is False;
   `_classify_sql_client_line(text) -> kind | None`. Test both return triples — executable
   (SQLite dot command, psql backslash meta-command, ASCII-case-insensitive MySQL `delimiter`
   followed by whitespace or EOL) returns full-line count / empty seed / no block (P45–P47), and
   the column-zero SQLite `#` client comment returns empty count / empty seed / no block (P48) —
   the indented-`delimiter` negative, and block authority (P49).
7. **PRESERVATION CONTROLS — test these as carefully as the fixes.** A44/P44 (after a recognized
   `>` a real `/*` opens, suppresses its body, and releases at its close) and A49/P49 (ordinary SQL
   `--` and multiline `/* … */` behavior byte-identical to shipped) are the contract's proof that
   the two bounded additions do not break normal C/SQL block comments. Both are claimed to ALREADY
   pass on shipped and to stay green. Reproduce both first-hand and judge whether they are
   non-vacuous — a control that passes for a reason unrelated to what it defends proves nothing.
8. **DANGEROUS-DIRECTION FALLBACK.** The contract claims every new boundary fails TOWARD counting.
   Test the specific fallbacks: an unterminated or line-spliced recognized header-name operand goes
   `AMBIGUOUS_OPEN` via the reused `_sticky_trigger` — the row counts, `block_open` is False, and no
   later hit is suppressed (P41); unrecognized heredoc introducers overcount through EOF (A28);
   unavailable state, nonnumeric line numbers, and absent map entries force-count for
   carried-state languages (P28–P30). Hunt for any path where a new rule could SUPPRESS rather than
   overcount — that direction breaches the watch item.
9. **DISCLOSED DIVERGENCES — judge whether disclosure is honest and correctly scoped.** §0.1.1
   records three host findings that constrain the design: (1) header-names form only in ACTIVE
   directive contexts, so (a4) shields regardless of `#if` liveness and knowingly OVERCOUNTS in a
   skipped group — claimed watch-item-safe and never a suppression, which is why A43 uses a `//`
   operand rather than a host-invalid `/*` one; (2) A42 is pinned to legacy trigraph mode exactly
   (`-std=c11` rc=0, `-std=gnu11` rc=1) and is NOT claimed under the default mode; (3) psql cannot
   run on the authoring host and mysql is absent, so **A46/A47 are static contract shapes with no
   psql/mysql execution claimed** — while their SHIPPED behavior is claimed executed. Test whether
   each disclosure matches what the contract elsewhere asserts, and whether any claim is stronger
   than its stated evidence.
10. **Matrix, oracle, and gates**: 49 end-to-end cases (A1–A49), 49 direct pins (P1–P49), 12
    self-tests (S1–S12), 8 mutations (M-A–M-H). Manifest cardinality assertions and every guard,
    diagram total, enumeration row, and prose total must agree with 49/49/12/8 with no superseded
    total presented as current. Test the §6.4 mutation oracle: each mutation is scored on exactly
    two assertions — every named PRIMARY failed, every named NON-DEPENDENT CONTROL stayed green —
    with dependent collateral recorded verbatim but unscored and no global "all else green" rule.
    Check the disjointness claims actually hold (M-E/M-F disjoint in primaries; M-G/M-H disjoint
    and each other's controls) and the disclosed required overlaps (A37/P37 under M-A; A38/P38
    under M-B). Check every per-label exactly-once regression guard binds each label exactly once
    and cannot be satisfied by duplicate labels, and that each guard's label strings match the
    fixture labels the contract enumerates.
11. **Enumeration, diagrams, disclosure, and bindings**: §11 row-level enumeration must give every
    enum value from §1–§10 its own anchor row, including each config, helper, trigger, inventory
    row, and A1–A49 / P1–P49 / S1–S12 / M-A–M-H individually. §10.1 and §10.2 must match the prose
    in both directions, including the two new bounded branches and every error/fallback-to-count
    path. §12 must disclose each helper divergence, including the two new private helpers. The
    kickoff must be in `forbidden_paths`; the §3.1 blob tables must match the target (verify the
    hashes yourself); §3's authority bindings and the §2/§2.1/§9 scope statements must match the
    committed authorities.
12. **AUTHORITY CONSTRAINTS — test the contract against what was actually authorized.** The Q14-B
    authority at `9fb05e9e` authorized bounded C/C++ header-name and SQL-client handling **within
    the existing four governed implementation paths and their existing fixture surfaces**; it did
    NOT authorize an AST/parser dependency, broad or unrelated language grammar, dialect grammar
    beyond the exact named forms, raw-SQLite backlog work, SQL client execution or runtime
    integration, `#if` liveness evaluation, new schema/runtime/provider/receipt behavior, or any new
    implementation path. The round-4 authority at `7557989a` is controlling and unamended: absolute
    B/D ceiling, critical-only blocking, frozen routes/roles/trust tiers, no cross-round stitching.
    The watch item is claimed unamended with no carve-out taken. Verify each of those bounds
    first-hand against the target bytes, and verify the claim that no product byte changes in this
    Phase-A revision (all eight governed and read-only blobs byte-identical to the effective base).
    A reproduced scope escape is a critical finding.

## Inspect (at the target commit)

`docs/specs/i150-token-spec.md` (primary), `manifests/i150-token.yaml`,
`docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`, `docs/trackers/i150-token.md`,
`docs/reviews/i150-token-A-r4-scope-halt-adjudication.md`, `scripts/_lib/strip_comments.py`,
`examples/grep-code-only-comment-aware-fixture.sh`, `examples/strip-comments-invariant-fixture.py`,
`examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`,
`scripts/grep-code-only.sh`, and the EH-15-A table in `scripts/verify-all.sh`.

## Required frontmatter

---
id: i150-token-B.1-codex-peer-r4
deliverable_id: i150-token
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]   # ONLY if you actually executed the checks; otherwise write [static-inspection] and do not approve
status: completed
---

# B.1 Codex Peer Review (Round 4)

Use exactly these sections, in order (Template 03 fixed scaffolding, plus the slice's watch-item
section):

## 1. Completeness check
Missing sections, gaps in coverage. Cite spec section or file with line context.

## 2. Diagram-prose cross-reference
Every component in the diagrams appears in the prose and vice versa; mismatches are blocking. Use
a table with columns for the diagram component, whether it is in prose, the prose component, and
whether it is in the diagrams.

## 3. Quality assessment
Design quality, clarity, implementability. Two to four paragraphs. State here which commands you
actually ran and which files you actually read, and confirm you reviewed the target commit rather
than a later tree; if your shell failed, say so here and label the evidence accordingly.

## 4. UX review
Operator-facing implications: fixture output readability, diagnostic quality, gate ergonomics.

## 5. Issues found
Three severity subsections, each a table with columns for the finding id, description, location,
evidence label, reproduction, and suggested action:
### Blocking (Critical)
Blocking findings require executed evidence with a citation. Under this round's critical-only
authority, ONLY findings you place here block.
### Should-fix (Major)
Recorded and carried this round unless your executed evidence proves critical impact.
### Minor
Recorded and carried this round.

## 6. Positive observations
What is done well. Required — absence reads as unearned severity.

## Watch-item re-attestation
Quote the manifest's `watch_item` string and give one table row
`| codex Peer | CLEAN or BREACHED | <invariants breached, or none> |` judged against contract v1.7.

## Verdict
The first nonblank line under this heading must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur` — no punctuation or commentary on that line; reasoning on later lines.

## Notes
Anything that does not fit above (may be empty).
