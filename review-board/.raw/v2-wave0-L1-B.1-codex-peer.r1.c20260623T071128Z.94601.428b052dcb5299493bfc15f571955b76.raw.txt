---
phase: B.1
role: peer
family: codex
deliverable_id: v2-wave0-L1
status: completed
---

# v2 Wave 0 L1/L4 Re-Review

## Verdict
Request changes

## Findings

### W0-L1-B1-001 — blocker
Severity: blocker  
Location: `manifest/run-state.ddl.sql:157`

`route_resolutions.route_resolution_sha256` is declared `TEXT PRIMARY KEY` but not `NOT NULL`. In SQLite rowid tables, non-`INTEGER PRIMARY KEY` columns can still accept `NULL`; `CHECK` constraints also pass on `NULL`. I verified the current DDL accepts a route_resolution row with `route_resolution_sha256 = NULL`, bypassing the content-address shape and breaking the claim that the hash is the immutable primary content address.

Why it matters: this undercuts W0-L1’s content-addressed route_resolution invariant and W0-L4’s receipt binding. A receipt cannot reliably bind to a missing hash, and the DDL does not actually enforce the schema’s required `^sha256:[0-9a-f]{64}$` field.

Concrete fix: add explicit `NOT NULL` to every SQLite text primary-key field, at minimum `route_resolutions.route_resolution_sha256`, and preferably all token/hash PKs: `runs.run_id`, `dispatches.dispatch_id`, `attempts.attempt_id`, `route_resolutions.route_resolution_sha256`. Consider `STRICT` / `WITHOUT ROWID` if compatible, but do not rely on `PRIMARY KEY` alone.

### W0-L1-B1-002 — major
Severity: major  
Location: `manifest/run-state.ddl.sql:224`

The DDL does not mirror the event-type required-field matrix. The YAML schema requires `route_resolved` to carry `dispatch_id`, `attempt_id`, and `route_resolution_id`; attempt lifecycle events to carry `dispatch_id` and `attempt_id`; `dispatch_created` to carry `dispatch_id`; and `operator_decision` to carry `operator_decision`. The SQL table only has co-presence checks when IDs are present, so an insert like `event_type='route_resolved'` with all FK columns omitted is structurally accepted by the DDL.

Why it matters: D.4 did add the YAML event matrix, but the SQL contract is presented as the declarative mirror for run_event_log invariants. A Wave-1 engineer implementing against the DDL can append meaningless lifecycle events unless they infer an external schema-validation step.

Concrete fix: add SQL `CHECK` constraints that mirror the YAML event matrix, or explicitly state as a Wave-1 write-path requirement that every run_event_log insert MUST validate against `manifest/run-state.schema.yaml` before persistence. The stronger fix is DDL checks such as `event_type <> 'route_resolved' OR (...)`, `event_type NOT IN (...) OR (...)`, and `event_type <> 'operator_decision' OR operator_decision IS NOT NULL`.

## Resolved Items Confirmed

D.4’s main fixes are present: CAS `if/then` now requires `at_sequence.sequence`, requires `run_event_log.new_sequence`, and pins first append to `new_sequence: 0`; composite FK spine rejects cross-run mixing when keys are non-null; the route_resolution hash preimage is specified with RFC 8785 JCS and self-field exclusion; hash `CHECK`s are tightened to 64 lowercase hex; `coverage_manifest_sha256` depends on `coverage_manifest_path`; L4 documents dangling-hash warning policy and SC-7 no-restamp behavior; and the JSON-blob wall is called out with a Wave-1 parse/scan requirement.
