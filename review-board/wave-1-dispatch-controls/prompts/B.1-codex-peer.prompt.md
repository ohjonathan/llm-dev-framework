# B.1 Peer Review — wave-1-dispatch-controls (#228, #246)

You are the **codex** family in the **peer** role for phase **B.1** of an advisory review board.
`evidence_cap: direct-run` — you MAY read files and execute fixtures.

**Review target commit:** `31a5417dbfe1e81811597d9459a69a61a36d2ef1`
**Lane A base (already reviewed and approved separately):** `55d6cf5`
**Wave base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

This target is **cumulative**: Lane A's route-reliability corrections (#217/#198) are already merged
beneath this lane, so you see the corrected verdict-extraction substrate that your own review artifact
depends on. **Review only the Lane B delta:**
`git diff 55d6cf5 31a5417` — 26 files, +1624/-54.

**You have your own private worktree.** No sibling seat shares it, so you may mutate files freely to test
non-vacuity. Restore the tree before you finish (`git diff 31a5417` must end empty).

## Scope under review

### #228 — circuit breaker can treat an unbounded new-blocker treadmill as convergence
`scripts/verify-circuit-breaker.sh` (+329). The pre-existing rule fired only when round N+1's
`preserved_blocker_ids` OVERLAPPED round N's; if every round introduced ALL-NEW blocker IDs the breaker
stayed quiescent and the treadmill read as "converging". The change is claimed to bound this: an
exhausted / fired breaker becomes machine-actionable and nonzero (exit 3), review-cycle and attempt
budgets are enforced BEFORE provider spend, new blocker IDs cannot reset the budget, and exactly one
narrow, attributable, non-renewing human override may extend it once.
Fixtures: `examples/circuit-breaker-bound-fixture.sh` + `examples/circuit-breaker-bound-fixtures/*.yaml`.

### #246 — make concurrent review waves concurrent by construction and mechanically verifiable
`scripts/verify-dispatch-wave.sh` (+400, new) and the `dispatch_batch_id` auto-derivation in
`scripts/dispatch-family-review.sh` (the old collision source was
`auto-<deliverable>-<phase>-round-<n>`, which is identical across separate sequential invocations).
Claimed: each wave gets a unique batch id; a claimed concurrent wave that actually overlapped passes; a
label-only concurrency claim fires; batch-id collision, seat mismatch, parent-window violation and
receipt-reconciliation gaps all fire.
Fixtures: `examples/dispatch-wave-fixture.sh` + `examples/dispatch-wave-fixtures/*.yaml`.

## What I need you to falsify

1. **The #228 bound must be real, not relabelled.** Construct a treadmill the new guard still misses —
   e.g. IDs that are "new" under the guard's comparison but semantically the same blocker (renamed,
   re-prefixed, case-shifted, whitespace-differing, reordered); a budget that resets via a path other
   than blocker IDs; a phase/round boundary that restarts the count. If the breaker can be starved
   indefinitely, that is a **P1**.
2. **The override must be genuinely non-renewing and attributable.** Try to consume it twice, consume it
   without attribution, forge attribution, or renew it across rounds/phases. `override-extends-once` and
   `override-consumed-non-renewing` claim to cover this — verify by execution, not by reading.
3. **Budgets must bind BEFORE provider spend.** Confirm the enforcement point precedes the first
   provider call rather than being checked after the fact. A budget that only fails *after* spending is
   not a budget.
4. **#246 concurrency proof must be falsifiable.** Does `verify-dispatch-wave.sh` actually *prove*
   overlap, or does it accept self-declared timestamps? If a wave can assert overlap it never had — by
   writing its own `started_at`/`ended_at` — the mechanism reproduces the very label-only-claim defect
   #246 exists to remove. That would be a **P1**.
5. **Batch-id uniqueness under adversarial conditions.** Same deliverable + phase + round dispatched
   twice sequentially; two genuinely concurrent siblings (which SHOULD share one wave id); a retry; a
   clock that does not advance. Distinguish these four states correctly: concurrent, authorized
   sequential, one-seat retry, legacy unknown.
6. **A real-world constraint I hit while operating this framework — please adjudicate it.** #246 wants
   "one parent-owned dispatch-wave operation" that validates all sibling intents before the first
   provider call. But the wrapper enforces repo-boundary containment (`dispatch-family-review.sh:1385`,
   realpath escape check `:2121-2122`), and the adopter root resolves to the first ancestor holding
   `.git` **or** `manifests/` (`scripts/_lib/adopter_root.py` walk-up) — and every git worktree has its
   own `.git` file. So when each concurrent seat runs in its own isolated worktree (now mandatory here,
   because a shared worktree let a direct-run seat's mutations be observed by a static-inspection
   sibling), a shared parent ledger path from one seat into another's worktree **escapes the boundary and
   is refused**. `--result-file` must also be the intent's sibling. **Question: does this lane's
   implementation actually deliver a parent-owned wave under per-seat isolation, or does it only work
   when all seats share one worktree — i.e. only in the configuration that caused the interference?** If
   the latter, say so; that is a design finding, not a nit.
7. **Non-vacuity.** Run both fixtures. Then neuter each guard in turn and confirm the corresponding
   fixture FAILS. Any assertion that cannot fail is a finding. Note that #228/#246 govern later
   certification waves, so a vacuous guard here silently weakens every subsequent board.

Do NOT run the full `scripts/verify-all.sh` — targeted fixtures suffice; the meta-orchestrator runs the
suite separately.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families (you and glm);
gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the ≥3-family quorum is structurally infeasible. `strict_p3_claim: false`;
certification is HELD. Do not describe this review as certifying. Author family is **claude**, excluded
from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-dispatch-controls/B.1-codex-peer.md`

```
---
phase: B.1
role: peer
family: codex
deliverable_id: wave-1-dispatch-controls
status: completed
---

# B.1 Peer Review — wave-1-dispatch-controls (#228, #246)

<findings as P1/P2 with file:line and a concrete reproduction; then your adjudication of item 6>

## Verdict
Approve
```

All six requirements are mandatory: (1) leading YAML frontmatter fenced by `---`; (2) keys `phase`,
`role`, `family`, `deliverable_id`, `status`, all non-empty exactly as above; (3) `status: completed`
regardless of verdict; (4) at least one ATX `#` heading outside frontmatter; (5) a `## Verdict` heading;
(6) the first non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation,
no backticks, not fenced — exactly one of `Approve` | `Request changes` | `Reject` | `Concur`.
"Approve with nits", "VERDICT: Approve" and "Verified" are all recorded `shape_invalid` and do NOT count.

**Self-check before finishing (direct-run seat — actually run it):**

```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-dispatch-controls/B.1-codex-peer.md
```

Exit 0 = `verdict_shaped`. Exit 1 = fix and re-run until 0. Also print the review to stdout as a
fallback capture path. Then restore the worktree so `git diff 31a5417` is empty.
