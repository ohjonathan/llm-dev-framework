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
preserved_blocker_ids: ["B1-1", "B1-2"]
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

- **ID:** B1-1
  - **Raised by:** codex / adversarial
  - **Description:** The writer-side dispatch-chain spine rule is exposed only as the standalone helper `check_chain_event_spine()` in `run_state_retrieval.py`; it is NOT wired into the public gated writer `append_event()` (`run_state_store.py`). A caller using `append_event` directly can still admit a chain-participating `fallback_selected` / `retry_scheduled` without `dispatch_id`, after which retrieval silently drops it from the dispatch-filtered chain.
  - **Location:** `run_state_retrieval.py` (`check_chain_event_spine`) vs `run_state_store.py` (`append_event`)
  - **Evidence:** direct-run (codex) — seeded run/dispatch/attempt/resolution then appended a spine-less `fallback_selected`; observed `append_event` accepted it at sequence=2 and the retrieved chain omitted it (`event types=['dispatch_created']`).
  - **Reproduction:** Python snippet seeding a store, appending `fallback_selected` without `dispatch_id`, then calling `retrieve_chain` (see codex B.1 artifact, Reproduction for B1-1).
  - **Required action (for orchestrator D.4 decision):** Determine whether the spine rule must be enforced at the writer boundary vs by contract on callers. NOTE: `append_event` lives in the frozen store engine — a direct wiring may conflict with the frozen-contract / no-schema-bump constraint; this is a design-tension the orchestrator must adjudicate, not a change this runner makes.

- **ID:** B1-2
  - **Raised by:** codex / adversarial
  - **Description:** `assess_store_path()` opens the store via `RunStateStore(path)`, which CREATES a missing SQLite store on the filesystem and then reports `PASS (0 run(s))`. For a missing / never-opened store path this is neither read-only (it writes a new DB file) nor a safe observable posture (a nonexistent store reads as complete/verified green).
  - **Location:** `run_state_posture.py` (`assess_store_path`)
  - **Evidence:** direct-run (codex) — `PYTHONPATH=scripts/_lib python3 scripts/_lib/run_state_posture.py <nonexistent-path>` reported `posture[PASS] ... (0 run(s))` and created a new SQLite file at that path.
  - **Reproduction:** see codex B.1 artifact, Reproduction for B1-2 (mktemp -u a nonexistent path, run posture CLI, `ls -l` shows the file was created).
  - **Required action (for orchestrator D.4 decision):** Decide whether posture on a missing store path must fail-closed / open read-only-without-create rather than silently create-and-green. Surfaced for D.4; not fixed here.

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
| Blockers preserved                    | 2 |
| Blockers downgraded to should-fix     | 0 |
| Should-fix findings (total)           | 0 |
| Minor findings (total)                | 0 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| glm    | 0 | 0 | 0 | direct-run |
| gemini | 0 | 0 | 0 | static-inspection |
| codex  | 2 | 2 | 0 | direct-run |

## Decision summary
B.1 design review is **Needs Fixes**. Two of three lenses (gemini alignment, glm peer) returned Approve; the design faithfully realizes the frozen S1 §4.5 mapping (#88 receipt→run-state→binding direction, #89 cross-run in-flight definition), the total four-state classifier with mid-cancel→recoverable-open, the read-only #93 check, and leaves the C1 walls + frozen contracts intact. The codex adversarial lens preserved two direct-run-evidenced blockers on writer-boundary / missing-store edge cases (B1-1 spine rule not enforced at `append_event`; B1-2 posture creates-and-greens a missing store) that the Approve lenses did not exercise. Both are preserved for the orchestrator's D.4 decision; B1-1 in particular carries a frozen-contract tension (the writer is in the frozen engine) that this board runner does not resolve.
