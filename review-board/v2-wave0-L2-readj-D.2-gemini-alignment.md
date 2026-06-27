---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave0-l2-readj
status: completed
evidence_mode: static-inspection
---

# Board B (W0-L2) Alignment Review — schema correctness vs spec

This alignment review re-adjudicates the FROZEN schema `manifest/coverage-manifest.schema.yaml` against the v2 Wave 0 L2 coverage-state contract specification (`docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md`) under strict-P3 certification criteria and the D.2 correctness lens.

## Constraint Verification Matrix

| # | L2 Spec / Alignment Constraint | Spec Authority (`docs/v2/specs/...`) | Schema Authority (`manifest/coverage-manifest.schema.yaml`) | Alignment Status |
|---|---|---|---|---|
| 1 | **B1 Conditional Gate**: `coverage_complete: true` requires `diff_quiet_predicate` (`quiet: true`), `governed_code_pathspec`, and `path_coverage`, while forbidding `sha_ack_override`. | §3 item 4, §3.2 | Lines 96–101 (body contract allocation) & Spec §3 structural tail rules | **Conforms** — Fail-closed affirmative proof structural rule properly defined for body schema tail. |
| 2 | **B2 Conditional Gate**: Forces `coverage_complete: false` whenever `sha_ack_override` is present. | §3 item 3, §6 (table) | Spec §6 item 2 structural tail rules | **Conforms** — Prevents override coexistence with strict `coverage_complete: true`. |
| 3 | **Disposition Enum**: Constrained strictly to `{re-review, downgrade-from-strict-p3}` with no strict-bypass value. | §6 item 1 | Spec §6 disposition enum specification | **Conforms** — Enforces no-bypass structural constraint. |
| 4 | **Canonical Digest Injectivity**: Preimages for `reviewed_tree_digest`, `base_tree_digest`, and `review_scope_digest` are injective (NUL-delimited tree listings and length-prefixed scope). | §7.1 (B3 & P1 fix) | Lines 75–88 (`reviewed_tree_digest`, `review_scope_digest`, `base_tree_digest`) | **Conforms** — Prevents preimage aliasing across arbitrary pathspec and tree bytes. |
| 5 | **Structural Home Constraints**: Regex `^sha256:[0-9a-f]{64}$`, FK to L1 `run_id`, and `additionalProperties: false`. | §1, §2 | Lines 37 (`additionalProperties`), 45–47 (`sha256`), 49–56 & 63–64 (`run_id` FK) | **Conforms** — Schema spine matches frozen home contract requirements exactly. |

## Deviations and Residual Analysis

No un-adjudicated deviations were identified during static inspection. The schema spine as frozen in `manifest/coverage-manifest.schema.yaml` correctly maintains byte-stability while leaving the body contracts allocated as specified in §1 and §8 of `v2-wave0-l2-coverage-state-contract-spec.md`.

Known already-adjudicated residuals:
- **Digest Injectivity (P1)**: Landed via NUL-delimited listings and length-prefixed scope serializations in §7.1.
- **Empty `path_coverage`**: Documented MINOR in §3.2.
- **Verifier-Layer Enforcement**: Tree-identity resolution (§7.2), per-path uniqueness by key (§1.1), and `docs/` / `review-board/` pathspec exclusion verification (§5) are explicitly assigned to the Wave-1 verifier layer by design.

## Verdict

Approve

Evidence note: verified via static-inspection reading of `manifest/coverage-manifest.schema.yaml` and `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` combined with orchestrator byte-stability verification; evidence_mode is set to `static-inspection`.
