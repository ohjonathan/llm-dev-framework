---
id: v2-home
type: reference
status: active
depends_on:
  - v2-master-proposal
  - v2-artifact-library-proposal
  - v2-artifact-library
  - v2-goal-mode-integration-proposal
  - v2-loop-engineering-control-plane-proposal
  - v2-implementation-tracker
  - v2-execution-plan
  - v2-route-planner-proposal
  - v2-route-planner-tracker
---

# llm-dev-framework v2 Home

This directory is the dedicated home for v2 proposals, trackers, and planning
logs.

## Active v2 planning

- [**v2 master proposal**](v2-proposal.md) — the canonical, self-contained v2
  proposal. States the unifying thesis ("v2 names the state; v1 already proved
  the evidence"), the four root causes, and addresses all three v2 goals
  (multi-connector/model support, FSM-adoption readiness, and the full open-issue
  backlog) while preserving every v1 invariant. Sits above the route-planner
  pillar below, which it absorbs and restates.
- [**v2 Addendum 1 — post-Wave-1 reconciliation**](v2-addendum-1-post-wave-1.md)
  — the first amendment record (2026-07-01): fact record of what Waves 0–1
  shipped, open-question dispositions (Q8 resolved; Q6/Q9/Q10 assigned), the
  execution-risk policy home ruling, the certifying-fallback flow elements, the
  SC-4 protocol question, the #121–#126 backlog map, the S1–S5 deferred-spec
  register, and the residual register. Amends the proposal by addendum; the
  certified body stays byte-stable.
- [v1→v2 run-id coexistence spec](specs/v2-v1-to-v2-run-id-migration-spec.md)
  — the adopter-facing migration story: disjoint id spaces, no back-migration,
  no restamping; upgrading = install the store and start minting; verifiers
  assert coexistence, never equivalence.
- [**v2 continuation meta-orchestrator prompt**](handoffs/2026-07-02_v2-continuation-meta-orchestrator-prompt.md)
  — seats a fresh Meta-Orchestrator session post-Wave-1: required start state
  (stacked-PR merge order), the Move 0–6 sequence (Wave-2 launch → EH boards →
  S1–S3 + Wave 3 → S4/S5 + Wave 4 → post-spine), scope-lock, and the full
  strict/fallback/stop-only paths. Passes
  `scripts/check-meta-orchestrator-handoff.sh` (9/9).
- [Artifact Library proposal](artifact-library-proposal.md) — registers
  `V2-I95`, a non-gating adapter/user-surface slice for reusable artifact
  accelerators such as PR descriptions, review comments, issue intake, and
  changelog entries.
- [**Artifact Library**](artifact-library.md) — the implemented library index
  and usage contract for the non-gating artifact accelerators under
  `templates/artifacts/` (the `V2-I95` GitHub-boundary six), including the
  metadata contract and the load-bearing `lifecycle_effect: none` boundary.
- [Goal-Mode Integration proposal](goal-mode-integration-proposal.md) —
  registers `V2-I96`, a non-gating adapter/user-surface slice for generated
  goal cards that a human orchestrator can paste into Codex, Claude Code, AGY,
  or another goal-capable runtime without changing lifecycle evidence.
- [Goal Cards](goal-cards.md) — human-orchestrator usage notes for the
  `scripts/llm-dev goal-card` adapter and its non-evidence boundary.
- [Loop engineering control plane RFC](loop-engineering-control-plane-proposal.md) — the V2
  backlog RFC that frames the loop-control plane as an executable FSM runtime:
  guard registry, controller decisions, execution ledger, certification
  semantics, concurrency envelope, and replayable lifecycle evidence.
- [v2 implementation tracker](trackers/implementation.md) — slice table,
  dependency lanes, completed work, and concurrency guidance for implementing
  the v2 master proposal.
- [v2 execution plan](trackers/v2-execution-plan.md) — optimized parallel
  agent-team execution path: contract-freeze barrier, wave-by-wave team
  topology, batched strict-P3 boards, critical-path time model, and kickoff
  sequence.
- [Route planner proposal](route-planner-proposal.md) — route profiles,
  first-run setup, role capability matching, connector/model fallback, and
  automatic model capability assessment.
- [Route planner tracker](trackers/route-planner.md) — backlog items and
  acceptance criteria for the v2 route planner.

## Planning logs

- [Route profile setup planning](logs/2026-06-20_route-profile-setup-planning.md)
- [Model capability assessment planning](logs/2026-06-20_v2-model-capability-assessment-planning.md)

## Boundary

v2 planning does not change v1 dispatch, verifier, lifecycle, or strict-P3
behavior. v1 model-routing work remains anchored in
[`../model-routing-and-tooling-abstraction-proposal.md`](../model-routing-and-tooling-abstraction-proposal.md)
and [`../trackers/model-routing-and-tooling-abstraction.md`](../trackers/model-routing-and-tooling-abstraction.md).
