---
id: example-retrospective-author-family-bypass
deliverable_id: example
role: retrospective
family: codex
status: completed
---

# Retrospective — example (author-family-in-review bypass)

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
user_facing: false
author_family: gemini
phase_a_spec_path: lifecycle-claim-fixtures/spec-gemini.md
phase_b_canonical_verdict_path: lifecycle-claim-fixtures/B-3-verdict.md
phase_b_family_verdicts:
  - lifecycle-claim-fixtures/B-1-claude-sonnet-peer.md
  - lifecycle-claim-fixtures/B-1-codex-alignment.md
  - lifecycle-claim-fixtures/B-1-gemini-adversarial.md
phase_b_product_verdict_paths: []
phase_d2_product_verdict_path: "n/a (user_facing: false)"
phase_d3_canonical_verdict_path: lifecycle-claim-fixtures/D-3-verdict.md
phase_d5_verifier_output_path: lifecycle-claim-fixtures/D-5-verifier.md
phase_d6_final_approval_path: d6-gate-fixture.md
```

## Context (2 sentences)

FL retrospective whose `author_family` is `gemini` and whose
`phase_b_family_verdicts` includes a `gemini`-family adversarial
verdict — a P3 author-family-exclusion breach. Expected verifier
outcome: exit 1 with `author-family-in-review` diagnostic.
