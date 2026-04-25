---
id: framework-integrity-remediation-build-plan
role: build-plan
status: draft
date: 2026-04-24
inputs:
  - docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
  - docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
  - docs/drafts/2026-04-24_codex-framework-noncompliance-remediation-report.md
  - docs/drafts/2026-04-24_codex-framework-noncompliance-transcript-excerpts.md
  - docs/drafts/2026-04-24_codex-noncompliance-attestation-fresh-opus.md
  - docs/drafts/2026-04-24_codex-noncompliance-attestation-gemini.md
---

# Framework Integrity Remediation - Build Plan

## 1. Context

This is a narrow framework-amendment plan opened in response to the
Codex-framework noncompliance incident. The incident report and two external
attestations are already preserved in this clean worktree. The goal here is
not to restate the incident, but to turn it into a full-lifecycle amendment
deliverable with explicit scope, review, and mechanical verification.

Planning posture:

- patch-shaped framework amendment
- framework-only changes
- product-recovery kept separate
- no `v1.5` spinoff work

## 2. Artifact map

| Artifact | Path |
|---|---|
| Phase A spec | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md` |
| Family verdicts | `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-<phase>-<family>-<role>.md` |
| Canonical verdicts | `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-<phase>-verdict.md` |
| Final approval | `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-final-approval.md` |
| Tracker | `docs/trackers/framework-integrity-remediation.md` |
| Retro | `docs/retros/framework-integrity-remediation-retro.md` |

## 3. Phase 0 - orchestration scaffolding

Opened in this session.

Artifacts:

- kickoff handoff
- scope proposal
- this build plan
- tracker
- retro stub
- imported report support artifacts (transcript appendix + both attestation
  drafts)

Phase 0 closes when the clean worktree has a self-contained amendment-input
package and the next worker can author Phase A without consulting the parked
WIP branch.

## 4. Phase A - spec authoring

**Goal:** produce a spec that locks the amendment boundary and chooses the
exact mechanical consumer for the lifecycle-backing check.

**Must-answer questions:**

1. Which docs/templates get canonical mode-label language?
2. Which artifacts must archive/retro docs cite to claim compliant closure?
3. What exact requirements make an incident-input document promotable?
4. Does Cluster D land as:
   - a new verifier under `scripts/verify-lifecycle-claim.sh`, or
   - a targeted extension to an existing verifier such as
     `check-handoff.sh` plus `verify-all.sh` wiring?

**Non-negotiable constraint:** the spec must keep product recovery out of
scope.

## 5. Phase B - spec review board

**Board objective:** confirm the amendment is narrow, enforceable, and not
just better prose.

Recommended Phase B lenses:

- Peer: pressure-test clarity and operator usability
- Alignment: verify direct alignment with `framework.md`, `playbook.md`, and
  the incident inputs
- Adversarial: attack the proposed mechanical check and any label-only bypasses

**Expected review pressure points:**

- whether the lifecycle-backing check validates structure, not just presence
- whether archive rules accidentally certify outside-framework work
- whether incident-report attestation rules create a loophole for self-promotion

## 6. Phase C implementation clusters

### Cluster 1 - doctrine and label cleanup

**Target files:**

- `frameworks/llm-dev-v1/framework.md`
- `frameworks/llm-dev-v1/playbook.md`
- `frameworks/llm-dev-v1/README.md`
- `frameworks/llm-dev-v1/templates/00-orchestrator-runbook.md`
- `frameworks/llm-dev-v1/templates/02-phase-dispatch-handoff.md`
- `frameworks/llm-dev-v1/templates/13-implementation-author.md`

**Acceptance:**

- canonical labels are present
- shortcut phrasing is removed as framework execution language
- framework-lifecycle claims are described as requiring backing artifacts

### Cluster 2 - archive and incident-input governance

**Target files:**

- `frameworks/llm-dev-v1/templates/08-retrospective.md`
- `frameworks/llm-dev-v1/templates/09-incident-postmortem.md`
- `frameworks/llm-dev-v1/playbook.md`

**Acceptance:**

- archive / retro guidance cites B / D / D.6 artifact expectations
- incident-report guidance requires transcript excerpts when transcript claims
  are load-bearing
- self-authored remediation inputs require non-orchestrator review before
  promotion

### Cluster 3 - mechanical lifecycle-backing enforcement

**Target files:**

- `frameworks/llm-dev-v1/scripts/` verifier surface chosen in Phase A
- `frameworks/llm-dev-v1/scripts/verify-all.sh`
- supporting fixtures under `frameworks/llm-dev-v1/examples/`
- any docs needed to define consumed fields or artifact expectations

**Acceptance:**

- FAIL when framework-labeled work has no backing artifacts
- FAIL when the backing artifacts exist but are structurally invalid
- PASS when the lifecycle claim is backed by valid dispatch / review-board /
  gate artifacts
- outside-framework work must be explicitly labeled, not silently treated as
  framework-governed

## 7. Phase D review and fix-pass

Phase D must specifically re-attack the failure mode this amendment exists to
close: a model saying the right lifecycle words while skipping the lifecycle.
If D.2/D.3 cannot demonstrate that the new docs plus the new verifier close
that gap in effect, the amendment is not ready.

## 8. Verification expectations

At minimum:

- `git diff --check`
- targeted verification for the chosen Cluster 3 script or extension
- `bash frameworks/llm-dev-v1/scripts/verify-all.sh`
- static search proving forbidden shortcut language is gone from the framework
  bundle's execution-mode instructions

## 9. Release and close

The release-line stamp stays open until the review phases confirm the scope
remains patch-shaped. If the implementation drifts into extraction,
cross-project recovery policy, or unrelated `v1.4.1` patch work, halt and
re-scope instead of widening this deliverable.
