---
id: log_20260701_v2-post-wave-1-reconciliation-and-addendum-1
type: log
status: active
event_type: implementation
source: claude
branch: v2/post-wave-1-reconciliation
created: 2026-07-01
---

# v2 post-Wave-1 reconciliation + Addendum 1

## Goal

Reconcile the v2 implementation tracker with the merged Wave-1 reality (PR
#118), and land the first amendment record for the pressure-test gaps found in
a post-merge review of the v2 proposal against the shipped tree — before the
Wave-2 orchestrator launches against a self-contradictory tracker.

## Key Decisions

- **Amendment-by-addendum convention established:** the certified proposal body
  is never edited beyond a status-banner pointer; amendments land as numbered
  `docs/v2/v2-addendum-N-*.md` docs plus tracker rows
  (`docs/v2/v2-addendum-1-post-wave-1.md` is the first instance).
- **Tracker sync with half-completion nuance:** `V2-RP-2` is complete only in
  its T7′ (W0-L3 conformance) half and `V2-RP-4` only in its profile-hygiene
  half — the cache write-path and cache/run-state hygiene halves remain Wave-2
  scope and the tracker says so explicitly rather than flatly marking the
  slices complete.
- **Wave-2 rows created:** the Wave-2 runbook's §8 done-criteria require
  tracker rows for verdicts + merge SHAs; those rows did not exist. Added,
  with empty verdict/SHA columns for the per-wave Orchestrator.
- **#121–#126 registered** into the backlog with dispositions (addendum §7);
  the Wave-2 prompt now names picking any of them up a `scope-violation` halt.
  #126 is flagged governance-sensitive (strict-P3-capable board; additive-gate
  framing only).
- **Deferred specs S1–S5 pre-registered** with freeze-before-consume ordering
  (S5 is a blocking input to the C4 board — SC-4's "==" is currently
  undefined).
- **Q8 recorded as resolved** (fact-capture: capability records are
  manifest-adjacent per the board-certified W0-L3 home); Q6/Q9/Q10 assigned
  owners, not decided.
- **v1→v2 migration story authored** as a prohibitions-only spec
  (`docs/v2/specs/v2-v1-to-v2-run-id-migration-spec.md`): disjoint id spaces,
  no back-migration, coexistence never equivalence.

## Alternatives Considered

- Editing `docs/v2/v2-proposal.md` §15 in place to mark Q8 resolved (the Q7
  precedent): rejected — that precedent predates board certification of the
  downstream contracts; the addendum convention is the safer amendment path.
- Folding all five deferred specs' content into the addendum now: rejected —
  their contents are board decisions for their owning waves; pre-deciding them
  in a docs-only PR would pre-empt review.
- Widening the Wave-2 prompt delta beyond three insertions: rejected — the
  runbook was already reviewed in PR #119; the diff stays surgical.
