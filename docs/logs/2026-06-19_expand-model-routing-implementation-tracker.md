---
id: log_20260619_expand-model-routing-implementation-tracker
type: log
status: active
event_type: model-routing-implementation-roadmap
source: cli
branch: codex/model-routing-implementation-roadmap
created: 2026-06-19
---

# Expand model routing implementation tracker

## Summary

Expanded the PR #80 implementation tracker into a meta-orchestrator roadmap for
the model routing and tooling abstraction work.

## Changes Made

- Converted the tracker from a short obligation list into a slice-by-slice
  implementation roadmap.
- Defined the meta-orchestrator contract and stop conditions for preserving the
  PR #80 tuple: `family`, `serving_provider`, `execution_cli`,
  `wire_protocol`, and `evidence_trust_tier`.
- Added a dependency graph and six implementation slices covering contract
  gates, redaction, OpenCode advisory routing, GLM dogfooding, Claude Code
  Router exploration, and strict-P3 promotion.
- Mapped the remaining PR #80 advisory review obligations to owning slices.
- Added handoff requirements and global fixture themes for future slice PRs.

## Goal

Give the implementation effort a durable roadmap so future agents can work from
PR #80 without collapsing model family, serving provider, execution CLI, and
transport identity back into one overloaded field.

## Key Decisions

- Make S1, the contract and gate slice, mandatory first.
- Keep OpenCode, GLM, Z.ai/Neuralwatt provider support, and Claude Code Router
  runtime changes out of S1.
- Treat secret-bearing provider configuration as blocked on the S2 redaction
  slice.
- Keep all non-first-party and router-mediated routes advisory or dogfood until
  a later strict-P3 promotion slice supplies attestation and fixture evidence.

## Alternatives Considered

- Starting directly with OpenCode or GLM implementation was rejected because it
  would make the new tuple semantics implicit and increase provenance risk.
- Collapsing the tracker into a simple TODO list was rejected because PR #80
  explicitly requires layer-boundary and review-board discipline across slices.

## Impacts

- Future implementation PRs have named branch suggestions, gates, fixtures, and
  stop conditions.
- PR #80 advisory should-fixes are preserved as implementation obligations
  rather than living only in the review-board verdict.
- The next concrete step is S1 on `codex/model-routing-contract-gates`.

## Testing

- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`
