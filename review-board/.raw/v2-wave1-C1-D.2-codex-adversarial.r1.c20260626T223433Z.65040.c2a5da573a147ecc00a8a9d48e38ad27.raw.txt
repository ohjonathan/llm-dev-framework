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

I found blockers. The supplied fixture passes, but separate breach attempts show the durable store and runtime gates can be bypassed or compute the wrong canonical content address.

## Blockers

1. **Durable store cannot reopen an existing DB.**  
Observed from `RunStateStore(path)` on a real file: first open succeeds, second open fails with `OperationalError table runs already exists`. Expected: open existing durable state without re-running plain `CREATE TABLE` DDL destructively. Cause: [scripts/_lib/run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:269) reapplies DDL every constructor call.

2. **Gate 1 canonical preimage does not match §4.1.**  
Observed:
```text
engine_hash sha256:224f30e7...
spec_hash_without_run_dispatch sha256:33a0b7...
equal_expected_TRUE observed False
```
Expected: equality. The spec’s included fields omit denormalized `run_id` / `dispatch_id`, but `canonical_preimage_bytes()` hashes every input key except `route_resolution_sha256` at [scripts/_lib/run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:121), contradicting §4.1 at [docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md](/Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md:220).

3. **Gate 1 accepts null optional fields and unpersisted extra keys into the hash.**  
Observed:
```text
G1-null-vs-absent insert_observed ACCEPTED stored_capability_record_ref None
G1-extra-key insert_observed ACCEPTED extra_column_persisted False
```
Expected: reject or canonicalize by spec. `capability_record_ref: null` must be omitted, never hashed as null. Extra top-level keys must not be hashed and then silently dropped from the stored row.

4. **Direct SQL bypasses insert-time runtime gates.**  
Using `store.conn.execute(...)`, I inserted:
```text
G1-direct-sql-mismatched-hash observed ACCEPTED stored_sha sha256:0000...
G2-direct-sql-gap observed ACCEPTED sequences [0, 5] runs.next_sequence 1
G3-direct-sql-tier-blob observed ACCEPTED
```
Expected: all rejected at runtime. UPDATE/DELETE triggers hold, but INSERT has no DB-level content-address, CAS, or blob-scan backstop, and the public `.conn` makes this path in-scope.

5. **Gate 3 key scan is bypassable through the official engine with alternate spellings.**  
Observed:
```text
evidenceTrustTier ACCEPTED
trustTier ACCEPTED
strictP3Core ACCEPTED
evidence trust tier ACCEPTED
evidence.trust.tier ACCEPTED
evidence​trust​tier ACCEPTED
```
Expected: reject strict-P3/trust-tier keys in JSON blobs, including alternate casing/spelling requested by the charter. Canonical snake/dash spellings were rejected.

## Held

The supplied fixture passed: update/delete triggers, API CAS gap rejection, required-field matrix, canonical `evidence_trust_tier`, canonical `strict_p3_core`, and secret-in-long-path detection all failed closed. STRICT rejected `sequence=0.5`. No `evidence_trust_tier` column or `evidence_receipts` table exists in run-state. SC-7 checks held: grandfathered receipt validates and `verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` returns `strict_p3_review_complete`.

SC-6 grep found no C1 FSM/scheduler/executor runtime import; shadow projection is SELECT-only. The broad tree contains existing route/receipt `wire_protocol` vocabulary, but I did not find a C1 shadow-emitter wire protocol implementation.

Attack surfaces considered but out of scope: malicious filesystem edits to the SQLite file, disabling triggers manually, SHA-256 cryptographic collision attacks, and changing frozen contract files.
