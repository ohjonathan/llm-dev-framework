---
id: i150-token-d3-r4-incomplete-consolidation
deliverable_id: i150-token
phase: D.3
role: meta-consolidator
family: claude
self_review: true
status: completed
certification: held
review_target_commit: 0bc87a5d253b9f2a01c9e872f75b31ef2b8fe658
---

# i150-token D.3 round-4 incomplete-board consolidation

## Result

D.2 round 4 is mechanically incomplete at **zero completed seats out of
three**. No D.2 canonical verdict exists, no family artifact is promoted into
`docs/reviews`, and no finding is treated as certification evidence.

This is a same-family lifecycle consolidation and is explicitly marked
`self_review: true`. It is not a counted seat and adjudicates only process
state, not implementation correctness.

## Seat accounting

| Planned seat | Route resolution | Immutable attempt outcome | Countable |
|---|---|---|---:|
| Codex adversarial | OpenAI Codex CLI, direct-run, unchanged primary | Local data-egress policy rejected transmission before provider execution; no result row, receipt, or verdict artifact exists | no |
| Gemini peer | Gemini through AGY, static-inspection cap, unchanged primary | Executed once; exit 1; zero stdout; failed `auth-or-sandbox-or-interactive`; result row and raw evidence preserved | no |
| GLM alignment | NeuralWatt/OpenCode `glm-5.2`, attested-third-party, unchanged primary | Executed once; exit 0 but no verdict artifact; route classified `auth-401-403` after tool permission rejection; result row and raw evidence preserved | no |

The strict verifier truthfully reports three violations across the three-seat
plan. The Gemini and GLM attempts are immutable and are not retried. The Codex
route is not silently replaced, locally simulated, or upgraded into a seat.

## Critical-only D.4 decision

No completed D.2 review produced a reproduced critical finding. Therefore D.4
does not open. This is not an approval of the implementation; it is the only
truthful result when the board produced no review verdicts.

## Certification posture

Certification was already held because the B.1 round-4 board is incomplete
and no new B.1 is authorized. The incomplete D.2 board independently prevents
quorum. Phase C test and mutation results remain implementation evidence only.
Capability scores, route availability, and successful local checks are not
certification evidence.

## Disposition

Proceed only to the pre-authorized D.5 lifecycle-feasibility checkpoint, then
halt. No retry, fallback, family/provider/model/trust-tier substitution,
canonical verdict, evidence upgrade, strict-P3 claim, D.6, merge, or release
action is permitted.
