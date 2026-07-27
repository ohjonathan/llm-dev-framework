# B.1 Adversarial Review — wave-1-dispatch-controls (#228, #246)

You are the **glm** family in the **adversarial** role for phase **B.1** of an advisory review board.

**Review target commit:** `31a5417dbfe1e81811597d9459a69a61a36d2ef1`
**Lane A base (already reviewed and approved separately):** `55d6cf5`
**Wave base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

This target is **cumulative** — Lane A's route-reliability corrections (#217/#198) are merged beneath
this lane. **Review only the Lane B delta:** `git diff 55d6cf5 31a5417` — 26 files, +1624/-54.

## IMPORTANT execution constraint

**IN-REPO STATIC INSPECTION ONLY** (`evidence_cap: static-inspection`). Your sandbox rejects external
directories — do NOT read or write `/tmp` or `/var`, and do NOT run `mktemp`-based fixtures. Read the
repository files and reason about them. If a tool call is rejected, continue with static reading; do not
abort the review.

**You have your own private worktree.** No sibling seat shares it, so nothing you read can be mutated
underneath you mid-review. (This isolation exists because in a previous round a concurrent direct-run seat
mutated a shared worktree while a static-inspection seat was reading it.) Do not modify any file.

## Scope under review

### #228 — circuit breaker can treat an unbounded new-blocker treadmill as convergence
`scripts/verify-circuit-breaker.sh` (+329). The pre-existing rule fired only when round N+1's
`preserved_blocker_ids` OVERLAPPED round N's; if every round introduced ALL-NEW blocker IDs the breaker
stayed quiescent and an endless treadmill read as "converging". Claimed fix: an exhausted / fired breaker
becomes machine-actionable and nonzero (exit 3); review-cycle and attempt budgets are enforced BEFORE
provider spend; new blocker IDs cannot reset the budget; exactly one narrow, attributable, non-renewing
human override may extend it once.
Corpus: `examples/circuit-breaker-bound-fixture.sh`, `examples/circuit-breaker-bound-fixtures/*.yaml`.

### #246 — concurrency by construction, mechanically verifiable
`scripts/verify-dispatch-wave.sh` (+400, new) plus the `dispatch_batch_id` auto-derivation in
`scripts/dispatch-family-review.sh` (old collision source: `auto-<deliverable>-<phase>-round-<n>`,
identical across separate sequential invocations). Claimed: unique batch id per wave; a genuinely
overlapping wave passes; a label-only claim fires; batch-id collision, seat mismatch, parent-window
violation and receipt-reconciliation gaps fire.
Corpus: `examples/dispatch-wave-fixture.sh`, `examples/dispatch-wave-fixtures/*.yaml`.

## Your adversarial mandate

Do not assume the change is correct. These two issues **govern every later certification wave**, so a
weak guard here silently weakens all subsequent boards. Prioritize:

1. **Is the #228 bound real or merely relabelled?** Assess whether a treadmill can still evade it: blocker
   IDs that are "new" to the comparison but semantically identical (renamed, re-prefixed, case-shifted,
   whitespace-differing, reordered); any path that resets the budget other than blocker IDs; a phase or
   round boundary that restarts the count. Indefinite starvation is a **P1**.
2. **Override integrity.** By reading, determine whether the single human override is genuinely
   non-renewing and attributable — can it be consumed twice, consumed without attribution, forged, or
   renewed across rounds/phases?
3. **Budget ordering.** Confirm the budget enforcement point precedes the first provider call. A budget
   checked only after spend is not a budget.
4. **Does #246 actually PROVE overlap, or trust self-declared timestamps?** If a wave can assert an
   overlap it never had by writing its own `started_at`/`ended_at`, the mechanism reproduces the exact
   label-only-claim defect #246 exists to remove — a **P1**.
5. **Batch-id semantics across four states.** Same deliverable+phase+round dispatched twice sequentially;
   two genuinely concurrent siblings (which SHOULD share one wave id); a retry; a non-advancing clock.
   Are concurrent / authorized-sequential / one-seat-retry / legacy-unknown correctly distinguished?
6. **Adjudicate an operational constraint I hit running this framework.** #246 wants "one parent-owned
   dispatch-wave operation" validating all sibling intents before the first provider call. But the wrapper
   enforces repo-boundary containment (`dispatch-family-review.sh:1385`; realpath escape check
   `:2121-2122`) and the adopter root resolves to the first ancestor holding `.git` **or** `manifests/`
   (`scripts/_lib/adopter_root.py` walk-up) — and every git worktree carries its own `.git` file. So with
   each concurrent seat in its own isolated worktree (mandatory now, to prevent the interference described
   above), a shared parent-ledger path from one seat into another's worktree **escapes the boundary and is
   refused**; `--result-file` must also be the intent's sibling. **Does this lane's implementation deliver
   a parent-owned wave under per-seat isolation, or only when all seats share one worktree — i.e. only in
   the configuration that caused the interference?** State your judgment; this is a design finding, not a
   nit.
7. **Vacuity sweep.** By reading, judge whether each fixture assertion could fail if the corresponding
   guard were reverted. Name any assertion that cannot fail.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families (codex and you);
gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the ≥3-family quorum is structurally infeasible. `strict_p3_claim: false`;
certification HELD. Do not describe this review as certifying. Author family is **claude**, excluded from
every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

Do BOTH, because either path can carry your verdict:

1. **Print the whole artifact as your stdout response** (primary path for your seat).
2. **Also** try to write it to `review-board/wave-1-dispatch-controls/B.1-glm-adversarial.md`. If the
   sandbox rejects the write, do not abort — the stdout copy suffices.

```
---
phase: B.1
role: adversarial
family: glm
deliverable_id: wave-1-dispatch-controls
status: completed
---

# B.1 Adversarial Review — wave-1-dispatch-controls (#228, #246)

<findings as P1/P2 with file:line and a concrete argument; then your judgment on item 6>

## Verdict
Request changes
```

All six requirements are mandatory: (1) leading YAML frontmatter fenced by `---`, with any narration
before it kept minimal; (2) keys `phase`, `role`, `family`, `deliverable_id`, `status`, non-empty exactly
as above; (3) `status: completed` regardless of verdict; (4) at least one ATX `#` heading outside
frontmatter; (5) a `## Verdict` heading; (6) the first non-blank line under `## Verdict` is the **BARE**
verdict word — no label, no punctuation, no backticks, not inside a code fence — exactly one of
`Approve` | `Request changes` | `Reject` | `Concur`. "Approve with nits", "VERDICT: Approve" and
"Verified" are all recorded `shape_invalid` and do NOT count as a verdict.
