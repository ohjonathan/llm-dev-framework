---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-c1
status: completed
---

# Board A Peer Review (r2) — V2-C1 Run-State Store

## Verdict
Approve

The Wave-1 C1 run-state store is well-designed, complete, and implementable
without follow-up questions. All three W0-freeze carry-forward gates are
ENFORCED AT RUNTIME (verified by running the fixture, the `verify-run-state.sh`
verifier, and independent probes on this worktree — sqlite 3.53.2). The frozen
contracts (`manifest/run-state.ddl.sql`, `manifest/run-state.schema.yaml`) are
byte-unchanged vs HEAD; the engine loads them via `conn.executescript()` and
adds no column. The API is coherent, the error handling is granular and
fail-closed, and the docstrings honestly document the one genuine boundary
(content-address has no SQL-layer backstop because SQLite lacks `sha256`).

### Charter gates — evidence

**Gate 1 — route_resolution immutability + content-address.**
- BEFORE UPDATE/DELETE triggers FIRE (`run-state.triggers.sql:28-40`); proven
  via an independent raw connection on a durable file (g1a/g1b →
  `sqlite3.IntegrityError: route_resolutions is write-once: ...`).
- Write-time content<->hash check rejects a mismatch
  (`run_state_store.py:704-713`, `compute_route_resolution_sha256` over the
  §4.1 canonical preimage); proven g1c → `ContentAddressMismatch`.
- §4.1 preimage is the EXPLICIT included-field allowlist
  (`_PREIMAGE_REQUIRED_FIELDS` / `_PREIMAGE_OPTIONAL_FIELDS` at
  `run_state_store.py:143-159`), matching spec §4.1 step 1 exactly
  (run_id/dispatch_id excluded as denormalized spine ids). Round-trips from the
  PERSISTED canonical fields (B2 test: recomputed == stored PK).
- Documented boundary (NOT a blocker): the content-address has NO DB-layer
  backstop, unlike every other gate. I reproduced an independent raw
  `INSERT INTO route_resolutions ... VALUES ('sha256:'+'f'*64, ...)` with a
  forged-but-valid-shape hash and it **landed**. This is exactly the honest
  boundary stated at `run_state_store.py:499-501` ("SQLite has NO sha256, so
  the content address is enforced ONLY in put_route_resolution()"); the closure
  + `__slots__` seal (B-r3-1/B-r4-1, proven) is what closes the casual/named
  write path. The charter requires the write-time check (satisfied), not a DB
  sha256 trigger, so this is concur-level, not request-changes.

**Gate 2 — run_event_log append-only + CAS + event-type matrix.**
- BEFORE UPDATE/DELETE triggers fire (`run-state.triggers.sql:49-61`); proven
  g2a/g2b.
- CAS monotonic gap-free sequence is the DB-layer BEFORE INSERT trigger
  `run_event_log_cas_sequence` (`run-state.triggers.sql:230-242`), the SINGLE
  authority advancing `runs.next_sequence`; proven B-r2-2 (a: gap rejected,
  b: trigger advances to 1, c: stale re-insert rejected, d: unknown run_id
  rejected). Engine no longer double-advances.
- Event-type required-field matrix validated before persist
  (`_validate_event_matrix` at `run_state_store.py:369-379`) — an EXACT mirror
  of the schema's `run_event` `allOf` and the DDL CHECK constraints; proven g2d
  → `EventMatrixViolation`.
- Concurrency: `BEGIN IMMEDIATE` + PK UNIQUE collision (GLM-005) AND DB
  CAS-trigger ABORT both map to `CASViolation` (the CAS race-loser path);
  any OTHER `IntegrityError` is re-raised unchanged (fail-closed,
  `run_state_store.py:883-889`). Boolean sequence rejected (B-r2-3).

**Gate 3 — JSON-text-blob scan.**
- Forbidden tier/strict-P3 key rejected at ANY depth with obfuscation
  normalization (NFKC + alphanumeric skeleton, `_normalize_key` /
  `_scan_blob_keys` at `run_state_store.py:252-281`); proven g3a/g3b + codex#5
  (camelCase/spaced/dotted/zero-width/uppercase all rejected).
- Secret scan via `route_redaction` (READ-ONLY import, `:57`); proven g3c →
  `SecretInStateError`.
- JSON-encoded-STRING blob bypass closed (`coerce_blob_object` requires a
  parsed JSON object) + DB-layer `json_type != 'object'` backstop + `json_tree`
  nested-key backstop; proven B-r2-1 a/b/c/d + B-r3-1 step 6.

### Cross-cutting (charter "Plus")
- CAS correctness under concurrency: single-authority DB trigger; race maps
  to `CASViolation`. (Note: the engine's CAS read via `_ro` is outside
  `BEGIN IMMEDIATE`, so its `claimed_seq != next_seq` is an early-reject; the
  authoritative check is the DB trigger under the write lock — documented in
  the `append_event` comment block. Correct.)
- Immutable content-addressed route_resolution: write-once PK + UNIQUE(id) +
  UNIQUE(attempt_id) + UPDATE/DELETE triggers (engine write-time hash check).
- Two-ledger wall: NO `evidence_trust_tier` column on any table, NO
  `evidence_receipts` table (SC-7, proven by PRAGMA scan + table-list scan).
- SC-6 read-only shadow emitter: `shadow_projection` is SELECT-only (proven
  non-mutating); engine import surface is stdlib only (`hashlib/json/os/re/
  sqlite3/unicodedata`) + `route_redaction` — grep for
  `import (fsm|scheduler|executor|asyncio|threading|concurrent|multiprocessing)`
  is clean (the `verify-run-state.sh:113` SC-6 grep passes; the `wire_protocol`
  hits from my grep are field-name strings in `route_trust.py`/`route_attestation.py`,
  NOT engine imports, and the engine does not import those modules).
- No raw secrets in run-state: secret scan on every blob before persist.
- SC-7 grandfathering: `route_trust.py` does not reference `run_state_store`/
  `run_event_log` (proven by text read in the fixture); the store writes no
  tier and feeds `route_trust` nothing.

### Design quality (peer lens)
- Coherent API: `init_run` / `add_dispatch` / `add_attempt` /
  `put_route_resolution` (→ sha256) / `append_event` (→ sequence) / `events` /
  `shadow_projection`; context-manager support; durable reopen (B1 — introspects
  `sqlite_master`, applies DDL only when tables absent, re-applies idempotent
  triggers).
- Granular, fail-closed error model: `ContentAddressMismatch` /
  `CASViolation` / `EventMatrixViolation` / `BlobWallViolation` /
  `SecretInStateError` under a `RunStateError` base; sqlite-version guard.
- Honest residual documentation: the docstring at `run_state_store.py:468-478`
  is explicit that deep closure/gc introspection can still recover the
  Connection (a Python limitation), and that the seal's GOAL is closing casual/
  named handles — which it does (B-r3-1/B-r4-1 proven, including
  `__slots__` blocking monkeypatching).
- The §4.1 preimage allowlist and the event-type matrix are exact mirrors of
  the spec/schema, with regression coverage for absent-optional-omitted and
  extra-key-rejected (B3).

### Reproductions run on this worktree
- `python3 examples/v2-wave1-c1-run-state-store-fixture.py` →
  `OK (all 3 gates + SC-6/SC-7 fail-closed)` (all ~70 assertions PASS).
- `bash scripts/verify-run-state.sh` →
  `OK (all run-state Board-A + Wave-1 C1 checks passed)` (schema metaschema,
  DDL+triggers load in `:memory:`, both W0 fixtures, SC-7 grandfathered
  receipt, C1 fixture, SC-6 grep).
- Independent probe: forged-hash raw insert on a durable file lands (confirms
  the documented engine-only content-address boundary above).

No blockers and no should-fixes from the peer lens. The adversarial residual
(content-address has no SQL backstop; closure recoverable via deep
introspection) is outside the peer charter and is already honestly documented
in the engine docstring.
