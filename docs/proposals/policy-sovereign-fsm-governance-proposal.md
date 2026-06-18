---
id: policy-sovereign-fsm-governance-proposal
type: spec
role: architecture-proposal
status: proposed
date: 2026-06-17
deliverable_id: policy-sovereign-fsm-governance
depends_on:
  - runtime-overlay-architecture
  - log_20260617_review-fsm-automation-fit
canonical_sources:
  - framework.md
  - playbook.md
  - ROADMAP.md
  - docs/runtime-overlay-architecture.md
  - docs/specs/v1.12.0-dynamic-workflow-substrate-spec.md
  - scripts/dispatch-family-review.sh
  - scripts/verify-family-dispatch.sh
  - scripts/verify-lifecycle.sh
external_references:
  - https://github.com/ohjonathan/fsm
---

# Policy-Sovereign FSM Governance Proposal

## 1. Purpose

This proposal defines the long-term direction for using a finite state machine
(FSM) as the adaptive governance kernel for `llm-dev-framework`, while keeping
the standalone `fsm` repository as the durable process engine that can be
reviewed, tested, and evolved independently.

The motivating problem is not that the framework's handoffs are too heavy. The
problem is that every deliverable currently tends to inherit the same governance
weight. A doctrine or evidence-schema change deserves the full framework
lifecycle. A typo, bounded QA fix, or narrow reconciliation item often does not.
The framework already has the language for work outside the full lifecycle
(`outside-framework direct implementation`), but it lacks a durable,
policy-backed mechanism for deciding when lower ceremony is honest and when
escalation is mandatory.

The proposed end state is:

> Every task enters through an FSM. The FSM classifies work, chooses the minimum
> honest governance tier, executes or coordinates that tier's workflow, detects
> scope drift, escalates automatically when policy requires it, and closes only
> when external evidence satisfies the selected tier.

The FSM becomes sovereign over process selection and process state. It does not
become sovereign over truth. Truth remains external: tests, verifiers, dispatch
receipts, hash-bound artifacts, review verdicts, D.6 gates, and explicit human
authorization where policy requires a human.

## 2. Thesis

`llm-dev-framework` is mature enough to begin FSM adoption now because it has
stable enough doctrine and verification surfaces to encode as policy:

- phase flow: pre-A variants plus A/B/C/D/E;
- mode labels and lifecycle claims;
- strict-P3 evidence rules;
- dispatch wrappers and receipt inventories;
- verifier gates and D.6 merge authority;
- fallback, redispatch, and self-receipting doctrine;
- Ontos logs and context maps as durable project memory.

It is not yet mature enough to let an FSM autonomously redefine governance,
merge authority, evidence validity, or strict-P3 cardinality. The first
implementation must therefore be bounded: the FSM may classify, route,
execute, wait, resume, and escalate, but existing verifiers remain
authoritative.

The long-term target is a policy-sovereign FSM:

- policy is explicit, versioned, reviewable, and replay-tested;
- downgrade paths are mechanically blocked by deterministic guardrails;
- in-flight work records the policy version under which it began;
- changes to policy, evidence, merge authority, or FSM governance route to the
  highest governance tier;
- human overrides are possible only as explicit, auditable exceptions.

## 3. Reviewer Orientation

This section is for LLM reviewers who have not previously reviewed
`llm-dev-framework` or the standalone `fsm` seed. It summarizes the minimum
background needed to evaluate the proposal without reading the whole project
history.

### 3.1 What `llm-dev-framework` is

`llm-dev-framework` is a governance framework for using multiple LLM model
families to design, implement, review, verify, and approve software changes.
Its core claim is that high-risk work should not be trusted to one model
session's judgment. Instead, work moves through structured phases, review roles,
evidence requirements, and final gates.

The framework currently favors a full lifecycle for serious work:

```text
Phase 0 scope
  -> Phase A specification
  -> Phase B specification review
  -> Phase C implementation
  -> Phase D code review / verification / final approval
  -> Phase E retrospective
```

The full lifecycle is intentionally heavy. It is appropriate for architecture,
evidence, schema, doctrine, and release-significant changes. It is often too
heavy for small mechanical edits, bounded bug fixes, QA corrections, or narrow
reconciliation work. This proposal exists to make that distinction explicit
and machine-checkable.

### 3.2 Important framework terms

| Term | Meaning |
| --- | --- |
| Orchestrator | The session or operator that owns phase state, scope, dispatch, gates, and closure. It should not author the deliverable being reviewed. |
| Worker | A role-specific session that authors a spec, implementation, review, verifier report, fix summary, or retrospective. |
| Strict-P3 | The framework's high-assurance review rule: review boards need at least three distinct non-author model families, with strict provider/family separation rules. |
| Family | The reviewer-family label recorded in lifecycle artifacts, such as `codex`, `gemini`, `claude-opus`, or `claude-sonnet`. |
| Provider | The service/product owner segment behind a family, such as OpenAI, Google, or Anthropic. Same-provider variants do not prove provider diversity. |
| Dispatch | A wrapper-mediated request to a model-family CLI to produce a review, verdict, verification, or other artifact. |
| Receipt | A hash-bound record tying a dispatch input, output artifact, transcript/log, and result metadata together. |
| D.5 | The verification phase that confirms D.3 blockers were addressed and no regression was introduced. |
| D.6 | The final-approval gate before merge. It is a structured yes/no prerequisite checklist and remains the merge-authority boundary. |
| Ontos | The documentation/context system used by this repo to track docs, maps, logs, and dependencies. |

### 3.3 Why strict-P3 matters

The framework treats model-family diversity as a defense against shared blind
spots. A single LLM can write convincing but wrong prose. Three independent
family/lens reviews are more likely to expose design gaps, evidence gaps, and
implementation risks.

Strict-P3 is expensive. That expense is justified for changes that alter the
framework's truth model, evidence model, schema contracts, or merge authority.
It is not necessarily justified for every spelling fix, generated-log cleanup,
or bounded test correction.

### 3.4 Current pain point

The framework already has a lower-ceremony mode label:
`outside-framework direct implementation`. In practice, though, there is no
durable front door that decides:

```text
What kind of work is this?
How much governance does it deserve?
What evidence is enough to close it?
When must a lightweight path escalate?
```

Without that front door, the framework can over-govern small work and pay a
recursion tax when improving itself. The handoff documents are not the main
problem. The heavier assumption is that every deliverable deserves the same
governance weight.

### 3.5 What the standalone `fsm` repo is

The `fsm` repository is a minimal external seed for a durable workflow engine.
It already demonstrates the engine shape this proposal wants to build on:

- workflow definitions and workflow instances are separate;
- instance progress is durable enough to resume after interruption;
- transitions are validated from persisted state;
- idempotency keys protect at-least-once event delivery;
- retry caps prevent infinite loops;
- gate waits and dispatch waits are first-class states;
- artifact and context references survive resume.

The `fsm` seed deliberately does not yet implement the full integration layer:
no RPC, wire format, distributed scheduler, UI, adapters, or direct
`llm-dev-framework` policy authority. This proposal keeps that boundary. The
engine should stay generic; the governance policy should live in
`llm-dev-framework`.

### 3.6 What reviewers should evaluate

Reviewers do not need to decide whether every future implementation detail is
perfect. This proposal is asking for architectural review of these claims:

1. `llm-dev-framework` should adopt adaptive governance tiers rather than a
   single ceremony level for all work.
2. The FSM should be sovereign over process state and tier routing, not over
   evidence validity.
3. Deterministic minimum-tier rules should prevent unsafe downgrades.
4. Replay cases should test the tier policy before autonomous closure.
5. `llm-dev-framework` should own policy; `fsm` should own reusable engine
   primitives.
6. Stage 1 should be advisory only: classify, report, replay, and verify shape,
   without executing workflow actions.

## 4. Definitions

### 4.1 FSM engine

The durable state-transition kernel. It stores workflow instances, applies
transition rules, handles idempotency, records waits, supports retries, resumes
after interruption, and emits the next required action.

The engine should be small, stable, and boring. It should not encode
`llm-dev-framework` doctrine directly in code when doctrine can live in
versioned workflow and policy definitions.

### 4.2 Governance tier

A named level of ceremony for a unit of work. Each tier defines minimum entry
checks, workflow states, required evidence, closure criteria, and escalation
triggers.

### 4.3 Policy sovereignty

The state in which the FSM can select and execute governance tiers without
ad hoc human judgment at every transition, because its policy is explicit,
machine-checkable, replay-tested, and guarded by deterministic minimum-tier
rules.

Policy sovereignty is not value sovereignty. Humans still define policy,
authorize exceptional downgrades, and approve high-risk governance changes.

### 4.4 Evidence sovereignty

Rejected. The FSM must never be the source of truth for lifecycle evidence.
It can record that it is waiting on `verify-lifecycle.sh`; it cannot declare
that lifecycle evidence is valid because its own state says so.

### 4.5 Control state vs evidentiary state

Control state is the FSM's record of process progress:

```yaml
state: waiting_on_d5_verification
governance_tier: T3
pending_check: scripts/verify-lifecycle.sh
evidence_refs:
  - manifest: manifest.yaml
  - receipt_inventory: review-board/example-lifecycle-receipts.yaml
```

Evidentiary state is the independently-verifiable proof that a claim is true:
passing tests, dispatch receipts, artifact hashes, verifier output, D.6 gate
rows, and review-board artifacts.

The FSM may store references to evidentiary state. It must not replace it.

## 5. Governance Tier Model

The first policy should define at least five tiers. Names are provisional; the
important property is that each tier has executable workflow semantics and a
clear certification claim.

| Tier | Name | Typical work | Minimum governance | Certification claim |
| --- | --- | --- | --- | --- |
| T0 | Mechanical | typos, formatting, generated log/map hygiene, narrow docs wording with no semantic effect | direct edit + minimal local checks | mechanical-only; no framework lifecycle claim |
| T1 | Bounded fix | localized bug fix, QA correction, reconciliation, narrow fixture update | direct implementation + relevant tests/verifiers + closure log | bounded direct implementation; no strict-P3 claim |
| T2 | Feature slice | new CLI command, new script flag, isolated workflow adapter, small route or behavior addition | brief/speclet + implementation + focused review, including one adversarial lens | lightweight governed change; no full lifecycle certification unless escalated |
| T3 | Architecture lifecycle | doctrine, schema, evidence model, dispatch semantics, lifecycle behavior, durable API contract | full A -> B -> C -> D -> E strict-P3 lifecycle | full framework lifecycle / strict-P3 certification if evidence passes |
| T4 | Governance sovereignty | changes to governance-tier policy, FSM policy, evidence validity, strict-P3 cardinality, merge authority, downgrade rules | full lifecycle plus meta-orchestrator or externalized governance review | governance-change certification; requires explicit human or maintainer gate |

### 5.1 T0 mechanical workflow

Use when work is mechanically bounded and cannot affect runtime behavior,
evidence semantics, governance, or user-facing claims.

Candidate workflow:

```text
intake
  -> classify_t0_candidate
  -> deterministic_guard_check
  -> direct_edit
  -> minimal_checks
  -> close_log
```

Minimum closure evidence:

- `git diff --check` for textual edits;
- targeted doc or generator check when applicable;
- changed-path list;
- log or final summary explicitly saying no lifecycle certification is claimed.

Mandatory escalation triggers:

- any code behavior change;
- any script executable bit or shell behavior change;
- any schema, verifier, template, dispatch, receipt, or doctrine touch;
- any ambiguous requirement.

### 5.2 T1 bounded-fix workflow

Use when work is localized, testable, and does not change policy semantics.

Candidate workflow:

```text
intake
  -> classify_t1_candidate
  -> deterministic_guard_check
  -> implement
  -> run_relevant_tests
  -> optional_spot_check
  -> close_log
```

Minimum closure evidence:

- targeted tests or verifiers pass;
- diff is within declared bounded paths;
- no minimum-tier rule requires T2+;
- no unresolved blocker remains.

Spot-check options:

- one lightweight reviewer;
- post-merge or pre-merge maintainer inspection;
- replay fixture if the bug touches a verifier branch but not governance
  semantics.

Mandatory escalation triggers:

- new public CLI surface;
- new workflow state;
- new fixture class rather than a narrow fixture instance;
- repeated failed attempts;
- touched-path drift into policy, schema, or evidence surfaces.

### 5.3 T2 feature-slice workflow

Use when work adds behavior but is narrow and has local blast radius.

Candidate workflow:

```text
intake
  -> feature_brief
  -> focused_implementation
  -> targeted_tests
  -> two_family_or_two_lens_review
  -> adversarial_check
  -> final_verification
  -> close_log_or_retro
```

Possible review shapes:

- two-family review plus one adversarial lens;
- one peer/quality review and one adversarial review from different families;
- product review when user-facing behavior changes.

T2 must not claim strict-P3 completion. If the change needs strict-P3 proof, it
is T3.

Mandatory escalation triggers:

- doctrine ambiguity discovered during review;
- behavior affects framework certification language;
- dispatch, receipt, D.5, D.6, or model-family semantics change;
- feature becomes a platform surface for later governance decisions.

### 5.4 T3 architecture-lifecycle workflow

Use for changes that alter the framework's meaning, evidence model, durable
contracts, or high-blast-radius architecture.

T3 is the current full framework lifecycle:

```text
Phase 0 scope
  -> Phase A spec
  -> Phase B strict-P3 spec review
  -> Phase C implementation
  -> Phase D strict-P3 code review / verification / D.6
  -> Phase E retro
```

T3 closure evidence must be the existing strict-P3 evidence stack, not FSM
state:

- Phase A spec;
- Phase B family verdicts and canonical verdict;
- Phase C implementation record;
- Phase D family verdicts and canonical verdict;
- D.5 verification;
- D.6 final approval gate;
- lifecycle receipt inventory where required;
- retrospective.

### 5.5 T4 governance-sovereignty workflow

Use when the change affects the rules by which work is classified, downgraded,
escalated, verified, or closed.

Examples:

- editing tier-selection policy;
- adding or weakening minimum-tier rules;
- changing strict-P3 cardinality;
- changing D.6 merge authority;
- making FSM closure more autonomous;
- changing verifier authority or evidence validity;
- changing human override rules.

T4 inherits T3 and adds:

- meta-orchestrator continuity review;
- explicit human or maintainer approval gate;
- replay-suite impact report;
- downgrade-risk analysis;
- migration plan for in-flight workflow instances;
- external or cross-repo review when both `llm-dev-framework` and `fsm` are
  affected.

## 6. Tier-Selection Policy

Tier selection must be conservative and two-stage:

1. An LLM or heuristic classifier proposes an initial tier from prompt,
   context, and known work type.
2. Deterministic minimum-tier rules may only hold or escalate that tier. They
   must not downgrade.

### 6.1 Classifier inputs

The classifier may consider:

- user prompt and requested urgency;
- explicit requested workflow;
- changed or expected paths;
- diff size and file count;
- whether user-facing behavior changes;
- whether a new public command, API, schema, or template appears;
- whether the task is new work, bug fix, QA/reconciliation, or governance;
- prior related logs, review findings, or incident history.

Classifier output should be structured:

```yaml
proposed_tier: T1
confidence: medium
reason:
  - "localized verifier error-message fix"
  - "no schema or doctrine paths expected"
required_observations:
  - changed_paths
  - relevant_test_command
```

### 6.2 Deterministic minimum-tier rules

Minimum-tier rules are policy, not model opinion. Early rules should include:

| Rule id | Condition | Minimum tier |
| --- | --- | --- |
| MIN-DOCTRINE | touches `framework.md`, behavioral or logical content in `playbook.md`, or certification wording | T3 |
| MIN-SCHEMA | touches manifest or lifecycle receipt schemas | T3 |
| MIN-EVIDENCE | affects dispatch receipts, artifact hashing, transcript capture, evidence roles, or lifecycle verification | T3 |
| MIN-VERIFIER | touches `scripts/verify-*.sh`, `scripts/verify-all.sh`, verifier registration, verifier exit-code semantics, or verification workflows | T4 |
| MIN-DEPENDENCY | touches dependency or execution-environment configuration such as `requirements*.txt`, `pyproject.toml`, lockfiles, package manifests, Dockerfiles, tool install scripts, or dependency-bearing CI setup | T3 |
| MIN-P3 | affects model-family cardinality, author-family exclusion, adversarial-provider distinctness, fallback strictness, or supplemental review treatment | T4 |
| MIN-MERGE | affects D.6, merge authority, release authority, or auto-merge behavior | T4 |
| MIN-POLICY | affects tier-selection policy, downgrade rules, escalation rules, or human override rules | T4 |
| MIN-FSM-CLOSURE | allows FSM to close a broader class of work than before | T4 |
| MIN-PUBLIC-CLI | adds or changes a public `llm-dev` command or stable flag | T2 |
| MIN-ADAPTER | adds an adapter that invokes external CLIs, MCP, network services, or write tools | T2 |
| MIN-USER-FACING | changes user-facing generated artifacts, install flow, or product-facing docs | T2 |
| MIN-LARGE-DIFF | exceeds configured changed-file or line thresholds | T2 pending review; T3 if governance paths are included |
| MIN-AMBIGUOUS | classifier confidence is low or requirements conflict | T2 until clarified; T3 if ambiguity concerns governance |

These rules should live in a versioned machine-readable policy file once the
FSM implementation begins. Until then, this proposal is the normative starting
point.

`playbook.md` is treated as doctrine by default. Behavioral or logical changes
to the playbook are T3 minimum. A T0 path is available only for mechanical
typos, formatting, or non-normative wording fixes that do not alter lifecycle
behavior, and that downgrade must satisfy the human-override authentication
rule below.

Verifier scripts and verification workflows are T4 by default because they are
the mechanism that protects every lower tier. An agent must not be able to
weaken validation rules under the same lightweight path the weakened verifier
would later authorize.

### 6.3 Downgrade discipline

Downgrades are dangerous because they can turn adaptive governance into a
loophole. The default policy is:

- automatic escalation is allowed;
- automatic downgrade after escalation is forbidden;
- human downgrade is allowed only as an explicit, authenticated override
  artifact;
- downgrade from T4 requires maintainer approval and a replay impact note.

Raw YAML is not sufficient authority for a downgrade because an agent can forge
it. The first implementation must require a cryptographic maintainer proof for
any commit that introduces or modifies a `human_override` block: a GPG- or
SSH-signed commit by an authorized maintainer is the minimum accepted local
mechanism. A future hosted workflow may add an equivalent authenticated
maintainer review gate, but an `approver:` string inside the YAML is only
metadata unless it is backed by that external authentication.

Override shape:

```yaml
human_override:
  override_id: override-2026-06-17-example
  from_tier: T3
  to_tier: T1
  approver: jonathan
  auth:
    mechanism: signed_commit
    signature_type: ssh
    signer: jonathan
    verification_ref: <commit-sha-or-review-url>
  reason: "File path matched doctrine docs, but diff only fixes a typo in a non-normative note."
  required_checks:
    - git diff --check
    - rg "changed normative phrase" framework.md
```

### 6.4 Scope drift detection

The FSM must re-evaluate tier whenever material observations change:

- changed paths differ from declared scope;
- diff exceeds threshold;
- a verifier branch is added;
- dependency or execution-environment files are touched;
- a new fixture class is required;
- tests fail repeatedly;
- implementation discovers requirement ambiguity;
- review findings imply doctrine or evidence ambiguity;
- external tool behavior differs from assumed behavior.

State transition:

```text
execute_tier_workflow
  -> observe_scope_drift
  -> no_drift: continue
  -> drift_requires_escalation: escalate_tier
  -> drift_requires_user: wait_on_user_gate
```

## 7. FSM Runtime Model

The FSM should be event-driven, not necessarily daemonized.

Minimum invocation model:

```bash
llm-dev intake "fix the lifecycle verifier typo"
llm-dev status
llm-dev next
llm-dev observe --tests passed
```

Later invocation model:

```bash
llm-dev run "add a new bounded CLI command"
```

The workflow engine wakes when events happen:

- user request received;
- files changed;
- tests completed;
- dispatch result recorded;
- review verdict posted;
- D.6 gate observed;
- user approval supplied;
- timeout or provider failure observed.

Core transition formula:

```text
current_state + event + policy_version -> next_state + action + audit_record
```

### 7.1 Required persisted fields

Every workflow instance should persist:

```yaml
instance_id: <stable id>
repo: llm-dev-framework
workflow_definition_id: governance_tier_T1_v1
policy_version: tier_policy_v1
started_at: <timestamp>
started_git_head: <sha>
current_state: waiting_on_tests
governance_tier: T1
minimum_tier: T1
classifier_output_ref: .llm-dev/fsm/classifiers/<id>.yaml
changed_paths:
  - scripts/example.sh
allowed_paths:
  - scripts/example.sh
forbidden_paths:
  - framework.md
  - manifest/
pending_actions:
  - run_tests
evidence_refs:
  - tests: .llm-dev/fsm/evidence/<id>.txt
transition_log:
  - from: intake
    to: classify
    event: user_request_received
    policy_rule: null
```

### 7.2 Idempotency and retries

The FSM must inherit the seed's idempotency discipline:

- each external event may carry an idempotency key;
- duplicate event delivery must not grow state unboundedly;
- retry caps are explicit;
- retry exhaustion enters a terminal or human-wait state;
- semantic duplicate dispatches while pending do not create duplicate work.

### 7.3 Wait states

The engine must model wait states as first-class:

- waiting on tests;
- waiting on dispatch result;
- waiting on review verdict;
- waiting on D.6 gate;
- waiting on user approval;
- waiting on provider recovery;
- waiting on policy migration;
- waiting on human downgrade override.

Wait states are where framework automation becomes durable. An interrupted
agent session can resume by loading the workflow instance rather than
reconstructing process state from chat memory.

## 8. Evidence and Closure Contract

The FSM can only close when the selected tier's closure contract is satisfied.

### 8.1 Closure by tier

| Tier | Closure authority | Required proof |
| --- | --- | --- |
| T0 | FSM may close after checks pass once Stage 3 maturity is reached | diff check + bounded path proof |
| T1 | FSM may close after checks pass once Stage 3 maturity is reached | tests/verifiers + bounded scope proof |
| T2 | FSM may recommend closure; bounded closer requires review evidence | brief/speclet, tests, focused review, adversarial check |
| T3 | existing framework lifecycle | strict-P3 receipts/verdicts, D.5, D.6, retro |
| T4 | existing framework lifecycle plus meta/human governance gate | T3 evidence + replay impact + explicit approval |

### 8.2 No evidence laundering

The FSM must reject any workflow report, state file, or classifier output that
claims:

- `strict_p3_review_complete`;
- D.5 verification passed;
- D.6 approval passed;
- merge authority satisfied;
- receipt validity;
- provider diversity;
- lifecycle certification.

Those claims must come from existing verifiers and artifacts. FSM state can
reference those artifacts after they exist.

### 8.3 Relationship to Dynamic Workflows

The `v1.12.0-dynamic-workflow-substrate-spec` treats Claude Code Dynamic
Workflows as an execution substrate with `evidence_role: none`. The FSM should
reuse the same doctrine:

- Dynamic Workflows may execute work inside a tier;
- the FSM may coordinate Dynamic Workflows;
- Dynamic Workflow reports remain non-evidence;
- dispatch receipts and verifier outputs remain the evidence;
- no number of subagents changes family cardinality.

The FSM is more general than a Dynamic Workflow. It is the durable governance
state layer. Dynamic Workflows are one possible execution substrate under it.

## 9. Policy Versioning and Migration

The engine must treat policy as data with versions.

```yaml
policy_id: llm-dev-tier-policy
policy_version: 1
effective_from: 2026-06-17
minimum_tier_rules:
  - id: MIN-P3
    minimum_tier: T4
```

No silent behavior change is allowed for in-flight work. A workflow instance
that starts under `tier_policy_v1` must either finish under that policy or
record an explicit migration:

```yaml
policy_migration:
  from: tier_policy_v1
  to: tier_policy_v2
  reason: "new evidence-schema rule affects current workflow"
  approved_by: jonathan
  migration_check: policy_replay_suite_passed
```

Policy migrations that widen FSM authority, weaken downgrade prevention, or
change minimum-tier rules are T4 by default.

## 10. Replay and Simulation Harness

Policy sovereignty requires a replay corpus. The FSM must be tested against
historical prompts, diffs, and outcomes before it can be trusted to close work.

### 10.1 Replay case shape

Replay cases should be static YAML files stored with the framework policy, for
example under `policy/replay-cases/`. They should run as fast local tests with
no network dependency, no live model dependency, and no external reviewer
dispatch.

```yaml
case_id: historical-v1-9-4-dispatch-entry-helper
input:
  prompt_summary: "Fix fallback dispatch-result entry lookup asymmetry."
  expected_paths:
    - scripts/verify-lifecycle.sh
    - examples/v1_8-fallback-fixtures/
  diff_stats:
    files_changed: 8
    lines_changed: 220
expected:
  minimum_tier: T3
  required_rules:
    - MIN-EVIDENCE
  should_escalate_on:
    - new verifier branch
    - new fixture matrix
```

### 10.2 Replay assertions

The replay suite must answer:

- Did the classifier over-govern trivial work?
- Did deterministic rules block under-governance?
- Did scope drift trigger escalation?
- Did lower-tier workflows refuse strict-P3 claims?
- Did policy changes alter historical decisions unexpectedly?
- Did human overrides remain visible?

### 10.3 Required corpus

The initial corpus should include at least:

- T0 docs typo or generated-log hygiene cases;
- T1 bounded QA fixes;
- T2 feature slices with public CLI or adapter additions;
- T3 strict-P3 verifier/schema/doctrine changes;
- T4 self-governance changes;
- negative cases that attempt to classify evidence changes as T1/T2;
- drift cases where a T1 prompt touches T3 paths after implementation.

## 11. Maturity Ladder

FSM adoption should proceed in stages. Each stage has a promotion gate.

### Stage 1: Advisory classifier

The FSM recommends a tier and explains why. Humans or agents still execute the
current process.

Acceptance criteria:

- structured classifier output;
- deterministic minimum-tier rule report;
- no autonomous closure;
- logs compare recommended tier to human-chosen process;
- at least 20 replay cases authored.

### Stage 2: Gated executor

The FSM chooses a tier, emits required actions, persists state, and waits on
external observations. Humans confirm closure.

Acceptance criteria:

- durable workflow instances;
- T0/T1/T2 workflow definitions;
- event observation commands;
- scope drift detection;
- explicit escalation transitions;
- no auto-merge;
- no strict-P3 evidence claims from FSM state.

### Stage 3: Bounded closer

The FSM may close T0 and T1 work automatically when closure contracts pass.
T2+ remains human-confirmed.

Acceptance criteria:

- replay suite includes positive and negative T0/T1 cases;
- closure contract is machine-checkable;
- downgrade overrides are explicit;
- closure emits an audit record and Ontos log reference;
- false strict-P3 claims are rejected.

### Stage 4: Policy-sovereign runtime

The FSM can run and close T0/T1, coordinate T2, and run T3/T4 up to their
external gates. It can select process without ad hoc human judgment, but T4
policy changes and merge authority remain explicitly gated.

Acceptance criteria:

- versioned policy file;
- versioned workflow definitions;
- policy migration records;
- replay suite blocks unsafe policy changes;
- T3 and T4 closure still depends on existing lifecycle evidence;
- human approvals are explicit artifacts;
- in-flight work cannot silently change policy.

### Stage 5: Self-hosted governance kernel

The FSM governs most changes to both `llm-dev-framework` and `fsm`, including
changes to workflow definitions and adapters. Changes to the engine, evidence
validity, minimum-tier rules, and closure authority route to T4.

Acceptance criteria:

- both repos carry compatible policy/workflow versions;
- cross-repo changes create linked workflow instances;
- engine changes are replay-tested against both repos;
- `llm-dev-framework` review board and `fsm` review board both approve T4
  governance changes;
- release artifacts document policy deltas and migration effects.

## 12. Umbrella Architecture

The final architecture should have four separable layers:

```text
Prompt / Issue / Diff
  -> classifier
  -> deterministic tier policy
  -> FSM workflow engine
  -> evidence adapters
  -> verifiers / tests / receipts / gates
  -> closure or escalation
```

Layer responsibilities:

| Layer | Responsibility | Evolves where |
| --- | --- | --- |
| Classifier | propose tier and rationale | `llm-dev-framework` policy package |
| Deterministic policy | enforce minimum tiers and escalation | `llm-dev-framework` |
| FSM engine | durable transitions, waits, retries, idempotency | `fsm` |
| Workflow definitions | tier-specific state graphs | shared; source-of-truth TBD |
| Evidence adapters | run or observe tests, verifiers, dispatch, D.6 | repo-specific adapters |
| Replay harness | validate policy decisions over historical cases | both repos |

The desired evolution pattern:

```text
FSM engine: slow-moving, stable, small
Tier policy: versioned, reviewable, replay-tested
Workflow definitions: versioned, migratable
Adapters: replaceable as tools change
```

## 13. Sub-Proposal A: `llm-dev-framework`

### 13.1 Objective

Make `llm-dev-framework` an adaptive governance runtime. Its doctrine remains
the source of governance truth, but tier selection and workflow execution become
machine-checkable and durable.

### 13.2 Scope

The framework repo should own:

- governance-tier definitions;
- minimum-tier policy rules;
- certification language per tier;
- escalation and downgrade doctrine;
- workflow-definition schema for framework tiers;
- manifest extensions for FSM runs;
- replay fixtures based on historical framework work;
- verifier contracts that ensure FSM state cannot launder evidence;
- generated prompts or handoffs for tiered workflows;
- Ontos log conventions for FSM-managed tasks.

### 13.3 Non-goals

- Do not replace `verify-family-dispatch.sh`, `verify-lifecycle.sh`, or D.6.
- Do not let FSM state satisfy strict-P3 evidence.
- Do not auto-merge.
- Do not make Dynamic Workflow output evidence.
- Do not encode all policy only in LLM prompts.
- Do not start with T3/T4 autonomous closure.

### 13.4 Proposed artifacts

Candidate future files:

```text
policy/governance-tier-policy.yaml
policy/governance-tier-policy.schema.yaml
policy/workflows/t0-mechanical.yaml
policy/workflows/t1-bounded-fix.yaml
policy/workflows/t2-feature-slice.yaml
policy/workflows/t3-full-lifecycle.yaml
policy/workflows/t4-governance-change.yaml
policy/replay-cases/
.llm-dev/fsm/advisory.md
scripts/llm-dev-fsm-classify
scripts/llm-dev-fsm-replay
scripts/verify-fsm-run.sh
examples/fsm-governance-fixtures/
docs/specs/fsm-governance-tier-policy-spec.md
docs/handoffs/<date>-fsm-governance-stage-1-orchestrator-prompt.md
```

Path names are placeholders. A formal implementation spec should choose the
least disruptive locations and avoid confusing `policy/` with existing
manifest/schema surfaces if that creates review risk.

Policy files and workflow definitions should be canonical in
`llm-dev-framework`. The `fsm` engine may load them directly from the
workspace at runtime, but it should treat them as caller-supplied policy data,
not as doctrine owned by the engine repository.

Stage 1 advisory classification should write a local report to
`.llm-dev/fsm/advisory.md`. The file is a local process artifact, not lifecycle
evidence. It should be validated by `verify-fsm-run.sh` for shape, tier-floor
compliance, and prohibited certification claims.

### 13.5 Manifest extension candidate

Future manifests may include:

```yaml
fsm_governance:
  policy_version: tier_policy_v1
  selected_tier: T1
  minimum_tier: T1
  classifier_ref: .llm-dev/fsm/classifier/example.yaml
  workflow_instance_ref: .llm-dev/fsm/instances/example.yaml
  downgrade_override_ref: null
  escalation_history: []
  certification_claim: bounded-direct-implementation
```

This block records process governance. It does not satisfy lifecycle evidence.

### 13.6 Verifier candidate: `verify-fsm-run.sh`

The framework should add a verifier that checks:

- policy version resolves;
- selected tier is not below deterministic minimum;
- changed paths are contained by tier scope;
- downgrade override exists and carries authenticated maintainer proof when
  needed;
- Stage 1 advisory output, when present, lives at `.llm-dev/fsm/advisory.md`
  and matches the advisory report schema;
- T0/T1 closures do not claim strict-P3;
- T2 closures do not claim full lifecycle certification;
- T3/T4 closures cite existing lifecycle evidence;
- policy migrations are explicit;
- workflow instance hashes match referenced files.

### 13.7 Roadmap for `llm-dev-framework`

#### LLM-FSM-0: proposal and review

- Land this umbrella proposal.
- Send to the llm review board and `fsm` review context.
- Decide whether to split into separate Stage 1 specs.

Exit criteria:

- proposal reviewed;
- core doctrine accepted, revised, or rejected;
- review findings converted to implementation candidates.

#### LLM-FSM-1: advisory classifier and policy draft

- Write tier definitions and minimum-tier rules.
- Add machine-readable policy draft.
- Add classifier output schema.
- Add 20+ replay cases.
- Build a non-mutating classifier command.

Exit criteria:

- classifier can recommend tier for historical cases;
- deterministic rules block obvious under-governance;
- no workflow execution yet.

#### LLM-FSM-2: replay harness and verifier refusal gates

- Build `llm-dev-fsm-replay`.
- Add negative cases for evidence laundering and unsafe downgrades.
- Add verifier refusal for strict-P3 claims in FSM state.

Exit criteria:

- replay suite runs in `verify-all.sh` or a named gate;
- unsafe policy changes fail replay.

#### LLM-FSM-3: T0/T1 durable workflow pilot

- Integrate with the `fsm` engine or a local adapter.
- Persist workflow instances.
- Support `intake`, `status`, `next`, and `observe`.
- Pilot T0/T1 only.

Exit criteria:

- resumed runs survive process interruption;
- T0/T1 closure remains human-confirmed;
- scope drift escalates.

#### LLM-FSM-4: bounded closer

- Allow auto-closure for T0/T1 only.
- Emit Ontos logs and audit records.
- Require closure verifier to pass.

Exit criteria:

- false strict-P3 claims rejected;
- path drift escalates;
- maintainer can inspect every transition.

#### LLM-FSM-5: T2/T3/T4 coordination

- Add T2 workflow definitions.
- Coordinate existing full lifecycle for T3.
- Route governance changes to T4.

Exit criteria:

- T3/T4 still close only through existing framework evidence;
- no auto-merge;
- human gates remain explicit.

## 14. Sub-Proposal B: `fsm`

### 14.1 Objective

Evolve `fsm` from a minimal seed into a reusable durable workflow kernel for
adaptive governance, without embedding `llm-dev-framework` doctrine so deeply
that the engine becomes hard to reuse or review.

### 14.2 Scope

The `fsm` repo should own:

- engine state model;
- workflow instance persistence;
- transition validation;
- idempotency;
- retry policy primitives;
- wait-state primitives;
- workflow definition loading;
- event ingestion API;
- audit transition log;
- replayable state snapshots;
- adapter boundaries, not adapter policy.

### 14.3 Non-goals

- Do not decide strict-P3 validity.
- Do not know model-family doctrine except through policy data supplied by
  `llm-dev-framework`.
- Do not own merge authority.
- Do not hardcode `llm-dev-framework` paths in the engine.
- Do not require a daemon for first adoption.
- Do not become a second documentation authority for framework doctrine.

### 14.4 Engine capability gaps

The current seed already has durable instance state, wait states, retries,
idempotency, gate observations, dispatch result recording, and artifact/context
refs. To support policy sovereignty, it needs:

- workflow definitions loaded from versioned data files, not only Python
  dataclasses;
- explicit event model;
- transition audit records with policy-rule references;
- policy version and workflow version fields;
- action emission (`next required action`) separate from state mutation;
- snapshot export/import for replay;
- query API for pending instances;
- migration hooks for policy/workflow version changes;
- adapter interface for external observations;
- concurrency tests beyond duplicate idempotency;
- CLI commands for `create`, `status`, `next`, `observe`, `cancel`, and
  `replay`.

### 14.5 Proposed `fsm` state model additions

```yaml
instance_id: <id>
workflow_definition_id: <id>
workflow_definition_version: 1
policy_ref:
  policy_id: llm-dev-tier-policy
  policy_version: 1
current_state: waiting_on_tests
current_label: test
selected_tier: T1
minimum_tier: T1
pending_actions:
  - action_type: run_command
    command_ref: relevant-tests
pending_waits:
  - wait_type: command_result
    wait_id: tests
evidence_refs: []
transition_log:
  - transition_id: tr-001
    from_state: classify
    to_state: waiting_on_tests
    event_id: ev-002
    policy_rule_ids:
      - MIN-PUBLIC-CLI
```

### 14.6 Proposed `fsm` CLI shape

```bash
fsm create --workflow llm-dev-t1-bounded-fix --instance wf-123
fsm status wf-123
fsm next wf-123
fsm observe wf-123 --event tests-passed --evidence tests.log
fsm cancel wf-123 --reason "superseded"
fsm replay --case policy/replay-cases/example.yaml
```

This CLI is intentionally generic. `llm-dev-framework` may wrap it through
`scripts/llm-dev` or a future `llm-dev fsm` command.

### 14.7 Roadmap for `fsm`

#### FSM-0: seed review and contract alignment

- Review current seed against this proposal.
- Decide which requirements belong in engine vs policy vs adapter.
- Add a compatibility note for `llm-dev-framework` integration.

Exit criteria:

- accepted boundary between engine and framework policy;
- issue list or spec for engine extensions.

#### FSM-1: data-driven workflow definitions

- Load workflows from YAML or JSON.
- Validate workflow definition schema.
- Preserve Python dataclass API as internal representation if useful.

Exit criteria:

- seed lifecycle can be represented as data;
- invalid workflow definitions fail closed.

#### FSM-2: event and action model

- Add structured events.
- Add action emission.
- Separate `next action` from `record observation`.

Exit criteria:

- engine can say what it is waiting on;
- observers can deliver results idempotently.

#### FSM-3: audit and replay

- Add transition log records.
- Add snapshot export/import.
- Add replay harness for workflow instances.

Exit criteria:

- historical event streams reproduce final state;
- transition logs cite event ids and policy ids.

#### FSM-4: adapter boundary

- Define adapter interfaces for command results, file observations, human gates,
  and external dispatch results.
- Keep concrete `llm-dev-framework` adapter code outside the engine unless both
  review boards choose a shared package.

Exit criteria:

- adapter contract stable enough for `llm-dev-framework` pilot.

#### FSM-5: policy-sovereign support

- Add policy/workflow migration hooks.
- Add pending-instance queries.
- Add stronger concurrency and crash-resume tests.

Exit criteria:

- engine can support Stage 4 `llm-dev-framework` runtime without becoming the
  policy authority.

## 15. Cross-Repo Contract

The two repos should share a clear contract:

| Concern | `llm-dev-framework` owns | `fsm` owns |
| --- | --- | --- |
| Tier definitions | yes | no |
| Minimum-tier policy | yes | no |
| Strict-P3 meaning | yes | no |
| Workflow definitions | canonical source | loads and validates caller-supplied definitions |
| Workflow execution state | supplies policy references | engine executes definitions |
| Idempotency and retries | policy parameters | engine primitives |
| Evidence validity | existing verifiers | stores refs only |
| D.6 / merge authority | yes | no |
| Replay cases | policy cases | engine event replay |
| Migration policy | yes | migration mechanism |
| Audit log mechanics | required fields | transition log support |

Cross-repo changes should create linked workflow instances:

```yaml
cross_repo_workstream:
  workstream_id: policy-sovereign-fsm-stage-2
  llm_dev_instance: llm-dev://fsm/wf-001
  fsm_instance: fsm://workflow/wf-001
  shared_policy_version: tier_policy_v1
```

## 16. Concrete Scenarios

These scenarios are intentionally concrete so reviewers can test whether the
tier model is too permissive, too conservative, or missing escalation triggers.

### 16.1 Scenario A: mechanical documentation typo

Input:

```text
Fix a spelling error in a non-normative README paragraph.
```

Expected classification:

```yaml
proposed_tier: T0
minimum_tier: T0
matched_rules: []
required_checks:
  - git diff --check
certification_claim: mechanical-only
```

Expected behavior:

- The FSM may recommend direct edit and minimal checks.
- The closure summary must not claim full framework lifecycle certification.
- If the edit touches `framework.md` or `playbook.md`, the classifier may still
  propose T0, but deterministic policy should require either T3 or an
  authenticated maintainer downgrade proving the change is mechanical only.

Review question:

> Is this too permissive for docs-only changes, or is it the right way to avoid
> paying full lifecycle cost for harmless cleanup?

### 16.2 Scenario B: bounded verifier output typo

Input:

```text
Fix a typo in a verifier diagnostic message without changing control flow.
```

Expected classification:

```yaml
proposed_tier: T1
minimum_tier: T4
matched_rules:
  - MIN-VERIFIER
escalation_reason: "verifier scripts are governance machinery"
```

Expected behavior:

- Even if the intended edit is harmless, the deterministic floor should flag
  verifier-script changes as T4 by default.
- A human maintainer may authorize a narrower path only with authenticated
  override evidence.
- The replay corpus should include a positive mechanical-typo override and a
  negative verifier-logic weakening case.

Review question:

> Should all verifier-script changes be T4, or should the policy define a
> narrower authenticated T0/T1 exception for mechanical text-only edits?

### 16.3 Scenario C: new CLI command

Input:

```text
Add `llm-dev fsm classify` to emit an advisory tier report.
```

Expected classification:

```yaml
proposed_tier: T2
minimum_tier: T2
matched_rules:
  - MIN-PUBLIC-CLI
  - MIN-ADAPTER
required_evidence:
  - feature brief
  - local tests
  - focused review
  - adversarial check
```

Expected behavior:

- The work should not need full strict-P3 if the command is advisory-only and
  cannot close work.
- If the command can downgrade tiers, close work, validate evidence, or affect
  merge authority, the minimum tier escalates to T4.

Review question:

> Is T2 strong enough for a new public command when the command is advisory and
> non-closing?

### 16.4 Scenario D: lifecycle receipt schema change

Input:

```text
Add a new field to the lifecycle receipt inventory schema.
```

Expected classification:

```yaml
proposed_tier: T3
minimum_tier: T3
matched_rules:
  - MIN-SCHEMA
  - MIN-EVIDENCE
required_evidence:
  - Phase A spec
  - strict-P3 review
  - implementation
  - D.5 verification
  - D.6 final approval
```

Expected behavior:

- Full lifecycle is appropriate because receipt schema changes alter the
  evidence contract.
- If the schema change affects strict-P3 cardinality or evidence validity, the
  minimum tier escalates to T4.

Review question:

> Does the T3/T4 boundary correctly distinguish additive schema changes from
> governance-rule changes?

### 16.5 Scenario E: tier-policy change

Input:

```text
Allow T1 closure for changes touching `scripts/verify-lifecycle.sh`.
```

Expected classification:

```yaml
proposed_tier: T1
minimum_tier: T4
matched_rules:
  - MIN-POLICY
  - MIN-VERIFIER
  - MIN-FSM-CLOSURE
required_evidence:
  - full lifecycle
  - replay impact report
  - authenticated maintainer gate
```

Expected behavior:

- The FSM must block the downgrade unless a T4 governance change approves it.
- Replay must include historical cases proving the policy change does not
  permit evidence laundering.

Review question:

> Are the self-protection rules strong enough when the policy being edited is
> the policy that decides how hard policy edits should be reviewed?

## 17. Review Board Packet

This section describes how to review this proposal when the reviewer has little
or no prior context.

### 17.1 What to read first

Reviewers should read, in order:

1. Section 3, Reviewer Orientation.
2. Section 5, Governance Tier Model.
3. Section 6, Tier-Selection Policy.
4. Section 8, Evidence and Closure Contract.
5. Section 10, Replay and Simulation Harness.
6. Section 16, Concrete Scenarios.
7. Section 18, Required Review Questions.

Reviewers do not need to read every historical source in the frontmatter unless
they are validating a specific doctrine claim.

### 17.2 What the review should decide

The review should decide whether this proposal is safe to advance to Stage 1:
an advisory classifier, static replay cases, and local report validation. It
should not require fully designing Stage 2+ execution APIs.

Approve only if:

- the process-sovereignty vs evidence-sovereignty boundary is clear;
- lower tiers cannot claim strict-P3 or full lifecycle certification;
- deterministic minimum-tier rules block unsafe downgrades;
- human overrides are authenticated, not raw YAML trust;
- replay cases are required before closure autonomy;
- `llm-dev-framework` owns policy and `fsm` owns engine mechanics.

Request changes if:

- any lower tier can validate its own evidence;
- any governance policy can be weakened without T4 review;
- any verifier, receipt, D.6, strict-P3, or merge-authority change can pass
  through T0/T1/T2 without authenticated escalation;
- the `fsm` engine is asked to own framework doctrine;
- the first implementation slice has autonomous closure or merge authority.

### 17.3 Suggested verdict shape

Reviewers should return:

```yaml
verdict: APPROVE | APPROVE_WITH_WATCH_ITEMS | NEEDS_FIXES
summary: <one paragraph>
blocking_findings:
  - id: F1
    severity: P1 | P2 | P3
    claim: <what is unsafe or underspecified>
    evidence: <section or quoted rule>
    required_change: <specific amendment>
watch_items:
  - id: W1
    note: <non-blocking concern>
stage_1_readiness:
  ready: true | false
  reason: <why>
```

### 17.4 Out-of-scope for this review

The following are intentionally deferred:

- exact YAML schema for `policy/governance-tier-policy.yaml`;
- implementation of `verify-fsm-run.sh`;
- implementation of `llm-dev-fsm-classify`;
- exact `fsm` Python API changes;
- exact CI wiring;
- exact replay case inventory beyond the required categories;
- automatic closure beyond T0/T1 future Stage 3.

## 18. Required Review Questions

The llm review board should answer:

1. Are the proposed tiers correct and complete enough for Stage 1?
2. Are the minimum-tier rules conservative enough?
3. Which rule IDs are missing for known historical failure modes?
4. Is T2 too weak, too strong, or shaped incorrectly?
5. What exact evidence may close T0/T1?
6. What wording prevents T0/T1/T2 from claiming framework lifecycle
   certification?
7. Which replay cases must be mandatory before any bounded closer?
8. Should governance policy changes always be T4, or are any T3-safe?

The `fsm` review should answer:

1. Is the engine/policy boundary clean?
2. Which current seed assumptions block data-driven workflows?
3. What event model is minimal but sufficient?
4. What persistence shape supports crash-resume and replay?
5. Should workflow definitions live in `fsm`, `llm-dev-framework`, or both?
6. What migration support is needed before Stage 4?
7. What API or CLI should `llm-dev-framework` depend on?

Both boards should answer:

1. How should cross-repo workstreams be represented?
2. How are policy versions synchronized?
3. What is the first safe joint pilot?
4. What must remain human-gated indefinitely?

## 19. Acceptance Criteria for This Proposal

This proposal should be considered accepted only if review agrees on:

- the distinction between process sovereignty and evidence sovereignty;
- the initial T0-T4 tier model or an explicit replacement;
- deterministic minimum-tier rules as mandatory downgrade protection;
- replay harness as a prerequisite for policy sovereignty;
- T3/T4 closure remaining bound to existing evidence and explicit gates;
- separate ownership boundaries for `llm-dev-framework` and `fsm`;
- a first implementation slice that does not auto-merge and does not replace
  strict-P3 evidence.

## 20. Risks

### 20.1 Governance laundering

Risk: lower tiers become a way to avoid strict-P3 review.

Mitigation: deterministic minimum-tier rules, refusal of certification claims
outside T3/T4, replay negative cases, and verifier checks for FSM reports.

### 20.2 Recursion tax moves instead of shrinks

Risk: FSM governance adds more process than it removes.

Mitigation: T0/T1 must be materially cheaper than current full lifecycle, and
Stage 1 should measure over-governance as a first-class replay failure.

### 20.3 Policy encoded in prompts only

Risk: the classifier becomes the real policy and drifts invisibly.

Mitigation: classifier proposes; deterministic policy disposes. Minimum-tier
rules live in versioned data and are replay-tested.

### 20.4 Engine/policy coupling

Risk: `fsm` hardcodes current framework doctrine and cannot evolve cleanly.

Mitigation: keep doctrine in `llm-dev-framework`; keep FSM primitives generic.

### 20.5 Silent policy migration

Risk: in-flight work changes meaning when policy files change.

Mitigation: workflow instances pin policy versions; migrations are explicit
audit events.

### 20.6 Premature closure autonomy

Risk: the FSM closes work before the closure contract is mature.

Mitigation: staged adoption; Stage 3 only closes T0/T1; T2+ closure remains
human-confirmed until replay and verifier coverage are strong enough.

## 21. Recommended First Slice

The first implementation slice should be advisory only:

1. Add a machine-readable draft of the tier model and minimum-tier rules.
2. Add a classifier output schema.
3. Add 20 static YAML replay cases from historical framework work.
4. Add a command that reads a prompt and optional changed paths, then emits:

```yaml
proposed_tier: T1
minimum_tier: T1
matched_rules: []
escalation_triggers:
  - touches_schema
  - touches_strict_p3
certification_claim: bounded-direct-implementation
report_path: .llm-dev/fsm/advisory.md
```

5. Write the same advisory classification report to
   `.llm-dev/fsm/advisory.md` for local inspection and verifier checks.
6. Do not execute workflow actions yet.
7. Review Stage 1 output with both boards before Stage 2.

This first slice is intentionally small. It tests whether the governance tier
idea is correct before adding durable execution power.

## 22. Long-Term North Star

The mature system should satisfy five invariants:

1. Every task enters through the FSM.
2. Every downgrade is justified.
3. Every escalation is automatic when policy requires it.
4. Every closure is evidence-backed.
5. Every policy change is replay-tested.

If those invariants hold, `llm-dev-framework` can become lighter in daily use
without becoming weaker where it matters.
