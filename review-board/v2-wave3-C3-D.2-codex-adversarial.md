---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave3-c3
status: completed
---
# V2 Wave 3 C3 State-Bug Closures Adversarial Review

| Category | Finding | Evidence |
|---|---|---|
| 1. #88/#89/#93 vs S1 4.5 | No blocker. #88 retrieval direction is receipt hash -> held run-state binding: `run_state_retrieval.py` `retrieve_chain` calls `RunStateStore.resolution_by_hash` and does not re-derive from prompt text or accept a `run_id` equality key. #89 registry is cross-run: `run_state_registry.py` `build_registry` consumes `classify_store`, not newest-run state. #93 remains read-only and does not create a root `.framework-version`; the per-slice lock checks fail closed for unknown format, out-of-range bundle, schema ceiling breach, and fingerprint drift, with absent lock reported as non-blocking. | Ran `bash scripts/verify-run-state.sh`; ran all three `examples/v2-wave3-c3-*` fixtures. Independent probe observed `lookup_direction_run=run.alpha` while a decoy receipt run was `run.beta`, `registry_in_flight=run.001-oldflight` with `registry_completed=run.999-newdone`, `root_framework_version_exists=False`, and every lock failure probe returned blocking fail. |
| 2. Recovery classifier four-state totality | No blocker. The round-1 D2-1 classifier under-detection is closed. The updated classifier catches broken event FK, broken resolution FK, terminal-over-unstarted-attempt, and post-terminal append as `terminal-unrecoverable`. The mid-cancel window remains correctly classified as `recoverable-open`, not quarantined. | Ran `python3 review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py`: all four cases observed `terminal-unrecoverable` and posture `FAIL exit=1`. Ran `python3 examples/v2-wave3-c3-recovery-negative-fixtures.py`, whose structural-corruption section also passed all four classes. Independent mid-cancel probe observed `midcancel_state=recoverable-open`. |
| 3. Retrieval read-only + dangling + spine rule | No blocker. Retrieval is read-only by observed row-count invariance, dangling hashes return warning-class unresolved results with an empty chain and no receipt restamp, and the writer-side spine rule is now wired into `RunStateStore.append_event` as well as the standalone helper. A public matrix-valid `fallback_selected` without dispatch/attempt spine is rejected before commit. | `examples/v2-wave3-c3-recovery-negative-fixtures.py` passed dangling-hash and spine-rule guards. Independent probe observed `retrieval_counts_unchanged=True`, `dangling_resolved=False`, `dangling_warning=True`, `dangling_chain_len=0`, `dangling_receipt_unchanged=True`, `spine_less_fallback_append=rejected-spine-rule`, and `spine_event_count=0`. |
| 4. Posture never silent-green | No blocker. The round-1 D2-2 posture failure is closed. Corrupt stores from the four D2-1 classes now produce `FAIL exit=1`; structurally valid incomplete stores produce `REPORTED-PARTIAL` with the run named; complete stores produce `PASS` with no partial report line. | Ran `python3 review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py`: every formerly silent-green corruption class now reported `FAIL exit=1`. Ran `python3 examples/v2-wave3-c3-recovery-posture-fixture.py`: complete, partial, and corrupt postures passed. Independent probe observed `partial_posture=REPORTED-PARTIAL`, `partial_report_names_run=True`, `complete_posture=PASS`, and `complete_report_lines=0`. |
| 5. Walls + no-weakening | No blocker. C1 integrity gates still pass; forged/dangling run-state hashes do not affect strict-P3 route-trust verdicts or raise a trust tier; frozen schema/DDL/triggers plus `route_trust.py` are byte-unchanged in the worktree; no schema version, column, event type, or trigger change was introduced in frozen files. | `bash scripts/verify-run-state.sh` passed the C1 gate fixture and all C3 checks. `git diff -- manifest/run-state.schema.yaml manifest/run-state.ddl.sql manifest/run-state.triggers.sql scripts/_lib/route_trust.py` produced no output. Independent probe observed `strict_p3_tier_unchanged=True` and `strict_p3_derived=first-party-native`. |

## Verdict
Approve

D2-1 is CLOSED: the four reproduced structural-corruption classes now classify `terminal-unrecoverable`.

D2-2 is CLOSED: those corrupt stores now produce verifier posture `FAIL exit=1`, while legitimate partial stores remain loud `REPORTED-PARTIAL`.

I found no new blocker in round 2.
