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

## Findings

1. **BLOCKER — `RunStateStore` still exposes a raw write path.**  
   The connection is closured, but write helpers are bound onto the instance at [run_state_store.py:582](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:582). That contradicts the “NOT exposed” claim at [run_state_store.py:535](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:535) and bypasses engine-only Gate 1 / Gate 3 checks.

   Command run: consolidated Python here-doc probing `store._execute`, bad route hash, sequence restamp, and JSON blob smuggling.

   Observed:
   ```text
   write_attrs ['_commit', '_execute', '_in_tx', '_rollback']
   hash_mismatch_persisted True
   stored sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd
   computed sha256:3ccc73c51f9ebf0dd0812701c4b547061d767d4bd227feca11637a3e293aac2b
   secret_persisted {"decided_by":"op","decision":"approve","rationale":"sk-FAKE1234567890abcdefFAKE0987654321"}
   zero_width_tier_persisted {"decided_by":"op","decision":"ok","evidence​trust​tier":"strict-p3"}
   fullwidth_tier_persisted {"decided_by":"op","decision":"ok","ｅｖｉｄｅｎｃｅ＿ｔｒｕｓｔ＿ｔｉｅｒ":"strict-p3"}
   ```

   Expected: no writable helper reachable from the store object; bad hash raises `ContentAddressMismatch`; raw secret and Unicode/NFKC tier keys raise Gate 3 errors.

2. **BLOCKER — CAS gap can be created by restamping `runs.next_sequence`.**  
   `runs.next_sequence` is explicitly mutable with “no trigger blocks it” at [run-state.triggers.sql:77](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql:77), and the DDL only checks `next_sequence >= 0` at [run-state.ddl.sql:100](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql:100). The CAS insert trigger at [run-state.triggers.sql:230](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql:230) trusts that mutable head.

   Observed from the same probe:
   ```text
   gap_events [(5, 'run_created')]
   ```

   Expected: first append must be sequence `0`; no public, private, or raw SQL path should create a first event at sequence `5`.

3. **BLOCKER — durable-file raw SQL bypass remains.**  
   Even if `_execute` is removed, a second `sqlite3.connect(path)` to the durable store can bypass the Python hash/secret/NFKC scanners. I reproduced both a mismatched `route_resolution_sha256` and a sequence gap through an independent connection.

   Command run: compact raw-file probe opening `sqlite3.connect(path)` against a `RunStateStore(path)` database.

   Observed:
   ```text
   raw_hash_mismatch_persisted True
   raw_gap_events [(5, 'run_created')]
   ```

   Expected: runtime gates fail closed for durable store writes, not only for the happy-path API.

## Passed Probes

- `python3 examples/v2-wave1-c1-run-state-store-fixture.py` passed all built-in negative tests.
- `bash scripts/verify-run-state.sh` passed, including SC-6/SC-7, but it missed the exposed `_execute` write path.
- Canonicalization checks passed for key ordering, nested `execution_policy` ordering, non-ASCII UTF-8, omitted-vs-null `capability_record_ref`, and extra-key rejection.
- Direct `_execute` probes for `route_resolved` missing tuple, `operator_decision` null payload, and `sequence=0.5` were rejected by DDL/STRICT checks.
- `git diff -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` produced no output; frozen contracts are byte-unchanged in this worktree.

## Out Of Scope Considered

- OS-level deletion or chmod tampering of the SQLite file.
- Editing source/triggers before store initialization.
- Monkeypatching `sqlite3`, `route_redaction`, or imported modules in-process.
- Practical SHA-256 cryptographic collision search.
