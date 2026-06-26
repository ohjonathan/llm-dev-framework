---
id: v2-route-planner-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-v2
status: proposed
date: 2026-06-21
target_release: v2.0.0
depends_on:
  - model-routing-and-tooling-abstraction-proposal
  - model-routing-and-tooling-abstraction-tracker
  - runtime-overlay-architecture
  - v1.9.2-model-family-restrictions-spec
canonical_sources:
  - docs/model-routing-and-tooling-abstraction-proposal.md
  - docs/trackers/model-routing-and-tooling-abstraction.md
  - docs/v2/trackers/route-planner.md
---

# v2 Route Planner Proposal

## Purpose

Define the v2 route planner: the layer that turns available model families,
serving providers, connectors, model ids, role needs, trust policy, and operator
preferences into recommended dispatch routes.

This proposal gathers the v2 route-profile and model-capability backlog that
was previously tracked inside the v1 model-routing proposal. v1 implementation
continues to use direct dispatch-intent routing for OpenCode/Neuralwatt work.

## Recommendation

v2 should introduce a route planner with this responsibility boundary:

```text
role need -> candidate family -> serving provider -> execution CLI
          -> model policy -> fallback policy -> trust/evidence cap
```

Roles choose the kind of work required. Route profiles choose how a family is
executed. Receipts prove what actually happened.

The planner must preserve these invariants:

- `family` remains the strict-P3 lineage/cardinality axis.
- `serving_provider` remains data/compliance metadata.
- `execution_cli` remains executable provenance.
- `wire_protocol` remains transport metadata.
- `evidence_trust_tier` remains verifier-derived or clamped.
- Route profiles and capability scores are not evidence.
- Capability assessment cannot promote a self-asserted router route to
  strict-P3.

## First-Run Route Profile UX

The installer or first-run setup surface should collect an adopter-owned route
profile before the first deliverable is scaffolded, after v2 has a route
planner that can account for role capability needs. The profile is distinct
from a deliverable manifest: it records local operator policy and connector
availability, while manifests continue to describe deliverable-specific phase
assignments and evidence requirements.

The setup flow should ask:

1. Which model families/lineages should this repo enable for authoring and
   review, such as Claude, Gemini, GPT/Codex, Qwen, GLM, Kimi, or future
   families?
2. For each enabled family, which execution CLIs/connectors are allowed, such
   as `claude`, `agy`, `codex`, `gemini`, `opencode`, or
   `claude-code-router`, and what is their preferred order?
3. For each connector route, what serving provider and wire protocol are
   expected, and is the route first-party native, advisory/router-mediated, or
   future attested third-party?
4. For each family or route, should model selection use the current P14
   `auto` rule, or should a human/operator-owned profile pin a model id?
5. On failure, should the wrapper halt and ask, try the next approved connector,
   try a same-family fallback model, or require an explicit one-off override?

`auto` remains the default and strictest path. A pinned model policy may be
supported only as adopter/operator configuration, not as an AI-authored
cross-family handoff shortcut. The verifier must preserve P14 by distinguishing
operator-owned model policy from orchestrator-authored literal model pins and
by rejecting any profile mutation that would let the active orchestrator
silently downgrade another provider.

The durable profile lives in `.llm-dev/routes.yaml`. RPUX-1a defines that file
as a schema-versioned, repo-level route profile: operator-owned defaults and
policy that can be supplied non-interactively by CI, fixtures, or installers.
The current flat `.llm-dev/config.yaml` remains bootstrap-only and is not the
route-profile contract.

Installer prompting must preserve deterministic, non-interactive installs: CI,
fixtures, and one-prompt installs should be able to choose defaults or pass an
explicit profile file without a TTY prompt.

Route profiles may reference secret names, but must not store raw API keys,
bearer tokens, or secret-bearing endpoints. Secrets should remain in provider
CLIs, environment managers, or secret stores.

### RPUX-1a Route Profile Contract

RPUX-1a adds the first route-profile contract only. It does not implement the
route resolver, run-state snapshotting, capability assessment, runtime
scheduling, or strict-P3 promotion.

The `.llm-dev/routes.yaml` contract is validated by
`manifest/route-profile.schema.yaml` and `scripts/verify-route-profile.sh`.
It records:

- profile metadata (`schema_version`, `profile_id`, operator owner, update
  timestamp);
- enabled model families/lineages;
- route tuples (`family`, `serving_provider`, `execution_cli`,
  `wire_protocol`);
- model policy (`auto` by default, operator-owned pins only);
- credential references, endpoint-origin audit metadata, failure policy, and
  execution-risk policy; and
- ordered family and role/phase route preferences.

The contract preserves the v1/v2 trust wall:

- Route profiles are operator configuration, not evidence, and do not replace
  dispatch receipts.
- Route profiles are snapshotted by future run-state work, but this slice does
  not implement snapshotting.
- Capability assessment: the **advisory harness shipped** (RPUX-2 / V2-RP-2,
  `scripts/model-capability-assess.py`, PR #113); durable cache + route-resolver
  consumption + W0-L3 record conformance remain open (Wave-1 T7′ / Wave-2). Capability
  scores still **cannot** promote strict-P3 eligibility.
- `family` remains the only lineage/cardinality axis; connectors and serving
  providers such as OpenCode, Neuralwatt, Claude Code Router, AGY, and Z.ai are
  not families.
- `evidence_trust_tier` remains verifier-derived or clamped and is not an
  author-trusted route-profile field.
- P14 remains intact: operator-owned model pins are distinguishable from
  AI/orchestrator-authored literal pins, and AI-authored cross-family pins are
  rejected.
- No raw secrets or secret-bearing endpoints are permitted; route profiles may
  reference env var names or secret-store refs only.

## Route-Resolution FSM

The route planner belongs beside FSM work, but not inside the A/B/C/D/E
lifecycle phase FSM. Treat it as an adopter setup and route-resolution FSM that
precedes Phase 0 and feeds dispatch:

```text
unconfigured -> probed -> selected -> dispatched -> failed
             -> operator-decision -> redispatched
```

Lifecycle phases consume selected route evidence; they do not own setup
questions.

## Model Capability Assessment

The route planner should include a model capability assessment harness. Its job
is to reduce guesswork when an adopter has access to many lineages and model ids
through one or more connectors. The harness should evaluate concrete route
tuples, not abstract model names:

```yaml
family: qwen
serving_provider: neuralwatt
execution_cli: opencode
model_id: Qwen/Qwen3-Coder-480B-A35B-Instruct
wire_protocol: openai-compatible
```

The output should be a role recommendation profile, not lifecycle evidence:

```yaml
recommended_roles:
  - role: adversarial
    confidence: medium
    evidence_cap: advisory
    rationale: strong bug-finding probe; weak verdict-shape stability
  - role: verifier
    confidence: low
    evidence_cap: none
    rationale: no tool execution path through this route
```

Minimum capability dimensions:

- **Verdict-shape reliability:** frontmatter, H1, `## Verdict`, concise
  blocker tables, and no prompt echo.
- **Instruction following:** obeys role prompt boundaries, evidence labels, and
  forbidden action constraints.
- **Long-context alignment:** can read framework docs, preserve invariants, and
  cite concrete sections.
- **Code reasoning:** can inspect diffs, find implementation defects, and
  propose scoped fixes.
- **Adversarial sensitivity:** catches category errors, forgery paths,
  bypasses, and hidden assumptions.
- **Product judgment:** evaluates user-facing impact and workflow fit.
- **Verification fit:** can reason over tests, commands, logs, and failure
  classes; tool execution remains a connector capability, not just a model
  score.
- **Operational fit:** latency, cost, quota, context window, rate-limit
  behavior, output stability, and provider failure modes.

The assessment should use role-shaped probes that mirror framework work:
spec-author, peer, alignment, adversarial, product, verifier,
meta-consolidator, and fix-author. A model can score well for one role and
poorly for another. The planner should therefore recommend role/family/route
tuples instead of ranking models globally.

Capability assessment must preserve the strict-P3 trust boundary. A high score
from a Qwen, GLM, or Kimi route can recommend advisory or dogfood use, and it
can inform human selection, but it does not make a self-asserted OpenAI-
compatible route strict-P3 eligible. Eligibility still comes from the
`family`/`serving_provider`/`execution_cli` route evidence, redaction proof,
trust-tier policy, and any future attestation mechanism.

The assessment should be reproducible and cacheable. Store probe version,
prompt hashes, model id, route tuple, timestamp, raw/artifact hashes, failure
classes, and confidence. Re-run when the connector version, model id, provider
config, prompt suite version, or role rubric changes. Do not store raw secrets
or secret-bearing endpoints in the assessment cache.

## Non-Goals

- Do not implement v2 runtime behavior in v1.x.
- Do not make connector names such as OpenCode, Neuralwatt, or Claude Code
  Router into model families.
- Do not make capability benchmark scores strict-P3 evidence.
- Do not make route profiles a substitute for dispatch receipts.
- Do not allow AI-authored cross-family model pins to bypass P14.
- Do not store raw secrets in route profiles or capability caches.

## Review Questions

1. Which first-run setup prompts and non-interactive installer flags should
   populate `.llm-dev/routes.yaml` after the RPUX-1a contract?
2. Which failure policies should be supported first: halt-and-ask,
   next-connector, same-family fallback model, or explicit one-off override?
3. Which role-shaped probes are required before the planner can recommend a
   model for peer, alignment, adversarial, product, verifier, or authoring
   roles?
4. How should capability profiles expire when provider-hosted open-source model
   ids, connector behavior, or route configs change?
5. How should first-run setup display recommendations without over-claiming
   strict-P3 eligibility?
