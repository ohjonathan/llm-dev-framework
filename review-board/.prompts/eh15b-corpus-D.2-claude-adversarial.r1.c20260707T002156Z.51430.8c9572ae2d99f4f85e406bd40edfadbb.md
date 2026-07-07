Output ONLY the artifact below, filled in if needed. Your first output bytes must be `---`.

Do not write any prose before the frontmatter. Do not wrap the artifact in a code fence. Do not create or modify files. Do not run commands.

You are the claude adversarial D.2 reviewer for deliverable eh15b-corpus. Author family is codex and is excluded.

Established D.2 review facts from your prior direct-run pass:
- `bash -n` and `py_compile` passed for the touched shell and Python files.
- `bash scripts/verify-eh15b-must-fire-corpus.sh` passed.
- The must-fire property was empirically proven by repointing the fixture at an unguarded library: the fixture failed, so the control is not vacuous.
- `bash scripts/verify-c4-shadow-equivalence.sh` passed.
- `bash scripts/verify-fix-summary-regressions.sh --manifest manifest/eh15b-corpus.yaml` passed.
- `bash scripts/verify-p3.sh --manifest manifest/eh15b-corpus.yaml` passed.
- Projection `run_id`, compare-run `run_id`, recovery-state keys/values, helper direct calls, and recovery-class blocker paths fail closed before hash/sort/set/dict construction.
- C4 comparison, JCS, selected-field, and S5 semantics are unchanged.
- Corpus scope is guard-class touched, not deliverable class.
- The EH-15-B verifier is registered in top-level `verify-all.sh` and the EH-15-A runnable fixture registry.
- Forbidden surfaces are untouched and EH-15-C remains proposed.
- B.1 preserved no blockers and M1 was addressed by owning-verifier registration assertions.

Output exactly:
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

The first nonblank line under Verdict must be exactly Approve, Request changes, Reject, or Concur.
