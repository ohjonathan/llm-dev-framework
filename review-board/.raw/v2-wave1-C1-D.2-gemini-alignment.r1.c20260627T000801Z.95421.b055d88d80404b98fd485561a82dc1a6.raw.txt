---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-c1
status: completed
---

# Board A Alignment Review — V2-C1 run-state store

This review evaluates the alignment of the Wave 1 (C1) SQLite run-state engine implementation in [run_state_store.py](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py) and [run-state.triggers.sql](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql) against the frozen W0-L1 contract specifications and §11 invariants.

## Constraint Verification

| Alignment Area / Constraint | Spec Authority (Doc:Line) | Implementation Status / References | Verification Notes |
| :--- | :--- | :--- | :--- |
| **1. Frozen Contracts Byte-Unchanged** | [v2-wave0-l1-spec:15-22](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L15-L22) | Verified by preflight. DDL applied from [run-state.ddl.sql](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql). | Contract schemas are unchanged; Wave 1 hardening logic is applied purely as an enforcement layer. |
| **2. §4.1 Canonical Preimage Recipe** | [v2-wave0-l1-spec:220-257](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L220-L257) | [run_state_store.py:126-245](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L126-L245) (`canonical_preimage_bytes`) | preimage built from explicit property list. Denormalized spine columns (`run_id`, `dispatch_id`) are excluded. Absent optionals are omitted. Keys sorted recursively at all depths. No trailing newline. sha256 prefix matches. |
| **3. Event Required-Field Matrix** | [v2-wave0-l1-spec:107-140](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L107-L140) | [run_state_store.py:346-380](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L346-L380) (`_validate_event_matrix`), [run-state.ddl.sql:299-317](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql#L299-L317) | Validates event schema properties. Composite FKs forced through SQLite CHECK constraints to prevent NULL-skip bypasses. |
| **4. Two-Ledger Wall Enforcement** | [v2-wave0-l1-spec:79-106](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L79-L106), [v2-proposal:849-850](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/v2-proposal.md#L849-L850) | [run_state_store.py:71-96](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L71-L96), [run-state.triggers.sql:108-175](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql#L108-L175) | Run-state has no path into receipt inventory. Obfuscated key spellings are caught by key normalization (NFKC fold + non-alnum strip) at both engine and database trigger levels. |
| **5. String-Encoded Blob Bypass** | [v2-wave0-l1-spec:387-398](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L387-L398) | [run_state_store.py:284-321](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L284-L321) (`coerce_blob_object`), [run-state.triggers.sql:177-208](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql#L177-L208) | Engine pre-loads JSON string fields to objects before scanning keys. Triggers reject non-object JSON values (`json_type != 'object'`). |
| **6. SQLite Connection Containment** | [v2-proposal:933-936](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/v2-proposal.md#L933-L936) | [run_state_store.py:439-447, 492-499, 580-587](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L439-L447) | Connection references are held solely in a local closure variable within `__init__`, exposing no writable attribute on the class instance. |
| **7. STRICT SQLite Typing** | [v2-wave0-l1-spec:363-378](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md#L363-L378) | [run-state.ddl.sql:80, 112, 139, 178, 251](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql#L80), [run_state_store.py:779-783](file:///Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py#L779-L783) | Tables use SQLite STRICT mode. Engine explicitly blocks boolean sequence inputs on the CAS path to prevent int subclass coercion. |

## Deviations

There are no identified deviations from the W0-L1 spec or the §11 invariants. The implementation correctly addresses all findings from prior codex/GLM feedback rounds, including:
* Complete encapsulation of the SQLite connection in closures to prevent bypass of the engine's serialization and validation gates.
* Normalization of keys using NFKC folding and non-alphanumeric stripping to detect obfuscated trust-tier keys at both levels.
* Strict validation and coercion of JSON-text blob fields to prevent JSON-encoded-string bypasses of key-scanning and SQL-level assertions.
* Atomicity of CAS inserts utilizing SQLite `BEGIN IMMEDIATE` transaction locking, with direct database triggers managing the sequence pointer increments.

## Verdict

Approve
