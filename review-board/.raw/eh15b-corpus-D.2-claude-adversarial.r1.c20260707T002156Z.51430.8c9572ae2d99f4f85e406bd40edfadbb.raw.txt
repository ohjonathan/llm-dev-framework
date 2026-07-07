---
phase: D.2
role: adversarial
family: claude
deliverable_id: eh15b-corpus
status: completed
evidence_labels_used: [direct-run]
---

# Adversarial Review - eh15b-corpus / D.2 / claude

## Attack surfaces

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| Malformed projection `run_id` leaks bare TypeError | Yes | EH-15-B fixture and ordering audit | Fails closed before set/sort use |
| Malformed `recovery_states` key/value or empty mapping | Yes | EH-15-B fixture with unhashable key, non-string value, and `{}` | Fails closed with `ShadowEquivalenceError` |
| `compare_run` touches store before validating `run_id` | Yes | `ExplodingStore` fixture | Store remains untouched |
| `recovery_class_blocker` direct call leaks on non-string inputs | Yes | EH-15-B fixture direct calls | Bad run id raises; bad class returns blocker |
| Verifier is vacuous | Yes | Mutant/unguarded-library proof | Fixture fails when guard is neutered |
| C4 equality/JCS/selected-field/S5 semantics changed | Yes | C4 verifier and diff audit | Unchanged |
| Corpus scope is deliverable-class based | Yes | Corpus metadata, README, proposal Q4 | Guard-class scope encoded |
| D.4/D.6 regression-row evidence is not suite-exercised | Yes | `verify-all.sh` top-level and EH-15-A registry entries | Runnable verifier is registered |
| Forbidden surfaces or EH-15-C overclaim | Yes | Diff/scope audit | No forbidden path touched; C remains proposed |

## Findings

### Blocking

| ID | Description | Evidence | Reproduction | Suggested action |
|----|-------------|----------|--------------|------------------|
| | none | direct-run | none | none |

### Should-fix

None.

### Minor

None.

## Verdict

Approve
