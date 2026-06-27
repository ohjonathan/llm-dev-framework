---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave0-l2-readj
status: completed
---

# D.2 Schema Correctness Review — coverage-manifest-v1 (W0-L2 re-adjudication)

Audit target: `manifest/coverage-manifest.schema.yaml` (byte-unchanged vs origin/main; FROZEN — no edits proposed).
Cross-checked against `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (§1.1, §3/§3.2, §6, §7.1).

## Findings

| id | file:line | severity | authority | note |
|----|-----------|----------|-----------|------|
| F1 | manifest/coverage-manifest.schema.yaml:568-588 | pass | B1 / spec §3 item4, §3.2 | B1 `if/then` fires iff `coverage_complete` present AND `const: true` (correct `properties`+`required` guard so bare-true is the trigger). `then` REQUIRES `diff_quiet_predicate`, `governed_code_pathspec`, `path_coverage`; `not: required:[sha_ack_override]` forbids override; sub-schema pins `diff_quiet_predicate.quiet: const true` + `required:[quiet]`. No bare-true path validates. Correct. |
| F2 | manifest/coverage-manifest.schema.yaml:545-553 | pass | B2 / spec §6 table | B2 `if/then` fires iff `sha_ack_override` present; `then` imposes `coverage_complete: const false` (no `required:[coverage_complete]`, so absent remains valid — matches §6 "present+absent ⇒ ✅"). Coexistence `coverage_complete:true`+override is independently rejected by both B2 (`const:false`) and B1 (`not:required:[sha_ack_override]`). Correct double cover. |
| F3 | manifest/coverage-manifest.schema.yaml:363-366 | pass | spec §6 item1, §3.2 | `sha_ack_override.disposition` enum = `{re-review, downgrade-from-strict-p3}` exactly; no third/bypass value. Matches spec §6 line 253-255. Correct. |
| F4 | manifest/coverage-manifest.schema.yaml:391-440, 47-87 | pass | spec §7.1 (P1) | `reviewed_tree_digest` / `base_tree_digest` descriptions encode NUL-delimited `<mode> NUL <type> NUL <object> NUL <path> NUL` listing algorithm; `review_scope_digest` encodes length-prefixed `<len(kind_bytes)> LF <kind_bytes> LF <len(pathspec_bytes)> LF <pathspec_bytes>` with combined-set byte sort; `reviewed_blob_digest` = raw `cat-file blob` bytes. Header (L47-87) documents P1 injectivity fix landed. Schema validates digest SHAPE; byte-level preimage construction is Wave-1 verifier concern by design (W0-L2 freezes shape only). Correct as encodable. |
| F5 | manifest/coverage-manifest.schema.yaml:111, 92, 113-119, 379-380, 101, 173, 218, 255, 318 | pass | spec §2, §1, §8 | Hash pattern `^sha256:[0-9a-f]{64}$` (L111). `run_id` required at top level (L92,379) + described as FK to L1 run-state-v1 with no-orphan rule (L113-119). `additionalProperties:false` at top-level (L101) and every nested object: `governed_code_pathspec` (L173), `path_coverage_detail` (L218), `diff_quiet_predicate` (L255), `sha_ack_override` (L318). No `evidence_trust_tier` key anywhere. Correct. |
| R1 | manifest/coverage-manifest.schema.yaml:467-470 | minor (known) | spec §1.1, §3.2 | `path_coverage` is an array with `uniqueItems:true` but no `minItems`. B1 (L578) requires PRESENCE of `path_coverage`, not non-emptiness — an empty `[]` would satisfy B1's presence clause. Documented MINOR (per review brief); Wave-1 derive/recompute (§3) catches the gap at gate time. Not a new blocker. |
| R2 | manifest/coverage-manifest.schema.yaml:204-212, 141-143, 188-197 | info (known) | spec §1.1, §7.2, §5 | Per-path `path` unique-by-key, `git_object_name` ⇒ tree-identity (`git cat-file -t == tree`), and docs/** + review-board/** exclusion are VERIFIER-layer (Wave-1) rules by design — draft-07 cannot express uniqueBy-key; regex cannot distinguish tree vs commit OID; exclusion-form precision is gate semantics. Schema applies strongest draft-07 encodable guard (`uniqueItems:true`, shape regex, `exclude.minItems:1`). Not blockers. |
| R3 | manifest/coverage-manifest.schema.yaml:47-87, 391-440 | info (known) | spec §7.1 P1 | Digest-injectivity P1 fix (NUL tree delimiters + length-prefixed scope) is landed in prose/field descriptions; the canonical-preimage construction is a documented Wave-1 verifier contract, not a schema-checkable assertion. Witness: `examples/v2-wave0-l2-digest-injectivity-fixture.py` (per spec L474-477). Not a new blocker. |

## Verdict

Approve

Schema is correct as written. B1 (proof-required for `coverage_complete:true`) and B2 (override ⇒ `coverage_complete:false`) conditionals are structurally sound and mutually reinforcing; disposition enum is exactly the two value set; canonical-digest preimage encodings (NUL-delimited tree listings, length-prefixed scope, raw blob bytes) are correctly mirrored from spec §7.1 with the P1 injectivity fix landed; hash pattern, FK-to-L1 `run_id`, and `additionalProperties:false` at top level + every nested object all hold. Only the previously-adjudicated residuals remain (empty `path_coverage` MINOR; per-path-uniqueness / tree-identity / docs+review-board-exclusion / byte-level digest construction delegated to Wave-1 verifier by design). No genuine new correctness blocker identified; the frozen file should remain byte-unchanged.
