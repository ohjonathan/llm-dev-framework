---
id: log_20260705_v2-goal-mode-integration-proposal
type: log
status: active
event_type: decision
source: codex
branch: codex/v2-goal-mode-integration
created: 2026-07-05
concepts:
  - goal-mode
  - v2
  - operator-ergonomics
---

# V2 goal-mode integration proposal

## Context

The maintainer asked whether the framework should become more goal-mode
friendly now that goal mode is useful in operator practice across Codex,
Claude Code, and AGY-style runtimes. The agreed boundary: goal mode is a
human-orchestrator launch aid, not a lifecycle primitive or evidence source.

## Decision

Added `docs/v2/goal-mode-integration-proposal.md` registering `V2-I96`
Goal-Mode Integration as a v2.0 proposed adapter/user-surface slice.
Registered the proposal from `docs/v2/README.md` and
`docs/v2/trackers/implementation.md`.

## Rationale

Goal cards can make long-running orchestrator, worker, continuation, and
verification sessions more self-driving without changing the framework's
certification model. The proposal mirrors the V2-I95 Artifact Library boundary:
generated aids may summarize existing context and done criteria, but they must
declare `lifecycle_effect: none` and `evidence_effect: none` when persisted.

## Consequences

- Goal mode remains human-orchestrator owned; scripts generate text but do not
  auto-drive external goal-mode UIs.
- `scripts/llm-dev goal-card ...` is proposed as the future command surface.
- Goal cards do not modify templates `00` through `24`, worker-session
  contracts, receipt schemas, strict-P3, D.5, D.6, merge authority, or release
  authority.
- Validation run: `bash scripts/verify-frontmatter.sh` passed.
- Ontos map regeneration indexed the new proposal but exited nonzero on the
  pre-existing `docs/v2/i66-signed-provenance-rfc.md` `status: design` enum
  diagnostic.
