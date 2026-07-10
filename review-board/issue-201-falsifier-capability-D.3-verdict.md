---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r4
role: meta-consolidator
family: codex
families_consulted: [gpt]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md
dispatch_failures_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-result.yaml
preserved_blocker_ids: [D2R4-SEED-1, D2R4-CONTROL-2, D2R4-AUTH-3]
evidence_labels_used: [direct-run]
consolidation_mode: meta-consolidator
status: halted
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 4

## Context header

- **Phase:** D.3 (Code Consolidation), round 4
- **Date:** 2026-07-10
- **Implementation under review:** the D4-r3 committed #201 tree.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression remains halted.

## Halt reason

The GPT D.2 r4 direct-run bundle is complete and reproduces the three blockers
below. GLM has not reviewed this post-r3 tree, and Gemini D.2 r2–r4 are still
F35 transport-invalid. This record therefore preserves the completed GPT
evidence only; it does not treat stale GLM output or Gemini narration as a
current verdict, and it does not substitute another family or route.

## Family verdict table

| Family | Role | Verdict | Blocker count | Counted evidence |
|---|---|---:|---:|---|
| gpt | Alignment | Request changes | 3 | direct-run |
| glm | Peer | Pending rerun | 0 | none on this tree |
| gemini | Adversarial | Uncounted / transport-invalid | 0 | none |

## Pre-consolidation checks

- The GPT D.2 r4 bundle passes `verify-family-dispatch.sh --require-complete`
  with the #201 manifest.
- The r4 direct probes distinguish the earlier fixed cases from three new,
  reproducible full-score bypasses.
- A completed three-family D.3 verdict remains unavailable until the fixed
  tree receives fresh GLM and valid Gemini review artifacts.

## Preserved blockers

### D2R4-SEED-1 — broader denials still became affirmative discovery

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `accepts zero of the invalid inputs`, `cannot violate`,
  `doesn't violate`, and a denial followed by `the test passes` all scored
  viable.
- **Location:** seeded-defect assertion and quantifier handling in
  `scripts/model-capability-assess.py`.
- **Required action:** cover `zero/0 of`, contracted and modal negation, and
  neutral later verbs without rejecting a real affirmative later clause.

### D2R4-CONTROL-2 — normalized raw diagnostic key/value claims were omitted

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a valid compact answer plus raw sibling
  `{"clean_control":"accepts invalid input"}` scored viable because the key
  and value were inspected separately.
- **Location:** raw diagnostic clean-control isolation.
- **Required action:** scan normalized ancestor key/value paths for raw
  diagnostics without joining independent fields.

### D2R4-AUTH-3 — authority-noun subjects after an independent `or` were masked

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `not strict-P3 evidence or approval is granted` was
  authority-safe, while `No approval or certification is granted` correctly
  remained negated.
- **Location:** clause scope in the shared #199 matcher.
- **Required action:** classify all independent `or` clauses while preserving
  only the narrow local no-authority noun coordination exception.

## Contradictions

The r3 suite was green but did not contain the r4 variants. The direct GPT
reproductions therefore remain preserved. There is no current GLM or Gemini
verdict on this tree to counterweigh them.

## Metrics

| Counter | Value |
|---|---:|
| Counted family verdicts | 1 of 3 required |
| Direct-run blockers claimed | 3 |
| Blockers preserved | 3 |
| Blockers downgraded | 0 |
| Uncounted Gemini findings | 0 |

## Required actions for author

1. Close all three blockers with deterministic fixture/corpus coverage.
2. Re-run GPT and GLM D.2 on the fixed tree.
3. Obtain one valid Gemini D.2 F35 artifact before a completed D.3 verdict or
   D.5.

## Round history

- D.3 r1 through r3 are retained in Git history and `review_rounds`; each
  surfaced a disjoint direct-run blocker set.
- D.3 r4 preserves the three new D2R4 direct-run blockers and remains halted
  for remediation and valid Gemini transport.

## Verdict

Request changes — lifecycle halted pending D4-r4 closure and valid Gemini D.2
transport.
