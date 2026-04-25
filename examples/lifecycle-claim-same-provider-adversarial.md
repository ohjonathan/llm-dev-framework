---
id: example-retrospective-same-provider-adversarial
deliverable_id: example
role: retrospective
family: codex
status: completed
---

# Retrospective — example (same-provider adversarial bypass)

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
user_facing: false
author_family: claude-opus
phase_a_spec_path: lifecycle-claim-fixtures/spec-claude-opus.md
phase_b_canonical_verdict_path: lifecycle-claim-fixtures/B-3-verdict.md
phase_b_family_verdicts:
  - lifecycle-claim-fixtures/B-1-codex-peer.md
  - lifecycle-claim-fixtures/B-1-gemini-alignment.md
  - lifecycle-claim-fixtures/B-1-claude-sonnet-adversarial.md
phase_b_product_verdict_paths: []
phase_d2_product_verdict_path: "n/a (user_facing: false)"
phase_d3_canonical_verdict_path: lifecycle-claim-fixtures/D-3-verdict.md
phase_d5_verifier_output_path: lifecycle-claim-fixtures/D-5-verifier.md
phase_d6_final_approval_path: d6-gate-fixture.md
```

## Context (2 sentences)

FL retrospective whose adversarial verdict carries `family:
claude-sonnet` while `author_family: claude-opus` — both share provider
segment `claude` (P3 v1.2+ adversarial-family invariant breach).
Expected verifier outcome: exit 1 with `same-provider-adversarial`
diagnostic.
