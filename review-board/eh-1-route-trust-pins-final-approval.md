---
id: eh-1-route-trust-pins-final-approval
deliverable_id: eh-1-route-trust-pins
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/eh-1-route-trust-pins.yaml
---

# Final-Approval Gate - eh-1-route-trust-pins

Strict-P3 D.6 closure for EH-1 route trust derivation pins. The board ratifies `eh-1-route-trust-pins` after B.1, D.2, and D.5 three-family review with author family `anthropic` excluded. The D.2 round-1 fixture-pin blocker is preserved and closed through the D.4 fixture-only correction; no blocker remains in the canonical verdict.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | EH-1 route-trust fixture passes. | PASSED | command-exit-0 | `python3 examples/route-trust-derivation-fixture.py` |
| 2 | Protected route trust modules are unchanged. | PASSED | grep-empty | `git diff --name-only origin/main..HEAD -- scripts/_lib/route_trust.py scripts/_lib/route_attestation.py` |
| 3 | B.1 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-1-route-trust-pins-B.1-dispatch-intent.yaml --result review-board/eh-1-route-trust-pins-B.1-dispatch-result.yaml --manifest manifest/eh-1-route-trust-pins.yaml` |
| 4 | D.2 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-1-route-trust-pins-D.2-dispatch-intent.yaml --result review-board/eh-1-route-trust-pins-D.2-dispatch-result.yaml --manifest manifest/eh-1-route-trust-pins.yaml` |
| 5 | D.5 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-1-route-trust-pins-D.5-dispatch-intent.yaml --result review-board/eh-1-route-trust-pins-D.5-dispatch-result.yaml --manifest manifest/eh-1-route-trust-pins.yaml` |
| 6 | Canonical verdict carries no preserved blocker. | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## Verdict/' review-board/eh-1-route-trust-pins-D.2-verdict.md \| grep -E '^- \*\*ID:\*\*'` |
| 7 | Strict-P3 lifecycle receipts verified - verify-lifecycle exits 0 with status=strict_p3_review_complete. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/eh-1-route-trust-pins.yaml --mode strict-p3` |

## Board provenance

Evidence is in `review-board/eh-1-route-trust-pins-receipts.yaml`, the B.1/D.2/D.5 dispatch result bundles, and the GLM live-probe sidecars under `review-board/.route-attestation/eh-1-route-trust-pins*`. The protected runtime modules `scripts/_lib/route_trust.py` and `scripts/_lib/route_attestation.py` are unchanged.
