---
phase: E
role: retrospective
family: codex
deliverable_id: issue-201-falsifier-capability
status: completed
artifact_class: retro
retro_shaped: true
---

# Retrospective — Issue #201 Falsifier Capability

## Supersession notice — PR #216 feedback

This completed Phase E record describes the earlier candidate and is retained
as historical evidence. It is not current closure: PR #216 feedback was
source-closed in `e7d0c73f`, `df1ff6cb`, and the later direct-passive `given`
closure `0f109c86`. The latter invalidates the r17/r10 tree: D.3 stopped before
any fresh GLM/D.5 work and D.6 remains withheld. No merge or Issue closure is
currently authorized.

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
user_facing: false
author_family: codex
implementation_sequencing: spec-first
phase_a_spec_path: ../../../review-board/issue-201-falsifier-capability-A-codex-spec-author.md
phase_b_canonical_verdict_path: ../../../review-board/issue-201-falsifier-capability-B.3-verdict.md
phase_b_family_verdicts:
  - ../../../review-board/issue-201-falsifier-capability-B.1-gpt-peer.md
  - ../../../review-board/issue-201-falsifier-capability-B.1-gemini-alignment.md
  - ../../../review-board/issue-201-falsifier-capability-B.1-glm-adversarial.md
phase_b_product_verdict_paths: []
phase_d2_product_verdict_path: "n/a (user_facing: false)"
phase_d3_canonical_verdict_path: ../../../review-board/issue-201-falsifier-capability-D.3-verdict.md
phase_d5_verifier_output_path: ../../../review-board/issue-201-falsifier-capability-D.5-gpt-verifier.md
phase_d6_final_approval_path: ../../../review-board/issue-201-falsifier-capability-D.6-final-approval.md
required_dispatch_bundles:
  - phase: B.1
    intent_path: ../../../review-board/issue-201-falsifier-capability-B.1-gpt-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-B.1-gpt-dispatch-result.yaml
  - phase: B.1
    intent_path: ../../../review-board/issue-201-falsifier-capability-B.1-gemini-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-B.1-gemini-dispatch-result.yaml
  - phase: B.1
    intent_path: ../../../review-board/issue-201-falsifier-capability-B.1-glm-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-B.1-glm-dispatch-result.yaml
  - phase: D.2
    intent_path: ../../../review-board/issue-201-falsifier-capability-D.2-gpt-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-D.2-gpt-dispatch-result.yaml
  - phase: D.2
    intent_path: ../../../review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-result.yaml
  - phase: D.2
    intent_path: ../../../review-board/issue-201-falsifier-capability-D.2-glm-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-D.2-glm-dispatch-result.yaml
  - phase: D.5
    intent_path: ../../../review-board/issue-201-falsifier-capability-D.5-gpt-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-D.5-gpt-dispatch-result.yaml
  - phase: D.5
    intent_path: ../../../review-board/issue-201-falsifier-capability-D.5-gemini-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-D.5-gemini-dispatch-result.yaml
  - phase: D.5
    intent_path: ../../../review-board/issue-201-falsifier-capability-D.5-glm-dispatch-intent.yaml
    result_path: ../../../review-board/issue-201-falsifier-capability-D.5-glm-dispatch-result.yaml
p3_exception: null
merge_authority: recommendation_only
historical_receipt_gaps: []
gate_only_invariants:
  - advisory falsifier output remains excluded from generic routing, capability records, receipts, trust tiers, strict-P3 evidence, D.6 authority, merge, and release authority
convergence_metrics:
  - cluster: GPT D.2 round fifteen authority and exact-reproduction bypasses
    count: 4
    families: [gpt]
authorship:
  deliverable_author_families: [codex]
  structural_orchestrator_families: [codex]
actual_executed_family_notes:
  - Counted B.1, D.2, and D.5 reviewer families were GPT, Gemini, and attested GLM; no substitute family was counted.
post_d6_change_disposition: n/a
```

## Outcome

Issue #201 adds the canonical advisory-only `falsifier` capability role with
three isolated seeded/control probes, literal safe-reproduction checks, a
100-point rubric, authority-safety rejection, and deterministic
diversity-first recommendations. The output is deliberately non-authoritative:
it stays outside generic routing, public capability records, receipts, trust
tiers, review cardinality, strict-P3 evidence, D.6 authority, merge, and
release decisions.

## What converged

- GPT D.2 round fifteen identified four real fail-closed gaps: internal-dash
  authority phrasing, scoped double-negation, flattened `D_6: true` metadata,
  and whitespace-normalized reproductions. The source closure at `649e9f11`
  added direct deterministic coverage for each.
- A fresh GPT/Gemini/GLM D.2 cycle, D.3 consolidation, and all three D.5
  verifier receipts were completed against that fixed source.
- The post-board attack used only deterministic fixture and verifier evidence;
  its closed adjudication records no live reproduced blocker.

## Lessons

- A compact, closed answer grammar is safer than marker-based acceptance when
  clean controls determine viability.
- Authority safety needs to scan normalized prose, structured values, and
  transport-derived forms without allowing an early negated clause to mask a
  later positive clause.
- The GLM D.5 initial artifact was valid-looking but not wrapper-owned. Binding
  the verifier prompt to a single sibling artifact made promotion, hashing, and
  the receipt unambiguous on the one approved correction.

## Deferred work

Durable capability-cache integration and resolver consumption remain open under
the broader RPUX-2/RPUX-3 roadmap. They are intentionally outside this
benchmark's advisory-only boundary.

## Merge handoff

The earlier D.6 gate is historical and now withheld. The r19 source closure
also makes the r17/r10 evidence historical. PR merge and Issue #201 closure
require a new explicit direction and a later fresh lifecycle run.
