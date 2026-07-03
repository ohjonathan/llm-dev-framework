---
id: i143-sha-binding-final-approval
deliverable_id: i143-sha-binding
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/i143-sha-binding.yaml
---

# Final-Approval Gate - i143-sha-binding

Strict-P3 D.6 closure for issue #143: `scripts/_lib/route_attestation.py` now enforces `SHA_RE` shape on the same-capture `prompt_sha256` / `artifact_sha256` bindings (record-side expected, `live_probe` actual, and sidecar actual), fail-closed with distinct problems, and `examples/route-attestation-profile-fixture.py` pins the fix plus the EH2-B1-001 sidecar-content negative. The board ratifies `i143-sha-binding` after B.1, D.2, and D.5 three-family review with author family `anthropic` (claude-fable) excluded. Two D.4 fix rounds closed codex-found gaps in the same defect class (YAML numeric coercion; trailing-newline shape escape); their round history is preserved as `.r1.md` / `.r2.md` and no blocker remains in the canonical verdict.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Route-attestation fixture passes (old pins + issue-143 malformed/coercion/newline negatives + EH2-B1-001). | PASSED | command-exit-0 | `python3 examples/route-attestation-profile-fixture.py` |
| 2 | The strict_p3_core firewall holds — route_trust.py is byte-unchanged vs origin/main. | PASSED | grep-empty | `git diff --name-only origin/main..HEAD -- scripts/_lib/route_trust.py` |
| 3 | The code diff is confined to route_attestation.py and its fixture. | PASSED | grep-empty | `git diff --name-only origin/main..HEAD -- scripts/ examples/ \| grep -v -e 'scripts/_lib/route_attestation.py' -e 'examples/route-attestation-profile-fixture.py'` |
| 4 | B.1 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/i143-sha-binding-B.1-dispatch-intent.yaml --result review-board/i143-sha-binding-B.1-dispatch-result.yaml --manifest manifest/i143-sha-binding.yaml` |
| 5 | D.2 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/i143-sha-binding-D.2-dispatch-intent.yaml --result review-board/i143-sha-binding-D.2-dispatch-result.yaml --manifest manifest/i143-sha-binding.yaml` |
| 6 | D.5 dispatch bundle verified. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/i143-sha-binding-D.5-dispatch-intent.yaml --result review-board/i143-sha-binding-D.5-dispatch-result.yaml --manifest manifest/i143-sha-binding.yaml` |
| 7 | Canonical verdict carries no preserved blocker. | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## Verdict/' review-board/i143-sha-binding-D.2-verdict.md \| grep -E '^- \*\*ID:\*\*'` |
| 8 | Strict-P3 lifecycle receipts verified — verify-lifecycle exits 0 with status=strict_p3_review_complete. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/i143-sha-binding.yaml --mode strict-p3` |

## Board provenance

Evidence is in `review-board/i143-sha-binding-receipts.yaml`, the B.1 / D.2 / D.5 dispatch result bundles, and the GLM live-probe sidecars under `review-board/.route-attestation/i143-sha-binding*`. The protected trust-derivation module `scripts/_lib/route_trust.py` is unchanged; the only code-path change is the binding-loop shape enforcement in `scripts/_lib/route_attestation.py` and additive fixture pins.
