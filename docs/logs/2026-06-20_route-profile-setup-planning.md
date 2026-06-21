---
id: log_20260620_route-profile-setup-planning
type: log
status: active
event_type: decision
source: cli
branch: main
created: 2026-06-20
---

# route profile setup planning

## Context

The model-routing and tooling abstraction work already separates
`family`, `serving_provider`, `execution_cli`, `wire_protocol`, and
`evidence_trust_tier`, but it did not yet give adopters a durable setup-time
place to choose model families, connector substrates, model-resolution policy,
or failure behavior.

User feedback on 2026-06-20 requested first-install choices for:

- connector/tooling substrate selection, such as Claude Code, AGY, Codex, and
  OpenCode;
- model/family selection, followed by connector choices for each model/family;
- auto-best model resolution versus fixed model versions; and
- explicit operator choice when model or connector failure occurs.

## Decision

Add first-run route-profile UX to the model-routing proposal, then defer the
runtime profile/setup work out of the v1.x slice sequence and into v2.0 route
planner scope.

The route profile is adopter/operator-owned configuration, not evidence. It may
select approved routes, connector order, model resolution policy, and failure
policy, but receipts still have to prove actual execution metadata and effective
trust tier. Operator-owned model pins must be distinguishable from AI-authored
cross-family literal model pins so P14 remains intact.

The earlier S2.5 framing was superseded by user direction: this feature is large
enough to affect connector/model layers and per-role model choice, so it should
be handled as v2.0 planning work rather than as a small v1.x bridge slice.

## Rationale

Broad connector support without setup-time route profiles would push policy
into hand-authored dispatch intents or manifests. That would obscure user
intent, make failure behavior implicit, and risk reopening the stale-model
failure class that P14 exists to prevent.

The route-profile work belongs beside FSM implementation, but as an adopter
setup / route-resolution FSM before Phase 0 rather than inside the A/B/C/D/E
lifecycle phase FSM. Because role capability matching and connector/model
fallback policy are part of the same problem, splitting off a small S2.5 runtime
slice would likely create a temporary abstraction the v2.0 planner would have to
replace.

## Consequences

Goal:

- Capture the user's connector/model setup idea in the current model-routing
  roadmap while explicitly deferring runtime route-profile behavior to v2.0.

Key Decisions:

- Added proposal section `5.1 V2.0 Route Planner And First-Run UX`.
- Removed the S2.5 runtime-slice framing from the tracker and deferred RPUX-1
  to a future v2.0 route planner.
- Defined route profiles as configuration and operator UX, not strict-P3
  evidence.
- Identified non-interactive installer compatibility as a v2.0 requirement for
  CI, fixtures, and one-prompt installs.
- Required raw secrets to stay out of framework-managed route profiles.

Alternatives Considered:

- Implement installer prompts immediately. Deferred because current
  `.llm-dev/config.yaml` is intentionally flat/bootstrap-only, and runtime
  dispatcher/verifier consumption requires a scoped slice plus review gate.
- Keep S2.5 as a v1.x bridge slice. Rejected after user feedback because route
  profiles affect model choice per role, connector fallback, and failure policy
  deeply enough to warrant v2.0 treatment.
- Put choices directly into deliverable manifests. Rejected for now because
  model/connector preferences are repo/operator policy and should not be
  duplicated per deliverable unless intentionally overridden.
- Treat this as part of the lifecycle FSM. Reframed as setup and route resolver
  state before Phase 0 so lifecycle evidence remains receipt-driven.

Impacts:

- S3 OpenCode advisory substrate remains the next v1.x slice after S2 Redaction
  merges, but must stay narrow and avoid becoming the hidden route-profile
  implementation.
- Future installer/profile work must preserve P14 by rejecting AI-authored
  cross-family model downgrades while allowing human/operator-owned connector
  defaults or pins.
- Future profile schema should decide between `.llm-dev/routes.yaml`, a
  versioned `.llm-dev/config.yaml` extension, or both.
- A future v2.0 planning track should collect the user's broader feedback from
  other sessions before committing to a route-profile schema.

Testing:

- Ran `git diff --check` successfully.
