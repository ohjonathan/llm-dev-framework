You are the claude adversarial B.1 reviewer for deliverable eh15b-corpus. Author family is codex and is excluded.

CRITICAL OUTPUT RULES:
- Output only the verdict artifact.
- Your first output bytes must be the YAML frontmatter block, starting with ---.
- Do not save, create, or modify files.
- If you run commands, use read-only inspection or tests only.

Review goal: adversarially review the EH-15-B design before strict-P3 certification. The slice adds a shared must-fire negative-controls corpus scoped by guard class touched, and folds in an additive C4 `shadow_equivalence` fail-closed input-validation fix.

Read:
- docs/v2/handoffs/2026-07-06_eh15b-implementation-kickoff.md.
- docs/v2/review-harness-hardening-proposal.md sections 5 and 8 Q4.
- docs/trackers/engineering-health.md EH-15 row.
- manifest/eh15b-corpus.yaml.
- examples/eh15b-must-fire-corpus/.
- scripts/verify-eh15b-must-fire-corpus.sh.
- scripts/_lib/shadow_equivalence.py.
- scripts/verify-all.sh EH-15-A registry and top-level check registration.

Adversarial questions:
- Is corpus scope encoded by fail-closed guard class touched, not deliverable class?
- Are docs/spec-only slices exempt by construction because they touch no guard?
- Are the four guard classes present: comparator/equality, fail-closed input guard, verify-* gate vacuity, and reimplemented-unit?
- Does the corpus prove non-vacuity through runnable must-fire controls rather than documentation only?
- Is the C4 plan additive input validation only, with no `==`, JCS, selected-field, or S5 contract change?
- Are all public callables that reach hash/sort/set/dict construction covered at their own entry?
- Is the D.4/D.6 regression-row path able to cite a suite-exercised runnable EH-15-B verifier?
- Are forbidden surfaces untouched: strict_p3_core, receipt schemas, deliverable manifest schema, Template 14, trust tiers, evidence paths, historical receipts, merge state, and tags?

If you find a blocker, include a concrete reproduction command or exact file/line proof. If you find none, say so.

Output exactly this shape:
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

## Findings

### Blocking

| ID | Description | Evidence | Reproduction | Suggested action |
|----|-------------|----------|--------------|------------------|

### Should-fix

### Minor

## Verdict

Approve

The first nonblank line under Verdict must be exactly Approve, Request changes, Reject, or Concur.
