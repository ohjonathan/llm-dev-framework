---
phase: B.1
role: adversarial
family: claude
deliverable_id: eh15b-corpus
status: completed
evidence_labels_used: []
---

# Adversarial Review - eh15b-corpus / B.1 / claude

## Attack surfaces

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| Corpus scope encoded by deliverable-class instead of guard-class-touched | Yes | `corpus.py` `SCOPE_RULE`/`EXEMPT_BY_CONSTRUCTION`; proposal §8 Q4 | Guard-class-touched; no static exemption list. No finding. |
| Docs/spec-only slices not exempt by construction | Yes | `EXEMPT_BY_CONSTRUCTION`; `test_corpus_metadata` asserts `docs-only/spec-only` string | Exempt because they touch no listed guard. No finding. |
| Missing one of the four guard classes | Yes | `test_corpus_metadata` asserts `set(controls)==expected`; fixture run | All four present + asserted. No finding. |
| Non-vacuity is documentation-only, not runnable | Yes | Ran `verify-eh15b-must-fire-corpus.sh` (RC=0); traced neuter of `_require_str`/`_validate_projection_array` | Type/orderability controls are runnable must-fire (removing a guard makes `expect_error` FAIL); referenced controls are suite-run by verify-c4 / verify-fix-summary-regressions. No finding. |
| C4 fix changes `==`/JCS/selected-field/S5 semantics | Yes | `git diff origin/main -- scripts/_lib/shadow_equivalence.py`; `verify-c4-shadow-equivalence.sh` (RC=0) | Only added validation helpers + entry calls; comparison path unchanged; C4 still passes. No finding. |
| A public callable reaching hash/sort/set/dict lacks own-entry validation | Yes | Diff of `canonical_bytes`, `classify_divergences`, `compare_projections`, `compare_run`, `recovery_class_blocker`, `_validate_event_shape` | Each validates run_id/recovery types at its own entry before the op; `compare_run` validates before touching store (fixture `ExplodingStore` not touched). No finding. |
| D.4/D.6 regression row cannot cite a suite-exercised runnable verifier | Yes | `git diff origin/main -- scripts/verify-all.sh` | Registered in top-level `checks=()` AND `eh15a_regression_fixtures` (expect exit-0). No finding. |
| Forbidden surfaces touched (strict_p3_core, receipt/manifest schemas, Template 14, trust tiers, evidence paths, historical receipts, merge state, tags) | Yes | `git diff --name-only origin/main -- <forbidden>` (empty); `git status` | No forbidden path modified; changed files within `allowed_paths`; no tag/merge state change. No finding. |

## Findings

### Blocking

None. The design resolves §8 Q4 by guard-class-touched scope, the four classes are present and asserted, the new fail-closed input guards are runnable must-fire controls, the C4 fix is additive (verified: `verify-c4-shadow-equivalence.sh` RC=0 with the fix in place), and every forbidden surface is byte-unchanged (`git diff --name-only origin/main -- scripts/_lib/strict_p3_core.py manifest/lifecycle-receipt-inventory.schema.yaml manifest/deliverable-manifest.schema.yaml templates/14-fix-summary.md` returns empty).

| ID | Description | Evidence | Reproduction | Suggested action |
|----|-------------|----------|--------------|------------------|
| — | — | — | — | — |

### Should-fix

None.

### Minor

| ID | Description | Evidence | Suggested action |
|----|-------------|----------|------------------|
| M1 | For three of the four classes (`comparator/equality`, `verify-* gate vacuity`, `reimplemented-unit`) the corpus proves presence by path-exists + a substring `needle` grep, not by asserting the referenced control is suite-registered. A control gutted while keeping its function-name/comment string would still satisfy `test_corpus_metadata`. Mitigated because each referenced control is independently run by `verify-c4-shadow-equivalence.sh` / `verify-fix-summary-regressions.sh` (both in `verify-all.sh`), so a gutted control fails there — defense-in-depth, not vacuity. | `corpus.py` `CONTROL_CLASSES[*].needle`; `scripts/verify-c4-shadow-equivalence.sh:45`; `scripts/verify-all.sh` checks array | Optionally have the corpus assert the referenced control's owning verifier is registered in `verify-all.sh` (not just that the needle string exists). Non-blocking. |
| M2 | `_validate_recovery_states` enforces `recovery_class` is a `str` but not membership in `RECOVERY_CLASSES`; the kickoff worded that as "ideally". This is correct by design — enum enforcement stays in `recovery_class_blocker`, which fires as a `passed=False` BLOCKER rather than raising, preserving the report model. Noting only to confirm it is intentional, not a leak. | `shadow_equivalence.py` `_validate_recovery_states` vs `recovery_class_blocker` unrecognized-class branch | No action. |

## Verdict

Approve
