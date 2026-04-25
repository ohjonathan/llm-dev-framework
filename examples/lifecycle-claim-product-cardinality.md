---
id: example-retrospective-product-cardinality
deliverable_id: example
role: retrospective
family: codex
status: completed
---

# Retrospective — example (manifest Product cardinality breach)

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
user_facing: true
author_family: claude-opus
phase_a_spec_path: lifecycle-claim-fixtures/spec-claude-opus.md
phase_b_canonical_verdict_path: lifecycle-claim-fixtures/B-3-verdict.md
phase_b_family_verdicts:
  - lifecycle-claim-fixtures/B-1-claude-sonnet-peer.md
  - lifecycle-claim-fixtures/B-1-codex-alignment.md
  - lifecycle-claim-fixtures/B-1-gemini-adversarial.md
phase_b_product_verdict_paths:
  - lifecycle-claim-fixtures/B-1-codex-product.md
phase_d2_product_verdict_path: lifecycle-claim-fixtures/D-2-claude-sonnet-product.md
phase_d3_canonical_verdict_path: lifecycle-claim-fixtures/D-3-verdict.md
phase_d5_verifier_output_path: lifecycle-claim-fixtures/D-5-verifier.md
phase_d6_final_approval_path: d6-gate-fixture.md
```

## Context (2 sentences)

User-facing FL retrospective citing exactly one Phase B Product
verdict. When invoked with `--manifest
lifecycle-claim-fixtures/manifest-multi-b1.yaml` (two `B.1`
review_rounds entries), the manifest-backed per-board cardinality
cross-check must FAIL with `missing-product-verdict: manifest declares
2 ... only 1 ... cited`. (Regression closes D.3 r1 preserved blocker
`CODE-2`.)
