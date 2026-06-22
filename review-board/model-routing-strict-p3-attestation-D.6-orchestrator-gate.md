---
id: model-routing-strict-p3-attestation-D.6-orchestrator-gate
deliverable_id: model-routing-strict-p3-attestation
phase: D.6
role: final-approval
author_family: codex
status: passed
certification_statement: framework_slice_complete; S6a strict-P3 route attestation merge-ready with operator live evidence
strict_p3_route_profile_capable: true
strict_p3_certified: false
merge_authority_mode: recommendation_with_operator_live_evidence
source_base_commit: 85240e1af8da6ef17ec462204e172dc53576a09d
source_reviewed_commit: c1c86e6c247db585be821001377e894f7a5f2fb0
pr: 101
captured_at: 2026-06-22T15:15:11Z
---

# D.6 Final-Approval Gate - S6a Strict-P3 Route Attestation

## Certification Statement

**`framework_slice_complete; S6a strict-P3 route attestation merge-ready with
operator live evidence; board strict_p3_certified: false`** for PR #101.

This D.6 gate records merge readiness for the S6a implementation. It does not
merge, tag, or close the PR. PR #101 is open, mergeable, and not draft.

The implementation creates a strict-P3-capable route only for the exact
GLM/Neuralwatt/OpenCode tuple under profile
`neuralwatt-opencode-glm-5-2-v1`. The review board itself is a Claude/Gemini
implementation board. It does not claim GPT participation, and it does not
claim GLM participated as a reviewer.

## Evidence Posture

| Slot | Family | Evidence |
|---|---|---|
| Author and implementation | codex | Branch `codex/model-routing-strict-p3-attestation`; base commit `85240e1af8da6ef17ec462204e172dc53576a09d`; reviewed commit `c1c86e6c247db585be821001377e894f7a5f2fb0`. |
| D.2 peer | claude | `review-board/model-routing-strict-p3-attestation-D.2-claude-peer.md` verdict Approve; artifact hash `sha256:a4728489b1cbcb478c848064b01ccfa4d2c9611c939a3c63a686d4c224764f55`. |
| D.2 alignment | claude | `review-board/model-routing-strict-p3-attestation-D.2-claude-alignment.md` verdict Approve; artifact hash `sha256:e7f48945b6960ca84a4c1c149e8b180e1a0b8c9f66729c44761073401bf5bafe`. |
| D.2 adversarial | gemini | `review-board/model-routing-strict-p3-attestation-D.2-gemini-adversarial.md` verdict Approve; artifact hash `sha256:a9c7af9394e917647cd4441c775a8ee655b50068eec2ab9dcbc7c9578b683ff4`; executed through AGY after unsupported Gemini CLI direct and one AGY timeout capture were superseded. |
| D.3 consolidator | claude | `review-board/model-routing-strict-p3-attestation-D.3-verdict.md` verdict Approve; artifact hash `sha256:d5bdc2068401a7e58f9f48b391cbb2aa82b115943512bc05c19d9a37bfe26059`. |
| D.5 verifier | gemini | `review-board/model-routing-strict-p3-attestation-D.5-gemini-verifier.md` verdict Approve; artifact hash `sha256:ee6eff037921d3e7f3bc64aed45f339c92338836481bf8d03c3c175c9428101e`; executed through AGY. |

The operator-provided live route evidence on PR #101 head is:

```text
PASS neuralwatt-opencode-live-probe[glm] glm-5.2 (worker_file) + S6a sidecar
PASS neuralwatt-opencode-live-probe (glm)
```

This shell did not rerun the live Neuralwatt probe because
`NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY` were missing. Treat the lines
above as operator-provided live route evidence, not a GLM review-board seat.

## Board Outcome

All completed board seats approved. No supported blockers remain.

The board verified:

- strict third-party eligibility is limited to the named
  GLM/Neuralwatt/OpenCode tuple;
- failed attestation clamps effective trust to `self-asserted-router`;
- live evidence is sidecar-backed, SHA-bound, and same-capture matched;
- the normal wrapper path emits result evidence and appended lifecycle receipt
  evidence without manual YAML post-processing;
- OpenCode route stderr is persisted only through sanitized stderr path/hash
  while route-redaction strictness remains unchanged;
- anti-laundering, family-only cardinality, lifecycle structural attestation
  errors, and legacy/advisory compatibility hold;
- the spec honestly states that sidecar evidence is hash-consistency-bound, not
  tamper-proof until future HMAC or GitHub-attestation envelopes exist.

## Caveat Closure

| Caveat | Disposition |
|---|---|
| D.2 peer noted the first review brief revision named the live-probe script as the required sidecar producer. | Closed before D.6: `review-board/model-routing-strict-p3-attestation-review-brief.md` now matches implementation/profile/spec and names `dispatch-family-review.sh`. Reviewer artifacts remain preserved as captured. |
| D.3 carried forward the same stale-brief caveat from the peer artifact. | Resolved by the same brief correction; no implementation change was required. |
| Gemini CLI direct failed with `IneligibleTierError`; the first AGY adversarial retry timed out. | Preserved in dispatch-result history and superseded by a completed AGY-backed Gemini adversarial capture. D.5 Gemini verifier also completed through AGY. |
| Sidecar evidence remains local hash consistency, not cryptographic attestation. | Accepted and documented. Future HMAC or GitHub-attestation envelopes remain the named hardening path. |

## Gate Table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|---|---|---|
| 1 | Local mechanical validation on PR #101 head passed. | PASSED | command-exit-0 | `git diff --check`; `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh scripts/verify-lifecycle.sh`; `python3 examples/model-routing-strict-p3-attestation-fixture.py`; `python3 examples/model-routing-opencode-fixture.py`; `python3 examples/model-routing-redaction-fixture.py`; `bash scripts/verify-frontmatter.sh`; `bash scripts/verify-portability.sh`; `bash scripts/verify-all.sh`. |
| 2 | Live GLM/Neuralwatt/OpenCode route evidence exists for PR #101 head. | PASSED | operator-provided-live-evidence | Operator reported the two PASS lines above, including `+ S6a sidecar`; this shell did not rerun due missing Neuralwatt env. |
| 3 | Prior OpenCode stderr-redaction blocker is resolved without relaxing redaction. | PASSED | fixture-and-suite | `model-routing-opencode-fixture.py`, `model-routing-strict-p3-attestation-fixture.py`, `model-routing-redaction-fixture.py`, and `verify-all` all passed; route stderr evidence is sanitized path/hash. |
| 4 | S6a board dispatch bundle is complete and hash-bound. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-strict-p3-attestation-dispatch-intent.yaml --result review-board/model-routing-strict-p3-attestation-dispatch-result.yaml --adopter-root "$PWD"`. |
| 5 | All S6a board artifacts are verdict-shaped. | PASSED | command-exit-0 | `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-strict-p3-attestation-D.2-claude-peer.md`; `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-strict-p3-attestation-D.2-claude-alignment.md`; `bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-strict-p3-attestation-D.2-gemini-adversarial.md`; `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-strict-p3-attestation-D.3-verdict.md`; `bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-strict-p3-attestation-D.5-gemini-verifier.md`. |
| 6 | PR #101 remains open, mergeable, and ready for review. | PASSED | command-exit-0 | `gh pr view 101 --json isDraft,state,mergeable,headRefName,url,title` returned `isDraft:false`, `state:OPEN`, `mergeable:MERGEABLE`, `headRefName:codex/model-routing-strict-p3-attestation`. |

## Final Status

`model-routing-strict-p3-attestation: framework_slice_complete; merge-ready for
PR #101 with operator-provided live route evidence; no GPT seat claimed; no GLM
reviewer seat claimed; board strict_p3_certified: false`.
