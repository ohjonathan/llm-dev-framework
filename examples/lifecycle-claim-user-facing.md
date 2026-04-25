---
id: example-retrospective-user-facing
deliverable_id: example
role: retrospective
family: codex
status: completed
---

# Retrospective — example (user-facing FL happy path)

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

User-facing FL retrospective fixture: `user_facing: true` requires ≥1
resolvable Phase B Product verdict plus the D.2 Product verdict; both
resolve and carry Template-19 frontmatter (`role: product`, `status:
completed`); engineering role-set is present and adversarial provider
differs from author provider; D.6 PASSED. Expected verifier outcome:
exit 0 (info-only line `info-product-verdict-cardinality-skipped`
emitted because the fixture is invoked without `--manifest`).
