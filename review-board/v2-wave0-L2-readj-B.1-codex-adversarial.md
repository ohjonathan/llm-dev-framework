---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave0-l2-readj
status: completed
---

# B.1 Adversarial Design Review — v2-wave0-l2-readj

Loaded: [ontos_context_map, v2-wave0-l2-coverage-state-contract-spec, v2-wave0-schema-homes-and-fk-reconciliation-spec, coverage-manifest-v1]

| ID | Probe | Finding | Authority / Evidence | Disposition |
|---|---|---|---|---|
| B1-L2-00 | Frozen contract | `manifest/coverage-manifest.schema.yaml` is byte-unchanged vs `origin/main`; both blob hashes are `3c02fbbb6e0c499ac80c26fa216d558c009fdc47`. | `git diff --exit-code origin/main -- manifest/coverage-manifest.schema.yaml` clean | Pass |
| B1-L2-01 | Additive strictness | No design path found where `coverage_complete` relaxes or substitutes for `strict_p3_core`; closure is specified as `strict_p3_core AND coverage_complete`, with no strict-P3 promotion surface. | L2 spec §3; schema `additionalProperties: false`, no `evidence_trust_tier` | Pass |
| B1-L2-02 | Fail-closed absence | Absent `coverage_complete`, `diff_quiet_predicate`, `governed_code_pathspec`, or `path_coverage` is specified as denial, not silence. Shape-valid minimal records do not preserve strict closure. | L2 spec §3.2; schema header absent-state block | Pass |
| B1-L2-03 | Affirmative proof for `true` | Draft-07 B1 works: bare `coverage_complete: true`, missing proof, and non-quiet predicate all reject; `true` validates only with required proof fields and `quiet: true`. | Schema `allOf` B1; local `jsonschema.Draft7Validator` probes | Pass |
| B1-L2-04 | SHA ack override | Override cannot coexist with `coverage_complete: true`; B2 forces explicit `false` if present, absent reads false, and enum has only `re-review` / `downgrade-from-strict-p3`. | L2 spec §6; schema B2 and disposition enum | Pass |
| B1-L2-05 | Tree identity and injective preimages | Binding is to tree/code identity, not commit identity. The four digest preimages are canonical and injective: NUL-delimited tree listings; length-prefixed scope serialization; raw blob bytes. | L2 spec §7, §7.1, §7.2 | Pass |
| B1-L2-06 | FK to L1 | L2 requires `run_id` as FK to L1 and does not redefine L1 spine fields (`dispatch_id`, `attempt_id`, `route_resolution_id`). Non-orphan rule is specified in W0-T0. | L2 spec §2; W0-T0 §2, §5, §8 | Pass |

## Verdict

Approve

Design soundly realizes the frozen W0-L2 coverage-manifest contract. I found no new design soundness hole requiring contract re-open; only the already-adjudicated verifier-layer/minor residuals remain.
