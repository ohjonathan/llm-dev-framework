---
id: i246-parent-owned-dispatch-wave-retro
deliverable_id: i246-parent-owned-dispatch-wave
type: retro
status: complete
date: 2026-07-27
base_sha: e6f914bb80c3666e9f0211f7498766068fd3ea50
---

# Phase E Retro — `i246-parent-owned-dispatch-wave` (#246)

**Outcome: D.6 GATED, not passed.** Both terminal D.5 seats returned `Request changes`; four gate rows
are FAILED; strict-P3 is HELD; `#246` remains OPEN. The parent-owned wave was built and dogfooded, and
the reconciliation that #246 asks for now passes — at a head no external seat has reviewed.

## What shipped

`scripts/dispatch-wave.sh` implements the four properties PR #259 explicitly left unimplemented (its
own header said *"Steps i-iv are UNIMPLEMENTED. Only step v exists today."*): per-seat normalized
intent digests recorded before launch, a parent outside every seat root reading them by path, one
closed hash-bound ledger, and an all-or-nothing preflight completing before any provider or
local-probe marker. Plus a closed ledger schema, a 44-assertion corpus running real child processes in
real git worktrees, the F37 supported-version fix with a closed content-hash pin table, checker field
11, and the lifecycle concurrency/fan-in matrix.

It was dogfooded in D.2 and D.5. The terminal D.5 wave was sealed, preflighted, launched and finalized
by the command itself, and `verify-dispatch-wave.sh` reconciles that ledger against the canonical
receipt inventory at exit 0.

## The one thing worth remembering

**I built a mechanism to replace an unprovable claim, and the replacement had the same flaw one layer
up.**

The timestamp predicate `max(launched_at) < await_started_at` cannot exclude an early-awaiting parent —
B.1's codex seat showed a parent can launch A, poll A while in flight, then launch B before A ends and
satisfy every conjunct. So I replaced it with a launch barrier: children block until the parent
releases, the parent releases only after the last fork, and a violating parent therefore *deadlocks*.
That is genuinely better — it makes a conforming launcher structurally unable to get the ordering wrong
by accident, and the fixture proves the deadlock.

Then D.2's codex seat pointed out that `launch_barrier.enforced` and `children_blocked_before_release`
are **both authored by the same process that decides when to fork, await and release**, and neither is
bound into a child receipt. In its words: *"materially equivalent to the timestamp evidence it
replaced: harder for the supplied launcher to get wrong accidentally, but no harder for the ledger
author to assert falsely."*

That is correct, and the honest ceiling of this deliverable is lower than the specification claimed at
revision 2. The verifier now reports overlap as **PROVEN** (receipt-bound, per-field, against
independently written receipts) and launch-all-before-await as **ATTESTED, not independently
witnessed**. Closing the gap needs a second writer and is queued `blocking`.

**The generalisable lesson:** when replacing self-attestation with a mechanism, ask *who authors the
mechanism's own evidence*. If it is the same principal, the trust class has not changed — only the
difficulty of accidental error.

## The defect class that dominated all three rounds

Six of the sixteen accepted findings were the same shape: **a claim in the tree stronger than the
evidence behind it.**

| Round | Instance |
|---|---|
| B.1 | `intent_sha256` over an 11-field subset while §5.2 claimed one mechanism caught all tampering |
| D.2 | the ledger schema stated the deferred child-attests-seal mitigation in **present tense** |
| D.5 | `framework.md` F37 said the launch discipline was "proven by DEADLOCK" |
| D.5 | `playbook.md` said the barrier "is what actually proves the ordering" |
| D.5 (self-found) | the manifest summary, a smoke-check name, and the ledger schema's `launch_barrier` description — three more the seats did not report |

glm's D.2 framing is the sharpest description of the failure mode: the tree was *"honest three times
and misleading once"*, and a reader consulting the one misleading surface would draw the wrong
conclusion. Honest prose in four places does not neutralise an overclaim in a fifth — readers consult
one surface, not all five.

**What worked:** after a seat taught me the search pattern, grepping for `prove|proof` near
`launch|ordering` across every surface found three instances the board missed. That sweep should have
been part of writing the claim, not a response to being caught.

## Dogfooding earned its cost, decisively

**Five defects were found by executing the command, not by reviewing it** — and each was invisible to
both the design review and to fixtures that supply their own child command:

1. **No production child path existed at all.** Only the fixture-only env seam, so a real wave could
   not invoke `dispatch-family-review.sh`.
2. **The batch id was allocated at finalize, after the children had run.** No child ever received the
   parent-allocated id; the parent-allocated/child-attested binding the whole two-phase design rests
   on was simply absent.
3. **`capture_id` is wrapper-allocated.** The parent recorded its own planned value, so *no capture
   could ever reconcile* — the wave was unverifiable however honest. Found by running the
   reconciliation, not by reading it.
4. **The ledger recorded the wrong window.** Parent-observed child-process time (including barrier and
   mutex wait) versus the receipt's provider window — an ~8 s difference that failed per-field
   agreement.
5. **`flock(1)` does not exist on macOS**, so the mutex path failed and the wave honestly recorded
   `partial`. The state machine was right; the lock was broken.

Fixes 3 and 4 both moved the design the same way: **adopt child-minted values, keep parent
observations separately labeled.** Reconciliation should bind two independently written artifacts, not
one document agreeing with itself. That principle emerged from the failures rather than the design.

## Process failures that were mine

**`git add -A` swept stray fixture output into a commit twice** — 186 files in Phase C, 170 in D.5
prep. Both outside `scope.allowed_paths`; the second was caught by a *review seat*, not by me. Catching
it twice by reading the diff is not a substitute for not doing it. Two fixtures (`model-routing-opencode`,
`agy-substrate`) leave untracked scratch that `verify-all` does not clean up, so `git add -A` in this
repo is unsafe by construction. **Use explicit path arguments.**

**My blast-radius measurement scanned two directories out of three.** The F37 version-gate change was
measured across `manifests/` and `manifest/` and never across `examples/`. Result: seven `verify-all`
checks broke, and a declared allowlist expansion was needed at a point where the round budget was
nearly spent. Row 13 of the D.6 gate is FAILED because of it. **Measuring a blast radius means
enumerating every consumer, not the obvious ones.**

**Smaller ones, all recorded:** an `open(p,"w").write(open(p).read())` ordering bug that truncated the
wave plan to zero bytes and got committed; reading a pipeline's exit code (`tail`'s) as the suite's and
briefly believing `verify-all` passed when it had failed; two fixture assertions that passed *vacuously*
when a ledger was missing; a checker assertion that accepted a **negated** contract (the fixture's own
"does not say to start every seat before awaiting any seat" satisfied the positive regex); an index
mode reset by `git add -A` after `update-index --chmod=+x`, which I reported as done twice before it
was; and conflating the lifecycle round ordinal with the per-seat dispatch counter.

## What the framework's own guards caught, and got right

Every one of these refused **before** spending provider budget, which is exactly the design intent:

- `#228` `CB-BIND=canonical-inventory-missing` — a manifest naming an inventory it cannot produce
  cannot authorize spend. This is a genuine bootstrapping deadlock for a *new* deliverable (the
  inventory schema requires `receipts` non-empty), recorded as out-of-scope.
- `#228` `CB-BIND=history-divergence`, twice — the manifest under-reported its own recorded rounds.
- `#228` `CB-BIND=history-absent` — my `--round` conflation.
- The OpenCode route validator — an incomplete route intent.
- The F35 artifact-shape gate — three times on glm artifacts.

`#228`'s pre-spend gate did real work here. Every refusal was correct and none cost a provider call.

## Two residuals queued blocking

- `ra-i246-barrier-second-writer` — launch discipline is attested, not witnessed.
- `ra-i246-toctou-child-attests-seal-deferred` — the seal is a snapshot, not a watch.

Both need the same thing: **a second independent writer**, specifically each child binding its own
observation into its wrapper-written receipt. That is one wrapper-scoped slice, and it would close the
central residual of this deliverable.

Also queued: `ra-i246-f37-cannot-express-retry-linked-wave`. F37's two clauses cannot express a
concurrent wave followed by a one-seat retry — a shape #246 requirement 7 requires to be
distinguishable, and which *both* of this deliverable's boards happened to be. I drafted a third clause
and **removed it** rather than ship a half-mechanism that would pass a three-seat board and fail a
two-seat board of the same shape.

## Honest scorecard against #246

Eleven of fourteen acceptance criteria met. One partially met (the checker rejects "dispatch all three"
only with a flag, because making it unconditional would fail fixtures outside even the expanded
allowlist). One met for overlap but only attested for launch discipline. One — F37 expressing the retry
shape — not met and queued.

`#246` should stay open. What it asked for is closer than it was: the parent operation exists, it
validates before spending, it launches all before awaiting, it authors a hash-bound ledger, and that
ledger reconciles against independently written receipts. What it does not yet have is a way for anyone
but the parent to vouch for the launch discipline.
