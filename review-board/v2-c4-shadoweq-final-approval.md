---
id: v2-c4-shadoweq-final-approval
deliverable_id: v2-c4-shadoweq
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/v2-c4-shadoweq.yaml
---

# Final-Approval Gate - v2-c4-shadoweq

Strict-P3 D.6 closure for the SC-4 C4 shadow-reconstruction equivalence harness. The board ratifies `v2-c4-shadoweq` after B.1, D.2, and D.5 three-family review (codex + gemini via AGY + attested GLM) with author family `anthropic` excluded. Board E passed unanimously; the **PR #168 cross-provider review then found one P1** (a `recovery_states={}` fail-closed bypass in `compare_projections`), which was fixed in a **D.4 fix round** (per-run recovery coverage enforced; see `review-board/v2-c4-shadoweq-D.4-fix-summary.md`). **D.2 and D.5 were re-run 3-family on the fixed tree and re-approved (9/9 Approve); B.1 stands.** No blocker is preserved in the certified tree. Reconstruction remains scheduling-authoritative — this gate is a C4 precondition only and does not flip or pre-bless C5.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | C4 fixture suite passes. | PASSED | command-exit-0 | `python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py` |
| 2 | C4 credential-free verify entry passes. | PASSED | command-exit-0 | `bash scripts/verify-c4-shadow-equivalence.sh` |
| 3 | Frozen trust/store/recovery/schema modules unchanged. | PASSED | grep-empty | `git diff --name-only origin/main..HEAD -- scripts/_lib/route_trust.py scripts/_lib/run_state_store.py scripts/_lib/run_state_recovery.py manifest/run-state.schema.yaml` |
| 4 | B.1 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/v2-c4-shadoweq-B.1-dispatch-intent.yaml --result review-board/v2-c4-shadoweq-B.1-dispatch-result.yaml --manifest manifest/v2-c4-shadoweq.yaml` |
| 5 | D.2 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/v2-c4-shadoweq-D.2-dispatch-intent.yaml --result review-board/v2-c4-shadoweq-D.2-dispatch-result.yaml --manifest manifest/v2-c4-shadoweq.yaml` |
| 6 | D.5 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/v2-c4-shadoweq-D.5-dispatch-intent.yaml --result review-board/v2-c4-shadoweq-D.5-dispatch-result.yaml --manifest manifest/v2-c4-shadoweq.yaml` |
| 7 | Canonical D.2 verdict carries no preserved blocker. | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## Verdict/' review-board/v2-c4-shadoweq-D.2-verdict.md \| grep -E '^- \*\*ID:\*\*'` |
| 8 | Strict-P3 lifecycle receipts verified - verify-lifecycle exits 0 with status=strict_p3_review_complete. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/v2-c4-shadoweq.yaml --mode strict-p3` |

## Board provenance

Evidence is in `review-board/v2-c4-shadoweq-receipts.yaml` (nine strict-P3 receipts: three families across B.1/D.2/D.5), the B.1/D.2/D.5 dispatch-result bundles, and the attested-GLM live-probe sidecars under `review-board/.route-attestation/v2-c4-shadoweq*`. The frozen trust/store/recovery/schema modules and the S1–S5 specs are byte-unchanged. The reviewed harness is `scripts/_lib/shadow_equivalence.py` with its fixture corpus and test suite; the harness output is read-only and never becomes receipt evidence (SC-2).
