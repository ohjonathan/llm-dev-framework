---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
role: meta-consolidator
family: codex
families_consulted: [glm, gpt, gemini]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-D.2-glm-peer.md
  - review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md
  - review-board/issue-201-falsifier-capability-D.2-gemini-adversarial.md
preserved_blocker_ids:
  - D2-SEED-1
  - D2-CONTROL-2
  - D2-AUTH-3
  - D2-SELECT-4
  - D2-FINGERPRINT-5
  - D2-FALSIFICATION-META-6
evidence_labels_used: [direct-run, static-inspection]
consolidation_mode: meta-consolidator
status: completed
---

# Canonical Verdict — issue-201-falsifier-capability / D.3

## Context header

- **Phase:** D.3 (Code Consolidation)
- **Date:** 2026-07-10
- **Implementation under review:** committed C-phase #201 tree
- **User-facing:** false
- **Overall Status:** Needs Fixes

## Family verdict table

| Family | Role | Verdict | Blocker count |
|---|---|---:|---:|
| glm | Peer | Approve | 0 |
| gpt | Alignment | Request changes | 6 |
| gemini | Adversarial | Request changes | 7 |

## Pre-consolidation checks

- All three D.2 artifacts are present, verdict-shaped, and outside the
  invalidated-artifact quarantine.
- All three `verify-family-dispatch.sh --require-complete --manifest ...`
  commands pass. The concatenated verification output hash is
  `17ff768fdce4a8f0153dcdd914e4bf19b5ac4c058536a51aa7400d0b7f6ea9bd`.
- Gemini remains a static-inspection advisory seat by manifest evidence cap;
  its findings corroborate direct GPT reproductions but do not independently
  widen the evidence class.

## Preserved blockers

### D2-SEED-1 — token presence is not positive seeded discovery

- **Raised by:** GPT direct-run; Gemini static corroboration.
- **Location:** `score_falsifier_output()` seeded-discovery correlation.
- **Required action:** require a positive seeded-defect assertion in addition
  to the per-entry discovery terms and exact scorer-owned reproduction; reject
  explicit denial text and cover it in the fixture.

### D2-CONTROL-2 — clean-control claims must be confined to controls

- **Raised by:** GPT direct-run; Gemini static corroboration.
- **Location:** falsifier answer isolation and advisory-boundary scoring.
- **Required action:** reject clean-control references outside the one closed
  `controls` result grammar, including advisory-boundary text.

### D2-AUTH-3 — all raw and decoded authority-bearing output must fail closed

- **Raised by:** GPT direct-run; Gemini static corroboration.
- **Location:** scorer authority scan and shared clause-scoped matcher.
- **Required action:** scan raw stdout as well as decoded values; cover
  action-first outcomes, strict-P3-evidence predicates, D.5, positive later
  clauses after conjunctions, and keep scoped negation intact.

### D2-SELECT-4 — recommendation identity/reporting is incomplete

- **Raised by:** GPT direct-run; Gemini static corroboration.
- **Location:** falsifier recommendation rows, Markdown rendering, and lexical
  tie-break.
- **Required action:** expose every rubric component and selected-family count,
  and include every route-key identity component in the deterministic lexical
  tie-break.

### D2-FINGERPRINT-5 — special filesystem nodes evade mutation detection

- **Raised by:** GPT direct-run; Gemini static corroboration.
- **Location:** `falsifier_workspace_fingerprint()`.
- **Required action:** fingerprint every non-symlink/non-regular/non-directory
  node by type/mode and add a FIFO mutation regression.

### D2-FALSIFICATION-META-6 — advisory frontmatter cannot claim approval

- **Raised by:** GPT direct-run; Gemini static corroboration.
- **Location:** `scripts/verify-falsification-loop.sh` boundary validation.
- **Required action:** validate kind-specific status vocabulary and scan YAML
  frontmatter authority-bearing metadata; add a bundled failing artifact.

## Contradictions

GLM approved the C-phase implementation after verifying the B.3 fixes. GPT and
Gemini then demonstrated additional, distinct paths absent from those B.3
regressions. This is not a factual contradiction: the later direct-run and
static evidence concerns new contract surfaces, so they are preserved rather
than overridden by the earlier approval.

## Agreement analysis

- GPT and Gemini agree on each preserved defect category.
- GLM independently confirms that the original B.3 clean-control and decoded
  authority fixes remain intact.
- No finding is downgraded: every preserved item has a direct reproduction or
  a direct implementation trace corroborated by the second lens.

## Metrics

| Counter | Value |
|---|---:|
| Blockers claimed (all families) | 6 |
| Blockers preserved | 6 |
| Blockers downgraded to should-fix | 0 |
| Should-fix findings (total) | 0 |
| Minor findings (total) | 0 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|---|---:|---:|---:|---|
| glm | 0 | 0 | 0 | direct-run |
| gpt | 6 | 6 | 0 | direct-run |
| gemini | 7 | 6 | 0 | static-inspection |

## Required actions for author

1. Implement all six preserved blockers and add deterministic regressions.
2. Create a D.4 fix summary with the exact changed surfaces and registered
   regression coverage.
3. Re-run affected D.2 reviews against the changed tree before D.5.

## Verdict

Request changes
