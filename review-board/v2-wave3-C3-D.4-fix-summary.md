---
id: v2-wave3-c3-D.4-fix-summary
deliverable_id: v2-wave3-c3
role: fix-author
family: claude
phase: D.4
canonical_verdict_consumed: review-board/v2-wave3-C3-D.2-verdict.md
status: completed
---

# Fix Summary — v2-wave3-c3 / D.4

Addresses the two preserved blockers in the canonical D.2 verdict
(`preserved_blocker_ids: ["D2-1", "D2-2"]`) plus the downgraded should-fix
(writer-side spine-rule not wired into `append_event`; codex D.2 cat-3 / B.1
B1-1). Work is confined to the C3 scope-lock set; no frozen contract
(schema/DDL/triggers/`route_trust.py`) was touched, and no `schema_version`
bump was made.

## Per-blocker fix table
| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| D2-1 | Recovery classifier now detects all four structural-corruption classes. (a) `_fk_spine_break` extended to the COMPLETE frozen FK spine (adds `run_event_log→dispatches`, `run_event_log→attempts`, `run_event_log→route_resolutions`, `route_resolutions→attempts`; composite, NULL-guarded) — closes broken-event-fk + broken-resolution-fk. (b) `classify_run` now reads the committed `attempts` rows and threads `committed_attempt_keys` into `classify_events`; the §4.1.1 internal-inconsistency arm evaluates over attempts-named-by-events UNION committed-attempts-rows — closes terminal-over-unstarted-attempt. (c) clean-terminal now requires the LAST event to be run-terminal; any event after a run-terminal event → terminal-unrecoverable — closes post-terminal-append. All four now classify `terminal-unrecoverable`. | `examples/v2-wave3-c3-recovery-negative-fixtures.py::fixture7_structural_corruption_classes` (4 classes × classify + posture); orchestrator repro `review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py` (all 4 now observed==expected) | `scripts/_lib/run_state_recovery.py:136` (classify_events + committed-attempt union + last-event-is-terminal), `:176` (post-terminal check), `:217` (committed-attempts union), `:240` (`_fk_spine_break` complete coverage), `:320` (classify_run reads attempts) | direct-run + orchestrator-preflight repro |
| D2-2 | Consequential on D2-1; NO posture-module edit required. `run_state_posture.assess_store` already maps `terminal-unrecoverable → POSTURE_FAIL exit=1` (S1 §4.3). Once the classifier (D2-1) correctly buckets the four corrupt/inconsistent stores as `terminal-unrecoverable`, posture emits FAIL exit=1 for all four — the silent-green (PASS/REPORTED-PARTIAL exit=0) is gone. Verified jointly. | Same fixture #7 asserts posture FAIL exit=1 for each of the four classes; repro prints `FAIL exit=1` for all four | `scripts/_lib/run_state_posture.py:98` (unchanged: `corrupt_runs → POSTURE_FAIL, EXIT_FAIL`), driven by corrected `run_state_recovery.py` | direct-run + orchestrator-preflight repro |

**D2-1 adjudication-note answer (reachability).** The D.2 verdict asked D.4 to
confirm whether each crafted store is a *reachable* committed store.
- `broken-event-fk` / `broken-resolution-fk`: **write-time-unreachable through
  the gated engine** (the frozen FKs + `PRAGMA foreign_keys=ON` block them); they
  are reachable only via external tampering / a raw connection with FKs OFF. The
  reproduced defect is that the read-only classifier *accepted* such a
  tampered-but-committed store as recoverable instead of failing closed — a
  defense-in-depth backstop for the corruption arm (S1 §4.1.1 explicitly lists "a
  broken FK spine row"). Fixture #7 builds these two via a raw connection with
  FKs OFF (matching how §6 fixtures #1/#3 build corrupt/tamper states).
- `post-terminal-append` / `terminal-over-unstarted-attempt`: **fully reachable
  through the gated engine** — each individual `append_event` / `add_attempt` is
  matrix-legal and CAS-legal, so a normal runtime can commit exactly these
  stores. Fixture #7 builds both via the gated public API (`RunStateStore`), no
  raw bypass. These are the higher-severity classes (a live runtime can produce
  them), and both now fail closed.

## Test-anchor additions (v1.4+ S4)

| Test file:line | Test name | Closes blocker | Satisfies spec § 18 anchor | Evidence |
|----------------|-----------|----------------|----------------------------|----------|
| `examples/v2-wave3-c3-recovery-negative-fixtures.py:483` | `fixture7_structural_corruption_classes` (broken-event-fk) | D2-1, D2-2 | S1 §4.1.1 corruption arm — "a broken FK spine row" → terminal-unrecoverable; §4.3 corrupt ⇒ FAIL | direct-run |
| `examples/v2-wave3-c3-recovery-negative-fixtures.py:483` | `fixture7_...` (broken-resolution-fk) | D2-1, D2-2 | S1 §4.1.1 corruption arm — broken FK spine (`route_resolutions→attempts`); §4.3 FAIL | direct-run |
| `examples/v2-wave3-c3-recovery-negative-fixtures.py:483` | `fixture7_...` (post-terminal-append) | D2-1, D2-2 | S1 §4.1.1 clean-terminal — "Last event is a run-terminal event" (event after terminal ⇒ corrupt); §4.3 FAIL | direct-run |
| `examples/v2-wave3-c3-recovery-negative-fixtures.py:483` | `fixture7_...` (terminal-over-unstarted-attempt) | D2-1, D2-2 | S1 §4.1.1 internal-inconsistency arm — run-terminal over a non-terminal attempt; §4.3 FAIL | direct-run |
| `examples/v2-wave3-c3-recovery-negative-fixtures.py:410` | `fixture6_spine_rule` — new "gated append_event REJECTS a spine-less fallback_selected" + "rejected append committed no row" assertions | should-fix (codex D.2 cat-3 / B.1 B1-1) | S1 §4.4 writer-side dispatch-chain spine rule; §6 fixture #6 | direct-run |

## Should-fix disposition
| Finding ID | Disposition | Rationale |
|------------|-------------|-----------|
| codex D.2 cat-3 / B.1 B1-1 (spine rule not wired into `append_event`) | **addressed** | Wired the existing `check_chain_event_spine` (single source of truth in `run_state_retrieval.py`) into the gated public `append_event` (`run_state_store.py:822`), so the producer write path itself rejects a chain-participating `retry_scheduled`/`fallback_selected` lacking `dispatch_id`/`attempt_id` (S1 §4.4). Feasible without a frozen-contract edit: the rule is a strictly narrower writer check over the frozen matrix (no schema column, no event type, nothing loosened); `append_event` is in the additive C3 scope. Import is circular-safe (`run_state_retrieval` has NO top-level imports; the store is passed to it as a parameter). No C1/Wave-0 fixture appends a spine-less chain event (verified: the only such append anywhere was C3 fixture #6's demonstration), so no existing fixture breaks. Fixture #6 updated: it now asserts the gated writer REJECTS the spine-less event (and commits no row), and preserves the "vanishes from the chain" motivation by injecting the spine-less row via a raw connection (the frozen matrix still permits it, proving why the writer-side rule is mandatory). |
| GLM peer minor notes (unused `repo_root` in `check_version_lock`; lazy import of `classify_run` in `is_in_flight`; `force_cancel` redundant terminal row) | **deferred** | Non-blocking author-discretion code-quality notes explicitly outside the preserved-blocker set; the `force_cancel` double-cancel is spec §4.2-correct (no cancel idempotency mandated). Not touched to keep this D.4 round blast-radius on the preserved blockers + the one adjudicated should-fix. |

## B.1 blocker B1-2 — posture creates-and-greens a missing store (RESOLVED this round)

The B.1 canonical verdict (`review-board/v2-wave3-C3-B.1-verdict.md`) preserved a
second codex-adversarial blocker, **B1-2**, "for the D.4 decision; not fixed
here." The D.4 round above (`e4cc0dad`) resolved D2-1 / D2-2 / B1-1 but never
actioned B1-2. This pass closes it.

- **Blocker:** `run_state_posture.assess_store_path()` opened the store via
  `RunStateStore(path)`, which calls `sqlite3.connect(path)` — CREATING a missing
  SQLite file and then reporting `posture[PASS] (0 run(s))` exit 0. Reproduced on
  HEAD: `python3 scripts/_lib/run_state_posture.py <nonexistent-path>` →
  `posture[PASS] ... (0 run(s))`, exit 0, **and the file was created** (parent dir
  exists). This is BOTH (1) a WRITE side-effect from a declared read-only verifier
  and (2) the extreme silent-green: a missing/empty/invalid store — at least
  corrupt — read as complete/verified green.

- **Spec anchors:** S1 §4.3 (no-silent-green — a corrupt/missing store must FAIL,
  never PASS) and §4.1 (read-only recovery surface — a verifier never mutates
  run-state, so it must not create-on-open).

- **Fix (`scripts/_lib/run_state_posture.py`):** a fail-closed read-only preflight
  `_assert_openable_store_path(path)` now runs BEFORE any `RunStateStore`
  construction inside `assess_store_path`. It raises the new
  `MissingOrInvalidStore` when the path is (a) missing / not a regular file, (b)
  empty (zero-byte), or (c) present but not an openable SQLite store. The
  openability probe opens `sqlite3.connect("file:<path>?mode=ro", uri=True)` —
  read-only URI mode, which NEVER creates the file — runs a trivial
  `PRAGMA schema_version` read, and closes. `:memory:` is passed through (no
  filesystem identity). The CLI `main` maps `MissingOrInvalidStore` to
  `POSTURE_FAIL` **exit 1** with a clear "missing/invalid store" report line.
  Real-store PASS / REPORTED-PARTIAL / FAIL semantics (S1 §4.3) are unchanged.

- **Sibling-module sweep:** `run_state_posture.assess_store_path` is the ONLY
  read-only module that constructs a store from a PATH; `run_state_recovery`
  (`classify_store`/`classify_run`), `run_state_registry` (`build_registry`),
  `run_state_retrieval`, and `run_state_cancel` all take an already-open `store`
  object (no create-on-missing hazard), and `run_state_version_lock`
  (`check_version_lock`) already fails closed on a missing lock path
  (`os.path.exists`). No sibling required the same fix.

- **Before/after repro:**
  - BEFORE: `python3 scripts/_lib/run_state_posture.py <nonexistent-path>` →
    `posture[PASS] ... (0 run(s))`, exit 0, file created.
  - AFTER: same command → `posture[FAIL] ...: missing/invalid store ...`, exit 1,
    file **NOT** created (`ls` shows no file). Same fail-closed exit 1 for a
    zero-byte file, a nested-missing path, and a non-SQLite regular file.

- **Permanent fixture (§6):** negative-fixture **#8**
  (`examples/v2-wave3-c3-recovery-negative-fixtures.py::fixture8_missing_or_empty_store`)
  asserts, for both a MISSING path and an EMPTY (zero-byte) file, that
  `assess_store_path` raises `MissingOrInvalidStore` and the CLI `main` exits 1,
  AND that the file was NOT created / not written (missing path stays absent;
  empty file stays zero bytes). All existing cases (incl. #7's 4 corruption
  classes) stay green.

- **Process gap closed (the D.6 gate only checked D.2).** The blocker-closure gate
  `G-blocker-1` in `manifest/v2-wave3-C3.yaml` — and its mirror row + Reproduction
  in `review-board/v2-wave3-C3-final-approval.md` — formerly grepped only the D.2
  verdict's `## Preserved blockers` section for `^- \*\*ID:\*\*` lines, so a
  B.1-preserved blocker (B1-2) could never trip it. Both are now widened to grep
  the `## Preserved blockers` section of BOTH the D.2 AND B.1 verdicts, still
  `expect: exit-nonzero` (no preserved `- **ID:**` line in EITHER verdict). The
  awk range was also corrected to a flag-based in-section scan
  (`/^## Preserved blockers/{f=1;next} /^## /{f=0} f`) so it actually reaches the
  ID lines below the header (the prior `awk 'start,/^## /'` range closed on the
  header line itself and never scanned the body).

- **B.1 verdict re-adjudicated:** `review-board/v2-wave3-C3-B.1-verdict.md` now
  carries `preserved_blocker_ids: []`, its `## Preserved blockers` section has NO
  `- **ID:**` lines, and B1-1 (resolved via the spine wiring above) + B1-2 are
  recorded under a new `## Resolved blockers` section.

## Spec deviations declared
None. Every fix implements the frozen S1 spec as written:
- D2-1 clean-terminal predicate change implements S1 §4.1.1 verbatim ("Last event
  is a run-terminal event") and the enumerated corruption / internal-inconsistency
  arms.
- D2-1 FK-spine completion mirrors the frozen `manifest/run-state.ddl.sql` FK
  edges exactly (no new invariant invented).
- The spine-rule wiring implements the S1 §4.4 writer-side rule, which the spec
  already declares as a writer-side check layered on the frozen matrix (not a
  schema change).

## Scope-lock proof
- **Forbidden paths unchanged.** Only the three in-scope files changed:
  `git diff --stat` → `scripts/_lib/run_state_recovery.py`,
  `scripts/_lib/run_state_store.py` (additive), and
  `examples/v2-wave3-c3-recovery-negative-fixtures.py`. No file under
  `wt-rp3-fsm`, no strict-P3 gate surface, no posture module edit.
- **Frozen contracts byte-unchanged.**
  `git diff origin/main..HEAD -- manifest/run-state.schema.yaml manifest/run-state.ddl.sql manifest/run-state.triggers.sql scripts/_lib/route_trust.py | wc -l`
  → `0`. Working-tree diff of the same set → `0`.
- **No `schema_version` bump** (store continues at `schema_version = 1`).
- `git diff --check` → clean (no whitespace/conflict errors).

## Regression count (v1.4+ S4)
| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | 2 (D2-1, D2-2) |
| Preserved blockers REMAINING | 0 |
| New tests added | 5 test-anchors (4 corruption classes in fixture #7 + the wired-writer assertions in fixture #6) |
| Lines changed (git diff --shortstat) | +400 / -43 across 3 files |
| Commits in this D.4 round | 1 |
| New blockers INTRODUCED by this D.4 round | 0 (target; all existing C1 + C3 fixtures + walls still green) |

## Smoke checks after fix
| Check | Result | Evidence |
|-------|--------|----------|
| Orchestrator repro `python3 review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py` | PASS | All 4 cases `observed_state=terminal-unrecoverable`, `observed_posture=FAIL exit=1` → observed==expected for every case |
| `bash scripts/verify-run-state.sh` | PASS (exit 0) | C1 g1–g3 + C3 posture + all C3 §6 negatives incl. the 4 new corruption classes + retrieval/cancel/#93 all PASS |
| C3 negative fixtures standalone | PASS (exit 0) | `#1–#7` all fail-closed; `v2-wave3-c3-recovery-negative-fixtures: OK` |
| C3 posture fixture standalone | PASS (exit 0) | 4 states + PASS/PARTIAL/FAIL + registry, no regression on mid-cancel→recoverable-open |
| C3 retrieval/cancel/versionlock fixture | PASS (exit 0) | retrieval order + forced-cancel + #93 all green |
| C1 store fixture standalone | PASS (exit 0) | 3 gates + SC-6/SC-7 fail-closed (append_event spine wiring did not regress C1) |
| `git diff --check` | PASS | clean |
| `bash scripts/verify-frontmatter.sh` | PASS (exit 0) | frontmatter ⇔ body for all templates |
| `bash scripts/verify-portability.sh` | PASS (exit 0) | no host-project strings in normative files |
| Frozen-contract byte-diff | PASS | `git diff origin/main..HEAD -- <frozen set> | wc -l` == 0 |

## Smoke-check re-baseline (v1.3+)
- [x] No fix in this summary changes the shape of an artifact that a manifest
  `smoke_checks[*].checks[*].command` regex consumes. The fixes are internal
  classifier logic, an additive writer-side gate, and additive negative-fixture
  cases; the fixtures' human-readable PASS/FAIL lines and the verifier's OK lines
  keep their existing shape. `smoke_checks` as authored at Phase 0 remain correct.

## Commits
| SHA | Blocker addressed | Message |
|-----|-------------------|---------|
| `e4cc0dad` | D2-1, D2-2, should-fix (spine wiring / B1-1) | `V2-C3 fix: classifier detects 4 structural-corruption classes (D2-1/D2-2) + wire spine rule into append_event (B1-1)` |
| (this round) | B1-2 (+ D.6 blocker-gate widen to B.1) | `V2-C3 fix: B1-2 posture missing/invalid store fail-closed (no create) + widen D.6 blocker gate to B.1` |
