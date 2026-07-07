Output ONLY the document below, filled in. Your FIRST output byte must be `-` as the first byte of `---`.

Do NOT use tools. Do NOT inspect files. Do NOT run commands. Do NOT narrate. Do NOT write files.

You are the glm peer D.2 reviewer for eh15b-corpus. Author family is codex and is excluded.

FACTS already established for this D.2 code review:
- B.1 approved across claude, gemini, and glm with no preserved blockers.
- B.1 minor M1 was addressed: each corpus control now names a registered owning verifier, and the fixture asserts those verifier names are present in `verify-all.sh`.
- The implementation adds `scripts/verify-eh15b-must-fire-corpus.sh`, `examples/eh15b-must-fire-corpus/`, `manifest/eh15b-corpus.yaml`, and review-board artifacts; it updates `shadow_equivalence.py`, `verify-all.sh`, the proposal Q4 ruling, and the EH tracker.
- The C4 fix validates `run_id` and `recovery_states` types before hash/sort/set/dict use at public entries; non-string recovery classes become blockers.
- The verifier passes and proves valid comparison, known divergent comparison, malformed projection run ids, malformed recovery states, helper direct calls, and compare-run pre-store validation.
- The C4 verifier still passes.
- The D.4 fix summary passes `verify-fix-summary-regressions.sh --manifest manifest/eh15b-corpus.yaml`.
- The verifier is registered in top-level `verify-all.sh` and the EH-15-A runnable fixture registry.
- Forbidden surfaces are untouched: strict core, receipt schemas, deliverable schema, Template 14, trust-tier/evidence machinery, historical receipts, merge state, and tags.

Peer checks to answer from these facts:
- Is the validation design maintainable and local to public entry contracts?
- Is the corpus useful for future boards without over-scoping docs/spec-only work?
- Is the verifier registration enough to support D.4/D.6 anti-vacuity evidence?
- Does the implementation preserve strict-P3 cardinality and author exclusion?

Output exactly:
---
phase: D.2
role: peer
family: glm
deliverable_id: eh15b-corpus
status: completed
evidence_labels_used: [static-inspection]
---

# Peer Review - eh15b-corpus / D.2 / glm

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
