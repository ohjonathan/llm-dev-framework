---
id: log_20260523_address-pr-39-round-3-feedback
type: log
status: active
event_type: fix
source: cli
branch: codex/agy-cli-migration-proposal
created: 2026-05-23
concepts:
  - antigravity-cli
  - release-discipline
  - cap-amendment
  - pr-39-review
  - fixtures
---

# address-pr-39-round-3-feedback

## Summary

Revised the v1.10.0 Antigravity CLI migration proposal after round-3 review.
Closed the cap-amendment loophole pattern by adding framework-level policy,
converted the ROADMAP edit from "under review" to a `merge TBD` release block,
and made §9.1 acceptance criteria cite explicit §5.6 fixture IDs.

## Root Cause

Round-3 review found that the prior cap-amendment fix solved the immediate
ROADMAP collision but created a reusable self-referencing pattern: a proposal
could cite a ROADMAP cap, and the same PR could add an "under review" ROADMAP
exception that cites the proposal. Without framework-level policy, future PRs
could reuse that pattern to erode release caps.

Review also carried forward load-bearing proposal gaps around fixture mapping,
schema compatibility, credential provenance, G-scope-1 retirement, and
all-Google-CLI-broken behavior.

## Fix Applied

- Added `framework.md` Release discipline cap-amendment policy: named workstream,
  framework-level review, enforcement mechanism, main-branch ordering before
  benefiting implementation work, and no blanket reuse of prior amendments.
- Reworked `ROADMAP.md` to add a concrete `v1.10.0 — Antigravity CLI Migration`
  release block stamped `merge TBD`, with trigger, scope, deliverables,
  non-scope, and a note excluding issues #26/#27 from this amendment.
- Updated older ROADMAP #26/#27 deferral notes so they no longer imply PR #39's
  cap amendment also authorizes those unrelated candidates.
- Updated proposal §4.2 to cite the framework policy and merge-SHA restamping
  path rather than relying on "under review" self-reference.
- Hardened §5.1-§5.6: orchestrator-only AGY tokens, timeout setting source,
  all-broken Google CLI halt, raw-output hash drift, credential class provenance,
  G-scope-1.5 successor invariant, additive schema shape, R-27 negative fixture,
  plugin provenance policy, and explicit fixture IDs F1-F16.
- Updated §9.1 so each implementation acceptance item cites the fixture IDs that
  prove it, closing the X-4 residual mapping gap.

## Testing

- Re-read round-3 verdict plus peer, alignment, and adversarial artifacts.
- Re-read `framework.md` Release discipline and ROADMAP cap/release sections.
- Confirmed local `agy --version` is `1.0.2` and updated proposal wording to
  avoid stale literal version pinning.
