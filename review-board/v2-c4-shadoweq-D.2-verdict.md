---
phase: D.3
role: consolidator
family: claude-opus
deliverable_id: v2-c4-shadoweq
status: completed
consolidation_mode: fast-path
---

# D.3 Canonical Verdict - v2-c4-shadoweq

Strict-P3 shadow-equivalence board (SC-4) for the C4 comparison harness, certifying that the comparator, the nine-row hand-authored fixture corpus, and the test suite faithfully implement the frozen S5 protocol. Reviewer author family `anthropic` is excluded; the board uses codex, gemini via AGY, and attested GLM via OpenCode/NeuralWatt.

## Board outcome

| Phase | codex | gemini | glm |
|---|---|---|---|
| B.1 (design vs S5) | Approve | Approve | Approve |
| D.2 (code review) | Approve | Approve | Approve |
| D.5 (verify) | Approve | Approve | Approve |

## Non-vacuity (S5 §4.5, the load-bearing check)

All three D.2 reviewers independently confirmed the passing fixtures use hand-authored INDEPENDENT golden projections (not a same-source transform of the store-seed events), and that the comparator provably fails a known-divergent pair differing in exactly one selected field (`route_resolution_id`), classified as a blocker naming that field. Same-source and before-equals-after controls are rejected as non-discharging. The pre-board review discovered an earlier same-source derivation and it was corrected before Board E; the corrected corpus is what all three families reviewed and approved.

## Scope

No frozen contract was modified: `route_trust.py`, `strict_p3_core`, the run-state store/schema/recovery modules, and the S1–S5 specs are byte-unchanged. The harness output is read-only and never becomes receipt evidence or raises `evidence_trust_tier` (SC-2). Reconstruction remains scheduling-authoritative; C5 is not flipped or pre-blessed.

## D.4 closure

No D.4 round was required: no reviewer preserved a blocker across any phase.

## Preserved blockers

None.

## Verdict

Approve
