---
id: v2-spine-retrospective
deliverable_id: v2-spine
deliverable_id_note: "synthetic spanning id; not a registered slice (cross-wave rollup of Waves 0-4 and the C1/C3/C4 spine)"
phase: E
role: retrospective
family: claude
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-05
author_family: claude-opus
depends_on:
  - v2-master-proposal
  - v2-implementation-tracker
  - v2-execution-plan
  - v2-addendum-1-post-wave-1
  - v2-addendum-2-q6-vsm-ownership-ruling
  - v2-wave-2-retrospective
  - v2-wave-3-retrospective
  - v2-wave-4-retrospective
---

# Retrospective - v2 Spine (Waves 0-4)

Spanning Phase-E retrospective for the v2 spine. This is a cross-wave completion record, distinct
from the per-wave retrospectives for Wave 2, Wave 3, and Wave 4. It summarizes the arc that built
the durable-state layer beneath v1's evidence layer and names the carry-forward work honestly.

## Context

The v2 spine built in five moves. Wave 0 froze the state contracts through #106 and #110 as
recommendation-only review because provider blockers prevented a real 3-family board; #120 later
closed the debt with the real W0-L1/L4/L2 re-adjudication. Wave 1 merged #118 (`e2e57e05`), adding
the C1 SQLite run-state store, C2 coverage binding, RP-2/RP-4 foundations, and the I90/I91/I92
point fixes. Engineering-health ratification then landed through #142 (`a212945a`), #148
(`ed29282a`), and #154 (`1285dfe3`). Wave 2 merged the cache and hygiene work (#144 `bff842f7`,
#145 `32dd94eb`, #146 `0c40e0c0`, tracker #147 `79701bb4`). Wave 3 merged the resolver/state
spine (#160 `9d2e99ab`, #161 `0b26c464`). Wave 4 closed with the shadow-equivalence capstone:
S5 #165 (`60ab9bdd`), S4 #166 (`2508efc7`), Q6/addendum-2 #167 (`878e88b2`), C4 #168
(`23ed1636`), and close-out #169 (`2f7108fa`).

The completion definition is narrow and important: **spine built = C1 (#118) + C3 (#160) + C4
(#168)**. It does not mean the whole v2 backlog is done, and it does not flip scheduling authority.
Move 6 remains open by design.

## What went well

- **The v2 thesis delivered.** v2 now has a durable state layer beneath v1's evidence layer: run
  state, coverage state, capability/cache state, route resolution, dispatch-attempt state, and the
  shadow projection surface are explicit and queryable instead of reconstructed by convention.
  Crucially, trust walls were tested, not merely asserted. The SC-4 comparator is provably
  non-vacuous: neutering it fails both the fixture suite and `verify-c4-shadow-equivalence.sh`,
  which discharges the V2-I125/Falsifier-B no-op control anti-pattern on the spine.

- **The strict-P3 invariants survived the state work.** `strict_p3_core` stayed unchanged; `family`
  remained the sole lineage/cardinality axis; `serving_provider`, `execution_cli`, route profiles,
  route resolutions, capability records, and run-state records never became receipt evidence.
  Capability and state can guide scheduling or recommendations, but they cannot promote trust.

- **Freeze-before-consume paid for itself.** The S1-S3 pre-step caught four major issues before
  Wave 3 implementation, and S4/S5 caught the C4 acceptance predicate before Board E. Freezing the
  acceptance rule before building against it is what made C4 falsifiable rather than ceremonial.

- **The post-D.6, pre-merge review net became real process, not decoration.** Wave 3's close-out
  audit found two doc-of-record majors (#164); Wave 4 found none (#169). More importantly,
  cross-provider PR review caught defects the boards missed while the PRs were still open: the C3
  B.1 posture miss, RP-3's vacuous Falsifier-B, and C4's `recovery_states={}` fail-closed bypass.
  Each was folded in before merge and re-verified as needed.

- **Q6 landed in the right shape.** Addendum 2 ruled that llm-dev owns the canonical VSM definition,
  the `fsm` engine consumes it, and strict-P3 gate evaluation stays in llm-dev. That unblocks
  V2-LCP/FSM-runtime work for Move 6 without changing C4 and without pre-blessing C5.

## What hurt

- **Wave 0 started with an honest but weak certification shape.** The first contract-freeze PRs
  (#106/#110) were recommendation-only because provider blockers prevented a real 3-family board.
  The later #120 re-adjudication fixed the record, but the arc matters: "frozen" was not enough
  until the frozen contracts had real cross-family review.

- **The recurring failure mode was a guard that did not fire.** Wave 3's D.6 `G-blocker` scan was
  too narrow; RP-3's Falsifier-B was a tautology; C4 accepted `recovery_states={}` on a lower-level
  path. These were not false claims so much as silent controls. The durable lesson is to prove a
  guard can reject a known-bad input, not merely prove the guard exists.

- **Shared-verifier hardening over historical artifacts remains delicate.** Wave 2's G1 defect
  showed that a stronger scanner can un-grandfather frozen receipts. The hash-pinned at-rest
  exemption plus closed-set drift pin fixed the committed-artifact re-scan path, but the same
  exemption is still not wired into the lifecycle re-scan path (#153).

- **Record labels needed repeated correction.** Several reports initially risked saying
  "post-merge" when the event was actually post-D.6/pre-merge, or saying "certified" loosely when
  the machine status was specifically `strict_p3_review_complete`. The close-out audits improved
  this record discipline over time: Wave 2 #151 found three doc-of-record majors, Wave 3 #164 found
  two, and Wave 4 #169 found zero.

- **Some limitations are intentionally post-spine.** #149, #150, #153, the C1 raw
  `sqlite3.connect` residual guarded by #125, the C4 disclosed observations, and the
  model-routing strict-P3 attestation fixture's cross-environment nondeterminism are real. They do
  not invalidate new spine certification, but they should stay visible rather than being washed out
  by the release label.

## Carry-forward

- **Move 6 stays open.** The post-2.0 phase should handle V2-LCP, V2-FSM-GOV (#74), V2-I95
  Artifact Library, V2-I126, #66 implementation if authorized, and the light/era-gated backlog:
  #94/I94 route-state carryover, I122 tactical timeout, #121, #123, #124, #125, #129, EH-9/#138,
  EH-12, #149, #150, #153, and #87.

- **C5 remains deferred.** C4 proves a precondition, not authority. A scheduling-authority flip
  needs separate strict-P3-capable approval and was never pre-blessed.

- **Keep the process upgrades.** Preserve freeze-before-consume for acceptance predicates, keep
  post-D.6/pre-merge cross-provider review, require non-vacuity/mutant proof for load-bearing
  negative fixtures, regenerate D.6 artifacts after material D.4 fixes, and state `verify-all`
  posture with environment-dependent legs named explicitly.

- **Keep the doctrine sharp.** Hardening shared scanners over frozen inputs needs a context-gated,
  hash-pinned grandfather path; `strict_p3_review_complete` is the machine status; "spine built"
  is not "backlog complete"; and capability/route/run-state surfaces remain below the receipt
  evidence wall.
