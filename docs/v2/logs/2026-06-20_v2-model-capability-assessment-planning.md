---
id: log_20260620_v2-model-capability-assessment-planning
type: log
status: active
event_type: decision
source: cli
branch: codex/neuralwatt-opencode-dogfood
created: 2026-06-20
---

# v2 model capability assessment planning

## Context

The user reported that OpenCode powered by Neuralwatt now exposes many model
lineages, including Qwen, GLM, Kimi, and likely future open-source models. This
changes the v2.0 route-planner problem: the framework should not only let
operators choose connectors and models, it should help assess model capability
and recommend which lifecycle roles each route is suited for.

## Decision

Add automatic model capability assessment to the v2.0 route-planner backlog.
The assessment should inventory available route/model candidates exposed through
connectors such as OpenCode/Neuralwatt, run role-shaped probes, and recommend
role/family/route tuples with confidence, evidence caps, and expiry metadata.

Capability assessment is advisory and does not promote a route to strict-P3.
Strict-P3 eligibility still depends on family/cardinality, route provenance,
redaction proof, trust-tier policy, and any future attestation mechanism.

## Rationale

Model diversification has been a recurring constraint for the framework. Broad
access to open-source model families can help, but only if the framework can
distinguish which models are good at which roles. A global "best model" ranking
is too blunt: adversarial review, alignment review, product review, verification,
and implementation each require different behaviors.

The capability harness belongs in v2.0 because it affects role assignment, route
selection, connector fallback, model policy, and the first-run setup profile.
Shipping it as a v1.x bridge would risk creating a temporary abstraction that
the v2 planner would replace.

## Consequences

Goal:

- Capture automatic model capability assessment as a first-class v2.0
  route-planner requirement.

Key Decisions:

- Moved model capability assessment planning into the dedicated v2 proposal at
  `docs/v2/route-planner-proposal.md`.
- Added tracker obligation `RPUX-2` to
  `docs/v2/trackers/route-planner.md`.
- Required role-shaped probes for verdict shape, instruction following,
  long-context alignment, code reasoning, adversarial sensitivity, product
  judgment, verification fit, and operational fit.
- Required recommendations to include confidence, evidence cap, expiry/cache
  metadata, and route tuple identity.
- Preserved the strict-P3 trust boundary: capability scores are not evidence
  and cannot promote self-asserted router routes.

Alternatives Considered:

- Manually assign roles based on model reputation. Rejected because OpenCode /
  Neuralwatt-style access changes frequently and reputation does not map cleanly
  onto framework roles.
- Rank all models globally. Rejected because models can be strong for one role
  and weak for another.
- Treat a strong benchmark score as strict-P3 eligibility. Rejected because
  capability and provenance are different gates.

Impacts:

- The v2 route planner should assess concrete route tuples, not only model ids.
- The first-run setup UX should be able to show recommended role assignments
  instead of asking the operator to guess.
- Capability probe caches must expire when model id, connector version,
  provider config, prompt suite version, or role rubric changes.

Testing:

- Documentation-only planning update; validation was `git diff --check`.
