---
id: log_20260621_v2-build-decisions
type: log
status: active
event_type: decision
source: cli
branch: codex/v2-build-decisions
created: 2026-06-21
depends_on:
  - v2-master-proposal
  - v2-route-planner-tracker
---

# v2 build decisions (Gate 0 resolved)

## Context

The v2 master proposal (`docs/v2/v2-proposal.md`) merged via PR #96. The proposal
is deliberately proposal-altitude and defers a set of build decisions (its §15
open questions plus the route-planner tracker's RPUX items). The operator settled
those decisions on 2026-06-21. This log records them as the authoritative
execution scaffold for v2 so specs and slices can proceed.

## Decisions

### Strategic / sequencing

- **D1 — Point-fixes are bundled into v2, not shipped as standalone v1.x.**
  #86, #90, #91, #92, #94 are scoped inside the v2 effort rather than released as
  separate v1.x hardening. (See Consequences for the #86 risk note.)
- **D2 — Track A (multi-model MVP) ships first**, then Track B (durable-state
  core). Track A builds on the in-flight NeuralWatt/OpenCode substrate (PR #97);
  acceptance is SC-8.
- **D3 — PR #74 (policy-sovereign FSM governance) stays independent**, sequenced
  after the durable-state core lands. It is complementary (it governs FSM
  authority tiers; v2 supplies the state layer it consumes — see §6.1).
- **D4 — #66 signed dispatch provenance stays deferred** (design-only; no crypto;
  Section P9 verbatim) until a CI dispatch pipeline exists. Maintainer-gated.

### Architecture / ownership

- **D5 — The run-state/event store is SQLite** (atomicity, compare-and-swap,
  monotonic ordering). Mutable YAML is inadequate as the authoritative store.
- **D6 — The VSM workflow definition is owned by `llm-dev`** (the semantics
  column) and merely CONSUMED by the `ohjonathan/fsm` engine. The layering fence
  holds.
- **D7 — Capability records split by mutability:** static capability
  *descriptors* live as a manifest-adjacent schema (repo-reviewed, so onboarding a
  connector is a reviewable repo change); the *probed* capability cache lives as
  `.llm-dev/` operator-state (local, expirable).
- **RPUX-1 — The route profile lives in `.llm-dev/routes.yaml` (Option A).** A
  versioned `config.yaml` pointer key (`routes_path:`, Option C) is the fallback
  only if a conflict forces it. Rationale: preserves config.yaml's flat
  bootstrap-time parser, keeps bootstrap vs route-policy lifecycles independent,
  isolates the redaction/P14 surface, and avoids the #93-style bump-leak class.
  `routes.yaml` holds defaults/policy only — never secrets, never the per-run
  `route_resolution` records (those are immutable run records in the store).

### Design defaults

- **D8 — Failure policies first:** `next-connector` and `halt-and-ask` ship first;
  same-family fallback-model and explicit one-off override are deferred. Any
  *certifying* fallback crossing a family/provider/trust boundary requires
  operator approval + a board-plan revision (not just a log entry).
- **D9 — Capability probes:** the first version is the 3-category objective suite
  (protocol conformance / operational reliability / task quality), keyed by a full
  route fingerprint. Per-role recommendations derive from those; the 8 subjective
  dimensions are a later target.
- **D10 — Capability expiry:** fingerprint-change invalidation is primary, with a
  TTL backstop. On expiry, the resolved route's execution-evidence-class ceiling
  tightens to a conservative default rather than the route becoming unselectable.
- **D11 — First-run display:** show confidence + execution-evidence-class ceiling
  + an explicit "advisory, not strict-P3-eligible" label. A capability score is
  never rendered as eligibility.

### Already resolved in the proposal

- Coverage binds to the reviewed **tree** / governed-path diff, not commit-SHA
  equality (§15 Q7 / SC-3).

## Build sequence

1. **Track A — multi-model MVP** (`route_plan` + per-dispatch immutable
   `route_resolution`; NeuralWatt via OpenCode; dynamic `/v1/models`;
   advisory-only; read-only sandbox). Acceptance: SC-8. Builds on PR #97.
2. **Track B — durable-state core** (`run_event_log` + `evidence_receipts` on
   SQLite; closes #86 coverage, #88, #89, #93). FSM prerequisite.
3. **Point-fixes** (#90, #91, #92, #94) folded into the v2 effort alongside the
   tracks above.
4. **PR #74 governance** sequenced after the durable-state core.
5. **#66 signing** deferred until a CI dispatch pipeline exists.

## Consequences

- **#86 risk (from D1):** bundling #86 into v2 (it lands with Track B) leaves the
  HIGH-severity strict-P3 false-assurance gap open until Track B ships — and Track
  A goes first. Flagged deliberately. If the exposure window becomes a concern,
  fast-track #86 alone (it needs no v2 machinery) ahead of Track B.
- D7 makes "onboard an open model" a two-part action: a repo PR for the static
  descriptor, plus a local operator-state probe/cache entry.
- D6 keeps the eventual FSM adoption a configuration step, not a rewrite, and
  preserves the anti-merge firewall.

## Next steps

- Stand up a v2 implementation tracker capturing the master proposal's full scope
  (run state, two ledgers, coverage binding, capability layers, execution-risk),
  not just the route-planner RPUX items.
- Scope the **Track A first slice**: a spec + deliverable manifest for the
  multi-model MVP, run through the A/B/C/D/E lifecycle with strict-P3 review.

## Testing

- Documentation/decision record only; validation is `git diff --check`.
