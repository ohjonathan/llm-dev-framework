---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave3-c3
status: completed
evidence_mode: direct-run
---

# D.5 Verifier — v2-wave3-c3 / C3 state-bug closures #88/#89/#93 (round 2, FIXED tree)

Narrow scope (Template 15): confirm the D.2 board findings (D2-1 / D2-2 / the
downgraded B1-1 should-fix) remain addressed on fix commit `e4cc0dad` and that
NO regression was introduced. Not a fresh review. Author family anthropic is
excluded; glm is the verifier family here.

## Direct-run evidence

`bash scripts/verify-run-state.sh` → **GREEN (exit 0)**. The single pass exercised
the C3 recovery classifier, verify-all partial-state posture, the six mandatory
S1 §6 negative fixtures, #88 retrieval, forced-cancel, #93 W0-L5 check, AND the
Wave-1 C1 integrity gates g1–g3 (immutability / append-only + CAS / blob-scan).

## No-regression table

| Check | Round-1 status | Round-2 status (e4cc0dad) | Evidence |
|-------|----------------|---------------------------|----------|
| `bash scripts/verify-run-state.sh` | GREEN | **GREEN (exit 0)** | direct-run; final line `OK (all run-state Board-A + Wave-1 C1 + Wave-3 C3 checks passed)` |
| C1 g1 route_resolution write-once | PASS | **PASS** | g1a/g1b UPDATE+DELETE rejected; g1c tampered SHA rejected |
| C1 g2 run_event_log append-only + CAS | PASS | **PASS** | g2a–g2d UPDATE/DELETE/gap/missing-spine all rejected |
| C1 g3 JSON-text blob scan | PASS | **PASS** | g3a/b forbidden-tier + g3c raw secret rejected |
| C1 SC-6 read-only shadow / SC-7 no-restamp | PASS | **PASS** | shadow read-only; no tier column; no evidence_receipts table |
| D2-1 classifier — 4 structural-corruption classes | blocker (under-detected) | **FIXED** | fixture #7: broken-event-fk, broken-resolution-fk, post-terminal-append, terminal-over-unstarted-attempt → all `terminal-unrecoverable` |
| D2-2 posture silent-green (consequential on D2-1) | blocker | **FIXED** | all 4 classes → `POSTURE_FAIL exit=1`; no PASS / no REPORTED-PARTIAL for corrupt stores |
| B1-1 spine rule wired into `append_event` (codex cat-3 should-fix) | downgraded should-fix | **FIXED** | gated `append_event` REJECTS a spine-less `fallback_selected` (writer-side spine rule WIRED into the producer path, B1-1); rejected append committed no row |
| #88 retrieval / forced-cancel | PASS | **PASS** | chain in sequence order; binds by content hash; forced-cancel appends attempt-scoped + run-terminal; attempt row untouched |
| #93 W0-L5 per-slice `.framework-version` | PASS | **PASS** | 5 §3 fail-closed arms + absent-lock info note; no live root lock created |
| Frozen schema/DDL/triggers byte-unchanged | n/a | **UNCHANGED** | `git diff --stat b97eb669..HEAD -- manifest/run-state.schema.yaml manifest/run-state.ddl.sql scripts/_lib/route_trust.py` → EMPTY; fix commit `e4cc0dad` touched none of them |
| `schema_version` bump | n/a | **NONE** | `run-state.ddl.sql` still `CHECK (schema_version = 1)`; `run-state.schema.yaml` schema_version property unchanged |
| New regression introduced by D.4 round | — | **NONE** | no existing C1 / C3 / Wave-0 fixture regressed; blast radius confined to `_lib/run_state_recovery.py` (classifier), `_lib/run_state_store.py` (additive writer gate), `examples/v2-wave3-c3-recovery-negative-fixtures.py`, D.4 summary |

## Verdict
Approve

The D.2 preserved blockers (D2-1 classifier under-detection of the four
structural-corruption classes; D2-2 posture silent-green consequential on D2-1)
and the downgraded should-fix (B1-1 spine rule not wired into `append_event`)
all remain addressed on `e4cc0dad`. The single mandated verification command is
GREEN; C1 g1–g3 still PASS; the frozen run-state schema / DDL / triggers and
`route_trust.py` are byte-unchanged across the full C3 range with no
`schema_version bump` (store stays at `schema_version = 1`).

The fix is additive and read-only at the recovery layer: the classifier's
FK-spine completion, last-event-is-terminal predicate, and committed-attempts
union are pure read-side classification tightened to the frozen S1 §4.1.1 spec;
the writer-side spine gate in `append_event` is a strictly narrower check over the
frozen event matrix (no schema column / event type / trigger added, no matrix
loosened). The only residual is the already-documented KNOWN should-fix: none
material — the three GLM peer minor code-quality notes (unused `repo_root` in
`check_version_lock`; lazy import of `classify_run` in `is_in_flight`;
`force_cancel` redundant terminal row — which is §4.2-correct) are explicitly
non-blocking / author-discretion and were deferred by D.4; none is a blocker.

No new blocker introduced. C3 state-bug closures #88 / #89 / #93 remain closed.
