---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-c4-shadoweq
status: completed
---

| ID | Area | Finding | Disposition |
|---|---|---|---|
| F-1 | S5 §4.1 equality | Comparator projects only the frozen selected fields, omits absent optionals, rejects null optionals, sorts by `(run_id, sequence)`, and compares compact sorted-key UTF-8 JSON canonical bytes. | OK |
| F-2 | S5 §4.2 corpus | Corpus contains exactly nine rows, covers all four S1 recovery classes, retry/fallback spine fixtures, partial stores, terminal-unrecoverable blocker, and a known divergent pair. | OK |
| F-3 | S5 §4.3 classification | Selected-field divergences block; recorded deltas are constrained to non-selected fields; unclassified byte divergence fails closed. | OK |
| F-4 | S5 §4.4 wall | Report is a plain comparison report, not receipt evidence/trust input/C5 approval; `compare_run` reads `shadow_projection` and recovery state without mutating the store. | OK |
| F-5 | S5 §4.5 vacuity | Reconstruction goldens are hand-authored, known-divergent controls fail, and same-source/before-after controls are explicitly non-discharging. | OK |

Ran `python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py`: PASS, all checks green.

## Verdict
Approve

No STOP/escalate design-level breach found. The C4 shadow-equivalence harness design faithfully implements the frozen S5 protocol sections 4.1 through 4.5 and does not create an evidence path or pre-bless C5.
