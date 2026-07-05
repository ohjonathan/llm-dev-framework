---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-c4-shadoweq
status: completed
evidence_mode: static-inspection
---

# C4 Alignment Review - B.1 Design

## Findings

The design of the C4 shadow-equivalence harness has been verified via static inspection of the protocol specification, the core comparison library, and the fixture corpus/test suite.

### 1. Equality reading (Section 4.1)
- The core implementation in [shadow_equivalence.py](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py) defines the `==` comparison strictly as a **field-equal comparison over a canonical projection**.
- Projections are filtered to the exact required (`run_id`, `sequence`, `event_type`, `emitted_at`) and optional (`dispatch_id`, `attempt_id`, `route_resolution_id`) field subsets.
- Absent optional fields are omitted completely rather than serialized as `null`.
- The serialized preimage is canonicalized using JCS/RFC-8785 rules via `json.dumps(..., sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")` after sorting by the tuple key `(run_id, sequence)`.

### 2. Fixture-Corpus Composition (Section 4.2)
- The corpus defined in [corpus.py](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py) includes exactly the nine mandated rows.
- The test suite in [v2-wave4-c4-shadow-equivalence-fixtures.py](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/examples/v2-wave4-c4-shadow-equivalence-fixtures.py) verifies that all four frozen S1 recovery classes (`clean-terminal`, `recoverable-open`, `recoverable-interrupted-attempt`, and `terminal-unrecoverable`) are covered.
- Spine rules for retry/fallback paths are correctly exercised, ensuring that missing/mismatched `dispatch_id` + `attempt_id` on spine events will block.
- At least one partial store and a known-divergent negative pair are implemented.

### 3. Divergence Classification (Section 4.3)
- Divergences are classified as either `blocker` or `recorded-delta`.
- Unclassified or unrecognized divergences fail-closed to a blocker disposition.

### 4. Comparison-Harness Contract (Section 4.4)
- The harness is strictly read-only and behaves as an observer, mutating no store records or logs.
- The comparison report does not emit receipt evidence, carry `evidence_trust_tier`, or trigger scheduling-authority flips.
- The report includes a fixed statement explicitly denoting that reconstruction remains authoritative for scheduling and that the C4 report is not a C5 approval.

### 5. Vacuity Guard (Section 4.5)
- The test suite verifies that the comparator fails on known-divergent inputs.
- Same-source and before-equals-after controls are verified and rejected as non-discharging.

## Verdict

Approve
