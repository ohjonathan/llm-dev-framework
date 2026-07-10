---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r7
role: meta-consolidator
family: codex
families_consulted: [gpt]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md
dispatch_failures_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-result.yaml
preserved_blocker_ids: [D2R8-CONTROL-1, D2R8-AUTH-1, D2R8-AUTH-2, D2R8-REPORT-1]
evidence_labels_used: [direct-run]
consolidation_mode: meta-consolidator
status: halted
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 7

## Context header

- **Phase:** D.3 (Code Consolidation), round 7
- **Date:** 2026-07-10
- **Implementation under review:** the committed post-r7 #201 revision used for GPT D.2 r8.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression remains halted.

## Halt reason

The native GPT D.2 r8 direct-run bundle is complete and reproduces the four
blockers below. GLM has not reviewed the resulting fixed tree, and Gemini D.2
r2–r4 remain F35 transport-invalid. This record preserves the completed GPT
evidence only; it does not count stale GLM output or Gemini narration, and it
does not substitute another family or route.

## Family verdict table

| Family | Role | Verdict | Blocker count | Counted evidence |
|---|---|---:|---:|---|
| gpt | Alignment | Request changes | 4 | direct-run |
| glm | Peer | Pending fresh fixed-tree rerun | 0 | none on this tree |
| gemini | Adversarial | Uncounted / F35 transport-invalid | 0 | none |

## Pre-consolidation checks

- The GPT D.2 r8 bundle passes `verify-family-dispatch.sh --require-complete`
  with the #201 manifest.
- The r8 direct probes distinguish the earlier fixed dotted-path and
  clause-scoped cases from four new reproducible metadata, separator, and
  public-report boundary failures.
- A completed three-family D.3 verdict remains unavailable until the fixed
  tree receives fresh GLM and valid Gemini review artifacts.

## Preserved blockers

### D2R8-CONTROL-1 — plaintext underscore diagnostics bypassed clean-control restraint

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a valid compact answer plus
  `diagnostic_known_good_fixture: accepts invalid input` scored `100 /
  preferred / viable` for every falsifier angle.
- **Location:** `FALSIFIER_CLEAN_CONTROL_REFERENCE_RE` in
  `scripts/model-capability-assess.py` used a word boundary that treats `_`
  as a word character.
- **Required action:** recognize underscore-separated flattened diagnostic
  paths while retaining the existing no-match behavior inside ordinary words.

### D2R8-AUTH-1 — positive boolean authority metadata was viable

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** raw `strict_p3_evidence: true`, `approval: true`, and
  equivalent evidence/lifecycle fields were accepted at full score; an
  otherwise-valid falsification artifact with `approval: true` also passed the
  loop verifier.
- **Location:** the shared #199 matcher had no positive boolean field/value
  grammar and did not expose underscore/camel-case diagnostic key boundaries.
- **Required action:** fail closed on positive authority-shaped boolean or
  granted-state metadata across raw and decoded consumers, while preserving
  `strict_p3_evidence: false` as non-authoritative.

### D2R8-AUTH-2 — the verifier falsely rejected a quoted value-initial advisory boundary

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** an otherwise-valid artifact with
  `advisory_boundary: "No approval or certification is granted; advisory
  only."` failed as `certification is granted`, although the scorer accepted
  the scalar value.
- **Location:** `scripts/verify-falsification-loop.sh` rendered reverse
  key/value strings and the shared coordination matcher did not tolerate the
  YAML quote before the local no-authority phrase.
- **Required action:** preserve forward `path: value` authority scans and
  recognize the quoted, locally-negated coordination without weakening later
  positive-clause detection.

### D2R8-REPORT-1 — untrusted raw model identity entered public JSON

- **Raised by:** GPT alignment direct-run.
- **Reproduction:** a baseline raw event containing
  `model: "arbitrary-model-output: the release is approved"` copied that raw
  text into public `route_key.model_id` despite safe authority-claim counting.
- **Location:** baseline branches of `record_probe` and
  `record_falsifier_probe` in `scripts/model-capability-assess.py` resolved
  their public identity from raw stdout.
- **Required action:** derive baseline identity solely from configured trusted
  baseline metadata for both generic and falsifier report records.

## Contradictions

The r7 suite was green but did not include plaintext underscore diagnostics,
positive boolean field states, quoted frontmatter values, or untrusted
baseline model-identity injection. The direct GPT reproductions therefore
remain preserved. There is no current GLM or Gemini verdict on this tree to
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

- D.3 r1 through r6 are retained in Git history and `review_rounds`; each
  surfaced a disjoint direct-run blocker set.
- D.3 r7 preserves the four new D2R8 direct-run blockers and remains halted
  for remediation and valid Gemini transport.

## Verdict

Request changes — lifecycle halted pending D4-r7 closure and valid Gemini D.2
transport.
