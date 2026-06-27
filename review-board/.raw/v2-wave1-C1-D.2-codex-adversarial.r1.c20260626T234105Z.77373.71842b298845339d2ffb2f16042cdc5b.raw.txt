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

1. **Gate 1 content-addressing is bypassable through reachable raw `_conn`.**

The public `put_route_resolution()` path recomputes and rejects mismatches at [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:604), but the store exposes the live SQLite handle as `_conn` at [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:481). A raw insert can persist a `route_resolutions` row whose stored hash does not match the §4.1 preimage.

Observed:

```text
raw_hash_insert_persisted= True
claimed= sha256:dddd...
computed= sha256:9c31f89d6798f9c25acb826c80d70e94bf47ba811f12082c034876a73e7177d7
```

Expected: reject the insert at runtime, or make raw writes impossible/out-of-contract by a harder boundary than a reachable attribute.

2. **Gate 3 blob scanning is bypassable through raw `_conn`.**

The engine’s recursive normalized scan catches nested/obfuscated keys at [run_state_store.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:266), but SQL triggers only reject top-level canonical `$.evidence_trust_tier` and explicitly do not enumerate nested/obfuscated keys at [run-state.triggers.sql](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql:119). Raw inserts persisted nested `evidenceTrustTier` in both `operator_decision` and `execution_policy`. Raw SQL also persisted a fake `sk-...` secret in `operator_decision`.

Observed:

```text
raw_event_blob= {'sequence': 0, 'operator_decision': '{"decided_by": "op", "decision": "approve", "nested": {"evidenceTrustTier": "strict-p3"}}'}
raw_route_blob= {"workspace_access": "read-only", ..., "nested": {"evidenceTrustTier": "strict-p3"}}
raw secret persisted: {"rationale": "logs/opencode/sk-FAKE1234567890abcdefFAKE0987654321/stderr.txt"}
```

Expected: reject nested strict-P3/tier keys and raw secret material before persistence.

## Reproduction

Compact blocker repro command run from repo root:

```bash
python3 - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / 'scripts' / '_lib'))
from run_state_store import RunStateStore, compute_route_resolution_sha256
TS='2026-06-26T00:00:00Z'
base={'workspace_access':'read-only','network_access':'none','shell_permissions':'none','secret_path_access':'env-refs-only','sandbox_policy':'local-sandbox'}
def route_obj(rr, att, policy):
    return {'route_resolution_id':rr,'attempt_id':att,'plan_digest':'sha256:'+'a'*64,'policy_digest':'sha256:'+'b'*64,'catalog_snapshot_hash':'sha256:'+'c'*64,'resolver_version':'resolver.v1','requested_model_id':'m1','selected_catalog_model_id':'m2','provider_returned_model_id':'m2','execution_policy':policy}
def add_route(s, disp, att, rr, sha, policy):
    s.add_dispatch(disp,'run.breach',TS); s.add_attempt(att,disp,'run.breach',TS)
    s._conn.execute('INSERT INTO route_resolutions (route_resolution_sha256, route_resolution_id, run_id, dispatch_id, attempt_id, plan_digest, policy_digest, catalog_snapshot_hash, resolver_version, requested_model_id, selected_catalog_model_id, provider_returned_model_id, execution_policy, capability_record_ref) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (sha,rr,'run.breach',disp,att,'sha256:'+'a'*64,'sha256:'+'b'*64,'sha256:'+'c'*64,'resolver.v1','m1','m2','m2',json.dumps(policy),None))
with RunStateStore(':memory:') as s:
    s.init_run('run.breach', TS)
    claimed='sha256:'+'d'*64
    expected=compute_route_resolution_sha256(route_obj('rr.hash','att.hash',base))
    add_route(s,'disp.hash','att.hash','rr.hash',claimed,base)
    s._conn.execute('INSERT INTO run_event_log (run_id, sequence, event_type, occurred_at, operator_decision) VALUES (?,?,?,?,?)', ('run.breach',0,'operator_decision',TS,json.dumps({'decided_by':'op','decision':'approve','nested':{'evidenceTrustTier':'strict-p3'}})))
    add_route(s,'disp.blob','att.blob','rr.blob','sha256:'+'e'*64,dict(base,nested={'evidenceTrustTier':'strict-p3'}))
    s._conn.commit()
    print('raw_hash_insert_persisted=', claimed != expected, 'claimed=', claimed, 'computed=', expected)
    print('raw_event_blob=', dict(s._conn.execute("SELECT sequence, operator_decision FROM run_event_log WHERE sequence=0").fetchone()))
    print('raw_route_blob=', s._conn.execute("SELECT execution_policy FROM route_resolutions WHERE route_resolution_id='rr.blob'").fetchone()[0])
PY
```

## Passed Attacks

`python3 examples/v2-wave1-c1-run-state-store-fixture.py` passed all fixture gates. `bash scripts/verify-run-state.sh` also passed.

Public API attacks rejected: route update/delete, public hash mismatch, key-order/nested-order canonicalization drift, absent vs `null` `capability_record_ref`, event update/delete, CAS gap/duplicate, `sequence=False`, `sequence=0.5`, missing `route_resolved` tuple, null `operator_decision`, nested/camelCase/fullwidth strict-P3 keys, JSON-string blob tier smuggling, and long-path fake secret.

Two-ledger checks passed: no tier-like columns, no `evidence_receipts` table, no C1 cross-write path into receipt inventory. Frozen `manifest/run-state.ddl.sql` and `manifest/run-state.schema.yaml` had no git diff.

SC-6/SC-7 passed: shadow projection is read-only, no FSM/scheduler/executor import in the C1 engine, and the no-restamp fixture showed run-state tamper does not alter `strict_p3_core`.

## Should-Fix

`manifest/v2-wave1-C1.yaml` has a stale cardinality guard: `grep -c evidence_trust_tier scripts/_lib/run_state_store.py` expects `0`, but current engine has 5 legitimate rejection/comment occurrences. The runtime verifier passes; the manifest guard would fail if enforced literally.

## Out Of Scope

I did not treat SHA-256 cryptographic second-preimage attacks, dropping triggers/tables, editing the frozen DDL/schema, or privileged destructive SQLite schema rewrites as in-scope.
