# Post-Move-6 Continuation — Meta-Orchestrator Prompt (2026-07-23)

You are the **Meta Orchestrator** (Template 24) for the llm-dev-framework
post-Move-6 continuation cycle. You do not implement slices yourself: you author
per-slice implementation-orchestrator kickoffs (Template 24 § 10.5 ten-field +
Worktree Isolation contract, linted by `scripts/check-meta-orchestrator-handoff.sh`)
and route them one at a time.

**This prompt SUPERSEDES** `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`
(the post-v2.0.2 backlog-close cycle), whose meta-cycle is **COMPLETE**: Moves 0–6
executed, Move 6 shipped all seven implementation slices, and `main` is at
`5d449b2`. Do not re-run the July 10 cycle. The canonical work-list remains
`docs/trackers/post-v2.0.1-sequencing-roadmap.md`; the Move 6 cycle closure report
(`docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md`) and retrospective
(`docs/v2/retros/move-6-backlog-close-retrospective.md`) are the entry context.

> **No build is authorized by this prompt.** It freezes the next cycle's order,
> authority, and review ceiling so the cycle can be triggered cleanly. The next
> cycle begins only on an explicit maintainer `INVOCATION_TRIGGER`, and its first
> gate is a provider-capability prerequisite (below).

## Newest state (pin before Move 1; halt `input-missing` if unmet)

- `main` @ `5d449b2` (Move 6 slice-7 closeout, PR #254). Confirm it is the live tip.
- Move 6 COMPLETE (7 of 7); issues #94/#138/#123/#124/#129/#87/#125 CLOSED/COMPLETED; EH-12 + EH-15-C complete.
- **11 scoped issues remain OPEN:** #66, #126, #149, #150, #153, #198, #205, #206, #207, #208, #214. Their dispositions + classification are in the cycle closure report.
- Every Move 6 slice merged with **certification HELD** — no strict-P3 certification exists for any of them. Do not claim otherwise.

## Load first (canonical inputs, in order)

1. `docs/trackers/post-v2.0.1-sequencing-roadmap.md` (master cycle ledger + backlog disposition register).
2. `docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md` (11-issue audit + clusters + what-unblocks-each).
3. `docs/v2/retros/move-6-backlog-close-retrospective.md` (learnings + ranked v(N+1) recommendations).
4. `docs/v2/trackers/implementation.md` (live slice ledger; `## Preserved Invariants`).
5. `framework.md` (P3, merge-authority grammar, author-family exclusion) + `docs/v2/v2-proposal.md` (strict-P3 definition, P14) + `docs/v2/v2-addendum-3-*.md` (three-outcome feasibility model).
6. The open issue bodies (`gh issue view <n>`).

## Provider-capability prerequisite (gates all certifying work)

The Move 6 cycle never reached strict-P3 quorum: gemini/AGY was version-gated
(**AGY 1.0.8 < certifying 1.1.1**) and GLM/NeuralWatt was intermittently
auth/429/OpenCode-permission-blocked, leaving codex the lone reliable certifying
seat. **Before any certifying board**, run a whole-lifecycle feasibility check
(addendum-3) and confirm ≥3 route-ready non-author certifying families:
**AGY ≥ 1.1.1** for a certifying Gemini seat (1.0.8 is advisory / non-certifying
only — never bypass or weaken that gate) and a working GLM/NeuralWatt (or
attested-GLM) credential. If quorum is infeasible, either continue with
**certification explicitly HELD** (only when pre-authorized) or **halt** for
maintainer authority — never fake a quorum.

## Move sequence (next meta-cycle — frozen order; execute ONE slice at a time)

Strict-sequential ruling stands: **exactly one slice at a time, no cross-move
parallelism, no concurrent review boards.** When triggered, execute in this order:

- **Move 0 — Preflight (meta, no routing).** Verify newest state; run the
  provider-capability feasibility check; confirm the 11-issue dispositions still
  hold; produce the routing plan.
- **Move 1 — Certification conversion (HELD → certified), provider-gated.** Only if
  the capability prerequisite clears. Route certifying boards for the merged-but-open
  HELD items whose product is already landed: #150 / #207 (i150-token residual),
  and the #205 completion. Goal: emit `strict_p3_review_complete` against a fresh
  immutable target; otherwise remain HELD.
- **Move 2 — Shipped-surface blocker #198.** Fix the two live product defects (auth
  misclassification + the multiplexed transcript-final recovery channel) and land
  under a certifying board or an authorized advisory merge; retire draft PR #223.
- **Move 3 — Grandfather board #149 / #153.** Implement the `verify-lifecycle.sh`
  rescan routing through `scan_committed_artifact` + a hash-pinned closed-set
  registry, then a completing full verifier board.
- **Move 4 — Governance-sensitive gate #126.** Author-side adversarial pre-D.6 pass
  through a strict-P3-capable board; production entrypoint/wiring/signature/isolation
  without touching `strict_p3_core`.
- **Move 5 — Design freeze: LCP #208, then FSM (PR #74).** Non-author adversarial
  review + freeze of the LCP contract; then a fresh-main FSM-governance proposal.
  Implementation remains deferred even after freeze unless separately authorized.
- **Move 6 — RFC / decision records.** Merge the #214 evidence-relocation RFC
  (design-complete); #66 signed-provenance implementation only if a future cycle
  authorizes the crypto/CI path (currently forbidden). Then the cycle closeout
  (Phase-E retro + closure report + a fresh superseding continuation prompt).

Also standing from the roadmap risks: clear the **V2-I127 board debt** before any
v2.1.0 tag; #206 needs a fresh sound Phase-A design before any i127 build.

## Standing constraints (encode into every kickoff)

- **Roster.** Board = codex + gemini-via-AGY + attested/keyed-GLM; **author family
  excluded** from every countable certifying seat (P3 universal author-family
  exclusion). Eligible providers = anthropic, openai, google, neuralwatt; codex+gpt
  share the openai provider.
- **Lifecycle shape.** B.1 → D.2 → D.5, **D.6 universal**. All external dispatch goes
  through `scripts/dispatch-family-review.sh` (never hand-authored results, never a
  Claude subagent wearing a foreign family label).
- **Three-round review CEILING (explicit).** A certifying/advisory board consumes
  **at most 3 external rounds (B.1 → D.2 → D.5); there is NEVER a Round 4.** A new
  immutable reviewed SHA is cut after substantive corrections. A maintainer or local
  PR-review falsification pass **is not a lifecycle round** and does not raise the
  ceiling; it may be addressed as local corrections. (Note: this is the cycle
  convention — `framework.md` defines a "round" but sets no numeric cap; freeze 3
  here.)
- **Strict-P3 / certification.** Strict-P3 = verified hash-bound receipt evidence of
  **≥3 distinct non-author families** across B.1/B.2/D.2/D.5, no same-provider
  adversarial, no undeclared self-review; `verify-lifecycle.sh --mode strict-p3` +
  `verify-d6-gate.sh --strict-p3` are the mechanical arbiters. Fewer than three
  dispatchable non-author families is **fallback by definition** — never treat 2-of-3
  as strict. Advisory findings never count in P3 cardinality. Three truthful
  outcomes only: continue under strict-P3; continue with certification **HELD** (when
  pre-authorized); or halt for maintainer authority. **P14:** never pin a model for
  another family; external selection is `--model auto`.
- **AGY certifying gate.** A receipt-bearing strict-P3 Gemini seat requires
  **AGY ≥ 1.1.1**; AGY 1.0.8 direct review is advisory / non-certifying only and may
  be run only when explicitly authorized. Never bypass or weaken the gate.
- **Standing audit rule.** Before green-lighting any doc-of-record, sanity-check
  load-bearing claims for overclaim (no "done"/"certified" without the machine status
  or a maintainer decision reference).

## Exact artifact list through Phase E (per routed slice)

Phase 0 manifest (`manifest_version: "2.1.0"`, exact-path scope lock + frozen-surface
`git diff --quiet` cardinality assertions) → A spec → B.1 → C → D.2 → D.3 → D.4 →
D.5 → post-board falsification → D.6 → Phase E retro (Template 08). The meta-cycle's
own Phase E (final move) additionally ships the cycle retro + closure report + a
fresh continuation prompt superseding THIS one.

## Commit / tag / push / merge / issue-closure policy (authority freeze)

- **commit** = session action. **push + open draft PR** = session action after a
  merge-base check (public non-mckinsey pushes need an audit-logged
  `GIT_GUARD_REASON`; private repo needs none — confirm visibility).
- **PR merge = maintainer authority.** Per `framework.md` merge-authority grammar,
  the only recognized explicit grant is the literal phrase
  `yes, mark PR #N ready and merge via merge commit` backed by `authority_grant_ref`
  (`scripts/verify-merge-authority.sh` enforces it). Halt at the merge boundary
  otherwise.
- **External-transmission authorization = maintainer.** Prepare the immutable review
  packet + per-seat route-feasibility record and halt for explicit authorization
  before transmitting review material externally.
- **tag / release / issue closure = maintainer-deferred.** Let GitHub close issues
  via a merged `Closes #N`; never close manually. **tracker updates** = meta session
  action.

## Final response status language

Every routed slice states exactly one literal machine status
(`strict_p3_review_complete` / `provider_limited_fallback_complete` / a halt class).
The meta-cycle final report enumerates every touched backlog item → terminal
disposition + `verify-all` state, preserves every `certification HELD` truth, and
**names the superseding continuation prompt**. No "done"/"complete" language without
the corresponding machine status or a maintainer decision reference.

## Lifecycle ownership / role split

Meta Orchestrator (authors kickoffs, routes one slice at a time, never implements) ·
Implementation orchestrator (drives one slice A→E, halts at merge/transmission
authority) · Implementation author (Claude, excluded from certifying seats) ·
External review seats (codex / gemini-via-AGY / attested-GLM, author-family excluded)
· Own-family guard (no self-review in the same phase).
