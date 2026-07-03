---
phase: D.2
role: alignment
family: gemini
deliverable_id: mr-local-cli-class-fix
status: completed
evidence_mode: static-inspection
---

# D.2 Alignment Review — mr-local-cli-class-fix vs framework contracts

This review evaluates the alignment of the `mr-local-cli-class-fix` point-fix diff with the declared contracts of the model routing and tooling abstraction framework.

## Alignment Analysis

| Contract Axis / Invariant | Conformance Status | Citations & Details |
| --- | --- | --- |
| **S3/S4 Substrate Invariants & Cardinality** | Conforming | <ul><li>[model-routing-neuralwatt-opencode-live-probe.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L213-L222)</li><li>[model-routing-and-tooling-abstraction-proposal.md](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/docs/model-routing-and-tooling-abstraction-proposal.md#L288-L294)</li></ul> The Qwen advisory leg keeps `advisory_only: true` and `evidence_trust_tier: self-asserted-router` under the self-asserted OpenAI-compatible route exception (non-eligible for strict-P3 cardinality). The GLM attested leg (`glm-5.2` via `neuralwatt/opencode`) retains `evidence_trust_tier: attested-third-party` under the narrow `neuralwatt-opencode-glm-5-2-v1` S6a profile, maintaining its hard-fail gating behavior in [run_probe](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L129) without cardinality or trust-tier modifications. |
| **Proposal §4.3 Discipline & Allowlist** | Conforming | <ul><li>[model-routing-and-tooling-abstraction-proposal.md](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/docs/model-routing-and-tooling-abstraction-proposal.md#L258-L260)</li><li>[verify-family-dispatch.sh](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/verify-family-dispatch.sh#L300-L315)</li><li>[model-routing-opencode-fixture.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-opencode-fixture.py#L2359-L2440)</li></ul> This change is not an executable-allowlist widening. The wrapper and verifier continue to restrict the allowed executable pattern to the pre-existing allowlist. The new `local-cli-error` failure class is introduced with a validation matrix in [model-routing-opencode-fixture.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-opencode-fixture.py), satisfying the §4.3 discipline requirement that enum/substrate modifications ship with a fixture verification suite. |
| **Taxonomy Documentation** | Conforming | <ul><li>[02-phase-dispatch-handoff.md](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md#L1314-L1321)</li><li>[dispatch-family-review.sh](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/dispatch-family-review.sh#L4320-L4322)</li><li>[verify-family-dispatch.sh](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/verify-family-dispatch.sh#L331-L344)</li></ul> The newly added failure class `local-cli-error` is integrated consistently across all locations. The taxonomy list in the Phase 02 dispatch template, the wrapper classifier case statement, and the verifier's [OPENCODE_FAILURE_CLASSES](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/verify-family-dispatch.sh#L331) set all contain the same eight members spelled identically. |
| **Advisory-Leg Softening & Evidence Doctrine** | Conforming | <ul><li>[model-routing-and-tooling-abstraction-proposal.md](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/docs/model-routing-and-tooling-abstraction-proposal.md#L285)</li><li>[model-routing-neuralwatt-opencode-live-probe.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L8-L13)</li></ul> Advisory legs utilizing the `self-asserted-router` trust tier are explicitly defined as ineligible for strict-P3 review cardinality. Gating verification on the availability of dynamic advisory models would enforce an empty constraint. Softening the advisory leg in [run_probe](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py#L129) to skip on missing models or warn on provider-side outcomes conforms with the evidence doctrine, while the S6a attested GLM leg's gate remains strictly unchanged. |

## Deviations

None detected. The changes as written fully conform to the framework's declared governance, substrate invariants, and trust tier definitions.

## Verdict

Approve
