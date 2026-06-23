---
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave0-L1
status: completed
---

# v2 Wave 0 L1/L4 D.5 Verifier Re-Review

## Verdict

Request changes

## Findings

### D5-CODEX-001
severity: blocker  
file:line: manifest/run-state.ddl.sql:157

`route_resolutions.route_resolution_sha256` is still declared as `TEXT PRIMARY KEY` without `NOT NULL`. In SQLite rowid tables, non-integer primary keys do not reliably imply `NOT NULL`, and the hash `CHECK` also passes on `NULL`. Direct in-memory SQLite execution against the current DDL accepted a `route_resolutions` row with `route_resolution_sha256 = NULL`; it also accepted `NULL` text PKs for `runs.run_id`, `dispatches.dispatch_id`, and `attempts.attempt_id`.

Why it matters: this breaks the immutable content-addressed route_resolution invariant and weakens the L4 receipt binding. A route resolution row can exist without the content address receipts are supposed to bind to.

Concrete fix: add explicit `NOT NULL` to all text primary-key columns, especially `route_resolutions.route_resolution_sha256`; preferably also `runs.run_id`, `dispatches.dispatch_id`, and `attempts.attempt_id`. `STRICT` or `WITHOUT ROWID` may be added if compatible, but do not rely on `TEXT PRIMARY KEY` alone.

### D5-CODEX-002
severity: major  
file:line: manifest/run-state.ddl.sql:269

The DDL still does not enforce the event-type required-field matrix. The YAML schema correctly rejects malformed events, but the SQL table only checks partial-spine co-presence when IDs are present. Direct SQLite execution accepted `event_type='route_resolved'` with no `dispatch_id`, `attempt_id`, or `route_resolution_id`, and accepted `event_type='operator_decision'` with `operator_decision = NULL`.

Why it matters: the D.4 event matrix is only partially resolved. A DDL-valid operational ledger can claim a route was resolved without binding any route resolution, which diverges from the L1 spec and from the YAML contract.

Concrete fix: add DDL `CHECK`s mirroring the YAML matrix:
`route_resolved` requires `dispatch_id`, `attempt_id`, `route_resolution_id`; attempt lifecycle events require `dispatch_id` and `attempt_id`; `dispatch_created` requires `dispatch_id`; `operator_decision` requires `operator_decision`.

## Confirmed Resolved

Direct checks confirmed the D.4 schema fixes for CAS: `at_sequence` requires `sequence`, `run_event_log` requires `new_sequence`, first append with `absent` requires `new_sequence: 0`, and `attempt`/`route_resolution` reject sequence appends.

The composite FK spine now rejects cross-run attempts, cross-run route resolutions, full-spine cross-run events, and the prior NULL-dispatch bypass when IDs are present. DDL hash checks reject malformed non-null hashes. L4 grandfathering holds at the schema layer: legacy receipts validate unchanged, `coverage_manifest_sha256` requires `coverage_manifest_path`, and `route_resolution_sha256` remains optional with lowercase `sha256:` shape.
