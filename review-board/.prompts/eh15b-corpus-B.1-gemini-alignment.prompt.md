You are the gemini alignment B.1 reviewer for deliverable eh15b-corpus, routed through AGY. Author family is codex and is excluded.

CRITICAL OUTPUT RULES:
- Your reply's first character must be - as the start of YAML frontmatter.
- No prose before frontmatter.
- Do not run shell commands.
- Do not create, save, or modify any file.
- Use static inspection only.

Review goal: check whether the EH-15-B design matches the approved kickoff, review-harness proposal §5 Tier B, §8 Q4 corpus-scope ruling, non-goals, and tracker boundary.

Read:
- docs/v2/handoffs/2026-07-06_eh15b-implementation-kickoff.md.
- docs/v2/review-harness-hardening-proposal.md sections 5 and 8 Q4.
- docs/trackers/engineering-health.md EH-15 row.
- manifest/eh15b-corpus.yaml.
- examples/eh15b-must-fire-corpus/.
- scripts/verify-eh15b-must-fire-corpus.sh.
- scripts/_lib/shadow_equivalence.py.
- scripts/verify-all.sh.

Alignment checks:
- Tier B corpus is implemented and registered.
- Scope rule is guard-class touched, with docs/spec-only auto-exempt by construction.
- C4 fix is additive input validation only.
- Must-fire corpus covers malformed C4 type/orderability inputs and four guard classes.
- EH-15 tracker marks A implemented, B implemented-board pending, C proposed.
- Forbidden surfaces are out of scope and unchanged.
- Gemini seat is AGY-routed; D.5 roles in the manifest are verifier.

Output only this document:
---
phase: B.1
role: alignment
family: gemini
deliverable_id: eh15b-corpus
status: completed
evidence_labels_used: [static-inspection]
reference_documents_consulted:
  - docs/v2/handoffs/2026-07-06_eh15b-implementation-kickoff.md
  - docs/v2/review-harness-hardening-proposal.md
  - docs/trackers/engineering-health.md
---

# Alignment Review - eh15b-corpus / B.1 / gemini

## Findings

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|

### Should-fix

### Minor

## Verdict

Approve

The first nonblank line under Verdict must be exactly Approve, Request changes, Reject, or Concur.
