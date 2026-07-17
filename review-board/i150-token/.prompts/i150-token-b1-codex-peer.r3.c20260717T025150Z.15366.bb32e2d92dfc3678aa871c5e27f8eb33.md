You are the Codex peer reviewer for `i150-token` at phase B.1, **round 3** — one fresh whole
coordinated strict three-seat design board under explicit post-halt maintainer authority. Round 1
is preserved failed evidence (its GLM seat produced no artifact). Round 2 was dispatched after
green preflights and destroyed by an orchestrator process-lifetime failure with ZERO seats
completed (0/3 countable; adjudicated in the preserved round-2 halt record). No earlier-round seat
verdict, finding, or substantive review evidence counts or carries over; preserved lifecycle
records are chronology only. Round 3 runs under explicit post-halt maintainer authority and is the
ABSOLUTE CEILING round.
The contract has been revised five times since round 1 (v1.1 through v1.4 were each
pre-dispatch-falsified with NO round-2 seat run); you review **v1.5** fresh. Your lens is quality
and completeness: is this contract well-designed, complete, clear, and implementable without
follow-up questions? Your job is to find problems; if you find none, look harder.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1
```

This is the frozen Phase-A contract commit (spec v1.5 + recalibrated manifest). The branch tip may
move. **Review the tree AT that commit** using `git show <target>:<path>` and commit-scoped
`git grep <pattern> <target> -- <path>`. Do not use any later worktree state.

## Temporal scope of target assertions (operational rule)

The design contract's temporal statements — including that no round-2 seat had run and that only a
subsequently generated round-2 packet could dispatch — are judged AS OF the frozen target commit,
where they were true snapshot facts. The later round-2 launch and orchestrator kill (0/3 countable,
adjudicated immutably) and the new round-3 authority are POST-TARGET lifecycle context: they do not
retroactively falsify, contradict, or alter the target's design bytes, and they must NOT be treated
as internal inconsistency of the contract under review. Judge design correctness solely against the
target snapshot. The post-target chronology is operational routing context and does not authorize
use of later worktree state.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict artifact on stdout.** The first byte of your output must be `-`; your first line
must be exactly `---`. **No narration, preamble, plan, or commentary before or after; no code
fence.** You may additionally write `review-board/i150-token/B.1-codex-peer.r3.md` with the same
bytes, but stdout alone must be sufficient. Do not write any other file.

## SHELL EXECUTION AND EVIDENCE HONESTY (labels are earned, not declared)

- You are expected to execute repository commands and inspect the frozen tree directly; this
  prompt is a summary, not evidence. Do not approve on the strength of this text.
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

## What v1.5 claims (verify each at the target commit)

1. **Sticky `AMBIGUOUS_OPEN` with current-line force-count** (spec §4.1.2b): one constant; a
   trigger found in proven code force-counts its OWN physical line and every later line, never
   clearing. Trigger table: JS `${` in an open template; unescaped `` ` ``/`$(`/`${` in an open
   shell double quote; `$(` in an open shell backtick; unrecognized `<<` introducers. Escaped
   forms inert (A23). One shared predicate — `_sticky_trigger` — is consulted by both quote
   scanners and the heredoc fallback, and one mutation (M-C) disables it to kill A18, A21, A22,
   A24, and A28 together.
2. **Count/seed split** (spec §4.1.2a): `_scan_code_regions(content, lang, in_block) ->
   (count_region, seed_region, block_open)`; the public `find_code_region` is a projection-only
   wrapper; the sole divergence is the unterminated-block ambiguous tail (A30 E2E; P21 direct
   pin; M-E kills a count-as-seed regression).
3. **Alignment corrections, each a pinned exception to shipped byte-compatibility** (spec
   §4.1.4(2c)): shell plain-single-quote literalness constrained to BASH_LIKE (trace the exact
   round-1 repro — spec §6.1 A19 — to force-count states false,false,true,true yourself); ANSI-C
   `$'…'` escape-honoring in scanners AND comment stripper (A25/P23); escaped backticks
   (A29/P31). M-D recreates the one-sided divergence by reverting ONLY the `_scan_code_regions`
   single-quote branch.
4. **Unified triple parity**: the odd/even consecutive-backslash rule applies to close candidates
   while a triple is open whether it opened on an earlier line (`scan_triple_close`; A31/P24) or
   on the CURRENT line (extended `detect_open_triple`; A33/P33). **Reproduce A33's shipped
   failure yourself**: the spec claims the exact three-line shape (opener line
   `DOC = """prefix \""" still inside`, then the body hit line, then the closer) is
   py-compile-valid, returns rc=1 through the shipped entry point, and shows the hit in legacy
   mode. Also reproduce A24/A31/A32 the same way from a `git archive` of the target.
5. **Heredoc model** (spec §4.1.2d): `(terminator, strip_tabs)` FIFO queue; column-zero exact
   terminator for `<<`; tabs-only strip for `<<-`; unrecognized introducers sticky; here-strings
   excluded (A26/A27/A28/A32, P25–P27).
6. **Unavailable-state force-count** (spec §4.1.3): unreadable file, nonnumeric line, or absent
   state entry force-counts for carried-state languages (P28–P30) — the shipped line-local
   suppression fallback is removed there.
7. **Issue-187 rewrite** (spec §4.4–§4.5): rg-else-grep; inventory = existing roots + `manifests`
   + README + ROADMAP + live trackers + active `docs/v2/specs` minus exactly the three wave-0
   registration notes; existence pre-check; twelve self-tests (S1–S12) with truthful SKIP
   semantics on rg-less hosts; three-way exit contract preserved. Re-run the pattern family over
   the v1.5 inventory at the target and confirm base cleanliness and boundary correctness.
8. **Matrix and gates**: 33 end-to-end cases (A1–A33), 33 direct pins (P1–P33), 12 self-tests,
   5 mutations; manifest assertions eq thirty-three / thirty-three / twelve / one; 14 per-label
   exactly-once regression guards (verify a guard cannot be satisfied by duplicate labels);
   row-level §11 enumeration; the kickoff in forbidden_paths; §3.1 blob table matching the target
   (verify the hashes yourself); the active §3/§3.1 target/prep language and the §10.1 diagram
   totals consistent with v1.5 and 33/33.

## Inspect (at the target commit)

`docs/specs/i150-token-spec.md` (primary), `manifests/i150-token.yaml`,
`docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`, `scripts/_lib/strip_comments.py`,
`examples/grep-code-only-comment-aware-fixture.sh`, `examples/strip-comments-invariant-fixture.py`,
`examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`,
`scripts/grep-code-only.sh`, the EH-15-A table in `scripts/verify-all.sh`, and (context only,
nothing settled) `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`.

## Required frontmatter

---
id: i150-token-B.1-codex-peer-r3
deliverable_id: i150-token
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]   # ONLY if you actually executed the checks; otherwise write [static-inspection] and do not approve
status: completed
---

# B.1 Codex Peer Review (Round 3)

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
Blocking findings require executed evidence with a citation.
### Should-fix (Major)
### Minor

## 6. Positive observations
What is done well. Required — absence reads as unearned severity.

## Watch-item re-attestation
Quote the manifest's `watch_item` string and give one table row
`| codex Peer | CLEAN or BREACHED | <invariants breached, or none> |` judged against contract v1.5.

## Verdict
The first nonblank line under this heading must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur` — no punctuation or commentary on that line; reasoning on later lines.

## Notes
Anything that does not fit above (may be empty).
