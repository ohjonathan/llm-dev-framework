---
id: v2-addendum-3-degraded-route-continuity-and-lifecycle-quorum-feasibility
type: spec
role: framework-scope-amendment
bundle: llm-dev-v2
status: proposed
strict_p3_certified: false
date: 2026-07-14
depends_on:
  - v2-loop-engineering-control-plane-proposal
canonical_sources:
  - docs/trackers/post-v2.0.1-sequencing-roadmap.md
  - docs/v2/loop-engineering-control-plane-proposal.md
  - docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md
  - docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md
  - docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md
  - docs/v2/specs/v2-wave4-vsm-transition-table-spec.md
  - docs/v2/v2-addendum-2-q6-vsm-ownership-ruling.md
---

# v2 Addendum 3 — Degraded-Route Continuity and Lifecycle-Quorum Feasibility

> **Status banner.** This is a maintainer scope amendment, not the Move-5
> design freeze and not a certification artifact. It freezes the required
> content that the future `lcp-spec` and fresh-main `fsm-gov` replacement must
> define. It does not start Move 5, authorize implementation, or change any
> existing strict-P3 evidence rule.

## 1. Ruling and ownership

The Move-5 `lcp-spec` scope is amended to include a degraded-route continuity
and whole-lifecycle quorum-feasibility contract. The contract is part of the
Loop Engineering Control Plane design under issue #208 and must freeze after
the already-required non-author adversarial proposal review.

After that LCP contract freezes, the fresh-main `fsm-gov` replacement must
define governance tiers and transition authority for retry, substitution,
certification-held continuation, and halt decisions. It must consume the LCP
contract rather than duplicate or weaken it.

The authority boundary is fixed:

- The route resolver selects routes from an ordered route plan.
- The LCP evaluates route facts, lifecycle feasibility, policy, and
  authorization when deciding which control outcome is available.
- The FSM governs whether a requested transition is permitted. It does not
  select a route.
- Existing boards and verifiers adjudicate evidence and certification. Neither
  the LCP nor the FSM may certify work from control state.

## 2. Required `lcp-spec` contract

### 2.1 Route-health observations are route-specific

The contract must define route health at the full route identity below. The
eventual spec may choose canonical field names, but it may not omit or collapse
any identity dimension.

| Required dimension | Contract meaning |
| --- | --- |
| account | Opaque, non-secret account or credential-context reference under which the route was observed. |
| provider | The serving provider identity used by the route; it is not inferred from model spelling. |
| family | The framework family identity used for author exclusion and quorum accounting. |
| model | The requested and/or resolved canonical model identity needed to distinguish models within one family. |
| connector | The execution connector or CLI path used to reach the model. |

Every route-health observation must also carry:

- a normalized health state and reason for that state, including a normalized
  failure or degradation class when applicable;
- the observation time;
- retry information, expiry information, or both, sufficient to decide when
  the observation may be reconsidered; and
- the source of the observation or probe so readiness is auditable.

A provider-wide or slice-wide availability boolean is forbidden. A summary may
not replace the full route-keyed observations or drive a certifying transition.
Unknown, missing, or expired health must not be silently interpreted as route
readiness.

The account reference must never expose credentials or secrets. Provider here
means the route's serving-provider identity; the lifecycle-feasibility check
must separately apply the framework's existing provider-distinct adversarial
rule without inventing a new quorum axis.

### 2.2 Ordered candidates are defined per lifecycle role and phase

The contract must consume the existing `route_plan` shape as a mapping from
each lifecycle role and phase to an ordered list of fallback candidates. Each
candidate must resolve to the full route identity in Section 2.1.

The effective plan is snapshotted for the lifecycle. Filtering, retry, and
substitution must preserve deterministic order under an explicit policy; a
controller may not silently reorder candidates from prompt judgment, a
capability score, or an unrecorded availability inference.

### 2.3 Retry and substitution are deterministic and attempt-immutable

The contract must define deterministic retry and substitution as a function of
the snapshotted route plan, current route-health observations, applicable
policy, applicable authorization, and immutable attempt history. It must define
retry caps, exhaustion, ordering, and the point at which a candidate is skipped
or selected.

Every actual execution is a new immutable attempt with a new immutable
`route_resolution`, including:

- retrying the same route;
- selecting another model through the same connector;
- selecting a route whose connector, account, provider, family, model, or
  independently derived trust tier differs; and
- resuming after a route recovers.

A failed or cancelled attempt remains terminal. Nothing may resubmit, mutate,
restamp, re-tier, or reuse its attempt or route resolution.

### 2.4 Whole-lifecycle feasibility is checked at two checkpoint classes

The LCP must perform a deterministic whole-lifecycle feasibility check at both
of these checkpoints:

1. before an author family is selected; and
2. immediately before every certifying board is convened.

At each checkpoint, the check must evaluate the proposed author and the full
remaining certifying plan, not only the next dispatch. It must jointly prove:

- author-family exclusion for every seat that may count;
- the unchanged strict-P3 distinct-family quorum;
- the unchanged provider-distinct adversarial-coverage requirement;
- whether current route-lineage and attestation facts predict that each
  certifying route can satisfy the verifier-derived trust requirement; and
- fresh route readiness for the account/provider/family/model/connector
  candidates needed to complete the lifecycle.

The feasibility result is operational planning state only. It is never a
receipt, never certification evidence, and never a substitute for the boards
or strict-P3 verifiers. Capability or benchmark scores may inform advisory
recommendations but may not satisfy route readiness, trust, quorum, or
certification. A pre-execution check may predict eligibility from current
lineage facts; it may not assert, write, or carry forward an
`evidence_trust_tier`. The existing receipt verifier derives the actual tier
from the executed attempt's own recorded route lineage and receipt/attestation
facts, bound to that attempt's route resolution; it never derives trust from
planning state.

### 2.5 The feasibility decision has exactly three truthful outcomes

Each feasibility checkpoint must emit exactly one of these outcomes:

| Outcome | Meaning and constraints |
| --- | --- |
| Continue under strict-P3 | The complete lifecycle is presently feasible under the unchanged strict-P3 predicate and approved route/board plan. |
| Continue implementation with certification held | Allowed only when an applicable pre-authorization explicitly permits this degraded continuation. Implementation may continue within that envelope, but certification remains explicitly held. The outcome itself grants no certifying, merge, issue-closure, tag, release, or evidence-upgrade authority. |
| Halt awaiting maintainer authority | Required when strict-P3 is infeasible and no applicable pre-authorization permits certification-held continuation, or when any requested transition falls outside its authorization envelope. |

`certification held` is not partial, degraded, provisional, or implied
certification. It may return to the strict path only after route readiness and
whole-lifecycle feasibility are re-evaluated against the then-current plan.

These three values are LCP control dispositions, not new S4 states or events.
`certification held` is an orthogonal permission latch: the Move-5 design must
map any permitted implementation continuation to an existing S4-legal
transition without changing the frozen state/event vocabulary or turning
strict-P3 into a state. While the latch is set, it blocks every certifying-board
dispatch, S4 G6 (`d6_gate_passed`), S4 G19 (`run_completion`), and any other
certification- or completion-carrying transition. Those transitions reopen only
after a fresh feasibility check returns `Continue under strict-P3` and the
existing verifier facts satisfy their unchanged guards.

### 2.6 Substitution envelopes are explicit and default-deny

The contract must define a pre-authorized substitution envelope as an
operator- or maintainer-owned policy object. At minimum, an envelope must bind:

- its immutable content digest and policy source;
- an externally verifiable operator/maintainer authorization reference whose
  validity is established outside the envelope itself;
- lifecycle/deliverable scope and expiry;
- affected phase, role, and seat;
- an enumerated closed set of allowed source and replacement route identities,
  boundary values, and board compositions, with no wildcard grants;
- retry/substitution caps and ordering;
- whether it permits strict-P3 continuation or only certification-held
  implementation; and
- the board-composition constraints that must remain true.

Anything not expressly inside an applicable envelope is denied by default. Any
unapproved change of family, provider, trust tier, or certifying-board
composition must halt for a board-plan revision and maintainer authority. An AI
orchestrator may not manufacture an envelope or use it as a cross-family pin.
An unverifiable, digest-mismatched, or expired envelope is inapplicable. A raw
actor string, self-asserted owner field, or mutable configuration file is not an
authorization source.

An in-envelope substitution still requires a new attempt and route resolution,
a current feasibility check, and an auditable board plan that names the
composition that will actually run. An envelope may permit remaining on the
strict path only when that fresh check returns `Continue under strict-P3`; an
envelope never authorizes certification.

For any substitution to which the S2 certifying-fallback flow applies,
pre-authorization is only the authority source referenced by a newly appended
S2 `operator_decision`; it never replaces that event. The decision must be on
the same `dispatch_id`, precede the replacement attempt in sequence order, and
be followed by the required board-plan re-issue before a new attempt and route
resolution are minted. The existing receipt verifier then derives trust from
the replacement attempt's own recorded route lineage and receipt/attestation
facts, bound to its route resolution. S2 remains authoritative after this
mapping: its existing within-boundary operational path remains unchanged, and
S4 G12 continues to govern the corresponding lifecycle transition. If the
Move-5 design cannot express an envelope through the applicable existing S2
flow without changing S2, it must halt for a separate maintainer scope
revision.

### 2.7 Ledger and receipt records expose the complete decision chain

The contract must distinguish three truthful ledger branches:

1. **Executed failure.** Record the failed `attempt_id`, failed route
   resolution, full failed route identity, normalized failure classification,
   and observation time.
2. **S1 partial or cancellation-prefix attempt.** When an attempt exists but
   the frozen committed prefix lacks a terminal event, a route resolution, or
   both, record the existing `attempt_id`, every route/terminal fact actually
   present, each absent fact explicitly, and the applicable S1 recovery
   classification. Forward progress, when S1 permits it, must use a new
   replacement attempt and route resolution. The record must not relabel the
   interrupted or cancelled attempt as an executed failure or fabricate a
   missing resolution, terminal event, or receipt.
3. **Pre-dispatch readiness exclusion.** Record the skipped full route identity,
   route-health observation and exclusion classification, and an explicit
   `no_attempt` disposition. It must not mint a fake attempt, route resolution,
   dispatch receipt, or failure receipt for work that never executed.

Every applicable branch must record the retry, substitution,
certification-held, or halt decision; its policy source and, when authorization
is required, its authenticated authorization source; the ordering from the
excluded, interrupted, cancelled, or failed route to the decision; and the
replacement `attempt_id` and route resolution when a replacement actually
runs.

The existing W0-L4 content-addressed receipt binding and S1 read-only
receipt-to-attempt-chain retrieval are necessary lineage substrate for an
executed replacement, but they do not currently encode the complete degraded-
route decision chain. A replacement evidence receipt binds its own
`route_resolution_sha256`, which anchors the replacement's executed-attempt
chain. The future LCP design must additionally define a separate immutable
operational decision/health record and a deterministic read-only link or join
from that receipt-bound replacement chain to the applicable failed,
interrupted, cancelled, or skipped route; its classification; the fallback
decision; the policy or authenticated authorization source; the ordering; and
the replacement route resolution.

Receipt-side identification is therefore content-addressed and joined, not a
copy of operational facts into evidence. If the complete operational record or
link cannot be expressed using the frozen schema and event vocabulary, the
design must record the required expansion as maintainer-deferred and halt for a
separate scope authorization before implementation. This amendment does not
authorize that schema/event expansion, a cross-ledger write, or a receipt
restamp.

The two-ledger wall remains intact. Operational failure and fallback facts live
in the execution ledger; an evidence-producing replacement receipt may bind to
that chain, but the reference does not turn the failed attempt, the controller
decision, route health, or an authorization into certification evidence. Each
replacement receipt binds its own route resolution, and the existing verifier
derives its tier from that replacement attempt's recorded route lineage and
receipt/attestation facts bound to the resolution; neither the LCP, envelope,
attempt chain, nor operational decision record asserts trust.

### 2.8 Explicit prohibitions

The LCP contract must prohibit all of the following:

- silent retry, fallback, substitution, or board-composition drift;
- reusing or mutating an attempt or route resolution;
- carrying forward or upgrading evidence trust from a failed route;
- treating route health, authorization, controller state, or an FSM transition
  as certification evidence;
- treating capability or benchmark scores as trust, quorum, route-readiness,
  or certification evidence; and
- interpreting `certification held` as any kind of certification claim.

## 3. Required `fsm-gov` replacement contract

The stale PR #74 branch must not be revived. After `lcp-spec` freezes, the
fresh-main replacement proposal must retain T0-T4 or define an explicit
replacement tier model, then map each degraded-route transition to a minimum
governance tier and named authority.

Its transition-authority matrix must cover at least:

| Decision class | Required governance question |
| --- | --- |
| Retry | When may deterministic policy permit another attempt under its cap? Exhaustion must halt; only a recorded maintainer plan/envelope revision may resume it. |
| In-envelope substitution | Which tier may consume a pre-authorization, which guard facts are required, and what board-plan/trust postconditions apply? |
| Out-of-envelope or boundary-changing substitution | Which authority may revise the plan, and how does default-deny force a halt before execution? |
| Certification-held continuation | Which tier and pre-authorization may permit implementation to continue, and which certification/closure transitions remain forbidden? |
| Return to strict-P3 | Which fresh feasibility result, route facts, board plan, and authority are required to leave certification-held or halted state? |
| Halt | Which conditions force halt, and which recorded maintainer plan/envelope revision and immutable decision record are required to resume? |

For every row, the replacement must name the minimum tier, permitted decision
maker, required policy/authorization source, entry guards, allowed transition,
ledger effect, and forbidden claims.

The FSM consumes route resolution, authorization, health, feasibility, and
verifier facts. It may allow or refuse a transition based on those facts. It
must not rank candidates, select a route, revise a board plan, derive evidence
trust, count quorum, or adjudicate certification. `certification held` remains
an LCP permission latch, not an FSM state or event. Permission for S4 G6/G19 or
any other certification- or completion-carrying transition requires the
existing llm-dev verifier result as an external fact and the unchanged S4 guard.

## 4. Relationship to frozen and adjacent substrate

This amendment adds a Move-5 control contract above existing substrate. It does
not rewrite that substrate:

- The v2 route plan/resolver contract remains the route-selection authority.
- The S2 dispatch-failure and certifying-fallback contract remains the
  halt-first, new-attempt, board-plan, and trust-rederivation substrate.
- The W0-L4 receipt binding and S1 recovery/retrieval contract remain the
  content-addressed, read-only bridge from a replacement evidence receipt to
  its operational attempt chain; no cross-ledger write is added.
- The S4 transition table remains frozen. Where S4 G13 describes an approval
  carrier, the Move-5 design must clarify that the FSM consumes externally
  selected route and board-plan facts and decides permission only; it must not
  edit S4 in place.
- Addendum 2 remains authoritative: llm-dev owns the workflow definition, the
  FSM executes it, and strict-P3 verification stays in llm-dev.
- `i94-route` remains the route-resolution carryover slice.
- `i124-fb` remains the operator-recipe and per-phase/round/seat state slice.

`i94-route` and `i124-fb` are adjacent substrate, not scope absorbed by this
amendment. Their sequence, board tier, and implementation content remain
unchanged. If the Move-5 design discovers that compliance requires changing a
frozen schema, verifier, S2/S4 contract, or either adjacent slice, it must halt
and request a separate maintainer scope revision.

## 5. Design-freeze falsifiers

The future `lcp-spec` or `fsm-gov` replacement is not freeze-ready if any of the
following is true:

1. Route readiness is represented by a provider-wide or slice-wide boolean.
2. Any route-health identity dimension, reason, observation time, or
   retry/expiry information is absent.
3. Author selection or a certifying board can proceed without the
   whole-lifecycle feasibility check.
4. A feasibility check omits author exclusion, distinct-family quorum,
   provider-distinct adversarial coverage, trust, or route readiness.
5. A retry or substitution can execute without a new immutable attempt and
   route resolution.
6. A family/provider/trust/board-composition change can proceed outside an
   authorization envelope without a halt and revised board plan.
7. `certification held` can be read as evidence, approval, merge authority, or
   partial certification, or requires a new S4 state/event instead of gating
   existing S4 transitions.
8. The ledger/receipt chain cannot identify the applicable failed,
   interrupted, cancelled, or skipped route; the failure, recovery, or
   exclusion classification; the fallback decision and policy/authorization
   source; and the replacement route resolution.
9. A capability score can raise trust, readiness, quorum, or certification.
10. The FSM selects a route or adjudicates certification instead of merely
    permitting or refusing a transition.
11. A pre-dispatch route exclusion fabricates an attempt, resolution, or
    receipt, or is omitted from the decision chain.
12. An authorization envelope is self-asserted, mutable, unverifiable,
    wildcard-scoped, digest-mismatched, or expired.
13. Pre-authorization replaces rather than references the mandatory S2
    `operator_decision` and its ordering requirements.
14. The LCP, FSM, envelope, planning result, or operational decision record
    asserts or upgrades an evidence trust tier instead of leaving derivation to
    the existing verifier over the executed attempt's recorded lineage and
    receipt/attestation facts.

## 6. Execution and authorization boundary

This amendment changes no execution order. Sequential control remains at the
blocked `i150-token` deliverable until a separate maintainer decision or the
recorded account reset permits that slice to resume. No Move-4 or Move-5 slice
is opened by this document.

This amendment does not alter `i150-token`, authorize a new implementation
slice, or authorize runtime, schema, receipt-schema, verifier, merge,
issue-closure, tag, release, branch, worktree, or provider-substitution actions.
It does not change `strict_p3_core`, D.6 authority, author-family exclusion,
family cardinality, provider-distinct adversarial coverage, or the two-ledger
wall.

When Move 5 is eventually reached in the existing sequence, only design/spec
freeze work is authorized for `lcp-spec`, followed by the fresh-main `fsm-gov`
replacement proposal. LCP implementation remains maintainer-deferred after the
design freeze.
