---
id: v2-loop-engineering-control-plane-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-v2
status: proposed
date: 2026-07-01
target_release: v2.0.0
depends_on:
  - v2-master-proposal
  - v2-implementation-tracker
  - v2-wave0-l1-run-state-contract-spec
  - v2-wave0-l2-coverage-state-contract-spec
canonical_sources:
  - docs/v2/v2-proposal.md
  - docs/v2/trackers/implementation.md
  - docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md
  - manifest/lifecycle-receipt-inventory.schema.yaml
  - docs/logs/2026-06-04_v1-10-3-pr160-remediation.md
---

# V2 Proposal: Loop Engineering Control Plane / FSM Runtime

_Backlog-ready RFC for `llm-dev-framework` V2. Originated from public-safe
company-os adopter feedback plus loop-engineering research, then merged into the
main framework repo with current V2 and v1.10.3 remediation state accounted for._

## 1. Executive summary

`llm-dev-framework` already has many of the important primitives of loop
engineering: manifests, strict-P3 review separation, dispatch receipts,
fallback and closeout fields, gate-only invariants, convergence metrics, D.6
certification, and adversarial review lenses. The missing V2 abstraction is a
single executable control model that explains how those primitives cooperate to
advance, block, retry, re-review, halt, or certify a lifecycle.

This proposal recommends treating the V2 loop-control model as an
operationalized finite state machine (FSM). The FSM is the deterministic kernel:
it names lifecycle states, events, allowed transitions, guards, effects, halt
states, and certification states. The loop control plane is the runtime layer
around that FSM: it evaluates evidence, executes dispatches, records actual
executor identity, runs guards, applies retry/fallback policy, emits receipts,
and makes lifecycle progression replayable.

The goal is not to add autonomy for its own sake. The goal is to make every
important lifecycle move mechanically justified. A lifecycle should not advance
through review, fallback, certification, or post-D.6 mutation unless there is a
named transition, a guard result, a controller decision, and a receipt.

Recommended backlog title:

```text
V2: Loop Engineering Control Plane / FSM Runtime
```

Recommended priority:

```text
P1 V2 umbrella. The former P0 scanner and executor-identity asks are now
existing v1.10.3 primitives or active V2 state primitives; this item registers
their controller/FSM integration as the V2 design pattern.
```

## 2. Background and evidence boundary

This RFC started from the public-safe company-os adopter retro and is now
registered in the main `llm-dev-framework` V2 docs. The main repo adds current
evidence from the v1.10.3 PR160 remediation log, the V2 master proposal, the V2
implementation tracker, and the V2 run-state contracts. The adopter retro
reported that several Phase 1 / roadmap asks had already landed:

- First-class manifest fields such as `p3_exception`,
  `harness_blocked_families`, `re_adjudication_queue`,
  `cross_repo_dependencies`, `gate_only_invariants`,
  `convergence_metrics`, `historical_receipt_gaps`,
  `fallback_evidence_mode`, and `merge_authority`.
- Strict-P3 intent/result bundles.
- AGY-substrate handling.
- Post-merge reconciliation.

The same retro records historical control failures that motivated this
control-plane framing. Several have since been remediated directly in the main
repo, but they remain useful evidence for the V2 controller pattern:

- Dispatch-time and bundle-time shape validation do not always match.
- D.6 artifact grammar is exacting but not sufficiently explicit.
- Post-D.6 normative edits can bypass strict-P3 unless mechanically gated.
- Regex/cardinality gates can be bypassed by paraphrase, delimiter changes, or
  line breaks.
- Acceptance criteria can drift into implementation details despite named
  carry-forward constraints.
- Predeclared fallback can diverge from the actual in-session executor.
- Transient provider throttles can be misclassified as provider-limited
  fallback.
- Concurrency and worktree cleanup claims are not always grounded in executable
  tests.

Main-repo status as of 2026-07-01: v1.10.3 already added explicit
`authorship.*`, `actual_executed_family`, `concurrency_envelope`, honest D.6
`gated`/`withheld` states, authoring-constraint scanners, post-D.6 scope
verification, and stale-handoff base verification. V2 Wave 0 also added durable
run-state and coverage-manifest contracts. This proposal does not re-request
those primitives. It groups the existing and remaining findings under a single
V2 operating model so future work implements one coherent controller instead of
accumulating unrelated special-purpose checks.

## 3. What loop engineering means here

In this proposal, loop engineering means:

```text
Designing repeatable, stateful, evidence-driven LLM workflows where a controller
decides the next lifecycle move from observed facts, explicit policy, and
mechanical guards.
```

A framework loop has this shape:

```text
trigger -> state -> context -> dispatch/action -> observation -> guard/eval
        -> controller decision -> next state / retry / fallback / halt / certify
        -> receipt -> learning
```

The important shift is from prompt discipline to executable control. Authors may
still write specs, prompts, and review instructions, but the framework should
not rely on author memory to preserve critical invariants. Critical invariants
must become guards, state transitions, receipts, or halt reasons.

Loop engineering is not just scheduled prompting. A repeated prompt without
state, evidence, gates, and stopping criteria is automation, not a control
plane. It is also not a request to remove humans. Human authority should remain
explicit through merge authority, gated certification, adjudication, and
review-separation rules.

## 4. Relationship to the FSM thesis

The loop control plane should be framed as an extension of the FSM proposal, not
as a competing architecture.

The FSM provides:

- Named lifecycle states.
- Events that may move a lifecycle forward or backward.
- Guards that decide whether a transition is allowed.
- Effects that run when a transition is accepted.
- Terminal states such as certified, gated, halted, or abandoned.

The control plane adds:

- Runtime dispatch and provider routing.
- Retry, backoff, fallback, and re-review policy.
- Actual executor identity and role-accounting evidence.
- Artifact hashes and receipt lineage.
- Guard execution and rule-named errors.
- Concurrency and batch semantics.
- Replayable transition history.
- Retro-to-guard learning.

In short:

```text
FSM = lifecycle legality model.
Loop control plane = executable runtime for that legality model.
```

The V2 implementation should treat the FSM as the stable conceptual core. The
control plane should be the mechanism that runs the FSM and proves that it ran
correctly.

## 5. Proposed control model

### 5.1 Lifecycle state machine

V2 should define a small canonical vocabulary for lifecycle state. The exact
schema can remain flexible, but the framework should distinguish at least these
state classes:

| State class | Purpose |
| --- | --- |
| Preflight | Establish base commit, framework version, provider availability, and lifecycle envelope. |
| Authoring | Produce or revise the artifact under author authority. |
| Dispatch pending | A review, adjudication, or final-approval dispatch has been requested but not promoted. |
| Review received | A model or human review result exists but has not yet been promoted into lifecycle state. |
| Guard evaluation | Mechanical checks are being run against artifacts, receipts, manifests, and roles. |
| Rework required | A guard or review finding requires revision before advancement. |
| Fallback pending | Primary execution failed in a way that may allow fallback, but fallback has not been certified. |
| Gated | The lifecycle is intentionally withheld and must not masquerade as certified. |
| Certified | Required dispatches, receipts, gates, and role-separation checks have passed. |
| Halted | The controller cannot continue without external action or explicit authority. |
| Retro complete | The lifecycle closed and learning has been captured for future checks. |

The framework does not need to expose every internal state to adopters, but the
state machine should be explicit enough that certification and fallback are not
implicit side effects of scattered scripts.

### 5.2 Events

Events are facts that request a transition. Suggested event categories:

| Event category | Examples |
| --- | --- |
| Artifact events | `artifact_created`, `artifact_changed`, `normative_section_changed`, `manifest_changed` |
| Dispatch events | `dispatch_requested`, `dispatch_started`, `receipt_received`, `receipt_promoted` |
| Guard events | `guard_passed`, `guard_failed`, `guard_warning`, `guard_blocked` |
| Provider events | `provider_throttled`, `provider_unavailable`, `provider_harness_blocked` |
| Fallback events | `fallback_declared`, `fallback_executed`, `fallback_rejected` |
| Certification events | `d6_requested`, `d6_gated`, `d6_certified`, `post_certification_change_detected` |
| Closeout events | `merge_authorized`, `post_merge_reconciled`, `retro_recorded` |

The controller should distinguish facts from decisions. For example,
`provider_throttled` is an observed event; `retry_primary` or
`provider_limited_fallback` is a controller decision.

### 5.3 Guards

Guards are mechanical checks that determine whether a transition is allowed.
The existing backlog already names several guards that should become first-class
control-plane rules:

- Dispatch-shape parity guard: dispatch-time validation must match final
  bundle-verification shape rules.
- D.6 grammar guard: verdict word, gate table, manifest path, and gated-state
  semantics must be rule-named and mechanically checked.
- Post-D.6 normative-edit guard: a certified artifact cannot receive normative
  changes without re-review or a scope-down marker.
- Multi-line proximity guard: N named tokens cannot co-occur within a K-line
  window regardless of order, punctuation, delimiters, or line breaks.
- AC-03 implementation-detail guard: acceptance-criteria lines cannot contain
  forbidden implementation-detail tokens such as storage engines, SQL-locking
  details, or private helper names.
- Actual-executor guard: B.3/D.3/D.6 cannot pass strict-P3 when the actual
  executor violates the break-point rule.
- Transient-throttle guard: a 429 or equivalent transient throttle cannot be
  classified as provider-limited fallback without exhausting retry/backoff
  policy.
- Base-staleness guard: a lifecycle handoff should warn when its assumed base
  commit lags the remote base.
- Concurrency-envelope guard: crash-recovery and cleanup claims must match the
  declared single-operator or multi-writer envelope and include executable
  proof where required.

Each guard should produce:

```text
guard_id
status: pass | fail | warn | blocked
rule_name
evidence
affected_transition
recommended_next_state
```

The key design requirement is rule-named failure. A user should not see a vague
promotion failure when the real problem is `d6.missing_gate_table` or
`strict_p3.actual_executor_matches_author`.

### 5.4 Effects

Effects are controlled side effects that happen after a transition is accepted.
Suggested effects:

- Dispatch a review or adjudication.
- Promote a receipt.
- Run a guard suite.
- Mark a lifecycle gated.
- Request re-review against the original artifact.
- Retry a provider after backoff.
- Declare provider-limited fallback.
- Certify D.6.
- Halt with a named reason.
- Record retro learning.

Effects should be narrow, auditable, and idempotent where practical. The
controller should be able to answer: "What effect ran, from which transition,
using which evidence?"

### 5.5 Controller decisions

The controller is the policy layer that interprets events and guard outcomes.
It should own at least these decisions:

| Situation | Controller decision |
| --- | --- |
| Shape invalid at dispatch | Reject dispatch before final bundle verification. |
| Review output malformed | Block promotion with rule-named parser error or documented tolerance path. |
| Artifact changed after D.6 | Move to re-review required unless scope-down marker applies. |
| Provider returns transient 429 | Retry/backoff primary rather than setting provider-limited fallback. |
| True provider unavailability | Enter fallback-pending state with explicit evidence. |
| Fallback executed by unexpected family | Fail strict-P3 break-point guard. |
| Gated D.6 | Mark explicit gated state; do not fake a passing gate table. |
| Parallel sibling dispatches run sequentially | Record batch semantics or suppress advisory when sequential execution is attested. |

The controller should not silently infer certification from the absence of
failures. Certification must be an explicit accepted transition.

## 6. Execution ledger and receipts

The execution ledger is the evidence backbone of the control plane. It should
record what actually happened, not only what was planned.

Recommended ledger concepts:

| Field concept | Purpose |
| --- | --- |
| `loop_id` | Stable identifier for the lifecycle loop run. |
| `transition_id` | Stable identifier for each accepted or rejected transition. |
| `from_state` / `to_state` | State movement requested and accepted. |
| `event` | Observed fact that triggered the transition attempt. |
| `controller_decision` | Chosen action: retry, block, certify, fallback, re-review, halt. |
| `guard_results` | Rule outcomes that allowed or blocked the transition. |
| `declared_family` | Family requested in dispatch intent. |
| `actual_executed_family` | Family that actually executed the slot. |
| `executor_role` | Role used for strict-P3 accounting. |
| `artifact_ref` | Path or manifest reference for the artifact under control. |
| `artifact_hash_before` / `artifact_hash_after` | Evidence for mutation-sensitive transitions. |
| `receipt_ref` | Raw or promoted receipt evidence. |
| `halt_reason` | Required when transition enters a halted or gated state. |

This does not need to be the final wire schema. The RFC should state the
semantic requirements so maintainers can place the fields in the existing
manifest/receipt structure without unnecessary churn.

## 7. Guard registry

V2 should introduce a guard registry so existing and new checks can be invoked
by stable IDs instead of being scattered across scripts and templates.

Suggested guard ID shape:

```text
<domain>.<rule>
```

Examples:

```text
dispatch.gemini_h1_required
dispatch.verdict_word_required
d6.gate_table_required
d6.gated_state_explicit
strict_p3.actual_executor_breakpoint
spec.ac_impl_detail_token
spec.multi_line_proximity
provider.transient_throttle_retry
artifact.post_d6_normative_edit
repo.base_staleness
concurrency.envelope_declared
```

Each registry entry should document:

- Rule name.
- Lifecycle transition guarded.
- Inputs required.
- Pass/fail/warn semantics.
- Error message shape.
- Fixtures or examples.
- Whether the rule blocks certification or only warns.

This registry becomes the bridge between the FSM and existing shell/Python
checks. The implementation can migrate checks gradually while exposing a single
control-plane vocabulary.

## 8. Public interface proposal

The RFC should not hard-code a final schema, but it should propose these public
interface concepts:

```yaml
loop_control:
  loop_id: ...
  state: ...
  controller_policy: ...
  allowed_transitions: ...
  guards: ...
  execution_ledger: ...
  certification: ...
  halt: ...
```

Conceptual field descriptions:

| Concept | Description |
| --- | --- |
| `loop_control` | Optional or versioned control section for V2 lifecycle state. |
| `state` | Current lifecycle state, derived from accepted transitions. |
| `controller_policy` | Retry, fallback, re-review, certification, and halt behavior. |
| `allowed_transitions` | Optional declared transition set for a lifecycle or phase. |
| `guards` | Guard outcomes by stable rule ID. |
| `execution_ledger` | Accepted/rejected transitions and executor evidence. |
| `certification` | Strict-P3 and D.6 certification state. |
| `halt` | Explicit halt/gated reason when progress is blocked. |

Backward compatibility should be explicit. Existing manifest fields should
remain valid. V2 can derive loop-control state from existing fields during a
transition period, then require explicit control-plane receipts for strict
certification later.

## 9. V2 implementation milestones

### V2-M1: FSM vocabulary and manifest model

Document canonical lifecycle states, events, guard semantics, effects, terminal
states, and certification states. Add the minimum manifest vocabulary needed to
represent current state and accepted transitions.

Acceptance criteria:

- The framework docs can explain how a lifecycle moves from preflight to
  certified, gated, halted, or retro-complete.
- Existing strict-P3, fallback, and D.6 concepts are expressible as state
  transitions rather than independent script conventions.
- Existing manifests remain valid during migration.

### V2-M2: Guard registry and first migrated guards

Introduce stable guard IDs and migrate the highest-risk checks behind the guard
registry.

Initial guards:

- Multi-line proximity scanner.
- AC-03 implementation-detail scanner.
- Dispatch-time and bundle-time shape parity.
- D.6 grammar and gated-state guard.
- Post-D.6 normative-edit guard.

Acceptance criteria:

- Each guard emits rule-named pass/fail/warn/blocked output.
- Failing guards identify the affected transition.
- Fixtures cover the known adopter-retro failure modes.

### V2-M3: Execution ledger and actual executor accounting

Fold existing receipt and executor evidence into execution-ledger semantics for
dispatch intent, actual execution, role-accounting, artifact identity, and
transition evidence.

Acceptance criteria:

- Existing `actual_executed_family` receipt support is represented as a
  control-plane ledger concept rather than a one-off receipt field.
- B.3/D.3/D.6 strict-P3 checks continue to fail when the actual executor
  violates the break-point rule.
- Artifact hashes or equivalent evidence can identify post-certification
  normative changes.

### V2-M4: Controller decisions

Implement controller-owned decisions for retry, fallback, re-review, gated D.6,
post-D.6 mutation, and certification.

Acceptance criteria:

- A transient 429 transitions to retry/backoff rather than provider-limited
  fallback.
- True provider unavailability can still enter fallback pending with explicit
  evidence.
- Gated D.6 is represented honestly and cannot masquerade as a passing table.
- Certification is an explicit accepted transition with receipt evidence.

### V2-M5: Observability, replay, and adopter portability

Make lifecycle runs inspectable and portable from adopter checkouts.

Acceptance criteria:

- A lifecycle run can be replayed from state, transition decisions, guard
  outcomes, receipts, and artifact references.
- Adopter-mode verification can run without framework self-test fixture noise.
- Batch semantics are visible enough to avoid false F37 advisory noise for
  sequential sibling dispatches.
- Retro findings can be promoted into new guard registry entries.

## 10. Backlog issue draft

```md
Title: V2: Loop Engineering Control Plane / FSM Runtime

Priority: P1 V2 umbrella. Integrates the v1.10.3 scanner, D.6, post-D.6,
transient-throttle, concurrency, and actual-executor primitives with the V2
run-state/FSM model.

Problem:
`llm-dev-framework` has strong lifecycle primitives, but they are not yet
organized under one explicit executable control model. As a result, critical
workflow decisions can be distributed across templates, scripts, manifests, and
author discipline: dispatch shape can differ from bundle verification, D.6
certification grammar can be unclear, post-D.6 normative edits can bypass
re-review, fallback can diverge from actual execution, and transient throttles
can be misclassified as provider-limited fallback.

Proposal:
Add a V2 Loop Engineering Control Plane built on the FSM thesis. The FSM defines
states, events, guards, effects, and terminal/certification states. The control
plane executes that FSM with guard registry checks, controller decisions,
execution-ledger receipts, retry/fallback policy, concurrency envelope handling,
and replayable transition history.

Acceptance criteria:
- No lifecycle advances through review, fallback, D.6 certification, or
  post-D.6 mutation without a named state transition, guard result, controller
  decision, and receipt.
- Existing strict-P3 and D.6 semantics are represented as explicit state
  transitions.
- Existing scanner and actual-executor primitives are registered or wrapped as
  control-plane guards.
- Transient provider throttle enters retry/backoff, not provider-limited
  fallback.
- A gated D.6 has an explicit gated state and cannot be represented by a fake
  passing gate table.
- Lifecycle runs are replayable from manifest state, guard outcomes, receipts,
  and transition decisions.

Non-goals:
- Do not weaken strict-P3.
- Do not replace human merge authority.
- Do not require adopters to rewrite all existing manifests at once.
- Do not introduce autonomous indefinite agent loops.
```

## 11. Acceptance scenarios

### Scenario A: Post-D.6 normative edit

Given a lifecycle is D.6 certified, when the artifact receives a normative
change, the controller must move the lifecycle out of certified state unless the
change is marked as scope-down/non-normative under an accepted rule. The next
state is re-review required, gated, or halted. Certification cannot remain
implicit.

### Scenario B: Fallback executor mismatch

Given B.3/D.3/D.6 were declared as cross-family fallback, when the execution
ledger records that the orchestrator family actually executed the slot, strict
P3 certification must fail if that executor violates the break-point rule.

### Scenario C: Provider throttle

Given a provider returns a transient 429, when the controller classifies the
event, it must enter retry/backoff before any provider-limited fallback state.
The fallback path requires evidence of true unavailability, not a single
transient throttle.

### Scenario D: AC implementation-detail drift

Given a spec author carries forward a rule that ACs must stay behavioral, when
AC lines contain private helper names, SQL-locking implementation details, or
storage-specific terms, the AC-03 guard must fail before spec promotion.

### Scenario E: Multi-line proximity

Given a gate prohibits a set of named tokens from co-occurring within a K-line
window, when prose lists the tokens in different order, with delimiters, or
across line breaks, the proximity guard must still detect the violation.

### Scenario F: D.6 grammar

Given a D.6 artifact is submitted for certification, when the verdict word, gate
table, or manifest path is malformed, certification must fail with a rule-named
error that identifies the exact missing or malformed field.

### Scenario G: Sequential sibling dispatch

Given sibling dispatches are intentionally run sequentially, when receipts carry
batch or sequential-execution evidence, F37 should not warn as if the lifecycle
has an unattested parallel-dispatch gap.

### Scenario H: Replay

Given a lifecycle is complete, a maintainer should be able to inspect the
manifest, execution ledger, guard outcomes, receipts, and controller decisions
to understand why the lifecycle ended certified, gated, halted, or rework
required.

## 12. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| The control plane becomes a large rewrite. | Define semantic concepts first; migrate existing checks behind guard IDs incrementally. |
| State-machine vocabulary becomes too abstract. | Anchor states and guards to known adopter-retro failures and existing lifecycle phases. |
| Manifest churn burdens adopters. | Support derived state and compatibility mode before requiring explicit V2 fields. |
| Guard registry duplicates existing scripts. | Wrap existing scripts first; only refactor internals where rule-named output requires it. |
| Controller policy hides human judgment. | Keep merge authority, gated states, and adjudication explicit. |
| More gates increase false positives. | Require each blocking guard to include fixtures, scoped inputs, and rule-named diagnostics. |

## 13. Source map

Local evidence:

- `docs/v2/v2-proposal.md`: canonical V2 thesis, durable state layer,
  FSM-adoption readiness, and preserved strict-P3 invariants.
- `docs/v2/trackers/implementation.md`: current V2 slice table, durable-state
  work, execution-handle rule, and open V2 implementation backlog.
- `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md`: V2 run-state
  contract and append-only operational ledger vocabulary.
- `manifest/lifecycle-receipt-inventory.schema.yaml`: receipt schema history,
  including additive `actual_executed_family`, route-resolution binding, and
  coverage-manifest references.
- `docs/logs/2026-06-04_v1-10-3-pr160-remediation.md`: main-repo closure log
  for the PR160 remediation primitives this RFC folds into the V2 controller
  model.
- company-os adopter retro feedback: original external evidence for the
  framework-level control failures and backlog shape.

Public conceptual references:

- Business Insider, ["The rise of 'loop engineering' as the next phase of AI
  prompting"](https://www.businessinsider.com/what-are-loops-ai-engineering-tips-2026-6):
  current public framing of loop engineering as recurring systems that guide
  agents.
- Anthropic, ["Building effective
  agents"](https://www.anthropic.com/engineering/building-effective-agents):
  workflow and agent patterns, including routing, parallelization,
  orchestrator-workers, and evaluator-optimizer loops.
- OpenAI, [Agents SDK docs](https://openai.github.io/openai-agents-python/):
  agent loop, tools, handoffs, guardrails, and tracing as runtime primitives.
- Anthropic Claude Code docs: [subagents](https://docs.anthropic.com/en/docs/claude-code/sub-agents)
  and [hooks](https://docs.anthropic.com/en/docs/claude-code/hooks) as practical
  examples of scoped agent roles and lifecycle intervention points.
- [ReAct](https://arxiv.org/abs/2210.03629),
  [Reflexion](https://arxiv.org/abs/2303.11366), and
  [Self-Refine](https://arxiv.org/abs/2303.17651): earlier research lineage for
  reason-act-observe loops, feedback-driven learning, and iterative refinement.

## 14. Final recommendation

Register a V2 umbrella backlog item for the Loop Engineering Control Plane /
FSM Runtime. Treat the existing FSM thesis as the deterministic kernel and use
this proposal to define the runtime obligations around it: guard registry,
controller decisions, execution ledger, strict-P3 executor accounting,
concurrency envelope, D.6 certification semantics, and replayable lifecycle
evidence.

This is the right level of abstraction for V2 because it consolidates existing
backlog items without diluting them. The former P0 scanner and actual-executor
asks are now strong primitives in the main repo; the control-plane proposal
explains why those primitives belong together and how future lifecycle controls
should be designed.
