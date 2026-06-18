---
id: log_20260617_draft-policy-sovereign-fsm-governance-proposal
type: log
status: active
event_type: decision
source: codex
branch: main
created: 2026-06-17
concepts:
  - fsm
  - policy-sovereignty
  - adaptive-governance
---

# draft-policy-sovereign-fsm-governance-proposal

## Context
Jonathan asked for a detailed proposal capturing the ultimate
policy-sovereign stage for `llm-dev-framework` and the ultimate stage for the
standalone `fsm` repository. The proposal is intended for review by the llm
review board and by the `fsm` repo review path.

## Decision
Created `docs/proposals/policy-sovereign-fsm-governance-proposal.md` as one
umbrella proposal with repo-specific sub-proposals and roadmaps.

The proposal defines:

- T0-T4 adaptive governance tiers.
- Deterministic minimum-tier rules and downgrade discipline.
- Scope-drift escalation.
- A process-sovereignty vs evidence-sovereignty boundary.
- Evidence and closure contracts per tier.
- Policy versioning and explicit in-flight migrations.
- Replay and simulation harness requirements.
- A staged maturity ladder from advisory classifier to self-hosted governance
  kernel.
- `llm-dev-framework` ownership of governance policy, tier definitions,
  certification language, replay cases, and verifier refusal gates.
- `fsm` ownership of durable engine primitives, workflow instance state,
  event/action model, waits, retries, idempotency, audit logs, snapshots, and
  replay mechanics.

## Rationale
The framework is mature enough to begin FSM adoption because it now has stable
phase, mode-label, strict-P3, dispatch, verifier, D.6, fallback, redispatch,
self-receipting, and Ontos-memory surfaces that can be encoded as policy.

It is not mature enough to let an FSM redefine governance, evidence validity,
strict-P3 cardinality, or merge authority. Therefore the FSM should first be
sovereign over process selection and durable process state, while existing
verifiers remain sovereign over truth.

The first implementation slice should be advisory classification and replay,
not autonomous execution. This tests whether the tier policy is sound before
giving the FSM workflow power.

## Consequences
- Adds one new Ontos-tracked proposal document.
- Regenerated `Ontos_Context_Map.md`; document count is now 153.
- Existing framework behavior is unchanged.
- The next review should decide whether to split the umbrella proposal into
  repo-local Stage 1 specs.
- Any future change to tier-selection policy, FSM closure authority,
  strict-P3 semantics, or merge authority should route to T4 by default.

Verification performed:

- `ontos activate`: usable with warnings.
- `ontos map`: generated the context map with 153 documents and 217 warnings.
- `git diff --check`: no whitespace errors reported for tracked diffs.
