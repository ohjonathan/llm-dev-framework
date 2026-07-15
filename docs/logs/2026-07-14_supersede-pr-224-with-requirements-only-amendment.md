---
id: log_20260714_supersede-pr-224-with-requirements-only-amendment
type: log
status: complete
event_type: chore
source: cli
branch: codex/move-5-degraded-route-requirements-v2
created: '2026-07-14'
concepts:
  - degraded-route-continuity
  - lifecycle-quorum-feasibility
  - move-5
---

# Supersede PR #224 with a requirements-only amendment

## Summary

Prepared a concise replacement for PR #224 on top of the separately published
control-history branch. The replacement preserves the maintainer's required
Move-5 topics while deferring concrete LCP, ledger, envelope, FSM-tier, and
state-mapping choices to the authorized sequential design lifecycle.

## Goal

Record the degraded-route continuity and lifecycle-quorum feasibility scope
without publishing a stale tracker, manufacturing a pre-B.1 implementation
path, or performing the future `lcp-spec` / `fsm-gov` design freeze.

## Changes Made

- Added a requirements-only v2 Addendum 3 covering route-keyed health,
  ordered fallbacks, immutable attempts, whole-lifecycle feasibility, the
  strict/held/halt outcomes, default-deny substitutions, truthful lineage,
  and evidence/capability separation.
- Preserved existing lifecycle gates: certification-held continuation cannot
  open spec-first Phase C before Phase B, and pre-B.1 implementation remains
  limited to an already-declared `code-first-user-gated` lifecycle.
- Preserved frozen S4 authority: G12 remains within-boundary; cross-family,
  cross-provider, or cross-trust certifying substitution uses G13 followed by
  a new G14 attempt.
- Bounded substitution envelopes to candidates already present in the
  immutable ordered plan and left plan supersession/new-run design open.
- Updated only the Move-5 rows in the canonical sequencing tracker.

## Key Decisions

- Stack the replacement on control-history PR #225 so tracker state and commit
  ancestry remain truthful without absorbing predecessor history into this
  amendment diff.
- Remove the old PR's permission-latch design, concrete envelope schema,
  ledger architecture, governance matrix, and fourteen design-freeze
  falsifiers.
- Leave the implementation tracker, historical meta-orchestrator handoff,
  Addendum 2, `i94-route`, and `i124-fb` unchanged.

## Alternatives Considered

- Repair PR #224 in place: rejected because its stale base cannot preserve
  ancestry, current tracker truth, and narrow scope simultaneously.
- Keep the 395-line Addendum 3 and patch only S4 wording: rejected because the
  document would still perform design adjudication reserved for Move 5.
- Omit the frozen lifecycle compatibility constraints: rejected because that
  would leave the amendment capable of contradicting spec-first sequencing or
  S4 G12/G13/G14 authority.

## Impacts

- Future Move-5 authors receive binding requirements and compatibility bounds,
  but still own the actual LCP and FSM design choices through fresh proposal
  review.
- Current execution remains blocked at `i150-token`; no new slice, runtime,
  schema, verifier, merge, issue-closure, tag, or release action is authorized.
- PR #224 can be closed as superseded after the replacement PR exists.

## Testing

- `git diff --check` passed.
- `bash scripts/verify-frontmatter.sh` passed.
- `bash scripts/verify-portability.sh` passed.
- `bash scripts/verify-tokens.sh` passed with only the existing
  `AUTHOR_RISK_LEVEL` warning.
- `scripts/llm-dev verify-live-docs` passed.
- `bash scripts/verify-all.sh` passed; the opt-in live
  NeuralWatt/OpenCode route probe skipped as expected.
- Independent scope review approved the requirements-only boundary and
  immutable ordered-plan constraint.
- Independent S4 review identified lifecycle and transition-authority wording
  that was corrected before publication; final targeted checks were rerun.
