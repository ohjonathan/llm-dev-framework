---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave3-c3
status: completed
evidence_mode: direct-run
---

# D.5 Verifier — v2-wave3-c3 (C3 state-bug closures #88/#89/#93) — Round 2

- **Verifier family:** glm (author family `anthropic` excluded)
- **Scope:** Template 15 narrow — confirm the Board findings were addressed and there is NO regression on the FIXED tree (fix commit `e4cc0dad`). Not a fresh review.
- **Tree under verification:** HEAD (`e4cc0dad` + follow-on `edb1e3c8` B1-2 posture fail-closed + D.6 gate).
- **Evidence mode:** direct-run — `bash scripts/verify-run-state.sh` executed this session.

## No-regression table

| Check | Expected | Observed | Result |
|-------|----------|----------|--------|
| `bash scripts/verify-run-state.sh` (single pass) | GREEN | all stages OK; final `OK (all run-state Board-A + Wave-1 C1 + Wave-3 C3 checks passed)` | PASS |
| Wave-1 C1 gate g1 (route_resolutions immutability + content-address) | fail-closed | g1a/b UPDATE+DELETE → IntegrityError; g1c hash-tamper → ContentAddressMismatch | PASS |
| Wave-1 C1 gate g2 (run_event_log append-only + CAS + matrix) | fail-closed | g2a/b UPDATE+DELETE rejected; g2c CAS gap → CASViolation; g2d missing spine → EventMatrixViolation | PASS |
| Wave-1 C1 gate g3 (JSON-text-blob wall + secrets) | fail-closed | g3a/b forbidden keys → BlobWallViolation; g3c raw secret → SecretInStateError | PASS |
| B-r3-1 / B-r4-1 connection/handle seal (codex r3/r4) | unreachable write handle | all `_conn`/`_execute`/`_commit` attrs absent; `__slots__` pinned; gated `append_event` still works | PASS |
| GLM-004 / GLM-005 / codex#5 obfuscation should-fixes | still enforced | UPDATE/DELETE attempts+dispatches blocked; CAS race → CASViolation; all 7 obfuscated tier spellings rejected | PASS |
| C3 recovery classifier — 4 states (S1 §4.1) | clean-terminal / recoverable-interrupted-attempt / recoverable-open / (terminal-unrecoverable) | run_completed→clean-terminal; attempt_submitted→recoverable-interrupted-attempt; mid-cancel→recoverable-open; deterministic + read-only | PASS |
| verify-all posture (S1 §4.3) | PASS / REPORTED-PARTIAL / FAIL | complete→PASS exit 0 (no partial line); partial→REPORTED-PARTIAL exit 0 naming run+state; corrupt→FAIL exit 1 | PASS |
| Six §6 negative fixtures | all fail-closed | #1 gap→FAIL; #2 no silent-green; #3 restamp rejected by frozen triggers; #4 dangling→WARNING; #5 tamper-invariant; #6 spine-less rejected | PASS |
| D2-1 four structural-corruption classes (fixture #7) | terminal-unrecoverable / FAIL | broken-event-fk, broken-resolution-fk, post-terminal-append, terminal-over-unstarted-attempt → all terminal-unrecoverable + posture FAIL exit 1 | PASS (fixed) |
| D2-2 posture silent-green (consequent) | corrupt → FAIL | corrupt stores now FAIL exit 1; legitimate partial still REPORTED-PARTIAL (loud) | PASS (fixed) |
| B1-1 spine rule wired into `append_event` | producer path rejects spine-less | `gated append_event REJECTS a spine-less fallback_selected`; ledger head unchanged | PASS (fixed) |
| B1-2 missing/empty store | fail-closed, no create | MISSING + EMPTY → MissingOrInvalidStore, exit 1, file not created/written | PASS (fixed) |
| #88 retrieval (S1 §4.4) | read-only, hash-bound | spine resolved by content hash; chain in sequence order; read-only | PASS |
| Forced-cancel (S1 §4.2) | append-only, classify clean-terminal | attempt-row untouched (no restamp); crash-mid-sequence → recoverable-open | PASS |
| #93 W0-L5 §3 version-lock (5 checks) | fail-closed | absent→note; in-range→PASS; out-of-range/unknown/ceiling-breach/drift→FAIL; no live root lock created | PASS |
| Cross-run in-flight registry (S1 §4.5, #89) | all recoverable-* runs, not just newest | in-flight == the two recoverable-* runs; quarantined empty | PASS |
| SC-6 / SC-7 (read-only shadow + no-restamp + grandfathered receipt) | unchanged | shadow read-only, no tier key; no evidence_trust_tier/strict_p3 column; grandfathered receipt validates | PASS |

## Frozen-contract integrity (byte-unchanged + no schema_version bump)

| Artifact | Diff vs board commit `88a857a9` | Diff vs Wave-0 freeze `9879ec04` | Status |
|----------|--------------------------------|----------------------------------|--------|
| `manifest/run-state.schema.yaml` (frozen schema) | empty | empty | byte-unchanged |
| `manifest/run-state.ddl.sql` (frozen DDL + triggers) | empty | empty | byte-unchanged |
| `scripts/_lib/route_trust.py` | empty | — | byte-unchanged |
| `schema_version` enum (`#/properties/schema_version`) | `enum: [1]` | `enum: [1]` | no bump |

`e4cc0dad` touched only: `scripts/_lib/run_state_recovery.py` (D2-1 classifier widening), `scripts/_lib/run_state_store.py` (B1-1 spine-rule wiring — a strictly **narrower** writer rule over the frozen matrix: no schema column, no event-type, nothing loosened; frozen contract byte-unchanged), the C3 negative fixtures (#7 + updated #6), and the D.4 fix summary. No frozen-contract edit; no `schema_version` bump.

## Board findings — still fixed on the fixed tree

- **D2-1** (recovery classifier under-detected structural corruption; S1 §4.1.1): `_fk_spine_break` now covers the complete frozen FK spine; committed-`attempts` union + last-event-is-run-terminal predicate. All four reproduced classes (broken-event-FK, broken-resolution-FK, post-terminal-append, terminal-over-unstarted-attempt) → `terminal-unrecoverable` / posture FAIL exit 1. **CLOSED** at `e4cc0dad`; re-verified green this run (fixture #7).
- **D2-2** (posture silent-green; S1 §4.3): consequent on D2-1, no posture edit. Corrupt stores now FAIL exit 1; legitimate partial stores remain loud REPORTED-PARTIAL. **CLOSED** at `e4cc0dad`; re-verified green this run.
- **B1-1 / codex D.2 cat-3 should-fix** (writer-side spine rule not enforced at `append_event`): `check_chain_event_spine` now wired into the gated public producer path; a spine-less `fallback_selected`/`retry_scheduled` is rejected at the gate (circular-safe import; retrieval has no top-level imports). **CLOSED** at `e4cc0dad`; re-verified green this run (fixture #6 gated-append arm).

## Residual

None material. The C3 slice is an **additive read-only recovery layer** (classifier + posture + retrieval + registry + version-lock check) plus a strictly-narrower gated writer-spine enforcement — over frozen contracts that are byte-unchanged. No new blocker.

## Verdict
Approve
