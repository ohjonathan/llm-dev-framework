---
id: v2-wave3-c3-B.1-verdict
deliverable_id: v2-wave3-c3
phase: B.1
role: meta-consolidator
family: claude
families_consulted: [codex, gemini, glm]
verdicts_consulted:
  - review-board/v2-wave3-C3-B.1-codex-adversarial.md
  - review-board/v2-wave3-C3-B.1-gemini-alignment.md
  - review-board/v2-wave3-C3-B.1-glm-peer.md
preserved_blocker_ids: []
status: completed
---

# Canonical Verdict — v2-wave3-c3 / B.1 (design-vs-spec review)

## Context header
- **Phase:** B.1 (Spec / design review)
- **Date:** 2026-07-03
- **Design under review:** C3 state-bug closures #88/#89/#93 (read-only recovery classifier, cross-run in-flight registry, receipt→attempt-chain retrieval, forced-cancel, verify-all posture, #93 W0-L5 per-slice check) against frozen S1 §4.1–§4.5 + W0-L5.
- **Reviewers:**
  | Family | Posture | Lens |
  |--------|---------|------|
  | glm | parallel | Peer |
  | gemini | parallel | Alignment |
  | codex | parallel | Adversarial |
- **Overall Status:** Needs Fixes

## Family verdict table
| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| glm | Peer | Approve | 0 |
| gemini | Alignment | Approve | 0 |
| codex | Adversarial | Request changes | 2 |

## Preserved blockers (merge-blocking)

None. Both B.1 blockers (B1-1, B1-2) were resolved in the D.4 fix round — see "Resolved blockers" below. `preserved_blocker_ids: []`.

## Resolved blockers

- **ID:** B1-1 — **RESOLVED** at D.4 `e4cc0dad`. The writer-side dispatch-chain spine rule (a chain-participating `fallback_selected` / `retry_scheduled` MUST carry `dispatch_id` + `attempt_id`) is now WIRED into the gated public writer `append_event()` (`run_state_store.py`), not merely exposed as the standalone helper `check_chain_event_spine()` a direct writer could skip. A spine-less chain event is rejected at the gate (`SpineRuleViolation`, fail-closed) before any DB write; the rule is a strictly narrower writer check over the frozen matrix (no schema column, no event type, nothing loosened — the frozen contract is byte-unchanged). Evidence: negative-fixture `#6` in `examples/v2-wave3-c3-recovery-negative-fixtures.py` asserts the gated `append_event` rejects a spine-less `fallback_selected` and the ledger head is unchanged. (This was the orchestrator's D.4 adjudication of the frozen-engine design tension: enforce at the writer boundary, additively.)

- **ID:** B1-2 — **RESOLVED** at D.4 (this pass). `assess_store_path()` in `run_state_posture.py` no longer opens a missing store through `RunStateStore(path)` (which called `sqlite3.connect(path)`, CREATING the file and then reporting `posture[PASS] (0 run(s))` exit 0 — both a WRITE side-effect from a read-only verifier AND the extreme silent-green S1 §4.3 forbids). A fail-closed read-only preflight (`_assert_openable_store_path`) now runs BEFORE any `RunStateStore` construction: a path that is missing / not a regular file / empty (zero-byte) / not an openable SQLite store raises `MissingOrInvalidStore` and the CLI maps it to `POSTURE_FAIL` **exit 1** with a clear "missing/invalid store" line, creating NO file (the openability probe uses `sqlite3` read-only URI mode `file:<path>?mode=ro`, which never creates). Real-store PASS / REPORTED-PARTIAL / FAIL semantics (S1 §4.3) are unchanged; `:memory:` is passed through. Anchors: S1 §4.3 (no-silent-green — a missing/empty/invalid store is at least corrupt → FAIL, never PASS) and §4.1 (read-only recovery surface — a verifier never mutates run-state).
  - **Location:** `run_state_posture.py` (`assess_store_path` / `_assert_openable_store_path` / `MissingOrInvalidStore`)
  - **Before/after repro:** `python3 scripts/_lib/run_state_posture.py <nonexistent-path>` — BEFORE: `posture[PASS] ... (0 run(s))`, exit 0, and a new SQLite file created at that path. AFTER: `posture[FAIL] ...: missing/invalid store ...`, exit 1, and the file is NOT created (`ls` shows no file).
  - **Fixture:** negative-fixture `#8` (missing-store + empty/zero-byte-store cases) in `examples/v2-wave3-c3-recovery-negative-fixtures.py` asserts posture FAIL exit 1 + the file is NOT created / not written.
  - **Process gap closed:** the D.6 blocker-closure gate (`G-blocker-1`) formerly checked only `review-board/v2-wave3-C3-D.2-verdict.md` for preserved `- **ID:**` lines, so a B.1-preserved blocker (B1-2) slipped the gate. The gate (in `manifest/v2-wave3-C3.yaml` and the D.6 final-approval row) is now widened to grep the `## Preserved blockers` section of BOTH the D.2 and B.1 verdicts, still `expect: exit-nonzero`.

## Downgraded blockers (now should-fix)
None.

## Should-fix findings
None beyond the preserved blockers. Codex, gemini, and glm each independently confirmed the OK dimensions below.

## Minor findings
None.

## Contradictions
No factual contradictions. gemini (static-inspection, alignment) and glm (direct-run, peer) both assessed the six Board-C design dimensions as sound and returned Approve; codex (direct-run, adversarial) concurred on the same OK dimensions (§4.5 #88/#89 direction, four-state classifier + mid-cancel→recoverable-open, #93 read-only + no live root lock, frozen contracts byte-unchanged, walls intact) but surfaced two additional writer-boundary / missing-store edge cases (B1-1, B1-2) that the Approve lenses did not exercise. This is coverage difference, not a fact conflict: the adversarial lens ran hostile writer/missing-store inputs the other two did not construct.

## Agreement analysis
- Issues raised by ≥2 families (high-confidence): none (both blockers raised by codex alone).
- Issues raised by 1 family with reproduction (evidence-preserved): B1-1, B1-2 (both codex, both with direct-run reproduction) → preserved per P5 rule 1.
- Issues raised by 1 family without reproduction (downgraded): none.
- Unanimous OK dimensions (all 3 families): #88 direction (receipt→run-state→binding, hash-keyed), #89 cross-run in-flight definition, four-state totality + mid-cancel→recoverable-open, #93 read-only per-slice check creating no live root lock, C1 g1–g3 intact + run-state never feeds strict-P3, frozen schema/DDL/triggers + route_trust.py byte-unchanged, no schema_version bump.

## Metrics
| Counter | Value |
|---------|-------|
| Blockers claimed (all families)      | 2 |
| Blockers preserved (now, post-D.4)    | 0 |
| Blockers resolved at D.4              | 2 |
| Blockers downgraded to should-fix     | 0 |
| Should-fix findings (total)           | 0 |
| Minor findings (total)                | 0 |

| Family | Claimed | Preserved (now) | Resolved at D.4 | Evidence cap |
|--------|---------|-----------------|-----------------|--------------|
| glm    | 0 | 0 | 0 | direct-run |
| gemini | 0 | 0 | 0 | static-inspection |
| codex  | 2 | 0 | 2 | direct-run |

## Decision summary
B.1 design review is **Needs Fixes**. Two of three lenses (gemini alignment, glm peer) returned Approve; the design faithfully realizes the frozen S1 §4.5 mapping (#88 receipt→run-state→binding direction, #89 cross-run in-flight definition), the total four-state classifier with mid-cancel→recoverable-open, the read-only #93 check, and leaves the C1 walls + frozen contracts intact. The codex adversarial lens preserved two direct-run-evidenced blockers on writer-boundary / missing-store edge cases (B1-1 spine rule not enforced at `append_event`; B1-2 posture creates-and-greens a missing store) that the Approve lenses did not exercise. Both were surfaced for the orchestrator's D.4 decision; B1-1 in particular carries a frozen-contract tension (the writer is in the frozen engine) that the board runner did not resolve.

**Post-D.4 resolution (both blockers now CLOSED — no blocker preserved):** B1-1 was resolved at D.4 `e4cc0dad` by wiring the writer-side spine rule into the gated `append_event()` additively (no frozen-contract edit, no schema bump — the orchestrator's adjudication of the frozen-engine tension). B1-2 was resolved at D.4 (this pass): `assess_store_path()` now runs a fail-closed read-only preflight before opening, so a missing / non-regular / empty / unopenable store path returns `POSTURE_FAIL` exit 1 with a "missing/invalid store" line and creates NO file (S1 §4.3 no-silent-green + §4.1 read-only). Both fixes are covered by permanent negative fixtures (`#6` spine-rule, `#8` missing/empty-store) in `examples/v2-wave3-c3-recovery-negative-fixtures.py`. The D.6 blocker-closure gate that let B1-2 slip (it checked only the D.2 verdict) is widened to also check this B.1 verdict. `preserved_blocker_ids: []`; the `## Preserved blockers` section carries no `- **ID:**` lines. Current disposition: **all B.1 blockers resolved.**
