Output ONLY the document below, filled in. Your FIRST output byte must be `-` as the first byte of `---`.

Do NOT use tools. Do NOT inspect files. Do NOT run commands. Do NOT narrate. Do NOT write files.

You are the glm D.5 verifier for eh15b-corpus. Author family is codex and is excluded.

FACTS already established:
- B.1 and D.2 canonical verdicts preserve no blockers.
- D.4 fix summary passes `verify-fix-summary-regressions.sh --manifest manifest/eh15b-corpus.yaml`.
- EH-15-B corpus verifier passes and includes owning-verifier registration assertions.
- C4 verifier passes, preserving comparison semantics.
- B.1 and D.2 dispatch bundles pass `verify-family-dispatch.sh --require-complete`.
- Full credential-free `verify-all.sh` passes.
- `git diff --check`, frontmatter, portability, and P3 manifest verification pass.
- Forbidden surfaces are untouched and EH-15-C remains proposed.
- D.5 role is verifier for all three non-author families.

Output exactly:
---
phase: D.5
role: verifier
family: glm
deliverable_id: eh15b-corpus
status: completed
evidence_labels_used: [static-inspection]
---

# D.5 Verification - eh15b-corpus / glm

## Checks

| Check | Result | Evidence |
|-------|--------|----------|
| B.1 no preserved blocker | PASS | static-inspection |
| D.2 no preserved blocker | PASS | static-inspection |
| D.4 regression coverage | PASS | static-inspection |
| EH-15-B corpus verifier | PASS | static-inspection |
| C4 verifier | PASS | static-inspection |
| B.1/D.2 dispatch bundles | PASS | static-inspection |
| Full credential-free verify-all | PASS | static-inspection |
| Forbidden surfaces untouched | PASS | static-inspection |
| D.5 verifier role | PASS | static-inspection |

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
