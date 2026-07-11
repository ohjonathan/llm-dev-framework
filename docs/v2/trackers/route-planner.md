---
id: v2-route-planner-tracker
deliverable_id: v2-route-planner
type: tracker
status: active
date: 2026-06-21
depends_on:
  - v2-route-planner-proposal
  - model-routing-and-tooling-abstraction-tracker
---

# v2 Route Planner Tracker

Updated: 2026-07-11

Proposal: `docs/v2/route-planner-proposal.md`

This tracker owns the v2 route-profile, role capability matching, connector
fallback, and model capability assessment backlog. It is intentionally separate
from the v1 model-routing tracker.

## Invariants

- Route profiles are operator configuration, not evidence.
- Capability assessments are advisory recommendations, not evidence.
- `family` remains the lineage/cardinality axis.
- `serving_provider`, `execution_cli`, and `wire_protocol` do not add strict-P3
  cardinality.
- `evidence_trust_tier` is verifier-derived or clamped.
- Self-asserted router routes remain non-strict unless a future strict-P3
  promotion slice approves a named attestation mechanism.
- P14 remains intact: AI-authored cross-family model pins are rejected.

## Backlog

| ID | Source | Required follow-up | Status |
| --- | --- | --- | --- |
| RPUX-1a | Operator feedback 2026-06-20 | Define `.llm-dev/routes.yaml` as the repo-level, operator-owned route-profile contract; validate route tuple shape, model policy, failure policy, credential refs, endpoint-origin handling, execution-risk separation, and role/phase route preferences. | complete |
| RPUX-1b | Operator feedback 2026-06-20 | Define first-run setup questions and non-interactive installer inputs for model families, connector choices, auto-vs-pinned model policy, failure choices, and role capability matching that populate `.llm-dev/routes.yaml`. | complete — PR #118 `e2e57e05` |
| RPUX-2 | Operator feedback 2026-06-21 | Add automatic model capability assessment for routes exposed through connectors such as OpenCode/Neuralwatt. Inventory available Qwen, GLM, Kimi, and future model lineages; run role-shaped probes; recommend lifecycle roles with confidence, evidence caps, and expiry metadata. Capability scores must not promote self-asserted router routes to strict-P3. Issue #201 adds an advisory-only three-angle falsifier benchmark and family-diverse post-board routing recommendation. | complete — harness #113; cache PR #144 `bff842f7`; resolver consumption PR #161 `0b26c464`; benchmark PR #216 `5841ea00`. PR #216's D.6-withheld verifier residual is tracked under V2-I127, not as open planner implementation. |
| RPUX-2a | Operator feedback 2026-06-25 | Define the long-context orchestrator bakeoff and operator route-control surface for constraints such as provider down, quota exhausted, cost pressure, role-specific speed preference, and "show safe alternatives." See `docs/v2/trackers/rpux-2-orchestrator-bakeoff-and-route-control.md`. | proposed |
| RPUX-3 | Derived from RPUX-1/RPUX-2 | Define the route-resolution FSM and how it interfaces with, but remains separate from, the A/B/C/D/E lifecycle FSM. | complete — PR #161 `0b26c464` |
| RPUX-4 | Derived from RPUX-1/RPUX-2 | Define profile/cache secret hygiene beyond RPUX-1a: route profiles now reject raw secrets and secret-bearing endpoint origins; future capability caches and run-state snapshots still need their own hygiene contracts. | complete — profile hygiene PR #118 `e2e57e05`; cache/run-state hygiene PR #145 `32dd94eb` |

## Acceptance Themes

- **Setup compatibility:** first-run prompts have non-interactive equivalents,
  and fixture installs remain deterministic.
- **Role matching:** recommendations are per role and route tuple, not global
  model rankings.
- **Capability probes:** probe suites mirror framework roles and produce
  bounded, cacheable outputs.
- **Trust boundary:** capability recommendations cannot promote trust tier,
  evidence cap, or strict-P3 eligibility.
- **Failure policy:** connector/model fallback behavior is explicit and
  operator-owned.
- **Cache expiry:** capability profiles expire when model id, connector version,
  provider config, prompt suite version, or role rubric changes.

## Stop Conditions

Stop v2 planner implementation and return to proposal/review if any of the
following happens:

- A route profile stores raw secrets or secret-bearing endpoints.
- A capability score is treated as strict-P3 evidence.
- A connector or serving provider is represented as a model family.
- The route planner can silently pin or downgrade another provider's model in
  violation of P14.
- Historical receipts would need restamping to pass.
- Route-profile state becomes a substitute for dispatch receipt provenance.
