---
id: model-routing-opencode-advisory-substrate-D.6-orchestrator-gate
deliverable_id: model-routing-opencode-advisory-substrate
phase: D.6
role: final-approval
author_family: codex
status: passed
certification_statement: framework_slice_complete; strict P3 not certified; recommendation_only
strict_p3_certified: false
merge_authority_mode: recommendation_only
source_reviewed_commit: fa93a156fbdaab856076babd703fbd0766c05abc
pr: 85
captured_at: 2026-06-21T03:41:34Z
---

# D.6 Final-Approval Gate - S3 OpenCode Advisory Substrate

## Certification statement

**`framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`**
for PR #85's S3 OpenCode advisory substrate.

This D.6 gate does not merge, tag, close, or mark the PR ready. It records that
the S3 implementation and follow-up review evidence are sufficient for a
recommendation-only final gate. OpenCode remains an advisory `execution_cli`
substrate for real model family `glm`; it is not a review family, does not add
provider cardinality, and is not strict-P3 eligible.

## Evidence posture

| Slot | Family | Evidence |
|---|---|---|
| Author and implementation | codex | Branch `codex/opencode-advisory-substrate`; reviewed source commit `fa93a156fbdaab856076babd703fbd0766c05abc`. |
| D.2 peer | claude | `review-board/model-routing-opencode-advisory-substrate-D.2-claude-peer.md` verdict Approve. |
| D.2 adversarial | gemini | `review-board/model-routing-opencode-advisory-substrate-D.2-gemini-adversarial.md` verdict Approve. |
| D.5 verifier | claude | Initial verifier plus R2 and R3 corrective verifier artifacts all verdict Approve. |

Strict-P3 is **not** certified. The board is provider-limited and
recommendation-only because the change widens advisory executable substrate
handling while OpenCode evidence itself remains `self-asserted-router` and
non-cardinality.

## Blocker closure record

| Finding | Closure |
|---|---|
| GLM lineage and route tuple honesty gaps from the initial PR review | Closed by follow-up verifier hardening and fixtures. D.5 R2 approves the closure. |
| Redaction and argv robustness gaps from the initial PR review | Closed by follow-up wrapper/verifier changes and fixtures. D.5 R2 approves the closure. |
| Round-2 optional non-terminal failure-class guard | Closed by `fa93a15`; D.5 R3 approves the pending-row guard and governance labels. |
| Governance label nit | Closed by `strict_p3_certified: false` plus `merge_authority: recommendation_only` in the review-board intent and docs. D.5 R3 approves the closure. |

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Full conformance suite passes. | PASSED | command-exit-0 | `bash scripts/verify-all.sh` |
| 2 | OpenCode advisory fixture matrix passes, including GLM lineage, secret redaction, failure classification, and non-terminal failure-class rejection. | PASSED | command-exit-0 | `python3 examples/model-routing-opencode-fixture.py` |
| 3 | Adjacent S1 contract-gate and S2 redaction fixture matrices still pass. | PASSED | command-exit-0 | `python3 examples/model-routing-contract-gates-fixture.py && python3 examples/model-routing-redaction-fixture.py` |
| 4 | Dispatcher, verifier, and CLI probe shell syntax is valid. | PASSED | command-exit-0 | `bash -n scripts/dispatch-family-review.sh && bash -n scripts/verify-family-dispatch.sh && bash -n scripts/cli-probe.sh` |
| 5 | OpenCode review-board dispatch bundle is complete and hash-bound. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-opencode-advisory-substrate-dispatch-intent.yaml --result review-board/model-routing-opencode-advisory-substrate-dispatch-result.yaml --adopter-root "$PWD"` |
| 6 | All S3 board artifacts are verdict-shaped. | PASSED | command-exit-0 | `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.2-claude-peer.md && bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-opencode-advisory-substrate-D.2-gemini-adversarial.md && bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier.md && bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r2.md && bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r3.md` |
| 7 | R3 verifier records the round-2 optional closure as Approve. | PASSED | grep-match | `grep -q '^Approve$' review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r3.md` |
| 8 | Governance metadata declares recommendation-only merge authority and no strict-P3 certification. | PASSED | command-exit-0 | `python3 -c 'import yaml; d=yaml.safe_load(open("review-board/model-routing-opencode-advisory-substrate-dispatch-intent.yaml")); c=d["review_board_classification"]; assert c["strict_p3_certified"] is False and c["merge_authority"] == "recommendation_only"'` |
| 9 | OpenCode is not a provider-equivalence or cardinality alias. | PASSED | command-exit-0 | `python3 -c 'from scripts._lib.provider_equivalence import equivalence_class; assert equivalence_class("opencode") == "opencode"'` |
| 10 | Branch contains current `main`; PR #85 remains open and draft. | PASSED | command-exit-0 | `python3 -c 'import json, subprocess; subprocess.run(["git","merge-base","--is-ancestor","main","HEAD"], check=True); d=json.loads(subprocess.check_output(["gh","pr","view","85","--json","isDraft,state"])); assert d["isDraft"] is True and d["state"] == "OPEN"'` |

## Scope note

The worktree still contains unrelated dirty log files that predate this D.6
gate and are intentionally outside the PR #85 staging scope:
`docs/logs/2026-06-20_model-routing-redaction.md`,
`docs/logs/2026-06-19_review-pr-80.md`, and
`docs/logs/2026-06-20_merge-pull-request-82-from-ohjonathan-codex-model.md`.

## Final status

`model-routing-opencode-advisory-substrate: framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`
