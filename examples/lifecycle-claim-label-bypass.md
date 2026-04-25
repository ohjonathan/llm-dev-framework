---
id: example-retrospective-label-bypass
deliverable_id: example
role: retrospective
family: codex
status: completed
---

# Retrospective — example (label bypass)

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
user_facing: false
author_family: claude-opus
phase_a_spec_path: TBD
phase_b_canonical_verdict_path: ""
phase_b_family_verdicts:
  - TBD
  - "<TODO>"
  - "n/a"
phase_b_product_verdict_paths: []
phase_d2_product_verdict_path: "n/a (user_facing: false)"
phase_d3_canonical_verdict_path: none
phase_d5_verifier_output_path: " "
phase_d6_final_approval_path: TBD
```

## Context (2 sentences)

FL retrospective with every path field set to a hollow value
(`TBD`, `<TODO>`, `none`, `n/a`, empty string, whitespace-only).
Expected verifier outcome: exit 1 with row-by-row `hollow-field`
diagnostics for each affected field.
