---
id: v2-wave4-s4-vsm-transition-table-spec
deliverable_id: v2-wave4-s4-vsm-transition-table-spec
role: spec-author
family: codex
version: 1.0
status: active
depends_on:
  - v2-wave-4-spec-prestep-kickoff
  - v2-master-proposal
  - v2-addendum-1-post-wave-1
  - v2-implementation-tracker
  - v2-wave3-s1-recovery-retrieval-spec
  - v2-wave3-s2-dispatch-failure-spec
  - meta-orchestrator-role-spec
---

# Spec v1.0 - v2-wave4-s4-vsm-transition-table-spec

## 1. Overview

**What this delivers.** This is the S4 Phase-A contract for the VSM
transition table required before the Q6 ownership ruling and before any
Wave-4 / V2-LCP FSM-runtime work opens. It specifies the lifecycle VSM over the
proposal Section 6.4 ten-state vocabulary:

`created, ready, running, waiting_on_gate, waiting_on_dispatch, retry_scheduled, paused, completed, failed, cancelled`

The table is total-by-construction over the C1 `run_event.event_type`
vocabulary in `manifest/run-state.schema.yaml`: every state x event cell is
either an explicit next-state transition with a named guard or `REJECT`.

**Target version.** v2 Wave 4 spec pre-step. This PR creates a docs-only
contract and updates the S4 row in the deferred-spec register. It does not
change a schema, verifier, fixture, runtime, or engine implementation.

**Theme.** State naming without semantic drift. The VSM names the lifecycle
state held for scheduling, while strict-P3 remains a gate condition evaluated by
the existing llm-dev semantics/verifier layer. Operational events in
`run_event_log` remain non-evidence; evidence receipts remain the certification
ledger.

**Risk level.** HIGH. A vague VSM table could accidentally absorb the RP-3
resolver, weaken strict-P3 by turning it into a phase, or imply an
llm-dev-to-FSM API that the role spec explicitly does not assert. This spec is
therefore intentionally closed-set, guard-labeled, and explicit about non-goals.

## 2. Scope

### In scope

- [x] The ten VSM states from `docs/v2/v2-proposal.md` Section 6.4.
- [x] The C1 operational event alphabet from `manifest/run-state.schema.yaml`
      `run_event.event_type`.
- [x] A 10-state x 16-event transition matrix with no blank or implicit cells.
- [x] Guard predicates for gated transitions, including strict-P3 quorum, D.6,
      and `coverage_complete` as additive gates only.
- [x] Re-entrance rules for states that may be entered more than once during a
      lifecycle, including D.4 fix rounds.
- [x] A halt-reason vocabulary composed from Template-00 halt classes, S1
      recovery classes, terminal run events, and the playbook circuit-breaker
      tuple.
- [x] Mapping notes for pre-A, Phase 0, A/B/C/D/E, D.4, and D.6.

### Out of scope

- [ ] Absorbing the dispatch-attempt machine. RP-3 remains the separate
      per-attempt machine: `selected -> submitted -> running -> succeeded |
      failed | cancelled`, with no `retrying` state.
- [ ] Absorbing the route resolver. The resolver remains a deterministic
      function evaluated per dispatch, not a lifecycle FSM.
- [ ] Asserting any internal state vocabulary of the `ohjonathan/fsm` seed
      engine. The ten-state set is a proposed workflow vocabulary for a future
      consumer, not a fact about that engine.
- [ ] Defining an llm-dev-to-FSM RPC, API, schema, or wire format. The
      Meta-Orchestrator role spec Section 5 explicitly says no such interface is
      asserted.
- [ ] Making the Q6 ownership ruling. This spec is the required input; the
      maintainer makes the ruling after this spec freezes and before V2-LCP
      work opens.
- [ ] Pre-blessing C5 or any scheduling-authority flip. C5 remains deferred
      behind Board-E sign-off.
- [ ] Creating halt classes beyond the Template-00 enumeration.

## 3. Dependencies

| Dependency | Source | Why it matters |
|---|---|---|
| Wave-4 spec pre-step | `docs/v2/handoffs/2026-07-04_wave-4-spec-prestep-kickoff.md` | S4 scope, docs-only rule, frontmatter convention, S4-only register-row rule. |
| VSM vocabulary and D5 diagram | `docs/v2/v2-proposal.md` Section 6.4 | Ten-state vocabulary; strict-P3 is a gate condition at `waiting_on_gate`, never a phase. |
| Three-separate-mechanisms rule | `docs/v2/v2-proposal.md` Section 6.5 | Resolver, dispatch-attempt machine, and lifecycle VSM must remain separate. |
| RP-3 dispatch semantics | `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` Section 4.1 | Retry/fallback creates a new attempt and new immutable `route_resolution`; no attempt reuse. |
| S1 recovery classifier | `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` Section 4.1 | VSM terminal and partial states must compose with `clean-terminal`, `recoverable-open`, `recoverable-interrupted-attempt`, and `terminal-unrecoverable`. |
| C1 event vocabulary | `manifest/run-state.schema.yaml` | Closed operational event alphabet for the transition matrix. |
| Template-00 halt classes | `templates/00-orchestrator-runbook.md` | Halt class enumeration used by this spec's composite halt vocabulary. |
| Circuit breaker | `playbook.md` "Halt circuit breaker" | Three halts on the same `(deliverable, phase, role, family)` tuple escalates. |
| FSM layer fence | `docs/meta-orchestrator-role-spec-v1.0.md` Section 5 | No llm-dev/FSM RPC, API, schema, or wire format is asserted. |

**Blockers.** None. All source contracts needed to author S4 exist on
`origin/main` after PR #163.

## 4. Technical Design

### 4.1 Component: closed VSM state vocabulary

**Purpose.** Define the only lifecycle states this table may emit.

| VSM state | Meaning | Terminal? | Re-enterable? |
|---|---|---:|---:|
| `created` | Run identity exists; Phase 0 scope/setup has not completed. | No | Yes, only by `resumed` from a recorded pre-setup pause target. |
| `ready` | Setup and Phase 0 scope are recorded; lifecycle work may start. | No | Yes, only by `resumed` from a recorded pause target. |
| `running` | A non-dispatch work span is active: Phase A authoring, Phase C implementation, D.4 fix work, or Phase E retrospective. | No | Yes |
| `waiting_on_gate` | The lifecycle is waiting for a gate decision: spec approval, review consolidation, D.6, or a halt-and-ask decision. | No | Yes |
| `waiting_on_dispatch` | The lifecycle is waiting for one or more dispatch attempts to finish. | No | Yes |
| `retry_scheduled` | A failed/cancelled/blocked attempt has selected retry or fallback follow-on, but the replacement attempt has not started. | No | Yes |
| `paused` | Forward progress is intentionally paused by halt, operator wait, or similar non-terminal stop. | No | Yes |
| `completed` | The run reached `run_completed`; all lifecycle work is done. | Yes | No |
| `failed` | The run reached `run_aborted`; lifecycle failed terminally. | Yes | No |
| `cancelled` | The run reached a run-scoped `cancelled`; lifecycle was operator-cancelled terminally. | Yes | No |

**Constraints.**
- Phases are not states. A/B/C/D/E and Phase 0 are properties of the run's
  lifecycle context while the VSM sits in one of the ten states above.
- strict-P3 is not a state. It is a guard evaluated while the run is in
  `waiting_on_gate`.
- Terminals reject every later event. A later append would be a corrupt or
  out-of-contract history for this VSM.

### 4.2 Component: event alphabet and table notation

The transition matrix uses the exact C1 event enum as its alphabet.

| Code | C1 event |
|---|---|
| E1 | `run_created` |
| E2 | `run_setup_recorded` |
| E3 | `dispatch_created` |
| E4 | `attempt_started` |
| E5 | `route_resolved` |
| E6 | `attempt_submitted` |
| E7 | `attempt_succeeded` |
| E8 | `attempt_failed` |
| E9 | `retry_scheduled` |
| E10 | `fallback_selected` |
| E11 | `paused` |
| E12 | `resumed` |
| E13 | `cancelled` |
| E14 | `operator_decision` |
| E15 | `run_completed` |
| E16 | `run_aborted` |

Cell notation:

- `REJECT` means the event is undefined from that state and MUST be rejected by
  the implementing VSM.
- `state/Gx` means transition to `state` when guard `Gx` is true.
- `state/Gx; other/Gy` means both transitions are defined, and the event
  payload/context chooses exactly one guard.
- `TARGET/G16` from `paused` means the stored pre-pause target state, restricted
  to the states named by guard G16.

**Birth note.** `run_created` is the birth event from no prior VSM state into
`created`. Because the formal table is only over the ten existing VSM states,
`run_created` is `REJECT` from every row: a second birth event is never a
re-entry path.

### 4.3 Component: guard predicates

| Guard | Predicate |
|---|---|
| G1 `setup_complete` | `run_setup_recorded` is the first setup completion for the run; Phase 0 scope/setup facts are valid. |
| G2 `start_work` | `operator_decision` records an allowed start/resume into a non-dispatch work span from `ready`. |
| G3 `phase_ready_for_gate` | `operator_decision` records that the active work span has produced the artifact/verdict needed for the next gate. |
| G4 `spec_gate_passed` | The Phase A/spec approval gate has passed and the next lifecycle span is a dispatch-backed review board. |
| G5 `fix_round_or_gate_reject` | A gate or review returns required fixes; the lifecycle re-enters `running` for Phase C or D.4 fix work. |
| G6 `d6_gate_passed` | D.6 final approval is satisfied: `strict_p3_core == true`, `coverage_complete == true`, and the D.6 gate has no withheld status. |
| G7 `dispatch_opened` | `dispatch_created` belongs to the current run and opens work that is legitimately dispatch-backed. |
| G8 `attempt_progress` | Attempt event belongs to an active `(run_id, dispatch_id, attempt_id)` in the current run. It is operational only and never receipt evidence. |
| G9 `dispatch_set_complete` | The terminal attempt event completes the required dispatch set for the current review/gate round, so the lifecycle can evaluate a gate. |
| G10 `dispatch_set_pending` | The terminal attempt event does not complete the required dispatch set; the lifecycle still waits on dispatch. |
| G11 `attempt_failure_recorded` | `attempt_failed` records a terminal attempt outcome; the follow-on policy is not applied until a later event. |
| G12 `retry_or_fallback_follow_on` | `retry_scheduled` or `fallback_selected` follows a terminal attempt and participates in the same logical dispatch chain. |
| G13 `certifying_fallback_approved` | `operator_decision` records the approval required before a certifying fallback crosses family, provider, or trust boundary; visibility alone is insufficient. From `waiting_on_dispatch`, this is the combined approval-plus-selection carrier for the replacement path. |
| G14 `replacement_attempt_minted` | `attempt_started` after `retry_scheduled` or `fallback_selected` creates a NEW `attempt_id` and a NEW immutable `route_resolution_id`. |
| G15 `pause_requested` | `paused` records a halt, operator wait, or other non-terminal pause with a Template-00 halt class or compatible rationale. |
| G16 `resume_to_recorded_target` | `resumed` names a stored non-terminal pause target: `created`, `ready`, `running`, `waiting_on_gate`, `waiting_on_dispatch`, or `retry_scheduled`. |
| G17 `run_scoped_cancel` | `cancelled` is run-scoped, is a run-terminal event, and closes the run only when there is no still-open attempt. A run-scoped cancel over a still-open attempt is not a valid VSM transition and S1 classifies that history as `terminal-unrecoverable`. |
| G18 `attempt_scoped_cancel` | `cancelled` is attempt-scoped; it is terminal only for that attempt and does not make the run terminal. |
| G19 `run_completion` | `run_completed` closes Phase E only after D.6 has passed under G6 (`strict_p3_core == true`, `coverage_complete == true`, and no withheld D.6 status) and there are no open attempts. |
| G20 `run_abort` | `run_aborted` closes the run with no still-open attempt; otherwise S1 classifies the history as `terminal-unrecoverable`. |
| G21 `halt_decision` | `operator_decision` records halt/force-cancel/await-input and transitions into `paused`, or extends an existing pause when already paused. |

**Gate discipline.** `strict_p3_core` is the unchanged family/trust predicate:
verified receipt evidence of at least three distinct non-author review families
across B.1 / B.2 / D.2 / D.5, no same-provider adversarial review, and no
undeclared self-review. `coverage_complete` is additive D.6 strictness. Guards
may require both; no guard may relax `strict_p3_core`.

**Run terminal discipline.** Every `cancelled/G17`, `completed/G19`, and
`failed/G20` cell inherits the relevant no-open-attempt precondition from the
guard table. In particular, the `waiting_on_dispatch + cancelled` cell may use
G17 only after the active attempt is already closed. If the event is
attempt-scoped, the cell uses G18 and remains in `waiting_on_dispatch`; if a
run-scoped terminal is stored over a still-open attempt, S1 classifies the
history as `terminal-unrecoverable`.

**Certifying fallback ordering.** Within-boundary retry/fallback uses
`retry_scheduled` / `fallback_selected` under G12. A certifying fallback that
crosses family, provider, or trust boundary does not use an automated
`fallback_selected` event to preserve certification. From `waiting_on_dispatch`,
`operator_decision/G13` is the combined approval-plus-selection record that moves
the lifecycle to `retry_scheduled`; the next valid progress event is
`attempt_started/G14`, which mints the replacement attempt and route resolution.
From `retry_scheduled`, a later `operator_decision/G13` only amends or extends
the already-recorded approval before attempt start.

### 4.4 Component: total state x event transition table

| Current state | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | E9 | E10 | E11 | E12 | E13 | E14 | E15 | E16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `created` | REJECT | `ready/G1` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | `paused/G15` | REJECT | `cancelled/G17` | REJECT | REJECT | `failed/G20` |
| `ready` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | `paused/G15` | REJECT | `cancelled/G17` | `running/G2` | REJECT | `failed/G20` |
| `running` | REJECT | REJECT | `waiting_on_dispatch/G7` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | `paused/G15` | REJECT | `cancelled/G17` | `waiting_on_gate/G3` | `completed/G19` | `failed/G20` |
| `waiting_on_gate` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | `paused/G15` | REJECT | `cancelled/G17` | `waiting_on_dispatch/G4; running/G5; running/G6; paused/G21` | REJECT | `failed/G20` |
| `waiting_on_dispatch` | REJECT | REJECT | `waiting_on_dispatch/G7` | `waiting_on_dispatch/G8` | `waiting_on_dispatch/G8` | `waiting_on_dispatch/G8` | `waiting_on_gate/G9; waiting_on_dispatch/G10` | `waiting_on_dispatch/G11` | `retry_scheduled/G12` | `retry_scheduled/G12` | `paused/G15` | REJECT | `waiting_on_dispatch/G18; cancelled/G17` | `retry_scheduled/G13; paused/G21` | REJECT | `failed/G20` |
| `retry_scheduled` | REJECT | REJECT | REJECT | `waiting_on_dispatch/G14` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | `paused/G15` | REJECT | `cancelled/G17` | `retry_scheduled/G13; paused/G21` | REJECT | `failed/G20` |
| `paused` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | `paused/G15` | `TARGET/G16` | `cancelled/G17` | `paused/G21` | REJECT | `failed/G20` |
| `completed` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT |
| `failed` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT |
| `cancelled` | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT | REJECT |

### 4.5 Component: re-entrance rules

| State | Re-entry rule |
|---|---|
| `created` | Re-enterable only as a `paused` resume target after a pre-setup pause. A second `run_created` remains rejected. |
| `ready` | Re-enterable only as a `paused` resume target under G16. It is not a second setup. |
| `running` | Re-enterable under G5 for fix rounds and under G6 for Phase E after D.6 passes. D.4 fix rounds are modeled as `waiting_on_gate -> running`, not as a new phase. |
| `waiting_on_gate` | Re-enterable whenever a work span or dispatch set reaches a gate. The gate context names whether this is spec approval, review consolidation, or D.6. |
| `waiting_on_dispatch` | Re-enterable for multi-role review dispatch and for replacement attempts after retry/fallback. |
| `retry_scheduled` | Re-enterable after each terminal failed attempt that legitimately schedules another attempt. Re-entry never reuses the old attempt. |
| `paused` | Re-enterable when additional halt rationale is recorded while still paused. |
| `completed` | Not re-enterable. |
| `failed` | Not re-enterable. |
| `cancelled` | Not re-enterable. |

### 4.6 Component: halt-reason vocabulary

This spec defines halt reason as a composite record, not a new event type or a
new flat enum.

| Field | Vocabulary |
|---|---|
| `halt_class` | One of Template-00's classes: `input-missing`, `scope-violation`, `tool-gap`, `spec-defect`, `framework-defect`, `capability-mismatch`, `process-substitution`. |
| `recovery_class` | Optional S1 classifier value: `clean-terminal`, `recoverable-open`, `recoverable-interrupted-attempt`, `terminal-unrecoverable`. |
| `terminal_event` | Optional terminal event when present: `run_completed`, `run_aborted`, or run-scoped `cancelled`. |
| `circuit_breaker_tuple` | `(deliverable, phase, role, family)`. Three halts on the same tuple escalate; do not dispatch a fourth time. |
| `halt_count_for_tuple` | Positive integer count used to evaluate the circuit breaker. |
| `rationale` | Free text. It never carries an evidence tier, certification class, or strict-P3 result. |

Halt composition with S1:

- `clean-terminal` is not a halt state; it is included so reports can state that
  no recovery action remains.
- `recoverable-open` may resume by appending new events, including the missing
  run-terminal `cancelled` in the mid-cancel crash window.
- `recoverable-interrupted-attempt` resumes by minting a new attempt, never by
  restamping the interrupted attempt.
- `terminal-unrecoverable` is quarantined for operator inspection and maps to a
  halt with `framework-defect` or `spec-defect` only after the operator
  identifies the defect class.

### 4.7 Component: lifecycle mapping notes

| Lifecycle span | VSM mapping |
|---|---|
| pre-A proposal, triage, validation | Outside the lifecycle table until a run is born; once accepted, `run_created` projects into `created`. |
| Phase 0 scope lock | `created` until setup/scope facts are recorded; `run_setup_recorded` moves to `ready`. |
| Phase A spec authoring | `ready -> running` under G2; spec approval is represented by `running -> waiting_on_gate` under G3 and `waiting_on_gate -> waiting_on_dispatch` under G4. |
| Phase B review | `waiting_on_dispatch` while review dispatch attempts run; `attempt_succeeded` moves to `waiting_on_gate` only when the required dispatch set is complete. |
| Phase C implementation | `waiting_on_gate -> running` under G5 after review/fix decisions, or after B/D review demands implementation changes. |
| Phase D review and verification | `running -> waiting_on_dispatch` for D.2/D.5 dispatches; completion returns to `waiting_on_gate`. |
| D.4 fix rounds | `waiting_on_gate -> running` under G5; this is re-entry into work, not a new state or phase. |
| D.6 final approval | `waiting_on_gate -> running` under G6 only when D.6 passes with `strict_p3_core` and `coverage_complete`. If either guard fails, the table uses G5 to re-enter fixes or G21 to pause/halt. |
| Certifying fallback | From `waiting_on_dispatch`, a cross-boundary certifying fallback halts until `operator_decision/G13`; that event carries approval plus replacement selection and moves to `retry_scheduled`. A subsequent `attempt_started/G14` mints the new attempt and route resolution. |
| Phase E retrospective | `running` until `run_completed` moves to `completed` under G19, which requires prior D.6/G6 closure and no open attempts. |

## 5. Open Questions

| Question | Options considered | Decision |
|---|---|---|
| Does `run_created` appear as a normal in-table transition? | (a) `created -> created`; (b) birth projection from no prior state, then reject from all ten states. | (b). The table is over existing VSM states; duplicate run birth is never a re-entry. |
| Does attempt-scoped `cancelled` terminate the lifecycle run? | (a) yes; (b) no, only run-scoped `cancelled` terminates the run. | (b), to compose with S1's mid-cancel `recoverable-open` window. |
| Does this spec define new `operator_decision.decision` values? | (a) yes; (b) no, it only constrains lifecycle effects of decisions. | (b). This avoids asserting a new schema/API surface in S4. |
| Can D.6 pass without `coverage_complete` if strict-P3 quorum exists? | (a) yes; (b) no. | (b). D.6 closure is `strict_p3_core AND coverage_complete`; coverage adds strictness and never relaxes strict-P3. |
| Does this spec decide Q6 ownership? | (a) yes; (b) no. | (b). S4 is input to the maintainer ruling. |
| Can setup be recorded while paused before Phase 0 completes? | (a) yes, allow `paused + run_setup_recorded`; (b) no, resume to `created` first. | (b). Setup is rejected while paused so scope/setup cannot race a halt decision; the operator resumes to `created`, then appends `run_setup_recorded`. |
| Can `run_completed` be appended from paused, gate, or dispatch states? | (a) yes; (b) no, only from `running`. | (b). Completion closes active Phase E work after prior D.6/G6 closure; a paused run must resume to `running`, and gate/dispatch states must resolve before completion. |

All open questions are resolved for Phase B review.

## 6. Test Strategy

### Authoring checks for this PR

- Run `git diff --check`.
- Run `bash scripts/verify-frontmatter.sh`.
- Run `bash scripts/verify-portability.sh`.
- Run `python3 scripts/verify-authoring-constraints.py ac-impl-detail --path docs/v2/specs/v2-wave4-vsm-transition-table-spec.md`.
- Manually confirm the diff contains only this spec file plus the S4 row in
  `docs/v2/trackers/implementation.md`.
- Manually confirm Section 4.4 contains 10 state rows and 16 C1 event columns,
  and that no cell is blank.

### Deferred implementation scenarios

The Wave-4 implementing slice must cover these scenarios:

- Birth projection: `run_created` projects from no prior state into `created`;
  a second `run_created` is rejected.
- Setup: `created + run_setup_recorded -> ready`; duplicate setup is rejected.
- Gate pass: `waiting_on_gate + operator_decision` reaches Phase E only when
  D.6 has both `strict_p3_core` and `coverage_complete`.
- Completion: `running + run_completed` reaches `completed` only after the
  D.6/G6 gate has already passed and no attempts remain open.
- Gate reject/fix: a failed spec/review/D.6 gate re-enters `running` for fixes,
  preserving D.4 fix-round behavior.
- Dispatch success: terminal attempt events remain operational and only move to
  `waiting_on_gate` when the dispatch set is complete.
- Retry/fallback: `retry_scheduled` and `fallback_selected` enter
  `retry_scheduled`; the replacement `attempt_started` creates a new attempt
  and route resolution.
- Certifying fallback: cross-boundary certifying fallback is blocked unless the
  prior `operator_decision` exists and precedes replacement attempt start; when
  the decision is recorded from `waiting_on_dispatch`, it carries approval plus
  replacement selection.
- Mid-cancel window: attempt-scoped `cancelled` does not terminate the run; a
  crash before run-scoped `cancelled` classifies as S1 `recoverable-open`.
- Run cancel: run-scoped `cancelled` reaches `cancelled` only when no attempt is
  still open; a run-terminal cancel over an open attempt is S1
  `terminal-unrecoverable`.
- Terminals: `completed`, `failed`, and `cancelled` reject every later event.
- Pause/resume: `paused + resumed` returns only to the stored non-terminal
  target state.

## 7. Migration / Compatibility

This spec is forward-only and additive:

- No existing receipt is restamped.
- No historical `run_event_log` event is rewritten.
- No schema enum is widened or narrowed by this PR.
- No dispatcher, resolver, verifier, or engine implementation changes in this
  PR.
- The table composes with S1 by treating run terminality as a property of
  `run_completed`, `run_aborted`, or run-scoped `cancelled`, and attempt
  terminality as attempt-scoped terminal events.

Rollback is trivial before merge: revert this spec file and the S4 register-row
edit. After merge, replacement requires a new docs PR and review/freeze cycle.

## 8. Risk Assessment

| Risk | Severity | Mitigation |
|---|---:|---|
| strict-P3 becomes a phase or state. | High | The table only allows strict-P3 as part of G6 while in `waiting_on_gate`; no state/event carries strict-P3 evidence. |
| Resolver and lifecycle are merged accidentally. | High | Section 2 and Section 9 explicitly exclude route resolver and dispatch-attempt ownership. |
| Attempt retry reuses an old attempt. | High | G14 requires a new `attempt_id` and new immutable `route_resolution_id`. |
| Mid-cancel crash is misclassified as terminal corrupt. | Medium | Attempt-scoped cancel uses G18 and does not enter `cancelled`; G17 requires attempts to be closed before a run-terminal cancel, so S1 `recoverable-open` and `terminal-unrecoverable` classifications stay distinct. |
| Paused state loses its resume target. | Medium | G16 requires an explicit stored non-terminal target. |
| S4 appears to decide Q6. | Medium | Section 2 and Section 9 say S4 is input only; maintainer decides Q6 after freeze. |
| This docs-only PR mutates implementation files. | Medium | Scope and test plan restrict the diff to one spec file plus one register-row edit. |

## 9. Exclusion List

This spec does NOT:

- Define or modify the RP-3 route resolver.
- Define or modify the dispatch-attempt machine.
- Add a `retrying` attempt state.
- Add a new `run_event.event_type`.
- Add a halt class beyond Template-00.
- Add an evidence path from `run_event_log`, shadow state, route state, or
  capability state into strict-P3.
- Add or modify `evidence_trust_tier`.
- Assert any `ohjonathan/fsm` seed-engine internal state.
- Assert any llm-dev/FSM RPC, API, schema, or wire format.
- Decide Q6 ownership.
- Pre-approve C5 or a scheduling-authority flip.
- Touch `manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`,
  `manifest/run-state.triggers.sql`, scripts, tests, fixtures, or S5's register
  row.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
              +------------------------------------+
              | llm-dev lifecycle semantics        |
              | phases, gates, strict_p3_core      |
              +------------------+-----------------+
                                 |
                                 | guard evaluation only
                                 v
+-------------------+     +------------------------+     +-------------------+
| route resolver    | --> | lifecycle VSM          | --> | run_event_log     |
| deterministic fn  |     | ten-state vocabulary   |     | operational only  |
| not a lifecycle   |     | this spec              |     | no evidence tier  |
| state machine     |     +-----------+------------+     +---------+---------+
+-------------------+                 |                            |
                                      | consumes immutable          |
                                      | route_resolution input      |
                                      v                            |
                         +--------------------------+               |
                         | dispatch-attempt machine |               |
                         | selected/submitted/      |               |
                         | running/terminal         |               |
                         | separate RP-3 mechanism  |               |
                         +--------------------------+               |
                                                                     |
                                                                     v
                         +----------------------------------------------+
                         | evidence_receipts                            |
                         | evidence-producing transitions only;         |
                         | certification stays here plus verifiers      |
                         +----------------------------------------------+
```

### 10.2 State Machine Diagram

```mermaid
flowchart TD
  NONE["no VSM state"]
  CREATED["created"]
  READY["ready"]
  RUN["running"]
  GATE["waiting_on_gate"]
  DISP["waiting_on_dispatch"]
  RETRY["retry_scheduled"]
  PAUSED["paused"]
  DONE["completed"]
  FAIL["failed"]
  CANC["cancelled"]

  NONE -->|"run_created birth projection"| CREATED
  CREATED -->|"run_setup_recorded / G1"| READY
  READY -->|"operator_decision start / G2"| RUN
  RUN -->|"operator_decision phase ready / G3"| GATE
  RUN -->|"dispatch_created / G7"| DISP
  DISP -->|"attempt progress / G8"| DISP
  DISP -->|"attempt_succeeded complete / G9"| GATE
  DISP -->|"attempt_failed / G11"| DISP
  DISP -->|"retry_scheduled or fallback_selected / G12"| RETRY
  DISP -->|"operator_decision cert fallback approval+selection / G13"| RETRY
  RETRY -->|"attempt_started new attempt+resolution / G14"| DISP
  RETRY -->|"operator_decision approval update / G13"| RETRY
  GATE -->|"spec gate passed / G4"| DISP
  GATE -->|"fix round or gate reject / G5"| RUN
  GATE -->|"D.6 strict_p3_core AND coverage_complete / G6"| RUN
  RUN -->|"run_completed after D.6, no open attempts / G19"| DONE

  CREATED -->|"run-scoped cancelled, no open attempts / G17"| CANC
  READY -->|"run-scoped cancelled, no open attempts / G17"| CANC
  RUN -->|"run-scoped cancelled, no open attempts / G17"| CANC
  GATE -->|"run-scoped cancelled, no open attempts / G17"| CANC
  DISP -->|"run-scoped cancelled after attempt closed / G17"| CANC
  DISP -->|"attempt-scoped cancelled / G18 (run still open)"| DISP
  RETRY -->|"run-scoped cancelled, no open attempts / G17"| CANC
  PAUSED -->|"run-scoped cancelled, no open attempts / G17"| CANC

  CREATED -->|"run_aborted / G20"| FAIL
  READY -->|"run_aborted / G20"| FAIL
  RUN -->|"run_aborted / G20"| FAIL
  GATE -->|"run_aborted / G20"| FAIL
  DISP -->|"run_aborted / G20"| FAIL
  RETRY -->|"run_aborted / G20"| FAIL
  PAUSED -->|"run_aborted / G20"| FAIL

  CREATED -->|"paused / G15"| PAUSED
  READY -->|"paused / G15"| PAUSED
  RUN -->|"paused / G15"| PAUSED
  GATE -->|"paused / G15"| PAUSED
  DISP -->|"paused / G15"| PAUSED
  RETRY -->|"paused / G15"| PAUSED
  GATE -->|"operator_decision halt / G21"| PAUSED
  DISP -->|"operator_decision halt / G21"| PAUSED
  RETRY -->|"operator_decision halt / G21"| PAUSED
  PAUSED -->|"operator_decision extends pause / G21"| PAUSED
  PAUSED -->|"resumed / G16"| CREATED
  PAUSED -->|"resumed / G16"| READY
  PAUSED -->|"resumed / G16"| RUN
  PAUSED -->|"resumed / G16"| GATE
  PAUSED -->|"resumed / G16"| DISP
  PAUSED -->|"resumed / G16"| RETRY
```

Diagram/prose reconciliation: every VSM state in Section 4.1 appears in both
diagrams. The resolver and dispatch-attempt machine appear as separate
components, and the evidence ledger is separate from `run_event_log`. Error and
interrupt paths include retry/fallback, pause/resume, run abort, run-scoped
cancel, attempt-scoped cancel, operator-decision halt, and certifying-fallback
approval.

## 11. Contract enumeration checklist

| Enum table (section) | Enum value | Implementation anchor | Anchor type |
|---|---|---|---|
| 4.1 VSM state | `created` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `ready` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `running` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `waiting_on_gate` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `waiting_on_dispatch` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `retry_scheduled` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `paused` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `completed` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `failed` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.1 VSM state | `cancelled` | `(deferred)` Wave-4 VSM projection over C1 store | deferred |
| 4.2 C1 event | `run_created` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `run_setup_recorded` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `dispatch_created` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `attempt_started` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `route_resolved` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `attempt_submitted` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `attempt_succeeded` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `attempt_failed` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `retry_scheduled` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `fallback_selected` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `paused` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `resumed` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `cancelled` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `operator_decision` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `run_completed` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.2 C1 event | `run_aborted` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.6 halt class | `input-missing` | `templates/00-orchestrator-runbook.md` halt handling | deferred |
| 4.6 halt class | `scope-violation` | `templates/00-orchestrator-runbook.md` halt handling | deferred |
| 4.6 halt class | `tool-gap` | `templates/00-orchestrator-runbook.md` halt handling | deferred |
| 4.6 halt class | `spec-defect` | `templates/00-orchestrator-runbook.md` halt handling | deferred |
| 4.6 halt class | `framework-defect` | `templates/00-orchestrator-runbook.md` halt handling | deferred |
| 4.6 halt class | `capability-mismatch` | `templates/00-orchestrator-runbook.md` halt handling | deferred |
| 4.6 halt class | `process-substitution` | `templates/00-orchestrator-runbook.md` halt handling | deferred |
| 4.6 S1 recovery class | `clean-terminal` | `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` Section 4.1.1 | deferred |
| 4.6 S1 recovery class | `recoverable-open` | `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` Section 4.1.1 | deferred |
| 4.6 S1 recovery class | `recoverable-interrupted-attempt` | `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` Section 4.1.1 | deferred |
| 4.6 S1 recovery class | `terminal-unrecoverable` | `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` Section 4.1.1 | deferred |
| 4.6 terminal event | `run_completed` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.6 terminal event | `run_aborted` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |
| 4.6 terminal event | run-scoped `cancelled` | `manifest/run-state.schema.yaml` `run_event.event_type` | schema-field |

## 12. Helper-divergence disclosure

This spec introduces no helper dependency and proposes no wrapper around an
existing helper family. Phase C implementation may consume existing helpers only
if its owning spec/implementation plan extends or discloses those helper shapes
under the Template-12 rule.

## A.5 Self-review

- Required inputs read: yes. Evidence: Sections 3 and 4 cite the Wave-4 kickoff,
  proposal Section 6.4/6.5, S1, S2/RP-3, C1 schema, Template-00, playbook, and
  role spec Section 5.
- No TBD or placeholder content: yes. Evidence: all open questions in Section 5
  have decisions.
- Implementable without guessing: yes. Evidence: Section 4.4 defines every
  state x event cell and Section 4.3 defines each guard.
- Diagrams reconciled with prose: yes. Evidence: Section 10 reconciliation
  statement names all components and failure paths.
- Scope lock held: yes. Evidence: Section 2 and Section 9 restrict this PR to
  this spec file and the S4 register row.
