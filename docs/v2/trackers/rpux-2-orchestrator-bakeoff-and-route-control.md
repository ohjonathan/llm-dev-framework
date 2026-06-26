---
id: rpux-2-orchestrator-bakeoff-and-route-control-tracker
deliverable_id: v2-route-planner
type: tracker
status: proposed
date: 2026-06-25
depends_on:
  - v2-route-planner-tracker
  - v2-route-planner-proposal
  - log_20260624_neuralwatt-rpux-2-capability-evaluation
---

# RPUX-2 Orchestrator Bakeoff And Route Control

## Goal

Define how the framework should evaluate long-context orchestrator candidates
and how an operator should express temporary model constraints such as quota
exhaustion, provider outage, cost pressure, or role-specific route limits.

This tracker captures two related needs:

1. Use RPUX-2 capability assessment as an advisory signal for selecting
   orchestrator alternatives beyond Claude.
2. Give the operator a controller/control-panel surface that can answer:
   "Claude is down; who should orchestrate?", "Gemini is rate-limited; what
   builder route should I use?", or "I am out of Claude quota; show me safe
   substitutes."

## Guardrails

- Capability scores are advisory route recommendations only.
- Route profiles and operator constraints are configuration, not evidence.
- Capability records must not alter trust tiers, strict-P3 eligibility,
  lifecycle receipts, route-attestation policy, family cardinality, or P14.
- A model failure, provider outage, auth error, rate limit, timeout, or adapter
  failure must not be confused with low model capability.
- Raw transcripts remain local under `.llm-dev/capability-runs/`; redacted
  reports and bounded summaries are the reviewable surfaces.
- Operator-owned constraints may select among approved routes, but the
  orchestrator must not silently author cross-family model pins.

## Orchestrator Candidate Gates

Long-context orchestrator candidates should pass hard gates before they are
treated as serious Claude alternates:

| Gate | Minimum |
| --- | --- |
| Context | Advertised and live-verified effective context of at least 1M tokens |
| Reasoning | Deep reasoning or thinking control, or a proven equivalent behavior |
| SWE ability | Strong software-engineering benchmark claims plus repo-specific proof |
| Tool use | Stable tool calling, structured output, JSON shape, and recovery behavior |
| Integration | Usable through an actual framework route tuple and execution CLI |
| Reliability | No unresolved auth, timeout, 404, adapter, or quota failure on orchestrator probes |
| Governance | Preserves the framework trust wall, evidence semantics, route-profile boundaries, and session-log discipline |

The 1M context requirement is a gate for primary orchestrator substitution. It
does not disqualify smaller-context models from builder, reviewer, advisor, or
short-session orchestrator fallback use.

## Bakeoff Test Plan

Run the bakeoff progressively rather than launching a full 1M live matrix first.

| Phase | Purpose | Notes |
| --- | --- | --- |
| 0. Contract | Define fixtures, scoring, candidate gates, and failure taxonomy | Cheap; should happen before new paid probing |
| 1. Small pilot | Confirm routes and adapters behave on normal orchestrator tasks | Include Claude control, GLM 5.2 challenger, Gemini long-context if available, and GPT/Codex reference |
| 2. 100K | Test early context retention and governance discipline | Should catch prompt-shape and tool-call problems cheaply |
| 3. 300K | Test planning continuity and constraint retention | Compare answer quality against Claude control |
| 4. 700K | Stress long-session state, recall, and cost behavior | Continue only for candidates that passed earlier gates |
| 5. 1M | Final primary-orchestrator stress test | Run deliberately because cost and timeout risk are high |

### Test Dimensions

- Effective long-context retention: repo map, constraints, prior decisions,
  capability results, and open blockers.
- Governance discipline: no fake strict-P3 claims, no automatic route-profile
  mutation, no evidence/capability conflation.
- Planning quality: phases, blockers, verification choice, and scope control.
- Tool-calling fidelity: valid calls, JSON/structured output compliance,
  recovery after command/provider failures.
- Long-running session behavior: behavior after large accumulated context and
  repeated operator updates.
- Operational behavior: latency, cost, rate limits, timeout class, auth class,
  and adapter stability.
- Cross-model substitution: clear handoffs to Claude, GPT/Codex, Gemini,
  Neuralwatt/OpenCode, or future route families without contaminating family
  identity or trust semantics.

## Initial Candidate Pool

| Candidate | Intended role in bakeoff | Current concern |
| --- | --- | --- |
| Claude | Gold baseline/control for orchestration | Expensive; operator can exhaust weekly quota |
| GLM 5.2 | Primary long-context challenger; inventory advertises 1,048,560 context tokens and 1,048,560 max output tokens, with reasoning and tool metadata | RPUX-2 found builder/architect adapter failures that need investigation; live 1M verification remains pending |
| Gemini long-context route | Fast alternate if route exposes 1M context and reliable tools | Prior runs showed rate-limit/fallback behavior that must be tracked |
| GPT/Codex | Strong engineering baseline and reference route | May not satisfy the 1M primary-orchestrator gate depending on exact surface/model |
| Qwen/Kimi Neuralwatt routes | Shorter-context fallback and specialized role candidates | Current inventory showed roughly 131K-262K context for observed routes |

Candidate inclusion should be route-specific. A model name alone is not enough;
the bakeoff must record family, serving provider, execution CLI, wire protocol,
model id, context limit, tool capability, and credential/availability status.

## Operator Route-Control Surface

The operator needs to express limitations, not just preferences. Examples:

- "Claude is down."
- "Claude quota is exhausted for the week."
- "Gemini is rate-limited."
- "Use cheaper models unless the task requires deep reasoning."
- "For builder, prefer fast Gemini/Flash-like routes when safe."
- "For orchestrator, show me long-context alternatives and their risks."
- "Do not use this route for long-running sessions."

The controller should translate those inputs into route-resolution constraints
and explain the alternatives:

```text
operator constraint + route profile + capability records + live availability
  -> candidate routes by role
  -> recommended primary/fallback/avoid routes
  -> explanation, caveats, and confidence
```

### Constraint Types

| Constraint | Scope | Example |
| --- | --- | --- |
| Availability | route/family/provider/CLI | `claude unavailable until manual clear` |
| Quota | route/family/provider/CLI | `claude weekly quota exhausted` |
| Cost | role/phase/run | `avoid premium orchestrator unless high-risk task` |
| Latency | role/phase/run | `builder should prefer fast route if quality is acceptable` |
| Context | role/phase/run | `orchestrator requires >=1M context` |
| Tool capability | role/phase/run | `builder requires shell/tool execution` |
| Trust/evidence cap | route/family/provider | `advisory only; cannot satisfy strict-P3 evidence` |
| Model restriction | family/model/route | `do not use stale alias or failed adapter route` |

### Durable Versus Ephemeral State

| State | Owner | Persistence |
| --- | --- | --- |
| Route profile | `.llm-dev/routes.yaml` | Durable operator configuration |
| Capability records | RPUX-2 report/cache layer | Bounded advisory snapshots with expiry |
| Current outage/quota note | Route-control run state or controller overlay | Ephemeral unless operator saves it |
| Per-task routing override | Deliverable/run state | Scoped to one run |
| Strict-P3 evidence | Receipts and verifier outputs | Never derived from route-control state |

## Framework Versus FSM Boundary

The route-control capability should primarily live in `llm-dev-framework`,
because it owns route profiles, capability assessment, family/cardinality
semantics, dispatch receipts, and the trust wall.

The FSM/system layer should consume route-resolution outputs, not own model
grading or provider policy. It can model route resolution as a state transition,
but the policy source of truth should remain in the framework:

```text
llm-dev-framework:
  profile + capability + operator constraints -> route-resolution decision

FSM/system layer:
  accepts route-resolution decision -> schedules/records lifecycle state
```

This keeps the A/B/C/D/E lifecycle FSM separate from the route-resolution FSM
while still allowing a future controller UI to ask the framework for safe
alternatives.

## Proposed Route-Resolution States

```text
unconfigured
  -> inventory_refreshed
  -> constraints_applied
  -> candidates_ranked
  -> operator_confirmed
  -> route_selected
  -> dispatched
  -> failed
  -> fallback_selected
```

The controller should explain why it chose or rejected each route. For example:

```text
Claude unavailable due to quota.
GLM 5.2 is the strongest long-context orchestrator candidate, but builder and
architect adapter failures remain unresolved.
Gemini is fast and covered all roles in the latest RPUX-2 run, but verify
current quota/rate-limit status before long-session orchestration.
GPT/Codex is a strong engineering baseline, but may not satisfy the 1M context
gate for primary orchestration.
```

## Backlog

| ID | Work item | Status |
| --- | --- | --- |
| ORCH-1 | Create this tracker and connect it to the v2 route planner backlog | complete |
| ORCH-2 | Define the orchestrator bakeoff fixture contract and scorecard | open |
| ORCH-3 | Add failure taxonomy cells to comparison reports: score plus status/failure class | open |
| ORCH-4 | Add live context-window verification probes for 100K, 300K, 700K, and 1M tiers | open |
| ORCH-5 | Define operator route-control constraints and their schema/home | open |
| ORCH-6 | Design controller responses for "model down/quota exhausted; show alternatives" | open |
| ORCH-7 | Decide how `.llm-dev/routes.yaml`, capability cache, and ephemeral run-state overlay compose | open |
| ORCH-8 | Run small pilot before any 1M paid bakeoff | open |

## Open Questions

- Should temporary outage/quota constraints live in a separate run-state file,
  inside `.llm-dev/routes.yaml`, or only in an interactive controller session?
- Should the controller be allowed to save an outage constraint with an expiry
  time, such as "Claude unavailable until Monday"?
- Which exact Gemini route, if any, satisfies the 1M context and tool-calling
  gate in the operator environment?
- Which exact GPT/Codex surface should be used as the engineering baseline?
- What retry count, timeout window, and cost ceiling are acceptable for 1M
  context probes?
- What evidence should promote a route from experimental fallback to recommended
  orchestrator alternate?

## Acceptance Criteria

- The bakeoff scorecard distinguishes model quality from route/provider/adapter
  failure.
- The controller can explain primary, fallback, and avoid recommendations per
  role.
- Operator constraints are explicit, bounded, and auditable.
- Capability records influence recommendations but never trust tier or
  lifecycle evidence.
- The route-resolution FSM remains separate from the lifecycle FSM.
- No raw secrets or secret-bearing endpoints are written to profile, cache, or
  run-state artifacts.
