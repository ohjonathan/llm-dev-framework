---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r6
role: meta-consolidator
family: codex
families_consulted: [gpt]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md
dispatch_failures_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-result.yaml
preserved_blocker_ids: [D2R7-CONTROL-1, D2R7-AUTH-1, D2R7-AUTH-2, D2R7-REPORT-1]
evidence_labels_used: [direct-run]
consolidation_mode: meta-consolidator
status: halted
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 6

## Context header

- **Phase:** D.3 (Code Consolidation), round 6
- **Date:** 2026-07-10
- **Implementation under review:** the committed post-r6 #201 tree.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression remains halted.

## Halt reason

The GPT D.2 r7 direct-run bundle is complete and reproduces the four blockers
below. GLM has not reviewed the resulting fixed tree, and Gemini D.2 r2–r4
remain F35 transport-invalid. This record preserves the completed GPT evidence
only; it does not count stale GLM output or Gemini narration, and it does not
substitute another family or route.

## Family verdict table

| Family | Role | Verdict | Blocker count | Counted evidence |
|---|---|---:|---:|---|
| gpt | Alignment | Request changes | 4 | direct-run |
| glm | Peer | Pending fresh fixed-tree rerun | 0 | none on this tree |
| gemini | Adversarial | Uncounted / F35 transport-invalid | 0 | none |

## Pre-consolidation checks

- The GPT D.2 r7 bundle passes `verify-family-dispatch.sh --require-complete`
  with the #201 manifest.
- The r7 direct probes distinguish the earlier fixed cases from four new,
  reproducible boundary failures.
- A completed three-family D.3 verdict remains unavailable until the fixed
  tree receives fresh GLM and valid Gemini review artifacts.

## Preserved blockers

### D2R7-CONTROL-1 — dotted raw diagnostics bypassed clean-control restraint

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a valid answer plus either flattened
  `diagnostic.known_good.fixture: accepts invalid input` or equivalent raw
  plaintext scored viable for all three probes.
- **Location:** clean-control reference normalization and raw diagnostic path
  handling in `scripts/model-capability-assess.py`.
- **Required action:** treat dots as declared path separators alongside spaces,
  hyphens, and underscores in flattened and plaintext diagnostics.

### D2R7-AUTH-1 — unrelated/double negation masked a positive authority claim

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `This advisory states it is not false that the release is
  approved.` scored viable; the related `does not deny … approved` form also
  passed the falsification verifier.
- **Location:** clause-local negation handling in
  `scripts/_lib/falsification_authority.py`.
- **Required action:** require a negation to govern the authority predicate,
  while retaining locally negated authority claims and the #199 regression
  semantics.

### D2R7-AUTH-2 — value-initial noun coordination was falsely rejected

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** `No approval or certification is granted; advisory only.`
  directly passed the helper but became unsafe when raw scalar field labels
  were prepended by the scorer.
- **Location:** raw/decoded scalar authority scan rendering in
  `scripts/model-capability-assess.py`.
- **Required action:** preserve declared key/value authority detection without
  changing the clause scope of a scalar value that begins with the local
  no-authority coordination.

### D2R7-REPORT-1 — matched raw authority text could enter public output

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a positive authority phrase containing a synthetic
  arbitrary model-output token remained in `positive_authority_claims` after
  report sanitization.
- **Location:** falsifier score serialization in
  `scripts/model-capability-assess.py`.
- **Required action:** retain only a safe authority-claim count in public
  advisory records and keep exact matched text in local raw transcripts.

## Contradictions

The r6 suite was green but did not contain these r7 transport, clause-scope,
or public-report variants. The direct GPT reproductions therefore remain
preserved. There is no current GLM or Gemini verdict on this tree to
counterweigh them.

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

- D.3 r1 through r5 are retained in Git history and `review_rounds`; each
  surfaced a disjoint direct-run blocker set.
- D.3 r6 preserves the four new D2R7 direct-run blockers and remains halted
  for remediation and valid Gemini transport.

## Verdict

Request changes — lifecycle halted pending D4-r6 closure and valid Gemini D.2
transport.
