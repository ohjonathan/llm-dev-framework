Output ONLY the document below, filled in. Your FIRST output byte must be `-` as the first byte of `---`.

Do NOT use tools. Do NOT inspect files. Do NOT run commands. Do NOT narrate. Do NOT write files.

You are the glm peer B.1 reviewer for eh15b-corpus. Author family is codex and is excluded.

FACTS already established for this B.1 design review:
- The slice is EH-15-B Tier B: shared must-fire negative-controls corpus plus folded-in C4 fail-closed input validation.
- Corpus scope is by guard class touched, not deliverable class. Docs/spec-only slices are exempt by construction because they touch no guard.
- The corpus records four guard classes: comparator/equality, fail-closed input guard, verify-* gate vacuity, and reimplemented-unit.
- The C4 fix is additive validation only: no equality, JCS, selected-field, or S5 contract change.
- Public entry validation covers projection event `run_id`, `compare_run` `run_id`, `recovery_states` key/value types, canonical helper entry, divergence classification entry, projection comparison entry, compare-run entry, and recovery-class blocker entry.
- Must-fire controls exercise malformed type/orderability inputs and fail closed through `scripts/verify-eh15b-must-fire-corpus.sh`.
- The verifier is registered in `verify-all.sh` and as a runnable EH-15-A regression fixture so D.4/D.6 can cite suite-exercised coverage.
- Scope excludes strict core, trust-tier/evidence machinery, receipt schemas, frozen contracts, historical receipts, Template 14, merge state, and tags.

Peer checks to answer from those facts:
- Is the guard-class scope rule clear enough for later boards?
- Is the corpus small but representative?
- Is the C4 validation boundary additive and maintainable?
- Is D.4/D.6 regression-row coverage grounded in a runnable verifier?
- Does the manifest roster preserve strict-P3 family cardinality and author exclusion?

Output exactly:
---
phase: B.1
role: peer
family: glm
deliverable_id: eh15b-corpus
status: completed
evidence_labels_used: [static-inspection]
---

# Peer Review - eh15b-corpus / B.1 / glm

## Findings

### Blocking

| ID | Description | Evidence | Suggested action |
|----|-------------|----------|------------------|
| | none | static-inspection | none |

### Should-fix

None.

### Minor

None.

## Verdict

Approve

The first nonblank line under Verdict must be exactly Approve, Request changes, Reject, or Concur.
