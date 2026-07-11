---
id: log_20260703_research-claude-code-ultracode-for-llm-dev-framewo
type: log
status: active
event_type: exploration
source: codex
branch: main
created: 2026-07-03
---

# Research Claude Code Ultracode for llm-dev-framework

## Objective

Research Claude Code Ultracode / Dynamic Workflows and identify which product
and framework patterns should be applied to llm-dev-framework.

## Goal

Produce a source-grounded brief, not an implementation slice. Preserve the
existing framework evidence/trust boundary while identifying useful V2-facing
operator controls and workflow ergonomics.

## Findings

- Anthropic documents Ultracode as a Claude Code setting, not a model effort
  level: it sends `xhigh` to the model and also lets Claude automatically
  orchestrate Dynamic Workflows for substantive tasks. It is session-scoped.
- Dynamic Workflows let Claude write JavaScript workflow harnesses that spawn
  and coordinate subagents, check results, and return one synthesized answer.
- Public community signal is split: users like the leverage for large audits,
  migrations, research, and verification, but complain about cost, token burn,
  runaway loops, process/memory pressure, activation confusion, and lack of
  live control over long runs.
- llm-dev-framework already anticipated the core safety boundary in
  `docs/specs/v1.12.0-dynamic-workflow-substrate-spec.md`: Claude workflow
  output is `evidence_role: none`; subagents do not add strict-P3 cardinality;
  only normal dispatch receipts can count as evidence.
- The fresh Ultracode delta is product/control-plane shape: workflow
  eligibility, approval, budgets, concurrency ceilings, watchdog/kill behavior,
  saved/reusable workflow scripts, operator visibility, and reusable workflow
  accelerators should be explicit surfaces.

## Key Decisions

- Recommend evolving the existing dynamic-workflow substrate spec rather than
  creating a competing orchestration doctrine.
- Keep workflow output out of strict-P3 evidence. Any Mode C workflow must drive
  `dispatch-family-review.sh` and rely on normal receipts.
- Map new Ultracode-inspired controls into V2 LCP / route-planner / execution
  risk work rather than treating them as a standalone "ultracode clone."

## Alternatives Considered

- Adopt Ultracode-like behavior as an always-on framework mode. Rejected for
  now: it conflicts with the framework's explicit lifecycle state, evidence
  boundary, and cost/risk discipline.
- Treat Claude subagents as review diversity. Rejected: multiple Claude
  subagents remain one Claude-family substrate and do not satisfy strict-P3.
- Build saved workflows first. Deferred: refusal/verifier gates and metadata
  should land before convenience workflows.

## Conclusions

- The framework should apply Ultracode as a controlled orchestration overlay:
  useful for non-gating discovery, advisory stress sweeps, large implementation
  support, and wrapper-driven dispatch matrices.
- The highest-leverage near-term update is to register a V2 "workflow control
  envelope" covering trigger policy, budget, concurrency, timeout/watchdog,
  approval, allowed paths, execution risk, and observability.
- Reusable workflow scripts fit naturally with the Artifact Library pattern as
  non-gating accelerators, provided each carries `lifecycle_effect: none`.
- The repo's existing v2 state, route-control, execution-risk, and LCP work
  already contains most of the correct hooks; the missing part is tying them
  together around workflow runs as an operator-facing product surface.

## Impacts

- Adds a clean path to adopt Claude Code workflow leverage without weakening
  strict-P3.
- Gives operators explicit cost and safety controls before enabling large
  parallel runs.
- Creates future work items for workflow telemetry and saved workflow
  accelerators without requiring immediate runtime implementation.

## Testing

- Ran `ontos activate` and read the generated context map.
- Read relevant local docs: v2 proposal, implementation tracker, dynamic
  workflow substrate draft, route-planner proposal, LCP proposal, Artifact
  Library proposal, execution-risk spec, and orchestrator runbook.
- Consulted current public sources including official Claude Code docs/blog,
  Hacker News, Reddit, and GitHub issues. No code or verifier tests were run
  because this was a research-only turn.

## Next Steps

- Draft a narrow follow-up proposal or tracker patch for a V2 workflow control
  envelope.
- Amend `docs/specs/v1.12.0-dynamic-workflow-substrate-spec.md` only if the
  maintainer wants the Ultracode session-mode controls captured in the existing
  draft before implementation.
