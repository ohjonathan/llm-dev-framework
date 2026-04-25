---
id: example-retrospective-missing-product-verdict
deliverable_id: example
role: retrospective
family: codex
status: completed
---

# Retrospective — example (missing user-facing Product verdict)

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
phase_b_product_verdict_paths: []
phase_d2_product_verdict_path: lifecycle-claim-fixtures/D-2-product-does-not-exist.md
phase_d3_canonical_verdict_path: lifecycle-claim-fixtures/D-3-verdict.md
phase_d5_verifier_output_path: lifecycle-claim-fixtures/D-5-verifier.md
phase_d6_final_approval_path: d6-gate-fixture.md
```

## Context (2 sentences)

User-facing FL retrospective whose `phase_b_product_verdict_paths` is
empty (breaches the `≥1` floor) AND whose `phase_d2_product_verdict_path`
resolves to a non-existent file. Expected verifier outcome: exit 1 with
`missing-product-verdict` diagnostic.
