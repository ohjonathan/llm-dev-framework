---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave3-c3
status: completed
---

# B.1 Design Review (peer) — v2-wave3-c3

Reviewer ran `scripts/verify-run-state.sh` (all Board-A + Wave-1 C1 + Wave-3 C3 green), the six §6 negative fixtures, and the posture/retrieval/cancel/#93 fixtures. Frozen `manifest/run-state.schema.yaml` / `run-state.ddl.sql` / `run-state.triggers.sql` / `lifecycle-receipt-inventory.schema.yaml` are byte-unchanged across the C3 commits; the only frozen-store edit is the additive, S1-§4.4-step-1-sanctioned read-only accessors on `run_state_store.py` (`resolution_by_hash` / `read_only_query` / `run_ids` — all `_ro` closures, SELECT-only, no write path).

| # | Board-C-for-C3 dimension | Realized? | Anchor |
|---|---|---|---|
| 1 | #88 dir = receipt→run-state→binding; #89 in-flight = recoverable-* across ALL runs | Yes | `run_state_retrieval.retrieve_chain` keys only by `route_resolution_sha256`; `classify_store` iterates `run_ids()` (every run); `build_registry` partitions whole store | `scripts/_lib/run_state_retrieval.py:148`, `run_state_recovery.py:236`, `run_state_registry.py:77` |
| 2 | Four states total + mutually exclusive; mid-cancel → `recoverable-open` | Yes | `classify_events` single-enum return; attempt-scoped `cancelled` ∈ terminal set ⇒ mid-cancel leaves no non-terminal attempt ⇒ `recoverable-open` | `run_state_recovery.py:176` |
| 3 | Retrieval read-only + dangling→WARNING (no restamp) + writer-side spine rule | Yes | `_projection_row` over `events(run_id)` Python-filtered; `RetrievalResult(resolved=False, warning=…)`; `check_chain_event_spine` ⇒ `SpineRuleViolation` | `run_state_retrieval.py:67`, `:166` |
| 4 | Posture never silent-green (names run + recovery state) | Yes | `assess_store` emits `REPORTED-PARTIAL` w/ per-run report line; `PASS` emits none | `run_state_posture.py:96` |
| 5 | #93 read-only per-slice check; creates NO live `.framework-version` | Yes | `check_version_lock` only `os.path.exists`+read; no `open('w')`; no `evidence_trust_tier`; fixture asserts no live lock | `run_state_version_lock.py:101` |
| 6 | C1 gates g1–g3 still PASS; run-state never feeds strict-P3 | Yes | Verifier green incl. tamper-invariant guard #5 (forged hash ⇒ no strict-P3 change); retrieval raises no trust tier | `verify-run-state.sh:110`, negative fixture #5 |

Non-blocking design-quality notes (not requests for change): `_structural_break` is a per-run view (gap/matrix); the FK-spine + `next_sequence≠count` cross-table checks live in `classify_store`/`classify_run` — the split is sound and documented. `read_only_query` permits arbitrary SELECT but is read-only by `_ro` construction (rejects non-SELECT/PRAGMA + multi-statement), consistent with S1 §4.4 step 1. All four modules hold no writable handle and import the store read-only; `run_state_cancel.force_cancel` writes solely through the gated `append_event`.

## Verdict

Approve

The design soundly realizes the frozen S1 + W0-L5 contracts: #88/#89 direction-and-definition are faithful, the four-state classifier is total + mutually-exclusive with the mid-cancel window correctly placed in `recoverable-open`, retrieval is read-only with WARNING-class dangling + a writer-side spine rule, the posture is never silent-green, the #93 check reads-only and creates no live lock, and the C1 integrity gates (g1–g3, SC-6/SC-7, tamper-invariant) remain uncompromised — verified by a green `verify-run-state.sh` and all six §6 negative fixtures.
