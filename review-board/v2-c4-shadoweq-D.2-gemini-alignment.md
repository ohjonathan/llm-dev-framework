---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-c4-shadoweq
status: completed
evidence_mode: static-inspection
---

# C4 Alignment Review - D.2 Code

## Findings
- **Section 4.1 (SC-4 Equality Decision):** The comparator in `scripts/_lib/shadow_equivalence.py` correctly implements field-equal comparison over a JCS canonical projection. The compared field subset matches Section 4.1 precisely: `run_id`, `sequence`, `event_type`, `emitted_at`, plus optional `dispatch_id`, `attempt_id`, and `route_resolution_id`. The array ordering is canonically sorted by the `(run_id, sequence)` tuple. Optional fields are omitted when absent, rather than serialized as `null`.
- **Section 4.5 (Non-Vacuity Guard):** The test fixtures in `examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py` use hand-authored, independent literal golden projections instead of a same-source transform of the store-seed events. The negative control fixture `known-divergent-pair` deliberately diverges in exactly one selected field. The selected field that differs in the negative control is **`route_resolution_id`**.
- **Section 4.3 (Divergence Classification):** Divergences are classified as either `blocker` or `recorded-delta`. Any unclassified byte divergences or unrecognized recovery classes fail closed as `blocker`.
- **Section 4.4 (Harness Contract):** The harness is strictly read-only and mutates no state. The generated `ComparisonReport` contains no trust-tier, receipt, or C5-approval properties. Reconstruction remains named as scheduling-authoritative.
- **Scope Limits:** No frozen trust, store, recovery, or schema modules were modified to certify the code.

## Verdict
Approve
