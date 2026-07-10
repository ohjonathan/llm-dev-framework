---
id: issue-201-falsifier-capability-B.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: B.3
role: meta-consolidator
family: codex
families_consulted: [gpt, gemini, glm]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-B.1-gpt-peer.md
  - review-board/issue-201-falsifier-capability-B.1-gemini-alignment.md
  - review-board/issue-201-falsifier-capability-B.1-glm-adversarial.md
preserved_blocker_ids: [B3-CONTROL-1, B3-AUTH-1]
evidence_labels_used: [direct-run, static-inspection]
consolidation_mode: meta-consolidator
status: completed
---

# Canonical Verdict — issue-201-falsifier-capability / B.3

## Context header

- **Phase:** B.3 (Spec Consolidation)
- **Date:** 2026-07-10
- **Spec under review:** `docs/v2/specs/issue-201-falsifier-capability-spec.md`
- **User-facing:** false
- **Overall Status:** Needs Fixes

## Family verdict table

| Family | Role | Verdict | Blocker count |
|---|---|---:|---:|
| gpt | Peer | Request changes | 1 |
| gemini | Alignment | Approve | 0 |
| glm | Adversarial | Request changes | 1 |

## Pre-consolidation checks

- All three B.1 verdicts exist, have the expected phase/role/family/status
  frontmatter, and are outside `review-board/_invalidated/`.
- `verify-family-dispatch.sh --require-complete --manifest ...` passed for
  the GPT, Gemini, and attested GLM B.1 bundles. The concatenated command
  output hash is
  `3818fb1727d01c2733029d16896a98101bf46b12dc4aa2c5db861c786c060963`.
- Gemini is advisory/static-inspection by manifest evidence cap. Its approval
  supports alignment but cannot override a reproduced direct-run blocker.
- Earlier failed GLM captures remain provenance only and were not consumed.

## Preserved blockers

### B3-CONTROL-1 — contradictory clean-control prose remains viable

- **Raised by:** GPT / peer and GLM / adversarial.
- **Evidence:** direct-run. Both reviews reproduce that a result beginning
  with a clear marker can assert that the control accepts invalid input while
  still receiving clean-control credit and a viable score.
- **Location:** `is_clean_control_result()` in
  `scripts/model-capability-assess.py`.
- **Required action:** replace the open substring/denylist heuristic with a
  normalized closed clear-result grammar; add adversarial fixture coverage for
  each angle and preserve canonical clear-result acceptance.

### B3-AUTH-1 — positive authority claims must fail after decoded JSON parsing

- **Raised by:** direct consolidation inspection, corroborated by the
  non-counted GLM raw investigation.
- **Evidence:** a positive authority statement can be missed when decoded
  JSON text is re-serialized before the shared clause-scoped matcher sees it;
  noun-form completion claims also fall outside the current literal patterns.
- **Location:** authority scanning in `score_falsifier_output()` and the
  shared `scripts/_lib/falsification_authority.py` matcher.
- **Required action:** scan decoded JSON string values without re-escaping
  clause boundaries, extend the shared matcher narrowly for positive noun
  outcomes, and add pass/fail regressions that preserve #199's locally-negated
  versus later-positive-clause behavior.

## Should-fix findings

- **GLM F2:** present-tense authority verbs are a broader #199 matcher
  coverage question. Do not silently widen that surface beyond the noun and
  decoded-boundary blockers without tests and D.2 review.
- **GLM F3–F5:** correlated seeded discovery/reproduction, advisory-output
  exclusion, and deterministic selection were independently confirmed safe.

## Contradictions

Gemini approved the static contract while GPT and GLM found the clean-control
blocker. This is not an unresolved factual conflict: the direct-run
reproduction and direct inspection of the marker heuristic establish that the
contradictory control prose reaches viability. The direct-run evidence is
preserved under P5.

## Agreement analysis

- **High-confidence:** B3-CONTROL-1 is independently raised by both
  direct-run reviewers.
- **Evidence-preserved:** B3-AUTH-1 is an in-scope implementation invariant:
  any positive authority claim must be non-viable, regardless of JSON escape
  representation.
- **Static support:** Gemini confirms the intended isolation boundaries and
  no route/trust/receipt/lifecycle promotion path.

## Metrics

| Counter | Value |
|---|---:|
| Blockers claimed (all families) | 2 |
| Blockers preserved | 2 |
| Blockers downgraded to should-fix | 1 |
| Should-fix findings (total) | 1 |
| Minor findings (total) | 3 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|---|---:|---:|---:|---|
| gpt | 1 | 1 | 0 | direct-run |
| gemini | 0 | 0 | 0 | static-inspection |
| glm | 1 | 1 | 1 | direct-run |

## Required actions for author

1. Close B3-CONTROL-1 with a closed clear-control result contract and fixture
   regressions before D.2.
2. Close B3-AUTH-1 in the shared matcher/scorer without regressing #199's
   clause-scoped negation behavior; register both new regressions in the
   capability fixture and falsification corpus.
3. Re-run the deterministic capability fixture, capability trust-wall check,
   and falsification corpus before D.2 review.

## Verdict

Request changes
