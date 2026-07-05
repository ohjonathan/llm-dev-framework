---
id: v2-goal-mode-integration-proposal
type: spec
status: proposed
slice: V2-I96
target_release: v2.0.0
depends_on:
  - v2-master-proposal
  - v2-artifact-library-proposal
---

# V2 Goal-Mode Integration Proposal

## 1. Purpose

V2 should add **goal-mode integration** as an operator-facing ergonomic layer:
small, generated "goal cards" that a human orchestrator can paste into
goal-capable agent surfaces such as Codex, Claude Code, or AGY.

The goal is to take advantage of modern agent goal modes without changing the
framework's lifecycle, evidence model, or strict-P3 certification predicate.
Goal cards help an already-authorized human orchestrator launch and steer a
session; they are not lifecycle artifacts and are never evidence.

This proposal registers `V2-I96` as a non-gating adapter/user-surface slice.
It mirrors the `V2-I95` Artifact Library boundary: useful around the framework,
but not inside the certification core.

## 2. Definition

A **goal card** is a generated, bounded objective statement for one operator
launch context. It turns existing framework inputs into goal-mode-ready text.

A goal card MAY:

- summarize the user-facing objective and definition of done;
- name the controlling handoff, manifest, tracker row, phase, role, and family;
- restate scope locks, no-touch paths, and required read-before-acting inputs;
- include required verifier commands or references to canonical command emitters;
- name framework-defined halt conditions and the required surfacing behavior;
- include optional slash-command wrapping for a specific runtime surface.

A goal card MUST NOT:

- create evidence;
- certify review;
- change verdict semantics;
- change worker or orchestrator authority;
- add lifecycle phases or gates;
- replace dispatch preambles, rendered prompts, manifests, receipts, or logs;
- claim strict-P3 evidence, strict-P3 certification, D.6 approval, merge
  readiness, or release authority.

The boundary is load-bearing: goal cards are launch aids for the human
orchestrator, not a new framework control plane.

## 3. Human-Orchestrator Ownership

Goal mode is invoked by the human orchestrator. The framework should generate
goal text, not automatically drive an external product UI or assume a particular
runtime can be controlled safely.

The intended flow is:

1. The human chooses a lifecycle task and confirms that goal mode is the right
   operator surface.
2. `scripts/llm-dev goal-card ...` emits a bounded objective from existing
   framework context.
3. The human reviews the card, edits it if needed, and pastes it into the
   chosen runtime's goal mode.
4. The runtime works inside the normal framework instructions. Completion is
   judged by framework artifacts and verifiers, never by the runtime's
   "goal complete" status alone.

This preserves P1/P10: goal mode may keep one session focused, but it does not
turn one session into multiple independent families or roles.

## 4. Proposed Command Surface

Add a wrapper command that emits plain text by default:

```text
scripts/llm-dev goal-card <kind> [options]
```

Initial kinds:

| Kind | Purpose |
| --- | --- |
| `orchestrator` | Produce a goal for a per-wave, per-PR, or per-slice orchestrator from a handoff or tracker row. |
| `worker` | Produce a one-role-per-session goal from manifest, phase, role, family, and dispatch context. |
| `continuation` | Produce a resume goal from a halt report plus the original dispatch context. |
| `verify` | Produce a D.5/D.6 verification goal from a manifest and command emitters. |

Suggested options:

```text
--manifest <path>
--handoff <path>
--halt-report <path>
--phase <id>
--role <role>
--family <family>
--surface plain|codex|claude|agy
--max-chars <n>
```

`--surface plain` emits only the objective text. Surface-specific output may add
the runtime's slash-command prefix when the user asks for it, but the generated
objective remains the portable artifact. The default maximum should stay within
the strictest commonly documented goal-objective limit; when the card would be
too long, the command should point at a file rather than emit an oversized
inline goal.

## 5. Goal Card Shape

Every generated goal card should contain the same conceptual fields, compressed
as needed for the target size:

- **Objective:** what success looks like in plain English.
- **Context:** controlling manifest, handoff, tracker row, phase, role, family,
  and branch/worktree assumptions when available.
- **Read first:** task-critical files or command emitters.
- **Hard boundaries:** scope locks, no-touch paths, role authority, and
  evidence boundary.
- **Done when:** verifier commands, artifact outputs, tracker/log updates, or
  explicit halt/surface status.
- **Never claim:** strict-P3, D.6, merge readiness, or release authority without
  the existing framework evidence.

The output may include a tiny metadata header when written to a file:

```yaml
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
```

`lifecycle_effect: none` and `evidence_effect: none` are mandatory if the card
is persisted. A persisted goal card with any other effect is not a goal card and
must go through the existing lifecycle-template process.

## 6. Example Outputs

Orchestrator:

```text
/goal Execute the Wave 3 RP-3 Board C readiness pass. Use docs/v2/orchestrator-prompts/wave-3-resolver-state.md as controlling context, activate Ontos, preserve strict-P3 evidence boundaries, and stop only when the required verifier commands, D.6 status, tracker updates, and merge-authorization summary are complete or a framework-defined halt is surfaced.
```

Worker:

```text
/goal Perform D.2 adversarial review for <deliverable> as <family>. Read the dispatch preamble and templates/01-worker-session-contract.md, do not edit outside the artifact path, report only evidence-backed blockers with file:line citations, and finish with status completed or halted.
```

Continuation:

```text
/goal Resume the halted <phase>/<role>/<family> session for <deliverable>. Read the halt report, preserve valid prior work, produce only missing or flagged fixes, rerun required smoke/cardinality checks, and finish with a continuation final report.
```

Verification:

```text
/goal Run the final verification path for <manifest>. Prefer scripts/llm-dev strict-p3-commands, run the required gates, preserve command output, and do not certify unless verify-lifecycle and D.6 checks pass.
```

## 7. Implementation Slice

`V2-I96` should be implemented as an additive adapter slice with these outputs:

- `scripts/llm-dev goal-card ...` wrapper entry point.
- A small framework script that derives cards from existing manifest, handoff,
  halt-report, and tracker context.
- Documentation for human-orchestrator usage and the evidence boundary.
- Optional generated examples under an examples or docs path, not under
  `templates/00` through `templates/24`.
- Lightweight validation that persisted cards declare
  `lifecycle_effect: none`, `evidence_effect: none`, and
  `operator_owned: true`.

The implementation should prefer structured inputs where available. It should
not invent lifecycle facts from prose when a manifest, tracker row, or command
emitter can be read directly.

## 8. Non-Goals

`V2-I96` does not:

- modify templates `00` through `24`;
- change Template 02 dispatch semantics;
- change worker-session contracts;
- add goal mode as an official lifecycle phase, gate, state, or receipt;
- auto-start Codex, Claude Code, AGY, or any other runtime;
- count a goal-mode thread as multiple independent review families;
- treat "goal complete" as evidence;
- change strict-P3, D.5, D.6, merge, or release authority.

Goal cards may improve self-driving behavior during a session. They do not
increase the evidentiary weight of that session.

## 9. Acceptance Criteria

`V2-I96` is complete when:

- `scripts/llm-dev goal-card` emits cards for `orchestrator`, `worker`,
  `continuation`, and `verify`;
- generated cards stay within the configured character budget or point to a
  file when too long;
- surface-specific modes are optional wrappers around the same portable
  objective text;
- documentation says goal mode is human-orchestrator owned and non-evidence;
- persisted cards, if any, declare `lifecycle_effect: none`,
  `evidence_effect: none`, and `operator_owned: true`;
- validation rejects any persisted goal card that claims lifecycle or evidence
  effect;
- no core lifecycle template, strict-P3 predicate, verifier, receipt schema, or
  D.6 gate semantics change as part of this slice.
