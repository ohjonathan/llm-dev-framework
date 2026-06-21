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

Proposal: `docs/v2/route-planner-proposal.md`
Build decisions: `docs/v2/logs/2026-06-21_v2-build-decisions.md` (Gate 0 resolved 2026-06-21)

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
| RPUX-1 | Operator feedback 2026-06-20 | Define first-run setup questions for model families, connector choices, auto-vs-pinned model policy, failure choices, and role capability matching; decide whether the durable profile lives in `.llm-dev/routes.yaml`, a versioned `.llm-dev/config.yaml` extension, or both. | **decided 2026-06-21**: `.llm-dev/routes.yaml` (Option A); a `config.yaml` `routes_path:` pointer (Option C) is the conflict fallback only. Failure policy = `next-connector` + `halt-and-ask` first (D8); first-run display per D11. See build-decisions log. |
| RPUX-2 | Operator feedback 2026-06-21 | Add automatic model capability assessment for routes exposed through connectors such as OpenCode/Neuralwatt. Inventory available Qwen, GLM, Kimi, and future model lineages; run role-shaped probes; recommend lifecycle roles with confidence, evidence caps, and expiry metadata. Capability scores must not promote self-asserted router routes to strict-P3. | **scoped 2026-06-21**: v1 = 3-category objective suite (protocol conformance / operational reliability / task quality) keyed by route fingerprint (D9); fingerprint-change + TTL-backstop expiry, ceiling-tightens on expiry (D10). Records split: static descriptors manifest-adjacent, probed cache in `.llm-dev/` (D7). |
| RPUX-3 | Derived from RPUX-1/RPUX-2 | Define the route-resolution FSM and how it interfaces with, but remains separate from, the A/B/C/D/E lifecycle FSM. | **superseded 2026-06-21**: master proposal reshaped this into a deterministic route resolver + dispatch-attempt state machine + lifecycle state machine. VSM workflow definition owned by `llm-dev`, consumed by `ohjonathan/fsm` (D6). |
| RPUX-4 | Derived from RPUX-1/RPUX-2 | Define profile/cache secret hygiene: allowed secret references, forbidden raw values, endpoint-origin handling, and redaction validation. | open — applies to `.llm-dev/routes.yaml` (home decided, RPUX-1) and the probed capability cache; redaction + P14 validation still to be specified. |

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
