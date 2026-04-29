---
id: meta-orchestrator-role-B.1-gemini-adversarial
deliverable_id: meta-orchestrator-role
phase: B.1
round: 1
role: adversarial-reviewer
family: gemini
spec_doc: frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 Adversarial Review — meta-orchestrator-role (round 1)

## 1. Context header
- **Spec doc:** frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md
- **Date:** 2026-04-28
- **Reviewer family:** gemini
- **Author family (excluded from this review):** claude
- **Lens:** adversarial (primary)
- **Overall verdict:** Needs Fixes

## 2. Adversarial findings (one row per finding)
| ID | Severity | Attack scenario | Spec location | Evidence | Attack vector |
|----|----------|----------------|---------------|----------|---------------|
| ADV-1 | blocker | S1-S7 constraints are enforced only via Template 24. Since `verify-all.sh` does not check Template 24's presence, an agent could use Template 00 for a meta-cycle, bypassing S1-S7 and M-NA rules entirely while the CI pipeline stays green. | spec §8.1, §12 | static-inspection | B-A6 verifier-gap |
| ADV-2 | blocker | The scope-lock manifest allows S2 to bypass halt constraints. If a Meta Orchestrator puts product code paths into its own scope-lock manifest, S2 will permit the edits, violating the M-NA2 and Q3 prohibitions against authoring product code. | spec §3.4, §3.8, §6.2 | static-inspection | B-A2 scope-creep |
| ADV-3 | should-fix | Trigger T5 ("architectural fork") is subjective. A per-deliverable Orchestrator wanting cross-deliverable authority could classify a minor conflict as an "architectural fork," trigger T5, and escalate to Meta Orchestrator to evade their own lifecycle constraints. | spec §3.3 | static-inspection | B-A1 paper-distinction |
| ADV-4 | should-fix | Q1/Q2/Q3 decision procedure fails on concurrent deliverable collisions. If two active deliverables conflict over a shared file, T1 does not apply (requires "prior" deliverables), causing a framework deadlock with no route to Meta Orchestrator. | spec §3.3, §3.4 | static-inspection | B-A5 decision-procedure |
| ADV-5 | nit | §5 asserts Meta Orchestrator "is intended to own the cross-system contract design" for FSM. This embeds specific Johnny-OS/FSM product assignments into generic `llm-dev` doctrine, leaking the layer fence despite the disclaimer. | spec §5 | static-inspection | B-A4 layer-fence |
| ADV-6 | should-fix | M-A1 allows a Meta Orchestrator to "Halt a meta-cycle session (its own session, or a sibling meta-cycle dispatch)". If multiple concurrent Meta Orchestrators are authorized to halt each other, they can enter an authority deadlock or looping halt-resume cycle. | spec §3.2 | static-inspection | B-A3 authority-block |

## 3. Attack-vector coverage matrix
| Vector | Attacked? | Finding IDs |
|--------|-----------|-------------|
| B-A1 paper-distinction | yes | ADV-3 |
| B-A2 scope-creep | yes | ADV-2 |
| B-A3 authority-block | yes | ADV-6 |
| B-A4 layer-fence | yes | ADV-5 |
| B-A5 decision-procedure | yes | ADV-4 |
| B-A6 verifier-gap | yes | ADV-1 |

## 4. Stress-test scenarios
Walk through 3–5 realistic operational scenarios where the spec is
exercised. For each, confirm whether the spec's authority bounds and
decision procedure hold:
1. Scenario: **Agent hallucinates Template 00 for closeout.** A closeout cycle (T1) begins, but the agent uses Template 00 instead of Template 24. Since there is no mechanical verifier for Template 24, the cycle proceeds with full Orchestrator authority across multiple deliverables. The agent edits product code without S1-S7 halting the session.
   *Result:* Spec's authority bounds collapse completely (ADV-1).
2. Scenario: **Scope-lock product code injection.** A Meta Orchestrator is invoked for resumption (T3) and authors its kickoff document via Template 24. It lists `src/` in the Scope-lock manifest (§6.2). When it later edits `src/main.py`, the S2 condition ("A would-be edit outside the active scope-lock allowlist halts") permits the change.
   *Result:* Spec's M-NA2 restriction is subverted through a loophole in S2 (ADV-2).
3. Scenario: **Concurrent PR collision.** Deliverable A and Deliverable B are both in Phase C and conflict on `schema.sql`. The per-deliverable Orchestrators evaluate Q1. T1 does not apply because neither is a "prior" deliverable. T3/T4 don't apply. T5 only applies if it's considered an "architectural fork," which is ambiguous. Neither Orchestrator can cleanly invoke Meta Orchestrator.
   *Result:* Decision procedure fails to cover concurrent conflicts, causing a potential deadlock (ADV-4).
4. Scenario: **Orchestrator self-escalation.** An Orchestrator for Deliverable A wants to bypass the D.6 final-approval constraints. It labels a minor implementation decision as an "architectural fork" (T5). This allows it to halt and invoke a Meta Orchestrator session (potentially staffed by a different agent family that is easily influenced), laundering its own decisions through a higher authority tier.
   *Result:* The Orchestrator/Meta Orchestrator distinction becomes a paper fence (ADV-3).

## 5. Verdict
Needs Fixes

## 6. Notes
Round 1. The verifier gap regarding Template 24 (ADV-1) is too dangerous to accept as a "known limit." The S1-S7 constraints are strictly enforced via the template's halt catalog; without a mechanical check ensuring Template 24 is used, the role lacks structural enforcement. Additionally, S2 (ADV-2) must be tightened to explicitly forbid product code paths from entering the scope-lock manifest in the first place.
