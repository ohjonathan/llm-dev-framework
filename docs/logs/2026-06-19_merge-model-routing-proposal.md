---
id: log_20260619_merge-model-routing-proposal
type: log
status: active
event_type: decision
source: codex
branch: codex/model-routing-tooling-proposal
created: 2026-06-19
---

# Merge model routing proposal

## Context

PR #80 proposes the model routing and tooling abstraction that supersedes the
GLM-specific PR #75 path. The proposal separates model family, serving provider,
execution CLI, transport metadata, and strict-P3 evidence trust tier before any
runtime implementation changes.

## Decision

Merge PR #80 after converting it from draft to ready, preserving the advisory
review-board evidence, and linking PR #75 as superseded prior research.

## Rationale

- The proposal keeps strict-P3 cardinality family-derived and treats serving
  provider as compliance/data-boundary metadata.
- The advisory board approved the proposal direction with
  `strict_p3_certified: false`, which is appropriate for a docs-only
  architecture PR.
- CSF-1 and CSF-2 were addressed in proposal text before merge:
  `evidence_trust_tier` is verifier-derived/clamped, and `serving_provider`
  is explicitly separate from the existing `execution_provider` field.
- Remaining should-fixes and minors were captured in
  `docs/trackers/model-routing-and-tooling-abstraction.md` as implementation
  obligations rather than proposal blockers.

## Consequences

- Implementation must start with the contract/gate slice before OpenCode or GLM
  dogfood routing.
- Any implementation touching provider equivalence, executable allowlists, or
  strict-P3 cardinality requires a strict-P3-capable review board.
- PR #75 remains useful GLM/Z.ai research but should not be used as the active
  implementation plan.

## Alternatives Considered

- Merge without a tracker: rejected because the remaining advisory-board
  obligations would live only in review artifacts.
- Continue the GLM-specific PR #75 path: rejected because it collapsed model
  family, serving provider, and execution tooling too early.
- Implement OpenCode or GLM immediately: deferred until the contract/gate slice
  defines the receipt and verifier semantics.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- Targeted `bash scripts/verify-family-dispatch.sh --allow-pending --intent review-board/model-routing-and-tooling-abstraction-dispatch-intent.yaml --result review-board/model-routing-and-tooling-abstraction-dispatch-result.yaml`
- Full `bash scripts/verify-all.sh`
