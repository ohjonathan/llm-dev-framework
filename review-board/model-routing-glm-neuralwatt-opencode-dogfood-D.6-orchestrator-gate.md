---
id: model-routing-glm-neuralwatt-opencode-dogfood-D.6-orchestrator-gate
deliverable_id: model-routing-glm-neuralwatt-opencode-dogfood
phase: D.6
role: final-approval
author_family: codex
status: passed
certification_statement: framework_slice_complete; strict P3 not certified; recommendation_only
strict_p3_certified: false
merge_authority_mode: recommendation_only
source_base_commit: 24fdcfd780ffc4aa2270fb730db0e5c4f2c89524
source_reviewed_commit: 9b221e37be9c374c282119a694b010a87e15b5c2
captured_at: 2026-06-21T17:48:59Z
---

# D.6 Final-Approval Gate - S4 GLM Neuralwatt OpenCode Dogfood

## Certification Statement

**`framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`**
for the S4 GLM + Neuralwatt + OpenCode advisory dogfood route.

This D.6 gate does not merge, tag, close, or mark the PR ready. It records that
the S4 implementation and completed review-board evidence are sufficient for a
recommendation-only final gate. Neuralwatt remains a serving provider and
OpenCode provider id for `execution_cli: opencode`; neither token is a review
family, neither contributes provider cardinality, and the route remains
`self-asserted-router` evidence rather than strict-P3 evidence.

## Evidence Posture

| Slot | Family | Evidence |
|---|---|---|
| Author and implementation | codex | Branch `codex/glm-neuralwatt-opencode-dogfood`; base commit `24fdcfd780ffc4aa2270fb730db0e5c4f2c89524`; reviewed commit `9b221e37be9c374c282119a694b010a87e15b5c2`. |
| D.2 peer | claude | `review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-claude-peer.md` verdict Approve. |
| D.2 adversarial | gemini | `review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md` verdict Approve. |
| D.5 verifier | claude | `review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.5-claude-verifier.md` verdict Concur. |

Strict-P3 is **not** certified. The board is recommendation-only because the
route expands advisory OpenCode execution for real model family `glm` through
Neuralwatt while relying on self-asserted router metadata and static review
evidence.

## Blocker Closure Record

| Finding | Closure |
|---|---|
| GLM lineage laundering risk. | Closed by dispatcher and verifier GLM model checks that reject slash-containing GLM model segments, plus fixture coverage for slash laundering and inverse slash laundering. |
| Neuralwatt/OpenCode family forgery risk. | Closed by rejection of `family: opencode`, `family: neuralwatt`, and `expected_provider: neuralwatt`; Neuralwatt remains serving metadata only. |
| Neuralwatt route metadata drift. | Closed by all-or-nothing GLM/Neuralwatt marker checks for `serving_provider`, `opencode_provider_id`, `NEURALWATT_BASE_URL`, `NEURALWATT_API_KEY`, `endpoint_origin_label`, and matching redacted provider config, with OpenCode advisory receipts self-describing top-level env handles. |
| Secret or endpoint leakage risk. | Closed by route redaction checks and fixture coverage for Neuralwatt API key leaks, bearer/config leaks, raw endpoints, and file-surface leaks. |
| OpenCode failure-state ambiguity. | Closed by state-bound closed failure-class checks for failed, completed, and non-terminal OpenCode advisory receipts. |
| Strict-P3 or cardinality promotion risk. | Closed by `strict_p3_claim: false`, `strict_p3_certified: false`, `merge_authority: recommendation_only`, `evidence_trust_tier: self-asserted-router`, and rejection of Neuralwatt/OpenCode as review families. |
| Trigger/body strictness asymmetry. | Verified fail-safe: trigger normalization can only move toward stricter Neuralwatt-contract enforcement, and upstream token/env validation blocks legitimate mixed-case or malformed body values before they can become accepted routes. |
| Value-level endpoint binding residual. | Accepted threat-model boundary: the static verifier checks redacted env-handle metadata, not `os.environ` values or live endpoints; `self-asserted-router` evidence cannot promote to strict-P3. |

## Gate Table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Full conformance suite passes. | PASSED | command-exit-0 | `bash scripts/verify-all.sh` |
| 2 | Whitespace and shell syntax checks pass. | PASSED | command-exit-0 | `git diff --check && bash -n scripts/dispatch-family-review.sh && bash -n scripts/verify-family-dispatch.sh && bash -n scripts/cli-probe.sh && bash -n scripts/verify-all.sh` |
| 3 | S4 OpenCode fixture matrix passes, including GLM/Neuralwatt happy path, missing env metadata rejection, env-handle laundering rejection, non-GLM model rejection, slash laundering, load-bearing inverse slash laundering, provider-prefix mismatch, family forgery, cardinality drift, secret/endpoint leakage, and failure classes. | PASSED | command-exit-0 | `python3 examples/model-routing-opencode-fixture.py` |
| 4 | Adjacent S1 and S2 fixture matrices still pass. | PASSED | command-exit-0 | `python3 examples/model-routing-contract-gates-fixture.py && python3 examples/model-routing-redaction-fixture.py` |
| 5 | Neuralwatt live probe handles this unconfigured host honestly. | PASSED | command-exit-0 | `python3 examples/model-routing-neuralwatt-opencode-live-probe.py` |
| 6 | Frontmatter and portability checks pass. | PASSED | command-exit-0 | `bash scripts/verify-frontmatter.sh && bash scripts/verify-portability.sh` |
| 7 | Repository dispatch receipts remain valid with pending legacy boards allowed. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --allow-pending` |
| 8 | S4 review-board dispatch bundle is complete and hash-bound. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml --result review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-result.yaml` |
| 9 | All S4 board artifacts are verdict-shaped. | PASSED | command-exit-0 | `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-claude-peer.md && bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md && bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.5-claude-verifier.md` |
| 10 | Governance metadata declares recommendation-only merge authority and no strict-P3 certification. | PASSED | command-exit-0 | `python3 -c 'import yaml; d=yaml.safe_load(open("review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml")); c=d["review_board_classification"]; assert d["strict_p3_claim"] is False and c["strict_p3_certified"] is False and c["merge_authority"] == "recommendation_only"'` |

## Scope Note

This D.6 gate is scoped to the S4 GLM/Neuralwatt/OpenCode advisory dogfood
package. It records recommendation-only readiness for the advisory route. It
does not assert live Neuralwatt runtime success on this host; the live probe
correctly reported a skipped state because `NEURALWATT_BASE_URL` and
`NEURALWATT_API_KEY` were not exported. Runtime env-value endpoint binding
remains outside this static, redacted artifact verifier and is constrained by
the `self-asserted-router` trust tier.

## Final Status

`model-routing-glm-neuralwatt-opencode-dogfood: framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`
