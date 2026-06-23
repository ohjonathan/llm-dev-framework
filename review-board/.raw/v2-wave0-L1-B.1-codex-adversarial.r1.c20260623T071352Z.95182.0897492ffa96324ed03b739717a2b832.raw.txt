---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave0-L1
status: completed
---

# v2 Wave 0 L1/L4 Adversarial Re-Review

## Verdict
Request changes

## Findings

### W0-L1-B1-001
Severity: major  
Location: `manifest/run-state.ddl.sql:224`

The DDL still accepts event rows whose `event_type` semantically requires FK/payload fields, but where all those fields are omitted. The new CHECKs at `manifest/run-state.ddl.sql:269` only prevent partial-spine NULL-skip when `attempt_id` or `route_resolution_id` is present; they do not enforce the event-type matrix.

Concrete reproduction against the current DDL:

```sql
.read manifest/run-state.ddl.sql
INSERT INTO runs(run_id, schema_version, initialized_at)
VALUES ('runa', 1, '2026-06-22T00:00:00Z');

INSERT INTO run_event_log(run_id, sequence, event_type, occurred_at)
VALUES ('runa', 0, 'route_resolved', '2026-06-22T00:00:01Z');
```

This is accepted and leaves a `route_resolved` event with no `dispatch_id`, no `attempt_id`, and no `route_resolution_id`. I also reproduced the same class with `operator_decision` carrying no `operator_decision` payload.

Why it matters: the L1 spec says `route_resolved` binds an attempt to its resolution along the full same-run spine (`docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md:116`). A DDL-valid row can now claim that a route was resolved while binding no route at all, weakening the operational ledger and making the SQL contract diverge from the schema-layer D.4 fix.

Concrete fix: add event-type-specific DDL CHECKs mirroring the YAML matrix, e.g.:

```sql
CHECK (event_type != 'route_resolved'
       OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL AND route_resolution_id IS NOT NULL)),
CHECK (event_type NOT IN ('attempt_started','attempt_submitted','attempt_succeeded','attempt_failed')
       OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL)),
CHECK (event_type != 'dispatch_created' OR dispatch_id IS NOT NULL),
CHECK (event_type != 'operator_decision' OR operator_decision IS NOT NULL)
```

## Confirmed Resolved

The D.4 CAS schema fixes hold: `at_sequence` without `sequence`, `run_event_log` without `new_sequence`, first append with `new_sequence: 5`, and `attempt` with `at_sequence` are rejected; first append with `new_sequence: 0` validates.

Composite FK spine fixes hold for populated ids: cross-run attempts, cross-run route resolutions, full-spine cross-run `route_resolved`, and the prior NULL-dispatch partial-spine bypass are rejected. DDL hash CHECKs now reject malformed `sha256:` values. L4 grandfathering and coverage co-dependence also hold: pre-L4 receipts validate unchanged, `coverage_manifest_sha256` without `coverage_manifest_path` is rejected, and `route_resolution_sha256` requires the `sha256:` prefix.
