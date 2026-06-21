---
id: v2-home
type: reference
status: active
depends_on:
  - v2-route-planner-proposal
  - v2-route-planner-tracker
---

# llm-dev-framework v2 Home

This directory is the dedicated home for v2 proposals, trackers, and planning
logs.

## Active v2 planning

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
