---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-c1
status: completed
---

# Board A Adversarial Review — V2-C1 Run-State Store

## Verdict
Request changes

## Blockers

1. Gate 3 is bypassable through the public API by passing JSON blobs as JSON-encoded strings.

The scanner only recursively inspects parsed `dict`/`list` keys in [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:266), but `put_route_resolution()` and `append_event()` accept scalar strings and then `json.dumps()` them into the DB at [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:529) and [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:652).

Repro command run: `python3 - <<'PY' ... PY` with direct `RunStateStore` calls.

Observed output:

```text
execution_policy_json_string: ACCEPTED sha256:b62df1a5ff6c2ff19231a50c5075a5802de18ef7103d698493f4d817cdc56dec
stored_execution_policy= "{\"workspace_access\": \"read-only\", ... \"evidence_trust_tier\": \"strict-p3\"}"
capability_record_ref_json_string: ACCEPTED sha256:dbe809b28ccfac3ea940fbd22ab5d9803f6df89902421818ec18984d0612b994
stored_capability_record_ref= "{\"family\": \"anthropic\", ... \"strict_p3_core\": true}"
operator_decision_json_string: ACCEPTED 0
stored_operator_decision= "{\"decided_by\": \"op\", \"decision\": \"approve\", \"evidence_trust_tier\": \"strict-p3\"}"
```

Expected: all three writes rejected before persist. This is a public-method breach of the JSON-text-blob scan, not just a raw SQL bypass.

2. Gate 1 and Gate 2 insert-time checks are bypassable through the reachable `_conn` handle.

The class documents `_conn` as private, but it is still reachable on the actual object at [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:411). Board A’s charter is runtime enforcement, and direct SQL can insert both a mismatched content hash and a sequence gap.

Observed output from the same repro command:

```text
raw_mismatched_hash_insert: ACCEPTED 1
raw_hash_row= {'route_resolution_sha256': 'sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd', 'selected_catalog_model_id': 'tampered'}
raw_gap_sequence_insert: ACCEPTED 1
raw_gap_rows= [{'sequence': 5, 'event_type': 'run_created'}]
raw_gap_next_sequence= 0
```

Expected: reject mismatched `route_resolution_sha256` and reject `run_event_log` sequence gaps at runtime. If direct SQL is intentionally out-of-contract, the store needs a harder boundary than a naming convention, or SQL-level CAS/hash guards where feasible.

3. Gate 2 accepts a boolean sequence through the public API.

Observed output:

```text
sequence_false: ACCEPTED 0
stored_sequence= {'sequence': 0, 'type': 'integer'}
```

Expected: reject JSON boolean/non-integer sequence input. `sequence=0.5` was rejected, but `False == 0` passes the Python CAS comparison at [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:597) and is then coerced by `int()` at [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:645).

## Passed Attacks

`python3 examples/v2-wave1-c1-run-state-store-fixture.py` passed, including normal-path negative tests for route-resolution update/delete, public hash mismatch, event update/delete, public CAS gap, event matrix, parsed forbidden keys, and fake secret detection.

`./scripts/verify-run-state.sh` also passed, including schema validation, trigger load, C1 fixture, SC-6 grep, grandfathered receipt validation, and no-restamp tamper fixture.

Additional probes found:

- Canonical preimage key order and nested `execution_policy` key order are stable.
- Non-ASCII string content hashes consistently under the implemented canonicalization.
- `capability_record_ref=None` hashes the same as absent and is omitted from the preimage.
- A trailing-newline hash differs from the canonical no-newline hash.
- Parsed nested/alternate forbidden keys are rejected: `evidenceTrustTier`, `trustTier`, `strictP3Core`, uppercase, dotted, spaced, and zero-width-spliced forms.
- Raw fake `sk-...` secret in parsed `capability_record_ref` is rejected.
- Raw SQL `UPDATE`/`DELETE` on `route_resolutions` and `run_event_log` are rejected by triggers.
- Raw SQL `sequence=0.5` is rejected by SQLite STRICT typing.
- Raw SQL `route_resolved` missing its tuple is rejected by DDL CHECK constraints.

## Wall Checks

`git diff -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` produced no output: frozen contracts are byte-unchanged in this worktree.

No `evidence_trust_tier`, `trust_tier`, or `strict_p3` columns exist in the run-state tables, and no `evidence_receipts` table exists in the run-state store. Greps found lifecycle receipt references to `route_resolution_sha256`, but no C1 code path cross-writing `run_event_log` into the receipt inventory.

SC-6 held under grep and runtime projection checks: `shadow_projection()` is SELECT-only and imports no FSM, scheduler, executor, or runtime wire protocol.

SC-7 held under `examples/v2-wave0-no-restamp-tamper-fixture.py`: run-state tamper altered no `strict_p3_core` verdict.

## Out Of Scope

I did not treat SHA-256 second-preimage attacks, dropping triggers/tables, changing the DDL, or opening the SQLite file with privileged destructive SQL as in-scope.
