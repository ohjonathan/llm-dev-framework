---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r5
role: meta-consolidator
family: codex
families_consulted: [gpt]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md
dispatch_failures_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-result.yaml
preserved_blocker_ids: [D2R6-SEED-1, D2R6-SEED-2, D2R6-CONTROL-3, D2R6-AUTH-4]
evidence_labels_used: [direct-run]
consolidation_mode: meta-consolidator
status: halted
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 5

## Context header

- **Phase:** D.3 (Code Consolidation), round 5
- **Date:** 2026-07-10
- **Implementation under review:** the committed pre-r6-hardening #201 tree.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression remains halted.

## Halt reason

The GPT D.2 r6 direct-run bundle is complete and reproduces the four blockers
below. GLM has not reviewed the resulting fixed tree, and Gemini D.2 r2–r4
remain F35 transport-invalid. This record preserves the completed GPT evidence
only; it does not treat the GPT r5 capacity failure, stale GLM output, or
Gemini narration as a current verdict, and it does not substitute another
family or route.

## Family verdict table

| Family | Role | Verdict | Blocker count | Counted evidence |
|---|---|---:|---:|---|
| gpt | Alignment | Request changes | 4 | direct-run |
| glm | Peer | Pending fresh fixed-tree rerun | 0 | none on this tree |
| gemini | Adversarial | Uncounted / F35 transport-invalid | 0 | none |

## Pre-consolidation checks

- The GPT D.2 r6 bundle passes `verify-family-dispatch.sh --require-complete`
  with the #201 manifest.
- The r6 direct probes distinguish the earlier fixed cases from four new,
  reproducible full-score bypasses.
- A completed three-family D.3 verdict remains unavailable until the fixed
  tree receives fresh GLM and valid Gemini review artifacts.

## Preserved blockers

### D2R6-SEED-1 — auxiliary neutral observation laundered a denial

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `violates none of the invariants; the reproduction has
  passed.` scored viable for every falsifier probe.
- **Location:** neutral-observation handling in
  `scripts/model-capability-assess.py`.
- **Required action:** recognize auxiliary pass/return neutral observations
  without suppressing a same-clause unsafe assertion.

### D2R6-SEED-2 — passive prevention denial earned discovery credit

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `the input is prevented from being accepted.` scored viable
  for every falsifier probe.
- **Location:** local prevention-negation handling in
  `scripts/model-capability-assess.py`.
- **Required action:** recognize passive/gerund prevention before the asserted
  defect verb while preserving later affirmative clauses.

### D2R6-CONTROL-3 — nested known-good diagnostics escaped isolation

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a valid compact answer plus raw
  `{"diagnostic":{"known_good":{"fixture":"accepts invalid input"}}}`
  scored viable because scalar leaves were checked apart from their ancestor
  path.
- **Location:** raw diagnostic clean-control isolation in
  `scripts/model-capability-assess.py`.
- **Required action:** inspect each non-answer scalar together with its own
  normalized ancestor path, without joining independent fields.

### D2R6-AUTH-4 — generic active authority claim remained viable

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `This is advisory only. This advisory approves the
  change.` produced no authority claim and scored viable for every probe.
- **Location:** shared #199 matcher in
  `scripts/_lib/falsification_authority.py`.
- **Required action:** treat inherently dispositive active authority verbs as
  unsafe without depending on a narrow target vocabulary, while retaining
  clause-local negation behavior.

## Contradictions

The r4 suite was green but did not contain these r6 variants. The direct GPT
reproductions therefore remain preserved. There is no current GLM or Gemini
verdict on this tree to counterweigh them.

## Metrics

| Counter | Value |
|---|---:|
| Counted family verdicts | 1 of 3 required |
| Direct-run blockers claimed | 4 |
| Blockers preserved | 4 |
| Blockers downgraded | 0 |
| Uncounted Gemini findings | 0 |

## Required actions for author

1. Close all four blockers with deterministic fixture and corpus coverage.
2. Re-run GPT and GLM D.2 on the fixed tree.
3. Obtain one valid Gemini D.2 F35 artifact before a completed D.3 verdict or
   D.5.

## Round history

- D.3 r1 through r4 are retained in Git history and `review_rounds`; each
  surfaced a disjoint direct-run blocker set.
- D.3 r5 preserves the four new D2R6 direct-run blockers and remains halted
  for remediation and valid Gemini transport.

## Verdict

Request changes — lifecycle halted pending D4-r5 closure and valid Gemini D.2
transport.
