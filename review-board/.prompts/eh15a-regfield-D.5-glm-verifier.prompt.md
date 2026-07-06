Output ONLY the document below, filled in. Your FIRST output byte must be `-` as the first byte of `---`.

Do NOT use tools. Do NOT inspect files. Do NOT run commands. Do NOT narrate. Do NOT write files.

You are the glm D.5 verifier for eh15a-regfield. Author family is codex and is excluded.

Artifact path: review-board/eh15a-regfield-D.5-glm-verifier.md.

FACTS already established for this D.5 verification:
- B.1 canonical verdict preserves no blockers.
- D.2 canonical verdict preserves no blockers.
- The D.4 fix summary contains EH-15-A Regression Coverage rows naming real suite-run fixtures.
- Local direct verification already passed: shell syntax, D4 manifest check, D6 pass fixture, D6 absent/unrun and missing-row fail fixtures, frontmatter, portability, and full credential-free suite.
- D6 cert is bound to the D4 check: for v2.0.0+ manifests with a fix summary, the gate requires the D4 regression coverage row and runs the D4 check against the effective manifest before lifecycle closure.
- Negative controls fail closed: absent/unrun D4, code-touching non-code, absent/unrun D6, and missing-row D6.
- Tier A scope is intact: core, evidence/trust machinery, receipt schemas, frozen contracts, historical receipts, and non-fix-summary templates are untouched.
- Claude D.5 is the direct-run verifier; this GLM verifier may rely on static-inspection facts.

Output exactly:
---
phase: D.5
role: verifier
family: glm
deliverable_id: eh15a-regfield
status: completed
evidence_labels_used: [static-inspection]
---

# D5 Verification - eh15a-regfield / glm

## Checks

| Check | Result | Evidence |
|-------|--------|----------|
| B1 has no preserved blocker | PASS | static-inspection |
| D2 has no preserved blocker | PASS | static-inspection |
| D4 coverage names suite-run fixtures | PASS | static-inspection |
| D6 cert is bound to D4 check | PASS | static-inspection |
| Negative controls fail closed | PASS | static-inspection |
| Tier A scope intact | PASS | static-inspection |

## Findings

### Blocking

| ID | Description | Evidence | Required action |
|----|-------------|----------|-----------------|
| | none | static-inspection | none |

### Should-fix

None.

## Verdict

Approve

The first nonblank line under Verdict must be exactly Approve, Request changes, Reject, or Concur.
