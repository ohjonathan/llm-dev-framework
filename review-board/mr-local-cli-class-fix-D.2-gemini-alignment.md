---
phase: D.2
role: alignment
family: gemini
deliverable_id: mr-local-cli-class-fix
status: completed
evidence_mode: static-inspection
---

# D.2 Alignment Review — mr-local-cli-class-fix vs framework contracts

This review evaluates the **mr-local-cli-class-fix** point-fix change against the framework's declared contracts. Verification was performed exclusively via static inspection of the codebase in the checkouts.

## Conformance Analysis

| Alignment Requirement | File & Section Citation | Status | Comments |
| :--- | :--- | :---: | :--- |
| **S3/S4 Substrate Invariants** | [model-routing-neuralwatt-opencode-live-probe.py:L208-223](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L208-223)<br>[02-phase-dispatch-handoff.md:L1327-1340](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md#L1327-1340) | **CONFORMS** | The Qwen routing leg retains its `advisory_only: true` and `evidence_trust_tier: self-asserted-router` properties. The S6a-attested `glm-5.2` leg retains its `evidence_trust_tier: attested-third-party` and strict hard-fail gating invariants. No trust-tier or strict-P3 cardinality changes are introduced. |
| **Proposal §4.3 Discipline** | [model-routing-and-tooling-abstraction-proposal.md#L258-265](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/docs/model-routing-and-tooling-abstraction-proposal.md#L258-265)<br>[model-routing-opencode-fixture.py:L2367-2455](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-opencode-fixture.py#L2367-2455) | **CONFORMS** | The point-fix does not widen the executable allowlist. The introduction of the `local-cli-error` failure class is accompanied by a full fixture matrix covering the wrapper failure-class matrices (`zai-glm`, `neuralwatt-glm`, `neuralwatt-qwen`). It also includes a negative-control stub case `server-5xx-sql-body` to ensure upstream SQL errors are still categorized as `server-5xx`. |
| **Taxonomy Documentation** | [02-phase-dispatch-handoff.md:L1320-1321](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md#L1320-1321)<br>[verify-family-dispatch.sh:L331-344](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/verify-family-dispatch.sh#L331-344)<br>[dispatch-family-review.sh:L4302-4328](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/dispatch-family-review.sh#L4302-4328) | **CONFORMS** | The enumerated class list in Template 02 matches the verifier's `OPENCODE_FAILURE_CLASSES` frozenset and the wrapper classifier exactly (all 8 members: `missing-auth`, `auth-401-403`, `not-found-404`, `rate-limit-429`, `server-5xx`, `local-cli-error`, `timeout`, and `malformed-output` are present with identical spelling). |
| **Advisory-Leg Softening** | [model-routing-and-tooling-abstraction-proposal.md#L285](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/docs/model-routing-and-tooling-abstraction-proposal.md#L285)<br>[model-routing-neuralwatt-opencode-live-probe.py:L8-12](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L8-12)<br>[model-routing-neuralwatt-opencode-live-probe.py:L319-341](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L319-341) | **CONFORMS** | Softening the Qwen leg (warning/skipping instead of failing verify-all) is consistent with the doctrine that `self-asserted-router` evidence cannot count for review cardinality. The live probe's docstring and the review brief explain this honestly. The S6a-attested leg's gate is genuinely unchanged. The probe verifier-validates a failed ADVISORY receipt *before* softening it to a WARN, ensuring it stays fatal on verifier rejection. |

## Deviations

No deviations from the framework's declared contracts are identified. All three blockers raised in the codex adversarial rounds have been fully resolved:
- The local-signature regex in [dispatch-family-review.sh](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/dispatch-family-review.sh) was tightened to process-local markers only (dropping bare SQL expressions), and a negative-control stub case was introduced in [model-routing-opencode-fixture.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-opencode-fixture.py).
- [02-phase-dispatch-handoff.md](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md) now refers to the correct active `qwen3.5-397b` model and flags the retired Qwen pin.
- The live probe in [model-routing-neuralwatt-opencode-live-probe.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py) verifier-validates a failed advisory receipt before softening it to a non-gating `advisory-warn`, preserving strict verifier enforcement on route metadata and model lineage.

## Verdict

Approve
