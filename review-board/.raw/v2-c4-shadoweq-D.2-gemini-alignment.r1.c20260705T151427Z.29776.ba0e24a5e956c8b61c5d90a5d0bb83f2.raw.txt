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

- **Component A (SC-4 Equality Decision - S5 §4.1)**: The comparator implemented in `scripts/_lib/shadow_equivalence.py` correctly enforces field-level equality over a canonical JCS projection. The compared fields are constrained to the required subset (`run_id`, `sequence`, `event_type`, `emitted_at`) and optional subset (`dispatch_id`, `attempt_id`, `route_resolution_id`). Projections are sorted by `(run_id, sequence)` before RFC 8785 / JCS serialization, and optional fields are omitted when absent rather than serialized as null.
- **Component E (Non-Vacuity Guard - S5 §4.5)**: The golden projections in `examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py` are hand-authored, independent literal witnesses rather than same-source transforms of the store-seed events. The comparator is tested against a known-divergent pair (`known-divergent-pair`) to prove it blocks divergent runs. The field that differs in the negative control is **`route_resolution_id`**.
- **Component C (Divergence Classification - S5 §4.3)**: Any difference in the compared field subset is treated as a `blocker`. Any unclassified byte-level divergence or unrecognized recovery class fails closed as a `blocker`.
- **Component D (Comparison-Harness Contract - S5 §4.4)**: The comparator performs read-only checks over the projections, mutating no state. The generated `ComparisonReport` is never receipt evidence, contains no `evidence_trust_tier` field, and explicitly asserts that reconstruction remains scheduling-authoritative and C5 is not approved.
- **Scope Verification**: No frozen schema, store, recovery, or trust module has been touched. The certification was performed via static inspection of read-only code and fixtures.

## Verdict
Approve
