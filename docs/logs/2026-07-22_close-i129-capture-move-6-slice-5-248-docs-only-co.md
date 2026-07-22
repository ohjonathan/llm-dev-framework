---
id: log_20260722_close-i129-capture-move-6-slice-5-248-docs-only-co
type: log
status: complete
event_type: chore
source: claude
branch: claude/i129-capture-closeout
created: '2026-07-22'
---

# close i129-capture Move 6 slice 5 (#248) — docs-only control-history closeout

## Goal

Record the truthful terminal disposition of Move 6 slice 5 (`i129-capture` / `V2-I129` / #129)
after PR **#248** squash-merged to `main` on **2026-07-22** as `a67f42a057831edcf304f134b316f14f9db5cca8`
(final source head `9e710adf615264710a69689239d596bf863f1604`; post-merge Ontos archive `3dc15ad0`).
Reconcile the active trackers/spec/log to `merged / complete / closed`, recompute the scoped
open-issue count from live GitHub, and record `i87-lean` as the next sequential slice — **docs /
control-history only**. No implementation, evidence, schema, template, fixture, receipt, dispatch
result, review-board artifact, raw provider output, route record, board, trust, or certification
state is changed; no reviewer is dispatched and no lifecycle review round is consumed.

## Key Decisions

- **`i129-capture` is merged and complete at the implementation-slice level.** Move 6 now has
  **five of seven** slices complete (`i94-route`, `eh9-eh12`, `i123-tele`, `i124-fb`, `i129-capture`);
  `i87-lean` (next) and `i125-eh15c` remain UNSTARTED.
- **Lifecycle wording recorded exactly.** The full receipt/verifier Board-C lifecycle consumed
  **three external advisory, provider-limited rounds: B.1 → D.2 → D.5**. The three-round ceiling was
  reached; **no Round 4 occurred or is permitted**. Only **Gemini/AGY 1.0.8** completed — advisory
  and non-certifying. **Codex** was route-degraded on review workloads; **GLM/NeuralWatt** was
  route-blocked because credentials were absent. The strict-P3 three-family quorum was **never
  reached**; the canonical verifier **did not emit `strict_p3_review_complete`**. **Certification
  remained HELD and is not claimed.**
- **Falsification findings were local maintainer PR-review corrections, not a fourth lifecycle-board
  round.** Two PR-review passes (R1: 4 P1 + 3 P2 at `9e53603`; R2: 3 residual at `ea1c3f3`) were
  fixed on the branch under the standing 3-round ceiling.
- **The merge was maintainer-authorized and does not upgrade advisory evidence.** #129 auto-closed
  through the merged `Closes #129` (CLOSED/COMPLETED).
- **Scoped open-issue count recomputed and independently verified from live GitHub:** 13 (was 14).
  Each remaining scoped issue was checked live and is OPEN — #66, #87, #125, #126, #149, #150, #153,
  #198, #205, #206, #207, #208, #214; #129 is CLOSED/COMPLETED.

## Alternatives Considered

- **Reopen or authorize a fourth lifecycle-board round.** Rejected — the hard 3-round ceiling was
  reached; the maintainer merged under explicit authority with certification HELD. A future strict-P3
  board (≥3 route-ready non-author families: codex recovery + NeuralWatt credentials + AGY ≥ 1.1.1)
  against a fresh immutable target remains the only path to actual certification, and is not part of
  this closeout.
- **Rewrite superseded narratives in place.** Rejected — historical/superseded narratives (e.g. the
  dated i124-fb closeout parenthetical noting `i129-capture … UNSTARTED` at the i124-fb merge moment)
  are preserved as dated history; only active, currently-stale statements were flipped.
- **Edit the spec's technical contract.** Rejected — only the spec's frontmatter `status` was moved
  `active → complete`; its technical contract is unchanged.
- **Touch code/fixtures/schema to "finish" anything.** Rejected — out of scope; the slice is merged.

## Impacts

Docs/control-history only. Files reconciled to the post-merge reality:

- `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — both active narratives (top + Move-6 section)
  flipped **four → five of seven** and `i129-capture` **in-progress/draft → MERGED**; scope count
  **14 → 13** with #129 removed from the open list and added to the closed enumeration; the #129
  register row and the `i129-capture` slice-table row flipped to MERGED/closed; `i87-lean` recorded
  as the next UNSTARTED slice.
- `docs/v2/trackers/implementation.md` — `V2-I129` row **IMPLEMENTATION-IN-PROGRESS → COMPLETE/MERGED**,
  #129 CLOSED/COMPLETED.
- `docs/trackers/i129-capture.md` — frontmatter `status: in_progress → complete`; merge row
  **pending → MERGED** with the source/squash SHAs.
- `docs/specs/i129-capture-spec.md` — frontmatter `status: active → complete` (status only; contract
  untouched).
- `docs/logs/2026-07-22_i129-capture-implementation.md` — the forward-looking "next maintainer
  decision / #129 remains OPEN" paragraph rewritten to the post-merge disposition.
- This closeout log (new).

No auto-closing issue reference is introduced by the closeout PR; #129 is already CLOSED/COMPLETED.

## Testing

`git diff --check`; changed-path proof showing docs/control-history only; a stale-state sweep
(no PR #248 draft/open, no #129 open, no i129/V2-I129 in-progress/awaiting-merge, no Move 6
four-of-seven, no remaining/authorized external round, no certification-achieved claim); the focused
`examples/i129-capture-fixture.py`; the EH-12 runner-order fixture; `verify-schema.sh` + `verify-p3.sh`
against the unchanged `manifests/i129-capture.yaml`; frontmatter/link integrity; `scripts/verify-all.sh`;
and an Ontos validation/link-check distinguishing pre-existing baseline findings from branch-introduced
ones (target: 0 branch-introduced). No Git operation is run concurrently with verification in the same
worktree.
