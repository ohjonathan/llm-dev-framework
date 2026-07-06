Output ONLY the document below, filled in. Your FIRST output byte must be `-` as the first byte of `---`.

Do NOT use tools. Do NOT inspect files. Do NOT run commands. Do NOT narrate. Do NOT write files.

You are the glm peer B.1 reviewer for eh15a-regfield. Author family is codex and is excluded.

FACTS already established for this B.1 design review:
- The slice is EH-15-A Tier A only: it adds D4 Regression Coverage to the fix-summary template, a D4 check, a D6 strict gate hook, and self-test fixtures.
- Fixture identifiers are repo-relative paths or script names that the suite visibly exercises.
- The D6 hook is certification-bound for v2.0.0+ manifests with a fix summary; it requires a D4 regression row and invokes the D4 check before lifecycle closure.
- The forward-only rule is content-based, not merge-base based.
- The prose escape hatch is exact-string only for non-code fixes and has a contradiction check against cited commits.
- Positive fixtures and must-fail absent/unrun controls exist.
- The tracker marks only A implemented; B/C remain proposed.
- Scope excludes strict core, trust-tier/evidence machinery, receipt schemas, frozen contracts, historical receipts, and templates other than the fix-summary template.

Peer checks to answer from those facts:
- Is the design clear and implementable?
- Is the fixture id scheme grounded in what the suite actually exercises?
- Is the D6 hook certification-bound?
- Is the code-vs-prose boundary crisp?
- Are the negative controls non-vacuous?
- Does the tracker avoid overclaiming?

Output exactly:
---
phase: B.1
role: peer
family: glm
deliverable_id: eh15a-regfield
status: completed
evidence_labels_used: [static-inspection]
---

# Peer Review - eh15a-regfield / B.1 / glm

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
