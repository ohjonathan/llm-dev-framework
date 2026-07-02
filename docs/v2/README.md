---
id: v2-home
type: reference
status: active
depends_on:
  - v2-master-proposal
  - v2-artifact-library-proposal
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
- [Artifact Library proposal](artifact-library-proposal.md) — registers
  `V2-I95`, a non-gating adapter/user-surface slice for reusable artifact
  accelerators such as PR descriptions, review comments, issue intake, and
  changelog entries.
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
