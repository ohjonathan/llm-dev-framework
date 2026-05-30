---
id: log_20260529_research-dynamic-workflows-for-llm-dev-framework
type: log
status: active
event_type: exploration
source: codex
branch: main
created: 2026-05-29
---

# research dynamic workflows for llm-dev-framework

## Objective

Research Anthropic's May 28, 2026 Claude Code Dynamic Workflows launch and
map likely uses, boundaries, and adoption steps for llm-dev-framework.

## Findings

- Anthropic describes Dynamic Workflows as Claude Code research-preview
  orchestration where Claude writes a JavaScript workflow script, fans work out
  across many subagents, cross-checks results, and returns a coordinated
  report.
- The public docs position workflows for codebase-wide audits, large
  migrations, cross-checked research, and multi-angle plan review.
- The docs emphasize material usage/cost impact, background execution,
  resumability within the same session, plan approval, up to 16 concurrent
  agents, and up to 1,000 agents per run.
- The feature is Claude-family orchestration. By itself it does not supply
  provider or model-family diversity for strict-P3 review boards.
- llm-dev-framework already has the right precedent from AGY: treat a new
  runtime as an execution substrate unless independently proven as lifecycle
  evidence.

## Conclusions

- Dynamic Workflows are promising for non-gating discovery and scale-out work:
  Phase 0 scope audits, codebase-wide migration implementation support,
  advisory stress tests, and cross-checked research.
- They should not count as strict-P3 cardinality. Multiple Claude subagents
  remain one Claude-family substrate unless each required non-author family is
  separately dispatched through the existing wrapper/evidence path.
- A safe adoption path is a v(N+1) spec that defines workflow metadata,
  captured reports, script hashes, allowed paths, permission/cost policy, and a
  verifier that rejects workflow artifacts as strict-P3 proof.
- Project-level saved workflows under `.claude/workflows/` could be generated
  as ergonomic runtime overlay content with `evidence_role: none`, parallel to
  the existing runtime-overlay doctrine.

## Next Steps

- Draft a Dynamic Workflow substrate proposal/spec if the maintainer wants to
  pursue implementation.
- Start with one non-gating saved workflow: codebase scope audit or
  advisory-stress sweep.
- Add verifier coverage only after the metadata contract is explicit.
- Testing: research-only turn. Ran `ontos activate`; read the context map and
  relevant framework docs; consulted official Anthropic/Claude Code sources.
