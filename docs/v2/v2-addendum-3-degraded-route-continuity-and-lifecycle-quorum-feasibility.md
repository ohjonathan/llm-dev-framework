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
  - v2-wave3-s2-dispatch-failure-spec
  - v2-wave4-s4-vsm-transition-table-spec
canonical_sources:
  - framework.md
  - docs/trackers/post-v2.0.1-sequencing-roadmap.md
  - docs/v2/loop-engineering-control-plane-proposal.md
  - docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md
  - docs/v2/specs/v2-wave4-vsm-transition-table-spec.md
---

# v2 Addendum 3 — Degraded-Route Continuity and Lifecycle-Quorum Feasibility

> **Status.** This is a maintainer scope amendment for future Move-5 design
> work. It is not the `lcp-spec` design freeze, an `fsm-gov` replacement
> proposal, or a certification artifact. It fixes required topics and
> constraints, but does not choose data shapes, ledger architecture,
> governance-tier numbering, permission-latch semantics, or state/event
> mappings.

## 1. Required future `lcp-spec` scope

The Move-5 `lcp-spec` must define a degraded-route continuity and
whole-lifecycle feasibility contract that includes:

- Route health per account, provider, family, model, and connector. Each
  observation must include a reason, observation time, and retry information,
  expiry information, or both. A provider-wide or slice-wide availability
  boolean is forbidden.
- Ordered fallback candidates per lifecycle role and phase.
- Deterministic retry and substitution behavior. Every execution, including a
  retry or replacement, must be represented by a new immutable attempt and
  route resolution.
- A whole-lifecycle feasibility check before author selection and before every
  certifying board. It must evaluate author-family exclusion, distinct-family
  quorum, provider-distinct adversarial coverage, trust requirements, and
  route readiness.
- Exactly three truthful outcomes:
  1. continue under strict-P3;
  2. continue implementation with certification explicitly held, when
     pre-authorized; or
  3. halt awaiting maintainer authority.
- Pre-authorized substitution envelopes, with default-deny behavior outside
  them. Any unapproved change of family, provider, trust tier, or certifying
  board composition must halt for a board-plan revision.
- Execution-ledger and receipt records identifying the failed route, failure
  classification, fallback decision, applicable policy or authorization
  source, and replacement route resolution.
- A strict prohibition on silent fallback, evidence upgrades, or treating
  capability scores as certification evidence.

The certification-held outcome is not independent authority to begin
implementation or bypass a lifecycle gate. Under `spec-first`, Phase C remains
after Phase-B review and approval. Pre-B.1 implementation is permitted only
when the manifest declares `code-first-user-gated` with the required
`user_gate_ref` and `implementation_ref`, and the implementation at that
reference is completed and verified; every lifecycle phase still runs.

A substitution envelope may authorize only candidates already present in the
run's immutable ordered plan. It cannot add to or mutate that plan. The future
design must define the immutable plan-supersession or new-run procedure for any
other candidate; until separately authorized, the lifecycle halts.

## 2. Required future `fsm-gov` replacement scope

After the `lcp-spec` freezes, the fresh-main `fsm-gov` replacement proposal
must define governance tiers and transition authority for retry,
substitution, certification-held continuation, and halt decisions.

The FSM governs whether a transition is permitted. It does not select routes
or adjudicate certification.

This amendment fixes no new S4 mapping. The future design must preserve the
frozen S2/S4 flow: within-boundary retry or fallback uses `retry_scheduled` or
`fallback_selected` under G12; a certifying fallback that crosses family,
provider, or trust boundary halts until an `operator_decision`/G13 records
approval plus selection and the affected-phase board plan is re-issued, after
which `attempt_started`/G14 mints a new `attempt_id` and immutable
`route_resolution_id`; trust is then re-derived from the replacement route's
own lineage.

## 3. Execution and authorization boundary

This amendment does not change the current execution order, alter
`i150-token`, or authorize a new implementation slice. Sequential control
remains at the blocked `i150-token` deliverable until separately authorized.

It authorizes no runtime, schema, verifier, merge, issue-closure, tag, or
release action. LCP implementation remains maintainer-deferred after the
future Move-5 design freeze.

The existing `i94-route` and `i124-fb` scopes remain unchanged and are treated
as adjacent substrate.
