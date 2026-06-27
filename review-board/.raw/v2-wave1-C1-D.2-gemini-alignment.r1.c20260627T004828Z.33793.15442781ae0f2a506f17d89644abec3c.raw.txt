---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-c1
status: completed
---

# Board A Alignment Review — V2-C1 run-state store

This alignment review evaluates the v2 Wave 1 (C1) SQLite run-state store engine (`run_state_store.py` and `run-state.triggers.sql`) against the frozen W0-L1 contract specification (`docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md`) and the v2 proposal invariants (`docs/v2/v2-proposal.md` §11).

## 1. Constraint Verification

The implementation has been verified for structural conformance and runtime hardening. Below is the verification status mapped to contract and specification authorities:

| # | Spec Constraint / Invariant | Spec Authority | Implementation Verification | Status |
|---|---|---|---|---|
| **1** | **Frozen Contracts Byte-Unchanged** | [W0-L1 Spec:L18-22](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L18-L22) | Verified via preflight. The declarative DDL [`run-state.ddl.sql`](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql) and schema [`run-state.schema.yaml`](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.schema.yaml) match origin/main exactly. The engine [`run_state_store.py`](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L12-L14) operates strictly on top of these schema declarations without modifying any column. | **Compliant** |
| **2** | **Canonical Preimage Recipe** | [W0-L1 Spec:L220-254](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L220-L254) | [`run_state_store.py`:L189-246](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L189-L246) constructs `canonical_preimage_bytes` using the exact properties allowlist. Denormalized fields (`run_id`, `dispatch_id`) are excluded; absent optional `capability_record_ref` is omitted (never serialized as `null`); keys are sorted lexicographically at all levels via JCS-compatible `json.dumps(sort_keys=True)`; has no trailing newline; and prefixes the lowercase hex hash with `sha256:`. | **Compliant** |
| **3** | **Event-Type Required-Field Matrix** | [W0-L1 Spec:L107-140](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L107-L140) | [`run_state_store.py`:L346-380](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L346-L380) implements `_validate_event_matrix` mapping each event type to its required columns. [`run-state.ddl.sql`:L296-317](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql#L296-L317) mirrors this with CHECK constraints enforcing identical fields. | **Compliant** |
| **4** | **Two-Ledger Structural Wall** | [v2-proposal:L362-387](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/v2-proposal.md#L362-L387), [L847-855](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/v2-proposal.md#L847-L855) | [`run_state_store.py`:L85-96, L249-344](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L85-L96) scans JSON blobs recursively, NFKC-normalizing keys to block `evidencetrusttier`, `strictp3`, and `trusttier` substrings. String-encoded JSON scalars are intercepted via `coerce_blob_object` and parsed before validation to prevent bypasses. DB triggers in [`run-state.triggers.sql`:L108-208](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql#L108-L208) verify `json_type == 'object'` and walk `json_tree` to enforce the wall on raw SQL insertions. | **Compliant** |
| **5** | **SQLite STRICT Integer Typing** | [W0-L1 Spec:L363-378](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L363-L378) | Tables carry the `STRICT` suffix in [`run-state.ddl.sql`](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql). To prevent python's `int` subclassing behavior from letting booleans pass the head validation, [`run_state_store.py`:L808-812](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L808-L812) explicitly rejects boolean sequence values. | **Compliant** |
| **6** | **Composite FK Spine** | [W0-L1 Spec:L288-331](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L288-L331) | [`run-state.ddl.sql`](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql) enforces same-run integrity via composite constraints on `dispatches`, `attempts`, `route_resolutions`, and `run_event_log`. CHECK constraints on `dispatch_id` and `attempt_id` co-presence ensure the composite FKs are active and cannot be NULL-skipped. | **Compliant** |
| **7** | **Sealed SQL Connections** | [W0-L1 Spec:L400-403](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L400-L403) | [`run_state_store.py`:L503-623](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L503-L623) seals instance properties by using Python `__slots__` and containing the active `sqlite3.Connection` strictly inside the `__init__` closure. Read access via `_ro` is restricted to read-only `SELECT` and `PRAGMA table_info` statements. | **Compliant** |

## 2. Deviations

No deviations from the frozen W0-L1 contract, spec, or Section 11 invariants were found. The engine implementation correctly applies all deferred Wave 1 gates, handles string-obfuscated JSON blob inputs, and maintains absolute segregation between operational sequencing and trust verification.

## Verdict

Approve
