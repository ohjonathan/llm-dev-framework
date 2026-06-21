---
id: model-routing-neuralwatt-opencode-dogfood-D.6-orchestrator-gate
deliverable_id: model-routing-neuralwatt-opencode-dogfood
phase: D.6
role: final-approval
author_family: codex
status: passed
certification_statement: framework_slice_complete; strict P3 not certified; recommendation_only
strict_p3_certified: false
merge_authority_mode: recommendation_only
source_reviewed_commit: dd25113cae70e3bdbc3027d92bb5f9e56ede3d35
pr: 95
captured_at: 2026-06-21T14:45:14Z
---

# D.6 Final-Approval Gate - S4a Neuralwatt OpenCode Dogfood

## Certification statement

**`framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`**
for PR #95's S4a Neuralwatt + OpenCode advisory dogfood route.

This D.6 gate does not merge, tag, close, or mark the PR ready. It records that
the S4a implementation and completed review-board evidence are sufficient for a
recommendation-only final gate. Neuralwatt remains a serving provider and
OpenCode provider id for `execution_cli: opencode`; neither token is a review
family, neither contributes provider cardinality, and the route remains
`self-asserted-router` evidence rather than strict-P3 evidence.

## Evidence posture

| Slot | Family | Evidence |
|---|---|---|
| Author and implementation | codex | Branch `codex/neuralwatt-opencode-dogfood`; reviewed source commit `dd25113cae70e3bdbc3027d92bb5f9e56ede3d35`. |
| D.2 peer | claude | `review-board/model-routing-neuralwatt-opencode-dogfood-D.2-claude-peer.md` verdict Approve. |
| D.2 adversarial | gemini | `review-board/model-routing-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md` verdict Approve. |
| D.5 verifier | claude | `review-board/model-routing-neuralwatt-opencode-dogfood-D.5-claude-verifier.md` verdict Approve. |

Strict-P3 is **not** certified. The board is recommendation-only because the
route expands advisory OpenCode execution for real model family `qwen` through
Neuralwatt while relying on self-asserted router metadata and static review
evidence.

## Blocker closure record

| Finding | Closure |
|---|---|
| P1: S4a board package was planning-only with three pending dispatches. | Closed by `dd25113`: the dispatch result now records 3 completed, 0 pending, with committed D.2 and D.5 artifacts plus prompt/raw/stderr captures. |
| Qwen slash-laundering and non-Qwen model leakage risks. | Closed by dispatcher/verifier lineage checks across slash-separated model segments and fixture coverage for both launder directions. D.5 approves. |
| Neuralwatt env/config metadata and redaction gaps. | Closed by checks for nested OpenCode config env bindings, endpoint hash/label metadata, Neuralwatt env redaction, and high-entropy model-field leak rejection. D.5 approves. |
| Strict-P3 or cardinality promotion risk. | Closed by `strict_p3_claim: false`, `strict_p3_certified: false`, `merge_authority: recommendation_only`, `evidence_trust_tier: self-asserted-router`, and rejection of `family: opencode` / `family: neuralwatt`. |

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Full conformance suite passes. | PASSED | command-exit-0 | `bash scripts/verify-all.sh` |
| 2 | S4a OpenCode fixture matrix passes, including Qwen/Neuralwatt happy path, rejected `family: opencode`, rejected `family: neuralwatt`, provider-cardinality preservation, non-Qwen model rejection, failure classes, and redaction cases. | PASSED | command-exit-0 | `python3 examples/model-routing-opencode-fixture.py` |
| 3 | Neuralwatt live probe handles this unconfigured host honestly. | PASSED | command-exit-0 | `python3 examples/model-routing-neuralwatt-opencode-live-probe.py` |
| 4 | Adjacent S1 contract-gate and S2 redaction fixture matrices still pass. | PASSED | command-exit-0 | `python3 examples/model-routing-contract-gates-fixture.py && python3 examples/model-routing-redaction-fixture.py` |
| 5 | Dispatcher, verifier, and CLI probe shell syntax is valid. | PASSED | command-exit-0 | `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh scripts/cli-probe.sh` |
| 6 | S4a review-board dispatch bundle is complete and hash-bound. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-intent.yaml --result review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-result.yaml --adopter-root "$PWD"` |
| 7 | All S4a board artifacts are verdict-shaped. | PASSED | command-exit-0 | `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-neuralwatt-opencode-dogfood-D.2-claude-peer.md && bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md && bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-neuralwatt-opencode-dogfood-D.5-claude-verifier.md` |
| 8 | Governance metadata declares recommendation-only merge authority and no strict-P3 certification. | PASSED | command-exit-0 | `python3 -c 'import yaml; d=yaml.safe_load(open("review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-intent.yaml")); c=d["review_board_classification"]; assert d["strict_p3_claim"] is False and c["strict_p3_certified"] is False and c["merge_authority"] == "recommendation_only"'` |
| 9 | OpenCode, Neuralwatt, and Qwen are not provider-equivalence aliases of each other. | PASSED | command-exit-0 | `python3 -c 'from scripts._lib.provider_equivalence import equivalence_class, same_provider; assert equivalence_class("opencode") == "opencode"; assert equivalence_class("neuralwatt") == "neuralwatt"; assert equivalence_class("qwen") == "qwen"; assert not same_provider("neuralwatt", "qwen")'` |
| 10 | Branch contains current `main`; PR #95 remains open, draft, and merge-clean. | PASSED | command-exit-0 | `python3 -c 'import json, subprocess; subprocess.run(["git","merge-base","--is-ancestor","main","HEAD"], check=True); d=json.loads(subprocess.check_output(["gh","pr","view","95","--json","isDraft,state,mergeStateStatus"])); assert d["isDraft"] is True and d["state"] == "OPEN" and d["mergeStateStatus"] == "CLEAN"'` |

## Scope note

This D.6 gate is scoped to PR #95 and the S4a Neuralwatt/OpenCode dogfood
package. It records recommendation-only readiness for the advisory route. It
does not assert live Neuralwatt runtime success on this host; the live probe
correctly reported a skipped state because `NEURALWATT_BASE_URL` and
`NEURALWATT_API_KEY` were not exported.

## Final status

`model-routing-neuralwatt-opencode-dogfood: framework_slice_complete; strict P3 not certified; merge_authority: recommendation_only`
