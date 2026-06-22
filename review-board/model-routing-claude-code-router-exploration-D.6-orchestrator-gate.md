---
id: model-routing-claude-code-router-exploration-D.6-orchestrator-gate
deliverable_id: model-routing-claude-code-router-exploration
phase: D.6
role: final-approval
author_family: codex
status: passed
certification_statement: framework_slice_complete; strict P3 not certified; recommendation_only
strict_p3_certified: false
merge_authority_mode: recommendation_only
source_base_commit: 80ee63a8aee42758d90c6bd7b5be25a233e5eb0c
source_reviewed_commit: bab01bc46cededa5389bd1e78aba9e67580abbda
source_reviewed_worktree: pr100-feedback-closure-diff-before-final-commit
captured_at: 2026-06-22T01:39:51Z
---

# D.6 Final-Approval Gate - S5 Claude Code Router Exploration

## Certification Statement

**`framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`**
for the S5 Claude Code Router exploration.

S5 is exploratory/lower-trust. No router-mediated route is strict-P3 eligible.
Claude Code Router is not a model family. S6 remains required for any strict-P3
promotion.

This D.6 gate does not merge, tag, close, or mark the PR ready. It records that
the S5 implementation and completed review-board evidence are sufficient for a
recommendation-only final gate. `router_substrate: claude-code-router` remains
receipt metadata for `execution_cli: claude`; it does not add provider
equivalence, strict-P3 cardinality, executable-family identity, or promotion
authority.

## Evidence Posture

| Slot | Family | Evidence |
|---|---|---|
| Author and implementation | codex | Branch `codex/claude-code-router-exploration`; base commit `80ee63a8aee42758d90c6bd7b5be25a233e5eb0c`; reviewed commit `bab01bc46cededa5389bd1e78aba9e67580abbda` plus the PR #100 feedback-closure working-tree diff captured before this final commit. |
| D.2 peer | claude | `review-board/model-routing-claude-code-router-exploration-D.2-claude-peer.md` verdict Approve; artifact hash `sha256:ee7c674678ec7d51a0ee267439844562ecc6f6c7be4a5ffd350b66317fa91276`. |
| D.2 adversarial | gemini | `review-board/model-routing-claude-code-router-exploration-D.2-gemini-adversarial.md` verdict Approve; artifact hash `sha256:ea963e723eae900720db5a2873b241facc73dd2edf1c3cb67d924f01cb39aa43`. |
| D.5 verifier | claude | `review-board/model-routing-claude-code-router-exploration-D.5-claude-verifier.md` verdict Concur; artifact hash `sha256:a373109146dd090d9221c7d5190d320566b5fd2f8a334672fa67a536ecb07ed1`. |

Strict-P3 is **not** certified. The board is recommendation-only because S5
widens a narrow advisory executable-stem exception for GLM through the Claude
tool surface while relying on self-asserted router metadata and static review
evidence.

## Blocker Closure Record

| Finding | Closure |
|---|---|
| Governance blocker: verifier executable-stem acceptance changed without board evidence. | Closed by this provider-limited, recommendation-only board bundle, the D.6 gate, and dispatch-intent metadata declaring `strict_p3_claim: false`, `strict_p3_certified: false`, and `merge_authority: recommendation_only`. |
| Missing non-GLM laundering fixture. | Closed by static fixture cases for Claude model leakage through `resolved_model`, `model_candidate_list`, and nested `provider_config_redacted` model fields. |
| Nested `provider_config_redacted` model metadata unchecked. | Closed by verifier lineage checks for `provider_config_redacted.model_id`, `provider_config_redacted.resolved_model`, and `provider_config_redacted.model_ref`. |
| CCR P14 case-sensitivity inconsistency. | Closed by lowercasing the family check in the CCR P14 advisory-route predicate. |
| CCR serving-provider drift. | Closed for S5 by pinning CCR advisory routes to `serving_provider: zai`; broader serving-provider support is deferred to a later named slice. |
| Stale docs and log nits. | Closed by replacing the default CCR representation with `execution_cli: claude` plus `router_substrate: claude-code-router`, renaming/filling the S5 Ontos log, updating the verify-all S5 comment, and normalizing dispatch family-case indentation. |

## Residual S6 Inputs

The board identified non-blocking residuals for S6: possible model leakage
through unmodeled custom redacted-config keys or command argv, `expected_model:
auto` intent/result asymmetry on router routes, public raw endpoint values under
generic nested keys, and the inherent lack of live endpoint attestation for a
self-asserted router. These are accepted within S5 because every CCR receipt
remains `self-asserted-router`, no higher-cap evidence is claimed, and no
router-mediated route can promote to strict-P3.

## Gate Table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | S5 board dispatch bundle is complete and hash-bound. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-claude-code-router-exploration-dispatch-intent.yaml --result review-board/model-routing-claude-code-router-exploration-dispatch-result.yaml --adopter-root "$PWD"` |
| 2 | All S5 board artifacts are verdict-shaped. | PASSED | command-exit-0 | `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-claude-code-router-exploration-D.2-claude-peer.md && bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-claude-code-router-exploration-D.2-gemini-adversarial.md && bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-claude-code-router-exploration-D.5-claude-verifier.md` |
| 3 | Governance metadata declares recommendation-only merge authority and no strict-P3 certification. | PASSED | command-exit-0 | `python3 -c 'import yaml; d=yaml.safe_load(open("review-board/model-routing-claude-code-router-exploration-dispatch-intent.yaml")); c=d["review_board_classification"]; assert d["strict_p3_claim"] is False and c["strict_p3_certified"] is False and c["merge_authority"] == "recommendation_only"'` |
| 4 | S5 CCR fixture matrix passes, including forged family/provider, first-party trust inflation, non-GLM model laundering, wrong wire protocol, missing router substrate, non-Z.ai provider, endpoint audit, and redaction cases. | PASSED | command-exit-0 | `python3 examples/model-routing-claude-code-router-fixture.py` |
| 5 | Targeted PR #100 feedback-closure validation passes. | PASSED | command-exit-0 | `git diff --check && bash -n scripts/dispatch-family-review.sh && bash -n scripts/verify-family-dispatch.sh && bash scripts/verify-frontmatter.sh && bash scripts/verify-portability.sh && python3 examples/model-routing-claude-code-router-fixture.py && python3 examples/model-routing-claude-code-router-live-probe.py && python3 examples/model-routing-opencode-fixture.py && python3 examples/model-routing-redaction-fixture.py && python3 examples/model-routing-contract-gates-fixture.py && bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-claude-code-router-exploration-dispatch-intent.yaml --result review-board/model-routing-claude-code-router-exploration-dispatch-result.yaml --adopter-root "$PWD"` |

## Scope Note

This D.6 gate is scoped to S5 Claude Code Router exploration on PR #100. It
does not certify live Claude Code Router availability, endpoint identity, or
third-party attestation. It records recommendation-only readiness for the
explicit lower-trust metadata contract. `bash scripts/verify-all.sh` was
attempted and reached the new S5 board bundle and CCR fixture successfully, then
failed on the pre-existing optional `model-routing-neuralwatt-opencode-live-probe.py`
because the local `opencode` binary is not on `PATH`.

## Final Status

`model-routing-claude-code-router-exploration: framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`
