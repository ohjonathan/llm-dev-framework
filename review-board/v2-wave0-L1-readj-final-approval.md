---
id: v2-wave0-L1-readj-final-approval
deliverable_id: v2-wave0-l1-readj
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/v2-wave0-L1-readj.yaml
---

# Final-Approval Gate — v2-wave0-l1-readj (W0-L1 + W0-L4 re-adjudication)

Strict-P3 D.6 closure for the **re-adjudication** of the FROZEN W0-L1 run-state contract and the
additive W0-L4 receipt↔resolution binding. **Strict P3 IS certified** — every required
`(phase, role, family)` tuple across B.1 + D.2 + D.5 (codex / gemini / glm; author family
`anthropic` excluded) is backed by a wrapper-attested execution receipt in
`review-board/v2-wave0-L1-readj-receipts.yaml`, and `verify-lifecycle.sh --mode strict-p3` exits 0
with `status=strict_p3_review_complete`. The frozen contracts are byte-unchanged vs `origin/main`;
all three families Approve; no blocker is preserved (no contract re-open).

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Deterministic schema/fixture conformance passes for the frozen L1/L4 contracts. | PASSED | command-exit-0 | `bash scripts/verify-wave0-deterministic.sh` |
| 2 | Scope-lock intact: frozen L1/L4 contract files byte-unchanged vs origin/main. | PASSED | command-exit-0 | `test "$(git diff origin/main..HEAD -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml manifest/lifecycle-receipt-inventory.schema.yaml | wc -l)" -eq 0 && echo ok` |
| 3 | Three-family B.1 + D.2 verdicts present (codex + gemini + glm). | PASSED | count-gte | `ls review-board/v2-wave0-L1-readj-B.1-*-*.md review-board/v2-wave0-L1-readj-D.2-*-*.md | wc -l` |
| 4 | Canonical verdict carries no preserved blocker. | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## Verdict/' review-board/v2-wave0-L1-readj-D.2-verdict.md | grep -E '^- \*\*ID:\*\*'` |
| 5 | Strict-P3 lifecycle receipts verified — every required (phase, role, family) tuple has a wrapper-attested receipt; verify-lifecycle.sh exits 0 with status=strict_p3_review_complete. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/v2-wave0-L1-readj.yaml --mode strict-p3` |
| 6 | Branch is ahead of origin/main by at least 1 commit. | PASSED | count-gte | `git rev-list --count origin/main..HEAD` |

## Board provenance

Nine review verdicts (B.1 ×3 + D.2 ×3 + D.5 ×3) wrapper-attested in
`review-board/v2-wave0-L1-readj-receipts.yaml`; glm receipts carry
`evidence_trust_tier: attested-third-party` (`route_attestation_profile_id:
neuralwatt-opencode-glm-5-2-v1`) with committed `.route-attestation/*.live-probe.yaml` sidecars.
Author family `anthropic` is excluded from every reviewer slot. W0-L4 certifies as a rider on this
board (its `route_resolution_sha256` schema field is in board scope and reviewed by all three
families).
