---
id: example-retrospective
deliverable_id: example
role: retrospective
family: codex
status: completed
---

# Retrospective — example (code-first sequencing mirror fixture)

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
user_facing: false
author_family: claude-opus
implementation_sequencing: code-first-user-gated
implementation_sequencing_user_gate_ref: TBD
phase_a_spec_path: lifecycle-claim-fixtures/spec-claude-opus.md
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

Code-first happy-path FL retrospective fixture (issue #64 item 5): the manifest declares implementation_sequencing.mode: code-first-user-gated and this backing block mirrors it with a HOLLOW user-gate ref (expected exit 1: sequencing-user-gate-unattested). Otherwise identical to the happy path: every cited artifact resolves,
the engineering role-set {peer, alignment, adversarial} is present
from distinct non-author families, the adversarial family's provider
segment differs from `author_family`'s provider segment, and the D.6
gate evaluates to PASSED. Expected verifier outcome: exit 0.
