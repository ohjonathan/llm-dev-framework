---
id: v2-wave3-c3-D.2-verdict
deliverable_id: v2-wave3-c3
phase: D.2
role: meta-consolidator
family: claude
families_consulted: [codex, gemini, glm]
verdicts_consulted:
  - review-board/v2-wave3-C3-D.2-codex-adversarial.md
  - review-board/v2-wave3-C3-D.2-gemini-alignment.md
  - review-board/v2-wave3-C3-D.2-glm-peer.md
preserved_blocker_ids: ["D2-1", "D2-2"]
status: completed
---

# Canonical Verdict — v2-wave3-c3 / D.2 (code review)

## Context header
- **Phase:** D.2 (Code review)
- **Date:** 2026-07-03
- **PR under review:** C3 state-bug closures #88/#89/#93 on branch `v2/w3-c3` (read-only recovery classifier, cross-run in-flight registry, receipt→attempt-chain retrieval, forced-cancel, verify-all posture, #93 W0-L5 check).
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

- **ID:** D2-1
  - **Raised by:** codex / adversarial (charter category 2 — recovery classifier four-state totality)
  - **Description:** The recovery classifier under-detects corrupt / internally-inconsistent committed stores in multiple reproduced ways: (a) `_fk_spine_break` in `run_state_recovery.py` misses event/resolution FK spine breaks; (b) `classify_run` ignores committed `attempts` rows when checking terminal-run attempt terminality; (c) clean-terminal is implemented as "any run-terminal event exists" rather than "the LAST event is run-terminal", so a post-terminal appended event still classifies `clean-terminal`. Result: broken-event-FK → `recoverable-interrupted-attempt`; broken-resolution-FK → `recoverable-open`; terminal-over-unstarted-attempt and post-terminal-append → `clean-terminal`. None classify `terminal-unrecoverable` per S1 §4.1.1.
  - **Location:** `run_state_recovery.py` (`_fk_spine_break`, `classify_run`, clean-terminal predicate)
  - **Evidence:** direct-run (codex, INDEPENDENTLY RE-RUN by this consolidator) — `python3 review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py broken-event-fk broken-resolution-fk terminal-over-unstarted-attempt post-terminal-append`. Observed states/postures matched the codex artifact exactly on re-run: two REPORTED-PARTIAL exit=0 and two PASS exit=0, all expected `terminal-unrecoverable` / FAIL.
  - **Reproduction:** committed repro `review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py` (in review-board scope; no slice source modified). Re-run confirmed.
  - **Required action (for orchestrator D.4 decision):** Make FK-spine validation complete; include committed attempt rows in terminal-run consistency checks; change clean-terminal to a last-event-is-run-terminal predicate. ADJUDICATION NOTE for D.4: confirm whether each crafted store is a REACHABLE committed store given the frozen DDL/triggers (the FK-spine-break cases in particular may be constructed by bypassing the gated writer). If some are write-time-unreachable, severity may narrow — but the classifier accepting them is the reproduced defect. This runner does not decide the fix.

- **ID:** D2-2
  - **Raised by:** codex / adversarial (charter category 4 — posture never silent-green), consequential on D2-1
  - **Description:** verify-all posture emits a non-FAIL observable for corrupt / operationally-inconsistent stores: the terminal-over-unstarted-attempt and post-terminal-append stores return `PASS exit=0` (indistinguishable from a complete clean store — a SILENT GREEN, the exact invariant §4.3 forbids); the two FK-spine-break stores return `REPORTED-PARTIAL exit=0` rather than `FAIL exit=1`. Because posture derives its per-run buckets from the classifier (D2-1), it inherits the mis-classification.
  - **Location:** `run_state_posture.py` (`assess_store`) driven by `run_state_recovery.py` classification
  - **Evidence:** direct-run (codex, RE-RUN by this consolidator) — same repro commands as D2-1; observed `PASS exit=0` / `REPORTED-PARTIAL exit=0` for stores that should be FAIL.
  - **Reproduction:** same committed repro script, posture columns.
  - **Required action (for orchestrator D.4 decision):** Once D2-1's classifier is corrected, re-confirm a corrupt/inconsistent store maps to POSTURE_FAIL (exit 1), never PASS/REPORTED-PARTIAL. Fixing D2-1 is expected to close D2-2; verify jointly.

## Downgraded blockers (now should-fix)

- **Writer-side dispatch-chain spine rule not enforced at `append_event`** (codex D.2 category 3; same root issue as B.1 blocker B1-1). `check_chain_event_spine()` correctly rejects a spine-less `retry_scheduled`/`fallback_selected`, but the raw public `RunStateStore.append_event` still admits one (frozen schema permits it) — every writer must call the helper first. codex itself classified this as a **should-fix integration risk** at D.2 ("unless the C3 runtime writer path is proven to call `check_chain_event_spine` before append"), a downgrade from its B.1 blocker framing. GLM peer independently observed the same seam as a non-blocking note. **Downgrade reason:** raising family (codex) declared it should-fix at D.2 given the helper exists and there is no proven C3 runtime writer that bypasses it; the frozen `append_event` cannot be edited by this slice. Carried for D.4 to decide writer-boundary enforcement vs caller contract. (Cross-ref: B.1 verdict preserved this as B1-1 at the design layer.)

## Should-fix findings
- (above) spine-rule writer-boundary enforcement.
- GLM peer minor code-quality notes (non-blocking, author discretion): unused `repo_root` param in `check_version_lock`; lazy in-function import of `classify_run` in `is_in_flight`; `force_cancel` double-cancel appends a redundant terminal row (spec §4.2 mandates no cancel idempotency, so in-scope-correct).

## Minor findings
None beyond the GLM code-quality notes above.

## Contradictions
No factual contradiction. gemini (alignment, static-inspection) and glm (peer, direct-run) both returned Approve and both confirmed the C3 layer conforms to frozen S1 §4.1–§4.5 + W0-L5 and leaves the walls intact; codex (adversarial, direct-run) concurred on categories 1, 3 (retrieval), and 5 (walls) but reproduced classifier/posture under-detection (categories 2, 4) that the Approve lenses did not construct. This is a coverage difference: the Approve lenses verified the classifier against the SHIPPED fixtures (all green) and the four-state enum definition; codex crafted corrupt/inconsistent stores the fixtures do not include. gemini's static read of `check_chain_event_spine` (it saw the helper and marked "Conforms") is not contradicted by codex — codex agrees the helper is correct; the gap is whether the writer path invokes it (an integration fact static inspection cannot resolve). No fact requires a halt.

## Agreement analysis
- Issues raised by ≥2 families (high-confidence): the spine-rule writer-boundary seam — codex (category 3, should-fix) + glm (non-blocking peer note) + B.1 codex (B1-1). Consistently flagged, consistently sub-blocker at D.2.
- Issues raised by 1 family with reproduction (evidence-preserved): D2-1, D2-2 (codex, direct-run repro, independently re-run by consolidator) → preserved per P5 rule 1.
- Issues raised by 1 family without reproduction (downgraded): none.
- Unanimous OK (all 3 families): #88 direction, #89 cross-run in-flight, #93 read-only + no live root lock + five §3 checks fail-closed, retrieval read-only + dangling→WARNING, C1 g1–g3 intact, run-state never feeds strict-P3 (forged hash raises no `evidence_trust_tier`), frozen schema/DDL/triggers + route_trust.py byte-unchanged, no schema_version bump.

## Metrics
| Counter | Value |
|---------|-------|
| Blockers claimed (all families)      | 2 |
| Blockers preserved                    | 2 |
| Blockers downgraded to should-fix     | 1 |
| Should-fix findings (total)           | 2 |
| Minor findings (total)                | 3 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| glm    | 0 | 0 | 0 | direct-run |
| gemini | 0 | 0 | 0 | static-inspection |
| codex  | 2 | 2 | 1 (its own cat-3 should-fix) | direct-run |

(codex raised 2 formal blockers [cat 2, cat 4] + 1 self-declared should-fix [cat 3]; both blockers preserved.)

## Decision summary
D.2 code review is **Needs Fixes**. Two of three lenses (gemini alignment, glm peer) returned Approve on the shipped code + fixtures; the read-only retrieval, cross-run registry, #88/#89 mapping, #93 check, and C1/strict-P3 walls are all sound and unanimously confirmed. The codex adversarial lens preserved two direct-run-reproduced blockers (D2-1 classifier under-detects corrupt/inconsistent committed stores; D2-2 posture consequently emits PASS/REPORTED-PARTIAL where FAIL is required — a silent-green violation), both re-run and confirmed by this consolidator. The spine-rule writer-boundary seam (B.1 B1-1) recurs here as a codex-declared should-fix. All blockers are surfaced for the orchestrator's D.4 decision; the classifier fix (D2-1) is expected to also close D2-2. This runner modified no slice code.
