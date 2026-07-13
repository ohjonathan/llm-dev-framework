---
title: "i127-board — V2-I127 falsification-loop hardening and strict-P3 board tracker"
type: log
status: in_progress
---

# i127-board — per-deliverable lifecycle tracker

## Frozen inputs

| Input | Value |
|---|---|
| Deliverable id | `i127-board` |
| Branch | `codex/i127-board` |
| Dedicated worktree | `/Users/jonathanoh/Developer/workspaces/wt-i127-board` |
| Routed control commit | `29d5e84b501892a851735f58efbb5c2c56806e90` |
| Changed-path scope base | `eb3438393be3392fd9cbb168363ec6ee810b31b0` |
| Kickoff (frozen Meta input) | `docs/v2/handoffs/2026-07-13_i127-board-kickoff.md` |
| Lineage (not current evidence) | PR #199 `a2832fb347626ca7124e728908f7cf9bafb283ab`; PR #216 `5841ea006616c52a1266f34ca3185b5a173f30cb` |
| B.1 target SHA | _frozen at Phase A_ |
| Implementation target SHA | _frozen at Phase C_ |

The kickoff is a frozen Meta-owned input, not a slice-owned write. Gate
`G-control-base-1` requires it to stay byte-identical to the routed control
commit through Phase E.

## Counted seats

Claude is the deliverable author, implementation/fix author, and structural
lifecycle operator. Claude holds **no** counted seat. The counted non-author
families are exactly:

| Phase | Codex/GPT (Codex CLI) | Gemini (AGY) | attested GLM (OpenCode/NeuralWatt) |
|---|---|---|---|
| B.1 | peer | alignment | adversarial |
| D.2 | alignment | adversarial | peer |
| D.5 | verifier | verifier | verifier |

B.3, D.3, conditional D.4, adjudication, D.6, tracker work, and Phase E belong
to the Claude lifecycle operator and never count as external seats.

## Phase ledger

| phase | owner | status | artifact | evidence | timestamp |
|---|---|---|---|---|---|
| 0 | claude | complete | `manifests/i127-board.yaml`, `docs/trackers/i127-board.md` | schema OK at 2.1.0; scope lock nonempty; control-base gate recorded. Commit `6ca8cb0a` | 2026-07-13 |
| A | claude | complete (superseded by B.1 findings) | `docs/specs/i127-board-spec.md` | committed and frozen as B.1 target `c23741dd` | 2026-07-13 |
| B.1 r1 | codex / gemini / glm | **non-certifying** | `review-board/i127-board/B.1-*` | 2/3 countable. gemini + glm completed with receipts (both `Request changes`); codex **failed**, `exit_code=1`, usage limit exhausted until 2026-07-19. Commit `0b41b4f0` | 2026-07-13 |
| B.3 | claude | complete | `docs/reviews/i127-board-B.3-canonical-verdict.md` | B.1 does not certify: cardinality 2/3 **and** four reproduced spec blockers. Phase C does not open | 2026-07-13 |
| B.1 r2 | codex / gemini / glm | **blocked** | — | requires a revised spec, a refrozen target, and all three seats rerun. Blocked on the Codex route | — |
| C | claude | not open | matcher + fixtures, `docs/reviews/i127-board-C-implementation.md` | gated behind B.1 concurrence | — |
| D.2 | codex / gemini / glm | not open | `review-board/i127-board/D.2-*` | — | — |
| D.3 | claude | not open | `docs/reviews/i127-board-D.3-canonical-verdict.md` | — | — |
| D.4 | claude | conditional | `docs/reviews/i127-board-D.4-fix-summary.md` | only if D.3 or falsification preserves a blocker | — |
| D.5 | codex / gemini / glm | not open | `review-board/i127-board/D.5-*` | — | — |
| post-board falsification | claude + non-author falsifier | not open | `review-board/i127-board/post-board-falsification-*` | advisory only; after D.5, before D.6 | — |
| D.6 | claude | not open | `docs/reviews/i127-board-D.6-final-approval.md` | no strict-P3 claim is made | — |
| E | claude | not open | retro, log, proposed global delta | — | — |

## Halt state

Returned to the Meta Orchestrator at the kickoff §5 authorization gate:

`i127-board: provider_limited_authorization_required; strict P3 not certified; evidence preserved; maintainer decision required`

No strict-P3 claim, no fallback, no substitution, and no two-of-three
cardinality is asserted. `strict_p3_review_complete` was **not** emitted.

Two independent conditions must clear before this slice can proceed:

1. **Codex/GPT route.** Authenticated but usage-limit exhausted until
   2026-07-19 12:00. It is a required counted seat in B.1, D.2, and D.5. Either
   wait for the reset, or a maintainer explicitly authorizes the
   provider-limited fallback path (kickoff §5), which is currently unauthorized.
2. **Phase-A spec.** Four blockers were raised by the two countable seats and
   reproduced first-hand. The spec is materially unsound as written and must be
   revised before any B.1 round 2. See the B.3 canonical verdict for the
   required revisions.

## Conditional D.4 exact paths

If D.3, D.5, or post-board falsification preserves a reproduced blocker, the
D.4 round reuses the same family path stems with an explicit round suffix,
recorded here **before** dispatch:

- `review-board/.prompts/i127-board-<phase>-<family>-<role>.r<N>.prompt.md`
- `review-board/i127-board/<phase>-<family>-dispatch-intent.r<N>.yaml`
- `review-board/i127-board/<phase>-<family>-dispatch-result.r<N>.yaml`
- `review-board/i127-board/<phase>-<family>-<role>.r<N>.md`
- `docs/reviews/i127-board-D.4-fix-summary.md`

Any fix path outside the initial allowlist requires a written Meta scope
amendment obtained at D.3, before D.4.

## Acceptance contract (Phase-0 restatement)

1. Fixed-length negation scoping is removed; no replacement character window.
   The matcher evaluates the complete local clause containing each candidate
   authority word.
2. A direct, same-clause negation stays effective regardless of distance, with
   a programmatic assertion that the passing fixture's negator-to-authority
   distance exceeds 64 characters.
3. A negation in one clause never suppresses a positive authority claim across
   a semicolon or em dash, in either order, including punctuation without
   surrounding spaces, with a locally-negated passing control per boundary.
4. Token-internal dash (`appro-ved`), compact (`D.6-passed`), format-control,
   Unicode-escape, and double-dash obfuscation handling stay closed.
   `CLAUSE_BOUNDARY_RE` and `NON_OR_CLAUSE_BOUNDARY_RE` stay consistent.
5. #199's established valid negations and #216's regressions are preserved.
6. Advisory artifacts stay forward-only and non-authoritative
   (`lifecycle_effect: none`, `evidence_effect: none`,
   `strict_p3_evidence: false`).
7. Emitter, `scripts/llm-dev`, the falsification/D.6 verifiers, and the D.6
   template agree on the advisory-authority boundary; `route_redaction.py`
   keeps its run-identifier invariant.
8. Post-board falsification is mandatory after D.5 and before D.6.
9. `strict_p3_core`, provider-equivalence cardinality, trust-tier semantics,
   receipt history, and existing artifact meaning are unchanged.
10. A real, mechanically countable Gemini/AGY leg completes in this slice.

## Known non-blocking condition: `git diff --check`

`git diff --check eb343839...HEAD` exits 2, reporting trailing whitespace at
`review-board/i127-board/B.1-gemini-alignment.md:16`. That file is the Gemini
seat's **immutable provider capture**, and its `artifact_sha256`
(`sha256:94ff3ca2…`) binds the dispatch result and the appended receipt; the
binding was verified intact.

The whitespace was produced by the provider, not the operator. Editing the file
to satisfy the check would break the hash binding and destroy the only countable
Gemini/AGY seat — the seat kickoff acceptance item 10 requires. Preserving
counted evidence byte-exactly outranks whitespace hygiene, so the artifact is
**left unmodified** and the condition is reported here rather than repaired.

No operator-authored file in this slice trips the check.

## Provider readiness (read-only preflight, not lifecycle evidence)

Preflight run 2026-07-13 in the dedicated worktree, before any counted
dispatch. A healthy preflight is not lifecycle evidence; an unhealthy one is
not a counted route failure. Both require mechanical adjudication through
`dispatch-family-review.sh`.

| Family | CLI | Preflight result |
|---|---|---|
| Gemini | `agy` 1.1.1 | live; non-interactive print probe returned the exact expected token |
| attested GLM | `opencode` 1.17.18 | live via NeuralWatt with a fresh wrapper-owned `XDG_DATA_HOME`; GLM mutex free |
| Codex/GPT | `codex-cli` 0.144.1 | authenticated ("Logged in using ChatGPT") but **usage limit exhausted**: `You've hit your usage limit ... try again at Jul 19th, 2026 12:00 PM` |

Codex/GPT is a required counted seat in B.1, D.2, and D.5. No provider-limited
fallback is authorized for this slice and no substitution is permitted, so a
persisted Codex route failure routes to the kickoff §5 authorization gate
(`provider_limited_authorization_required`), not to the stop-only path.
