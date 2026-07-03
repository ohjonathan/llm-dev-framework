---
phase: D.2
role: alignment
family: gemini
deliverable_id: mr-local-cli-class-fix
status: completed
evidence_mode: static-inspection
---

# D.2 Alignment Review — mr-local-cli-class-fix vs framework contracts

This review evaluates the **mr-local-cli-class-fix** point-fix change against the requirements of the model routing and tooling abstraction framework.

## Conformance Analysis

| Alignment Requirement | File & Section Citation | Status | Comments |
| :--- | :--- | :---: | :--- |
| **S3/S4 Substrate Invariants** | [model-routing-neuralwatt-opencode-live-probe.py:L147-221](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L147-221)<br>[02-phase-dispatch-handoff.md:L1221-1236](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md#L1221-1236) | **CONFORMS** | The Qwen routing leg retains its `advisory_only: true` and `evidence_trust_tier: self-asserted-router` properties. The S6a-attested `glm-5.2` leg retains its `evidence_trust_tier: attested-third-party` and strict hard-gating invariants. No trust-tier or strict-P3 cardinality changes were introduced. |
| **Proposal §4.3 Discipline** | [model-routing-and-tooling-abstraction-proposal.md#L258-265](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/docs/model-routing-and-tooling-abstraction-proposal.md#L258-265)<br>[model-routing-opencode-fixture.py:L2367-2455](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-opencode-fixture.py#L2367-2455) | **CONFORMS** | The change is not an executable-allowlist widening. The new failure class `local-cli-error` represents a substrate classification change and is accompanied by a full fixture matrix covering all three wrappers (`zai-glm`, `neuralwatt-glm`, `neuralwatt-qwen`). It also includes a negative-control stub case `server-5xx-sql-body` to ensure upstream SQL errors are still categorized as `server-5xx`. |
| **Taxonomy Documentation** | [02-phase-dispatch-handoff.md:L1320-1321](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md#L1320-1321)<br>[verify-family-dispatch.sh:L331-344](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/verify-family-dispatch.sh#L331-344)<br>[dispatch-family-review.sh:L4288-4328](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/dispatch-family-review.sh#L4288-4328) | **CONFORMS** | The enumerated class list in Template 02 matches the verifier's `OPENCODE_FAILURE_CLASSES` frozenset and the wrapper classifier exactly (all 8 members: `missing-auth`, `auth-401-403`, `not-found-404`, `rate-limit-429`, `server-5xx`, `local-cli-error`, `timeout`, and `malformed-output` are present with identical spelling). |
| **Advisory-Leg Softening** | [model-routing-and-tooling-abstraction-proposal.md#L285](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/docs/model-routing-and-tooling-abstraction-proposal.md#L285)<br>[model-routing-neuralwatt-opencode-live-probe.py:L8-12](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L8-12) | **CONFORMS** | Softening the Qwen leg (warning/skipping instead of failing verify-all) aligns with the doctrine that `self-asserted-router` evidence cannot count for strict-P3 cardinality. The live probe's docstring and the review brief explain this honestly. The S6a-attested leg's gate is genuinely unchanged. |

## Deviations

No deviations from the framework's declared contracts are identified. The round-1 blockers concerning regex specificity for process-local markers and the template's retired Qwen pin reference have been fully addressed:
- The local signature regex in [dispatch-family-review.sh](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/dispatch-family-review.sh) was narrowed to target only process-local markers (dropping bare SQL expressions), and a negative-control stub case was introduced in [model-routing-opencode-fixture.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-opencode-fixture.py).
- [02-phase-dispatch-handoff.md](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md) now documents the current `qwen3.5-397b` model and flags the retired Qwen pin.

## Verdict

Approve
