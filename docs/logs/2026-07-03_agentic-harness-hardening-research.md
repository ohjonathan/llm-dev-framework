---
id: log_20260703_agentic-harness-hardening-research
type: log
status: active
event_type: exploration
source: cli
branch: main
created: 2026-07-03
---

# Agentic harness hardening research

## Goal

Produce a board-ready Markdown research report on agentic harness and
hardening practices across Claude Agent SDK, OpenAI Agents SDK, LangGraph,
Microsoft Agent Framework/AutoGen, CrewAI, and LlamaIndex Workflows, then map
those findings into `llm-dev-framework` v2 without relaxing strict-P3, P14,
receipt authority, or route trust boundaries.

## Key Decisions

- Saved the report at `docs/reports/agentic-harness-hardening-research-2026-07.md`.
- Treated official framework documentation as primary evidence and marked
  runtime-boundary interpretations as inference where the official docs do not
  claim a managed sandbox.
- Preserved external runtimes, subagents, handoffs, and workflows as execution
  substrates or advisory accelerators unless repo-owned receipt/trust mechanics
  promote their outputs.
- Organized repo recommendations by timing and invariant impact:
  advisory-only, future-spec, or evidence-affecting.

## Alternatives Considered

- A single-framework adoption recommendation was rejected because the stronger
  pattern is engine-neutral harness hardening: explicit state, guards,
  permissions, sandbox/control-plane separation, traces, evals, and receipts.
- Community sources were left out of the proof layer because they are useful
  signal but not suitable evidence for a review-board research artifact.
- Direct code or schema changes were deferred because the requested deliverable
  was a research report with repo-actionable recommendations, not an
  implementation slice.

## Impacts

- Adds a durable source-backed comparison matrix and mechanism examples for
  agentic harness work.
- Gives V2-LCP, RP-3, route planner, and capability-harness follow-up work a
  concrete set of borrowed hardening primitives.
- Clarifies that sandbox execution, traces, evals, and human approvals improve
  safety and auditability but do not independently certify evidence.

## Testing

- `ontos activate`: passed with `usable_with_warnings`; loaded the expected v2
  and AGY context IDs.
- `scripts/verify-frontmatter.sh`: passed.
- Local Markdown link target check for the new report: passed.
- ASCII scan for the new report: passed.
- `scripts/verify-portability.sh`: passed.
- `scripts/verify-cross-repo-dependencies.sh`: passed.
- `ontos link-check --scope docs`: failed on existing repo-wide link debt
  (`broken_references: 202`); the new report no longer contributes broken
  references after converting repo-local Markdown links to code paths, though
  it is listed as an orphan until another doc links to it.
