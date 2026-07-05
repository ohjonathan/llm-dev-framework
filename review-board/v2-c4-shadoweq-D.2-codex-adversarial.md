---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-c4-shadoweq
status: completed
---

## Findings
None.

Comparator matches S5 §4.1: selected fields are exactly `run_id`, `sequence`, `event_type`, `emitted_at`, plus optional `dispatch_id`, `attempt_id`, `route_resolution_id`; optionals are omitted and null optionals are rejected; canonical bytes are over arrays sorted by `(run_id, sequence)`. See [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:95), [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:323), and [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:423).

Non-vacuity is satisfied. Passing fixtures use hand-authored independent golden projections, not an events-to-projection helper or same-source transform. See [corpus.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py:14). The live negative control differs in exactly `route_resolution_id`, and the test asserts that this is the sole blocker field. See [corpus.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py:456) and [fixtures.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/examples/v2-wave4-c4-shadow-equivalence-fixtures.py:518).

Fail-closed behavior is present: selected-field mismatches and optional presence mismatches are blockers, selected fields cannot be recorded deltas, and unclassified byte divergence fails closed to blocker. See [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:549), [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:592), and [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:801).

SC-2 wall holds: `compare_run` only reads `shadow_projection` and `classify_run`, the report has no receipt/trust/C5 approval surface, and tests assert store/projection/reconstruction inputs are unchanged. See [shadow_equivalence.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/shadow_equivalence.py:832), [fixtures.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/examples/v2-wave4-c4-shadow-equivalence-fixtures.py:871), and [fixtures.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/examples/v2-wave4-c4-shadow-equivalence-fixtures.py:1000).

No scope breach found: current status/diff checks showed no modifications to `run_state_store.py`, `run_state_recovery.py`, route trust, or `manifest/run-state.schema.yaml`.

Verification run:
`python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py` passed.
`bash scripts/verify-c4-shadow-equivalence.sh` passed.

## Verdict
Approve
