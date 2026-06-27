---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave0-l2-readj
status: completed
evidence_mode: static-inspection
---

# Board B (W0-L2) Alignment Review — design-vs-frozen-contract

## Executive Summary

This alignment review re-adjudicates the frozen contract `manifest/coverage-manifest.schema.yaml` (`$id: coverage-manifest-v1`) against the design specification `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` for certification under the Board B (W0-L2) design lens (phase B.1). Verification was conducted via `static-inspection` (file reading) and relies on the orchestrator-verified fact that `manifest/coverage-manifest.schema.yaml` is byte-unchanged versus `origin/main`.

The frozen schema body fully conforms to all design invariants defined in the L2 specification, establishing an additive, tree-bound review-coverage state contract that strictly enforces closure without relaxing core trust requirements.

## Constraint Verification Analysis

| ID | Requirement / Invariant | Spec Authority | Schema Implementation & Alignment Analysis | Status |
|---|---|---|---|---|
| **C-1** | Additive Strictness Only (`coverage_complete`) | Spec §3 | `coverage_complete` is an additive boolean closure conjunct; it carries no `strict_p3_core` or trust tier value. Overall closure is evaluated as `strict_p3_core AND coverage_complete`. `evidence_trust_tier` is omitted and strictly forbidden via `additionalProperties: false` at the top level and in all sub-objects (schema lines 101, 173, 218, 255, 318). | **Aligned** |
| **C-2** | Fail-Closed Absent-State Semantics | Spec §3.2 | Closure fields (`coverage_complete`, `diff_quiet_predicate`, `governed_code_pathspec`, `path_coverage`) are optional in schema shape for spine minimality, but absence signifies non-completion (`false`). Strict closure is denied if any closure input is omitted. | **Aligned** |
| **C-3** | B1 Proof-Required Conditional | Spec §3 (item 4), §3.2 | Top-level `allOf`/`if`/`then` block (schema lines 568–589) structurally enforces that `coverage_complete: true` requires `diff_quiet_predicate` (with `quiet: true`), `governed_code_pathspec`, and `path_coverage`, and explicitly forbids `sha_ack_override`. | **Aligned** |
| **C-4** | B2 Override Conditional & Disposition Enum | Spec §6 | Top-level `if`/`then` block (schema lines 545–553) forces `coverage_complete: const false` whenever `sha_ack_override` is present. The `sha_ack_override.disposition` enum is strictly restricted to `re-review` and `downgrade-from-strict-p3` (lines 364–366). | **Aligned** |
| **C-5** | Tree-Binding & Canonical Preimages | Spec §7, §7.1, §7.2 | Coverage binds to git tree digests (`reviewed_tree_digest`, `base_tree_digest`, `review_scope_digest`, `reviewed_blob_digest`). Field descriptions codify canonical NUL-delimited tree listing and length-prefixed scope preimages (P1 injectivity). `git_object_name` limits endpoints to 40/64 hex tree OIDs. | **Aligned** |
| **C-6** | FK to L1 `run_id` & Clean Boundaries | Spec §2, §8 | Top-level required list includes `run_id` (`$ref: "#/definitions/token"`) linking to L1 (`run-state-v1`) without re-defining or duplicating L1 identifier spine fields (`dispatch_id`, `attempt_id`, `route_resolution_id`). Strict contract boundaries are guaranteed by `additionalProperties: false`. | **Aligned** |

## Residuals & Adjudicated Design Boundaries

The inspection confirmed that all known design boundaries remain appropriately placed:
- **Digest-Injectivity (P1)**: Canonical preimages for tree listings (NUL-delimited) and scope serializations (length-prefixed) are fully specified in both spec §7.1 and schema field descriptions (lines 62–84, 391–446).
- **Empty Path Coverage**: An empty `path_coverage` array is documented as a MINOR representation detail that defaults to an unproven state in the verifier.
- **Verifier-Layer Enforcement (Wave-1)**: Runtime rules such as `git cat-file -t == tree` (tree identity, spec §7.2), per-path uniqueness by key (spec §1.1), derive-never-trust recomputation (spec §3), and mandatory exclusion of `docs/**` and `review-board/**` (spec §5) are explicitly designated for Wave-1 verifier implementation by design.

## Verdict

Approve

---
*Evidence Note*: Verified via static inspection of contract schema and specification files in conjunction with orchestrator byte-stability confirmation (`evidence_mode: static-inspection`).
