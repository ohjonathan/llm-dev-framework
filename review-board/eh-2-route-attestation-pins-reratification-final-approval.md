---
id: eh-2-route-attestation-pins-reratification-final-approval
deliverable_id: eh-2-route-attestation-pins-reratification
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/eh-2-route-attestation-pins-reratification.yaml
---

# Final-Approval Gate - EH-2 Re-ratification

Strict-P3 D.6 closure for EH-2 issue #134 after PR #148 fixed issue #143. **Strict P3 IS certified**: every required `(phase, role, family)` tuple across B.1 + D.2 + D.5 is backed by wrapper-produced receipts and manifest-aware verification from codex, gemini-via-AGY, and attested GLM, with author family `anthropic` excluded. Codex and GLM artifacts are wrapper-captured `raw_transcript_promoted` artifacts; Gemini receipts record `resolved_model: cli-default-unknown` and `evidence_cap: static-inspection`; GLM receipts additionally carry attested S6a live-probe sidecars. `verify-lifecycle.sh --mode strict-p3` exits 0 with `status=strict_p3_review_complete`.

The 2026-07-02 EH-2 halt artifacts remain historical evidence under the original `eh-2-route-attestation-pins` board id. This re-ratification uses the separate `eh-2-route-attestation-pins-reratification` board id and does not edit `scripts/_lib/route_attestation.py` or `scripts/_lib/route_trust.py`.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | PR #148 fix is present in main history. | PASSED | command-exit-0 | `git merge-base --is-ancestor ed29282a HEAD` |
| 2 | EH-2 fixture passes against fixed current semantics. | PASSED | command-exit-0 | `python3 examples/route-attestation-profile-fixture.py` |
| 3 | Fixture pin count is the current checked-in count: 57 PASS assertions. | PASSED | count-eq | `python3 examples/route-attestation-profile-fixture.py \| grep -c '^  PASS '` |
| 4 | Re-ratification did not edit the protected trust modules. | PASSED | grep-empty | `git diff --name-only origin/main..HEAD -- scripts/_lib/route_attestation.py scripts/_lib/route_trust.py` |
| 5 | B.1 dispatch bundle verified with manifest-aware R30-B checks. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-2-route-attestation-pins-reratification-B.1-dispatch-intent.yaml --result review-board/eh-2-route-attestation-pins-reratification-B.1-dispatch-result.yaml --manifest manifest/eh-2-route-attestation-pins-reratification.yaml` |
| 6 | D.2 dispatch bundle verified with manifest-aware R30-B checks. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-2-route-attestation-pins-reratification-D.2-dispatch-intent.yaml --result review-board/eh-2-route-attestation-pins-reratification-D.2-dispatch-result.yaml --manifest manifest/eh-2-route-attestation-pins-reratification.yaml` |
| 7 | D.5 dispatch bundle verified with manifest-aware R30-B checks. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-2-route-attestation-pins-reratification-D.5-dispatch-intent.yaml --result review-board/eh-2-route-attestation-pins-reratification-D.5-dispatch-result.yaml --manifest manifest/eh-2-route-attestation-pins-reratification.yaml` |
| 8 | Canonical D.2 verdict preserves no blocker. | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## Verdict/' review-board/eh-2-route-attestation-pins-reratification-D.2-verdict.md \| grep -E '^- \*\*ID:\*\*'` |
| 9 | Strict-P3 lifecycle receipts verified | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/eh-2-route-attestation-pins-reratification.yaml --mode strict-p3` |

## Board provenance

Evidence is recorded in `review-board/eh-2-route-attestation-pins-reratification-receipts.yaml`, the B.1 / D.2 / D.5 dispatch result bundles, the promoted raw transcripts under `review-board/.raw/`, and the GLM same-capture live-probe sidecars under `review-board/.route-attestation/eh-2-route-attestation-pins-reratification*`.

The first B.1 codex dispatch attempt failed before producing a receipt and remains audit history only; it was superseded by a completed same-round codex redispatch before lifecycle certification. After PR review feedback, the D.5 GLM verifier was redispatched as round 2 to replace a round-1 promoted artifact whose frontmatter opener had trailing whitespace; the round-1 GLM receipt/result remain superseded historical evidence. No D.4 fixture repair, D.4 fix summary, or retro artifact is required for this no-repair re-ratification.

All current B.1, D.2, and D.5 reviewers approve. The repeated endpoint-origin hash observation is pre-existing, audit-only, and not a current EH-2 trust-predicate blocker; no new module-level trust-predicate defect is preserved.
