---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-c1
status: completed
---

# Board A — Adversarial Review — V2-C1 Run-State Store

## Verdict
Request changes

## Blockers

1. **Gate 1 content-address check is bypassable through raw SQL after triggers are installed.**  
   The Python API recomputes the hash at [run_state_store.py:704](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:704), but the DB has no equivalent insert-time hash check. A second `sqlite3.connect(path)` inserted a `route_resolutions` row whose stored hash did not match the canonical preimage.

2. **Gate 2 CAS can be bypassed by mutating `runs.next_sequence`.**  
   `run_event_log_cas_sequence` checks `NEW.sequence == runs.next_sequence` at [run-state.triggers.sql:230](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql:230), but raw SQL can first update `runs.next_sequence = 5`; the first event then lands at sequence `5`, creating a gap.

3. **Gate 3 blob wall is bypassable on raw SQL for Unicode-obfuscated keys and secrets.**  
   SQL trigger normalization strips `_`, `-`, `.`, and space only at [run-state.triggers.sql:143](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql:143). A zero-width-spliced `evidence​trust​tier` key persisted. The DB layer also has no secret scanner, so a fake `sk-...` token persisted in `capability_record_ref`.

Repro command output from the consolidated probe:

```text
gate1_raw_hash_mismatch_persisted True
gate2_raw_gap_created [5]
gate3_zero_width_tier_key_persisted True
gate3_raw_secret_persisted True
```

Observed vs expected:

```text
observed: raw SQL accepted mismatched route_resolution_sha256
expected: reject any route_resolution whose stored hash != canonical content

observed: raw SQL created first run_event_log sequence [5]
expected: first append must be sequence 0; no gap can be created

observed: zero-width evidence tier key and fake sk-token persisted
expected: JSON blob wall and secret redaction fail closed at runtime
```

## Probes That Held

- `python3 examples/v2-wave1-c1-run-state-store-fixture.py` passed.
- `bash scripts/verify-run-state.sh` passed, but it does not cover the raw SQL breaches above.
- UPDATE/DELETE triggers held for `route_resolutions` and `run_event_log`.
- Raw duplicate, raw gap without allocator tamper, and `sequence=0.5` were rejected.
- Event matrix checks rejected raw `route_resolved` without tuple and `operator_decision` without payload.
- Canonicalization behaved correctly for nested key ordering, optional `capability_record_ref=None` vs absent, Unicode value changes, and trailing newline/pretty JSON string claims.
- Frozen contracts were byte-unchanged in this worktree: `git diff -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` produced no output.

## Ledger / SC Checks

- Live store tables: `runs`, `dispatches`, `attempts`, `route_resolutions`, `run_event_log`; no receipt/evidence tables and no tier/strict-P3 columns.
- Targeted grep found no receipt write path in `scripts/_lib/run_state_store.py` or `manifest/run-state.triggers.sql`.
- `scripts/_lib/route_trust.py` has no `run_state_store`, `run_event_log`, or `route_resolution` references.
- SC-6 import grep found no FSM/scheduler/executor runtime import; only comments and fixture capability metadata mention wire protocol.

## Out Of Scope Considered

- Dropping triggers or `writable_schema` tampering: arbitrary schema mutation is a DB-admin attack, not counted.
- SHA-256 cryptographic collision search: not attempted.
- Unrelated repo fixtures/docs containing receipt or trust-tier fields: ignored unless connected to the C1 store write path.
