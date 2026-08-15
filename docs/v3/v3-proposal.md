---
id: v3-program-orchestration-continuous-development-authority
type: spec
role: framework-scope-proposal
bundle: llm-dev-v3
status: proposed
normative: false
target_release: v3.0.0
date: 2026-08-15
depends_on:
  - v2-master-proposal
  - v2-loop-engineering-control-plane-proposal
  - v2-goal-mode-integration-proposal
  - v2-wave0-l1-run-state-contract-spec
  - v2-addendum-3-degraded-route-continuity-and-lifecycle-quorum-feasibility
  - meta-orchestrator-role-spec
canonical_sources:
  - framework.md
  - playbook.md
  - templates/00-orchestrator-runbook.md
  - templates/07-final-approval-gate.md
  - templates/08-retrospective.md
  - templates/24-meta-orchestrator-kickoff.md
  - manifest/generator-spec.md
  - manifest/run-state.ddl.sql
  - ROADMAP.md
  - PROVENANCE.md
  - docs/v2/v2-proposal.md
  - docs/v2/loop-engineering-control-plane-proposal.md
  - docs/v2/goal-mode-integration-proposal.md
  - docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md
external_references:
  - https://github.com/ohjonathan/company-os/commit/650bb8bd5a4196699a939d1bb593109f46dd336d
  - https://github.com/ohjonathan/company-os/commit/f7e29a0ac83a13eda67fa489bd5e8a126c44917b
  - https://github.com/ohjonathan/company-os/commit/c8f9a30c48f728ddc3f6ac592bb167e6f4e64566
  - https://github.com/ohjonathan/company-os/commit/de1684a1ade7ded6d1f321064aadfa5fe4b093d9
  - https://github.com/ohjonathan/company-os/commit/c491705a2e5397fb45b60e641f2a434874328d4d
  - https://github.com/ohjonathan/company-os/commit/a97b87b6fef6f9f90576f78c990dfb4925600137
  - https://github.com/ohjonathan/company-os/commit/332aaf358137580051f0aa0e91cf81b7be272869
  - https://github.com/ohjonathan/company-os/blob/650bb8bd5a4196699a939d1bb593109f46dd336d/docs/handoffs/company-os-phase4-s35-p2-build-input-ceremony-r1-founder-authorization-excerpt.md
  - https://github.com/ohjonathan/company-os/blob/b8f1d639d35559868e66b44130261520f35adb71/docs/handoffs/company-os-phase4-s27-m2-slack-principal-binding-convergence-r1-implementation-orchestrator-prompt.md
  - https://github.com/ohjonathan/company-os/blob/650bb8bd5a4196699a939d1bb593109f46dd336d/docs/.project-internal/incidents/2026-07-16_company-os-p4-s17-b1-review-loop.md
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/18
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/26
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/26#issuecomment-5302610837
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/26#issuecomment-5302753171
---

# LLM Dev Framework v3: Program Orchestration and Continuous Development Authority

> **Status banner.** This is a proposal, not an authority grant or an
> implementation. It changes no current runtime, merge rule, live-operation
> permission, or strict-P3 result; `PROVENANCE.md` classifies this path as
> non-normative until a reviewed release lifecycle adopts it. It recommends
> **v3.0.0** for the complete
> design because program-level authority, automatic continuation, resumable
> execution, and changed stop semantics are breaking framework contracts. A
> strictly additive, opt-in shadow controller could be trialed on a v2.x minor
> first, but the full behavior should not be labeled a patch or minor release.
>
> **Thesis.** One-shot development is not a larger prompt. It is a compiled,
> resumable program: a terminal objective, a governed graph of work, a durable
> authority envelope, a deterministic next-action policy, cumulative budgets,
> typed event routing, and immutable evidence. Inside that envelope, ordinary
> implementation failures produce repair or rerouting; they do not repeatedly
> ask the user for permission.

## Table of contents

1. [Executive decision](#1-executive-decision)
2. [Research basis and evidence boundary](#2-research-basis-and-evidence-boundary)
3. [What one-shot means](#3-what-one-shot-means)
4. [The current framework gap](#4-the-current-framework-gap)
5. [Design principles](#5-design-principles)
6. [Proposed architecture](#6-proposed-architecture)
7. [The program contract](#7-the-program-contract)
8. [Program-level authority](#8-program-level-authority)
9. [Continue, wait, stop, and complete](#9-continue-wait-stop-and-complete)
10. [Programs, work units, and governance profiles](#10-programs-work-units-and-governance-profiles)
11. [Durable state, checkpoints, and resumption](#11-durable-state-checkpoints-and-resumption)
12. [Autonomy budgets and circuit breakers](#12-autonomy-budgets-and-circuit-breakers)
13. [Evidence, provider truth, and negative witnesses](#13-evidence-provider-truth-and-negative-witnesses)
14. [Phase E as an executable learning loop](#14-phase-e-as-an-executable-learning-loop)
15. [Conceptual framework interfaces](#15-conceptual-framework-interfaces)
16. [Compatibility and migration](#16-compatibility-and-migration)
17. [Delivery sequence](#17-delivery-sequence)
18. [Acceptance scenarios](#18-acceptance-scenarios)
19. [Risks and non-goals](#19-risks-and-non-goals)
20. [Semver decision](#20-semver-decision)
21. [Evidence limits and open decisions](#21-evidence-limits-and-open-decisions)
22. [Recommendation](#22-recommendation)

---

## 1. Executive decision

The framework should add a first-class **Program Mode** above its existing
per-deliverable lifecycle.

The current lifecycle remains the governed execution kernel for one work unit:
Phase 0, A, B, C, D, merge, and E. Program Mode owns the larger objective. It
selects the next work unit, preserves authority and evidence across work units,
routes ordinary failures into bounded repair, waits without discarding
authority, resumes from durable state, and stops only at an enumerated program
boundary.

This is the missing layer demonstrated by the two adopter programs:

- `llm-dev-framework` provided a strong per-deliverable kernel.
- The initiating directive supplied an informal program controller above it.
- Git commits, trackers, manifests, receipts, and checkpoint records supplied
  durable memory.
- Humans retained authority for credentials, live systems, destructive or
  costly effects, final business choices, and other explicitly withheld
  actions.

The proposal therefore does **not** recommend removing governance or making an
agent unbounded. It recommends replacing accidental conversational checkpoints
with a predeclared, inspectable, revocable authority model.

The intended result is:

```text
one umbrella directive
  + one terminal evidence contract
  + many native work units, attempts, reviews, repairs, and resumptions
  + human action only at declared authority boundaries
  = continuous, governed program execution
```

The full implementation belongs in **v3.0.0**. The roadmap's existing v3
trigger—real duplication across two or more adopter repositories—has now fired:
duplicated program-layer machinery is visible across the related `company-os`
and `stanza-deployment-platform` adopter repositories. That satisfies the
roadmap threshold, but it is not independent validation.

## 2. Research basis and evidence boundary

This proposal was prepared against repository state observed on 2026-08-15.
Coordinates are included because “latest Phase E” is otherwise ambiguous in
repositories with fast-moving branches and multiple worktrees.

### 2.1 LLM Dev Framework baseline

The published default-branch baseline was the v2.0.4 bundle at
`31dd5e50ae0808fe94ad5bbf2e3d2e5be1dc0c64`. The audit also inspected a local
cleanup checkout eight commits after the v2.0.4 tag at
`5a0b96cb5e9131c6e2e999a12609d78091757c38`; no conclusion in this proposal
depends on that unrelated cleanup diff. The audit covered the current doctrine,
templates, run-state store, CLI, v2 proposals, and verification surfaces. In
particular:

- `framework.md` already delegates a one-shot implementation orchestrator the
  deliverable lifecycle through Phase E.
- `templates/24-meta-orchestrator-kickoff.md` already requires a ten-part
  one-shot handoff contract.
- `manifest/run-state.ddl.sql` already supplies useful durable state and an
  append-only run event log.
- `docs/v2/loop-engineering-control-plane-proposal.md` already specifies much
  of a deterministic per-lifecycle FSM/controller.
- The current CLI has no program `drive`, `resume`, `status`, or `reconcile`
  execution surface, and the handoff checker verifies prompt wording rather
  than continuous behavior.

This proposal extends those assets; it does not restart the architecture.

### 2.2 Latest `company-os` Phase E material

The latest `company-os` `origin/main` observed was
`650bb8bd5a4196699a939d1bb593109f46dd336d`, merging PR #514. The newest Phase E
content on that line was authored at
`f7e29a0ac83a13eda67fa489bd5e8a126c44917b` for the P4-S35/P2 build-input
ceremony. The primary closeout files were:

- `docs/logs/company-os-phase4-s35-p2-build-input-ceremony-r1-lifecycle.md`
- `docs/retros/company-os-phase4-s35-p2-build-input-ceremony-r1-retro.md`
- `review-board/company-os-phase4-s35-p2-build-input-ceremony-r1-D.6-founder-acknowledgment.md`
- `docs/handoffs/company-os-phase4-s35-greenfield-two-run-execution-r1-P2-subject-build-prerequisite-packet.md`

The most recent commit explicitly named “Phase E” was P4-S27-M2B at
`c8f9a30c48f728ddc3f6ac592bb167e6f4e64566`. Newer program evidence existed
beyond main on `origin/codex/p4-s35-p2-bootstrap-build-operator-r1` at
`332aaf358137580051f0aa0e91cf81b7be272869` as of 2026-08-15 13:22 PDT; it was
treated as active branch evidence, not as mainline truth.

The local `company-os` checkout was stale and dirty, so no claim in this
proposal relies on its working-tree contents. Files were inspected through
exact remote commits.

The central `company-os` findings were:

- repository-only implementation authority was broad and continuous, while
  secrets, cloud/project/billing state, image publication, Terraform, and live
  production actions remained withheld;
- `AUTHORITY_MODE=CONTINUOUS_PROGRAM` and
  `TASK_LEVEL_PERMISSION_REQUIRED=false` were declared in repository records
  and directed the orchestrator to treat ordinary failures and review findings
  as continuation events;
- waiting on a declared dependency retained authority and permitted automatic
  resumption;
- a repeated CI failure was initially mislabeled a “program stop,” then
  correctly reclassified as a failed work unit inside an authorized program;
- the failed P2A work unit stayed closed with its budget exhausted, while a
  distinct, externally preauthorized issue-backed P2B successor received a
  fresh lifecycle and continued without pretending that P2A had more attempts;
- Phase E recorded an externally supplied, exact-SHA founder disposition that
  authorized only the named ordinary merge—not live-operation authority—and
  preserved the failed CI and narrow correction history;
- provider-limited closeout added a separate exact-SHA gate without weakening
  or relabeling the generic verifier that correctly remained nonzero;
- the active P2B branch then reached provider-limited D.5, rejected a
  verifier-failed advisory artifact instead of promoting it, spent no pointless
  retry that could not change strict-P3, and advanced to D.6 readiness while
  exact-head hosted qualification, founder disposition, merge, Phase E, and live
  action remained pending;
- at the D.5 head `a97b87b6...`, the tracker phase table had advanced while a
  legacy `NEXT_EXACT_ACTION` still named D.2; direct child `332aaf358...`
  corrected it while binding D.6 readiness—useful evidence that narrative state
  needs mechanical reconciliation;
- safe autonomy depended on hard review/attempt/time/falsification budgets plus
  a separate materiality and proof-layer gate.

### 2.3 `stanza-deployment-platform` PR #18

[PR #18](https://github.com/ai-stanza/stanza-deployment-platform/pull/18) was
observed as an open draft at
`96b5c1b1c98864edf7284385dcf7a48328cba33c`, parent
`79e017cf4a8a503dc70cf279f44bfa26bc367790`. Its report package is documentation
only and freezes a mid-program Slice 4 coordinate, `713cc99`; the program later
completed.

PR #18's field study reports the clearest architectural finding: the initiating
directive acted as the program controller, while `llm-dev-framework` acted as
the governed work-unit kernel. It also records the practical techniques that
made continuity possible: a terminal objective, predeclared DAG, broad
repository latitude inside a narrow authority envelope, explicit prose
classification of local versus program stops, bounded repair, exact
checkpointing, and separate product, assurance, strict-P3/countability,
CI-replay, and live-launch status axes. Phase 2 later added integration state.
Machine-typed stop semantics are the framework primitive still missing.

### 2.4 `stanza-deployment-platform` PR #26

[PR #26](https://github.com/ai-stanza/stanza-deployment-platform/pull/26) merged
at `6ed8fceb01269360276d62407dcc74beb30a80a0`. Its evidence-preserving structure
is itself reusable:

1. immutable participant testimony at
   `fcc66120256b2e2dce849891a8c5e668926d8d5f`, parent
   `c56fc9c8da4eceeecc8a27b4f2c1dc8d0d905674`;
2. independent synthesis as its direct child at
   `f7cce6ae39364aed7ca9aa95200f67dc96a5775b`;
3. a [recorded independent falsification and recomputation pass](https://github.com/ai-stanza/stanza-deployment-platform/pull/26#issuecomment-5302610837),
   with separate reviewer-family provenance not authenticated; and
4. a [final integration record](https://github.com/ai-stanza/stanza-deployment-platform/pull/26#issuecomment-5302753171)
   without rewriting the participant source.

The report measured a long program rather than a single generation: 145 PR-head
authoring commits, 44 caller deploy workflows, 32 successful Cloud Builds, 18
successful caller workflows, seven mainline PR results, and ten production
workflow dispatches. These counts demonstrate native execution grains; they do
not establish prompt causality or independent certification.

PR #26 adds four decisive lessons:

- “one-shot” means one umbrella directive, not one attempt, generation,
  commit, build, or human-free run;
- continuous build latitude does not grant operational authority;
- repository receipts cannot overrule provider truth;
- terminal handback requires reconciliation across Git, PR, tracker, provider,
  approval, and residual-risk state.

### 2.5 Latest `stanza-deployment-platform` Phase E material

The latest observed stanza main was
`637b4793d97d2b0704301161bc90074dd214a907`. The most relevant Phase E chain
leading into the field studies was:

- `docs/retros/slice-4-guarded-self-service-retro.md` at
  `97056449b61008d0ce0532b7c2b2532ad20c9ce8`;
- `docs/retros/slice-5-extension-framework-retro.md` at
  `496502528a2abc5c3f04d41cf077f6b4add04bc7`;
- `docs/retros/repo-integration-retro.md` at
  `e71039b7907b636bb2b00fb7a117cf04c0120821`;
- `docs/retros/phase-1-falsification-remediation-retro.md` at
  `af11503c2c281cadd91c0d31b809e7d262265481`.

Together these retros show that controls need planted failures; repair should
fix the mechanism rather than one reviewer example; parsers and evidence
harnesses are product-grade boundaries; historical evidence should be replayed
against its original range; accepted-red conditions must remain red; and
corrections should be append-only without retroactively raising the original
artifact's countability ceiling. Individually green component controls also do
not prove that their composed transaction boundary is safe.

They also expose a terminal-reconciliation gap. The Phase 2 manifest names
expected `final-approval-gate.md` and `phase-e-retrospective.md` paths, but
neither file exists; its formal `review_rounds` ledger is empty, and no Phase 2
review-board or canonical D.3 artifact exists. Two GitHub-comment falsification
rounds occurred separately and did not satisfy the manifest lifecycle or
strict-P3 apparatus. Product/repository progress therefore cannot be treated as
proof that the formal framework lifecycle closed. “Repository repaired” and
“program closed” are different states, and an agent may synthesize neither
human-held authority nor missing historical provider evidence.

### 2.6 Evidence classification

The evidence is strong enough to justify a framework proposal and shadow
implementation. It is not a controlled causal study and does not certify
strict-P3. This proposal distinguishes:

- **observed:** repository history, committed artifacts, provider/run
  coordinates, failures, repairs, merges, and explicit authority records;
- **reported:** participant testimony and recorded reviewer attribution;
- **inferred:** which prompt clauses caused which behavior, and how well the
  design generalizes to other programs;
- **proposed:** the framework primitives and release boundary below.

## 3. What one-shot means

### 3.1 Definition

A one-shot program begins with one umbrella directive that defines a terminal
objective and the authority to pursue it. It may contain many:

- work units and lifecycle phases;
- model sessions and account transfers;
- commits, pushes, and pull requests;
- test, review, CI, build, deployment, and verification attempts;
- failures, repairs, reroutes, waits, and resumptions;
- explicit steward actions at predeclared boundaries.

It remains one shot because ordinary next actions do not require a new task
definition or permission grant. The program ends only when its terminal
evidence contract is satisfied, it reaches a declared terminal failure, or it
is cancelled. When it needs authority the original envelope did not grant, it
pauses and hands back an exact request while remaining resumable.

### 3.2 What it is not

One-shot does not mean:

- one prompt string must fit every detail;
- one LLM session must remain alive;
- one model authors, reviews, and certifies its own work;
- every check must pass on the first attempt;
- a failed workflow made no mutation;
- the agent receives credentials, spending, destructive, or production
  authority by implication;
- review, strict-P3, negative witnesses, or Phase E may be skipped;
- the controller may renew its own budget or expand its own authority;
- absence of a human response is consent.

### 3.3 The behavior change

The key semantic change is simple:

```text
failure != permission request
```

Failure is an observation. The controller classifies it against declared
policy, budgets, and authority, then chooses repair, retry, fallback, successor,
wait, or stop. Only the last option returns an authority question to the user.

## 4. The current framework gap

The current framework already contains most of the safety primitives. The gap
is that they are coordinated by prose and session judgment rather than a
program object.

| Existing capability | Present form | Missing program behavior |
|---|---|---|
| One-shot ownership | Prompt doctrine in `framework.md` and Template 24 | Executable objective, graph, next-action rule, and terminal contract |
| Lifecycle control | Strong Phase 0/A/B/C/D/E procedure | Parent controller spanning multiple lifecycles and repositories |
| Durable run state | Runs, dispatches, attempts, routes, event log | Program state, authority grants, work-unit graph, budgets, and effects |
| FSM proposal | Per-lifecycle controller design in v2 | Program hierarchy, automatic continuation, and retained-authority waits |
| Goal Mode | Human copy/paste launch aid | A goal compiled into a governed, resumable execution contract |
| Meta Orchestrator | Cross-deliverable control-plane role | A durable execution role that may continue the program without repeated handback |
| Stop catalogs | Many legitimate defensive halts | Typed separation of local recovery, wait, and new-authority stop |
| Phase E | Rich retrospective and metrics | Machine-readable lesson promotion and recurrence measurement |
| Merge/Phase E | D.6 ordinarily waits for PR-specific merge authority | Up-front capability policy that may reference an external bounded merge grant while withholding live release effects |
| Provider fallback | Honest, explicitly authorized provider-limited path | Assurance-axis degradation without unnecessary product/program termination when the named exception is active |

Two contradictions are especially important.

First, the framework says a one-shot implementation orchestrator owns a slice
through Phase E, but Phase E is post-merge and the default lifecycle stops at
D.6 for exact merge authority. The promise cannot be made executable until
merge is represented as a scoped capability that may be granted or withheld up
front by an authorized external actor.

Second, the framework tells agents not to invent halts, yet many intermediate
events are still expressed locally as halts. A model optimized for risk
avoidance will reasonably turn a failed test, stale assumption, route refusal,
or architecture fork into a user handback even when the larger program already
authorizes a bounded repair. The missing abstraction is not more emphatic prose;
it is an authoritative decision table.

### 4.1 Explicit supersession map

This proposal intentionally changes some current and proposed-v2 rules. It must
not rely on an implicit “newer doc wins” interpretation.

| Current or proposed-v2 rule | v3 Program Mode decision | Preserved boundary |
|---|---|---|
| v2 holds state but embeds no engine | v3 implements the proposed work-unit FSM plus a small deterministic program controller/reference driver | Provider credentials, UIs, and host-specific adapters remain outside the kernel |
| Template 24 one-shot handoff is prompt-only | Program contract is canonical; the prompt is generated/exported from it | Existing Template 24 behavior remains for legacy invocations |
| Meta halt/resumption returns through explicit user routing | A declared program dependency enters `WAIT` and may auto-resume while the original grant remains valid | Scope/authority changes still require external routing |
| Template 24 S1 falsified assumption requires user routing | Program Mode may replan only under an exact externally approved decision rule covering source precedence, allowed scope, evidence invalidation, and re-review | Otherwise `STOP_FOR_AUTHORITY` remains mandatory |
| Template 24 S3 architecture fork requires user routing | Program Mode may choose only through an exact externally approved architecture decision rule | An unruled material product/architecture choice remains `STOP_FOR_AUTHORITY` |
| Merge is PR-specific and human-held by default | An exact external capability may preauthorize a named merge | No inference from recommendation/spot-check; legacy default remains human-held |
| Any non-generated conflict halts | It still halts absent an exact external integration rule; authorized resolution invalidates affected evidence and triggers re-review | Generated-only regeneration rule and evidence coverage remain |
| Proposed v2 rejects autonomous indefinite loops | v3 permits continuous **bounded** programs | Unbounded loops, self-renewed budgets, and self-expanded authority remain prohibited |
| Provider-limited fallback requires the named exception | Program Mode may carry that external exception up front | It is never synthesized from route failure and never certifies strict-P3 |
| strict-P3, P1/P10 role separation, and receipt trust | Unchanged | Program scheduling cannot manufacture reviewer independence or evidence |

## 5. Design principles

Program Mode should be governed by the following principles.

### V3-PROG-01. The terminal objective is the task boundary

A merge, review verdict, failed attempt, or completed slice is an intermediate
event unless the program contract names it as terminal.

### V3-PROG-02. Authority is explicit, durable, and non-self-expanding

The program may use, narrow, consume, or retire externally granted authority.
It may never create a grant that widens its own authority.

### V3-PROG-03. Continue is the default inside the envelope

If an action is authorized, prerequisites are met, a budget remains, and no
stop predicate holds, the controller advances without task-level permission.

### V3-PROG-04. Wait is not stop

A declared external dependency may suspend execution while retaining program
authority. The controller resumes when the dependency predicate becomes true
or the grant expires or is revoked.

### V3-PROG-05. Work-unit failure is not program failure

A work unit can close truthfully as failed or budget-exhausted while the program
opens a distinct governed successor matching an externally preauthorized and
activated rule. The successor must not erase counters, rewrite evidence, or
masquerade as another attempt by the failed unit.

### V3-PROG-06. Autonomy is bounded by budgets, not conversational checkpoints

Review rounds, attempts, elapsed time, compute/cost, changed surface, and
materiality need cumulative limits. Repeated permission requests are not a
substitute for those limits.

### V3-PROG-07. Provider truth and negative witnesses are first-class

Receipts prove what they actually observed. They do not override an
authoritative provider, establish non-vacuity without a planted failure, or
prove that a failed workflow made no change.

### V3-PROG-08. Assurance axes remain separate

Product completion, repository integration, lifecycle closure, review
assurance, strict-P3 certification, live readiness, and program completion are
not one boolean.

### V3-PROG-09. Every external effect is replay-safe or explicitly uncertain

The controller needs idempotency keys, before/after coordinates, and an
uncertainty state for effects whose result cannot be established. It must
compose all known preconditions before expensive compute or mutation, and
reconcile before retrying an uncertain effect.

### V3-PROG-10. Phase E changes future behavior only through reviewed promotion

A retrospective lesson becomes a candidate, not an automatic normative rule.
Promotion requires a named primitive or policy, a negative witness, and a way
to measure adoption and recurrence.

## 6. Proposed architecture

Program Mode adds a hierarchy above the current lifecycle rather than
flattening all work into a monolithic loop.

```mermaid
flowchart TD
    U["Steward / externally sourced authority"] --> PC["Program contract"]
    PC --> C["Deterministic program controller"]
    C --> O["Program implementation orchestrator"]
    C --> S["Durable program state and operation ledger"]
    O --> N1["Work unit A: existing llm-dev lifecycle kernel"]
    O --> N2["Work unit B: existing llm-dev lifecycle kernel"]
    O --> NX["Work unit N: governed alternate profile"]
    N1 --> E["Evidence receipts and provider joins"]
    N2 --> E
    NX --> E
    E --> C
    C --> H["Typed steward checkpoint when authority is withheld"]
```

### 6.1 Program compiler and validator

The compiler turns a goal, source context, and authority grant into a validated
program contract. It resolves repositories, framework versions, graph edges,
governance profiles, initial budgets, forbidden effects, terminal witnesses,
and open steward checkpoints before autonomous driving begins.

Compilation must fail closed on an ambiguous authority grant. It may propose a
contract for review, but proposal text is not authority.

### 6.2 Deterministic program controller

The controller owns state transitions and next-action decisions. Given the same
state, observations, policy, and authority, it should choose the same action.
The model may propose implementation details; it does not decide whether its
own proposed effect is authorized.

The controller absorbs and implements the proposed v2 lifecycle-FSM contract
rather than assuming that runtime already exists. Current v2 run state is
deliberately non-executing and its verifier forbids FSM, scheduler, and executor
imports. Once implemented, the work-unit FSM answers “what is legal next inside
this work unit?” Program Mode adds “which work unit is active, what program
authority applies, and what happens after the work unit reaches any terminal
state?”

### 6.3 Program implementation orchestrator

This is the logical long-lived execution role. It may span model sessions,
context windows, machines, or account transfers, provided author lineage and
state continuity are preserved and the external grant permits the executor
transition. It:

- implements and repairs work;
- dispatches external review/verifier roles without occupying their seats;
- invokes deterministic checks and controller decisions;
- records effects and checkpoints;
- reconciles uncertain or external state;
- advances to the next authorized work unit.

Role separation remains intact. A persistent orchestrator identity does not
turn its own family into an independent reviewer.

### 6.4 Work-unit lifecycle kernels

The existing `llm-dev` Phase 0/A/B/C/D/E lifecycle remains the default kernel.
Each node declares its governance profile and exit contract. The controller
cannot silently downgrade that contract because a route is unavailable.

### 6.5 Effect adapters

Git, GitHub, CI, build, deployment, and other providers are accessed through
typed effect adapters. An adapter exposes:

- operation identity and authority class;
- validation and precondition composition;
- idempotency/reconciliation behavior;
- provider result coordinates;
- known mutation semantics on success, failure, timeout, and cancellation;
- reversal or compensating-action metadata when applicable.

Before dispatch or credentialed mutation, an adapter should support one
non-mutating preflight that composes all knowable failures. Route diagnostics
must distinguish authentication, entitlement, strict-P3 countability versus
advisory eligibility, content-policy refusal, quota/capacity, circuit-breaker
refusal, and other static readiness classes. After dispatch, a separate result
classifier distinguishes provider refusal/timeout, artifact-written with
nonzero exit, verifier rejection, advisory completion, and successful countable
completion. For live effects the preflight should report static, identity,
approval, quota, and policy failures together rather than spending a build to
discover them one at a time.

Each adapter also publishes a versioned identity-policy matrix: which bound
principal/role may request each operation, which provider object authorizes it,
and which result proves it occurred. Capability discovery and permission checks
remain separate columns.

The framework should own the canonical effect and decision contracts plus a
headless reference driver. Host-specific credentials, UI, scheduling, and live
provider adapters remain pluggable. This is the proposed v3 adjustment to v2's
current “no engine embedded” boundary.

### 6.6 Two ledgers, linked but not collapsed

The current distinction remains load-bearing:

- the **operation ledger** records every state transition, attempt, refusal,
  mutation, wait, human action, reversal, and controller decision;
- the **evidence ledger** records only evidence-bearing receipts and their
  verifier-derived trust.

Operational history is not automatically assurance evidence. Evidence receipts
do not automatically establish provider or authority truth.

## 7. The program contract

The contract is the durable, reviewable form of the umbrella directive. Exact
schema design belongs to a later spec, but the following semantic fields are
required.

### 7.1 Identity and objective

- immutable program identifier and version;
- human-readable objective;
- repositories, roots, framework pins, and branch/worktree policy;
- terminal success, allowed-residual, terminal-failure, and cancellation
  conditions;
- canonical source precedence when documents conflict.

### 7.2 Terminal evidence contract

The program must name the positive and negative witnesses required at handback,
including immutable coordinates. “Code complete” is not terminal unless the
contract says so. Missing populations are reported as `NOT_MEASURED`, not
estimated into success.

### 7.3 Work graph

Each work unit declares:

- dependencies and readiness predicates;
- governance profile;
- allowed repositories and paths;
- entry and exit evidence;
- budgets and successor policy;
- integration and reconciliation obligations;
- steward/dependency owner, readiness predicate, timeout/expiry, and
  unavailable/denied behavior;
- concurrency class and collision boundaries.

The graph may be expanded only through an externally preauthorized and activated
expansion rule. An LLM-authored tracker row is not by itself permission to
expand the graph.

Program-owned checkpoints, account-transfer records, integration evidence,
cross-work-unit ledgers, and terminal reconciliation need an explicit program
namespace and authorized write surface distinct from each deliverable's paths.
PR #18 showed that forcing these artifacts into an active slice can create
accepted-red scope evidence even when the artifact is essential to continuity.
One program integration manifest should inventory those paths, their producing
work units, exact coordinates, and whether each item is operational memory or
assurance evidence.

### 7.4 Authority policy

The contract references externally sourced grants and partitions effects into:

- `automatic`: the controller may execute when guards pass;
- `steward_checkpoint`: the program may prepare and wait, but a named steward
  must perform or approve the effect;
- `prohibited`: the program must not execute the effect under this contract.

`steward_checkpoint` covers a grantable effect that is currently withheld.
`prohibited` covers a program or higher-policy denial and cannot be overridden
by an agent-authored request. If system/tool policy absolutely disallows an
effect, the controller replans or reaches `FAIL_PROGRAM`; it does not imply that
a user response could legalize it. The existing named
`provider-limited-review-exception` is itself a typed capability: Program Mode
may carry explicit authorization for it up front, but route failure cannot
synthesize it.

### 7.5 Continuation policy

The contract defines typed handling for failed tests, review findings, provider
refusal, CI failure, merge conflicts, stale assumptions, budget exhaustion,
dirty workspaces, context transfer, uncertain effects, and external
dependencies. An unclassified event fails closed into a narrow incident state;
it does not invent broad authority.

### 7.6 Budget policy

Budgets bind program, work unit, phase, role/family tuple, action, resource,
elapsed time, and cost/compute where measurable. Consumption is append-only.
An extension is a new external grant, never a counter edit.

### 7.7 State axes

At minimum, the contract carries distinct values for:

- product state;
- repository/integration state;
- lifecycle state;
- review/assurance state;
- strict-P3 state;
- live/provider state;
- authority state;
- program terminal state.

### 7.8 Illustrative, non-binding shape

```yaml
program:
  id: example-program-r1
  objective: "Deliver the named repository outcomes and terminal witnesses."
  terminal_contract:
    positive_witnesses: []
    negative_witnesses: []
    allowed_residual_policy: named_and_accepted_only

  authority:
    grants:
      - ref: external-grant-sha256
        activation_ref: external-activation-sha256
    effects:
      repository_edit: automatic
      test_and_review_dispatch: automatic
      provider_limited_review_exception: steward_checkpoint
      ordinary_merge: steward_checkpoint
      credential_access: prohibited
      production_mutation: prohibited

  graph:
    - id: work-unit-a
      governance_profile: full_lifecycle
      depends_on: []
      successor_policy: externally_preauthorized_and_activated_issue_backed_only
    - id: work-unit-b
      governance_profile: full_lifecycle
      depends_on: [work-unit-a]

  policies:
    test_failure: repair_within_budget
    review_changes_requested: consolidate_and_adjudicate_materiality
    external_dependency: wait_with_authority_retained
    effect_result_unknown: reconcile_before_retry

  budgets:
    review_rounds: 2
    attempts_per_tuple: 3
    elapsed: "4h"
```

This example demonstrates concepts only. It does not authorize those effects
and should not freeze the eventual field names.

## 8. Program-level authority

### 8.1 Effective authority

No prompt has authority merely because it says “be autonomous.” Permission and
feasibility are related but distinct:

```text
permitted effect =
  system and tool policy
  INTERSECT verified active externally sourced user/steward grants
            whose subject, principal, executor, delegation, transfer,
            anti-replay, activation, consumption, and retirement bindings pass
  INTERSECT program scope
  INTERSECT active work-unit scope
  INTERSECT current gate state
  INTERSECT unexpired budgets and time limits

executable effect =
  permitted effect
  INTERSECT runtime/provider capabilities
```

Runtime capability can make a permitted action infeasible; it can never make an
unpermitted action authorized. Any policy/grant layer may narrow permission.
Only an authorized external actor may widen it.

### 8.2 Grant requirements

A capability grant needs:

- source identity and immutable source reference;
- subject program and optional work-unit binding;
- grantee principal plus permitted role, executor class, host/tool/account
  bindings, delegation rules, and transfer rules;
- allowed action types and resources;
- explicit denied or steward-held effects;
- branch, SHA/tree, environment, or provider binding where relevant;
- reversibility/risk class;
- attempt, time, and cost ceilings;
- anti-replay context plus activation, expiry, revocation, consumption, and
  retirement states.

The running program may record that a grant was consumed or retire unused
authority. It may not turn a locally authored proposal, manifest exception, or
checkpoint into broader authority.

The presence of a grant record is not activation. Activation must be a separate
externally sourced fact satisfying the grant's exact predicate. Historical
exhaustion stays immutable before activation; the grant becomes consumable only
inside its named phase/action/resource window and retires at its terminal or
expiry condition.

### 8.3 Authority survives process boundaries

Context compaction or process restart need not require a new grant when the
bound principal/executor remains valid. Account, host, tool, or executor
transfer preserves permission only when the external grant explicitly allows
that transition and its anti-replay binding verifies. Otherwise the program
rebinds through an external grant or enters `STOP_FOR_AUTHORITY`. Logical author
lineage alone is not authority transfer.

### 8.4 Authority and merge

Merge should become an ordinary typed capability rather than a universal
conversational checkpoint. An external steward grant referenced by the program
may authorize automatic merge only for an exact class. It must bind repository,
PR, base, head/tree, merge method and topology, graph/contract version, D.6 and
reviewed-tree coverage, strict-P3 or explicitly authorized fallback state, and
expiry, plus the relevant branch-protection/ruleset/approval-policy snapshot or
named invariants. The controller revalidates that policy immediately before
merge; drift enters reconciliation or `STOP_FOR_AUTHORITY`. Existing
`recommendation_only`, `operator_spot_check`, or older PR-specific grants are
never promoted automatically. Tag, release, deployment, secrets, billing,
cloud, or production authority remains separately withheld.

Exact-head merge authority never implies authority to change branch protection,
rulesets, CODEOWNERS, required approvals, bypasses, or other repository policy.
A semantic/non-generated conflict resolution creates a new tree, invalidates
affected coverage evidence, and requires review of that resulting tree.

The field evidence is mixed: PR #18 observed preauthorized repository-only
merges, while `company-os` and PR #26 retained load-bearing human merge or
operational authority. General merge capability is therefore a proposed typed
generalization, not an independently replicated conclusion.

This preserves human control while making ownership through post-merge Phase E
coherent. If merge remains steward-held, the program enters a wait state with
authority retained, then automatically performs reconciliation and Phase E
after the steward action is observed.

### 8.5 Authority request packet

When new authority is genuinely required, the program emits one compact packet:

- exact proposed effect and resource;
- why the objective cannot proceed within current authority;
- evidence and alternatives already exhausted;
- blast radius and reversibility;
- validation and rollback plan;
- requested duration/budget;
- exact continuation after grant or denial.

The packet asks for a decision, not for the user to reconstruct program state.

## 9. Continue, wait, stop, and complete

Program Mode needs a small top-level decision vocabulary.

```mermaid
stateDiagram-v2
    [*] --> VALIDATE_AUTHORITY
    VALIDATE_AUTHORITY --> CONTINUE: contract and active grant bindings pass
    VALIDATE_AUTHORITY --> STOP_FOR_AUTHORITY: grant missing / inactive / invalid
    CONTINUE --> CONTINUE: authorized work / repair / reroute / successor
    CONTINUE --> WAIT: declared external predicate not yet true
    WAIT --> VALIDATE_AUTHORITY: dependency predicate satisfied
    CONTINUE --> STOP_FOR_AUTHORITY: next required effect exceeds envelope
    WAIT --> STOP_FOR_AUTHORITY: grant expired, revoked, or dependency changed scope
    CONTINUE --> RECONCILE_REQUIRED: unknown effect or unclassified integrity event
    RECONCILE_REQUIRED --> VALIDATE_AUTHORITY: state reconciled
    RECONCILE_REQUIRED --> STOP_FOR_AUTHORITY: reconciliation needs new decision/effect
    CONTINUE --> COMPLETE: terminal evidence contract satisfied
    CONTINUE --> FAIL_PROGRAM: objective impossible within declared terminal policy
    CONTINUE --> CANCELLATION_REQUESTED: authorized cancellation
    WAIT --> CANCELLATION_REQUESTED: authorized cancellation or terminal revocation
    STOP_FOR_AUTHORITY --> CANCELLATION_REQUESTED: steward cancels
    CANCELLATION_REQUESTED --> RECONCILE_REQUIRED: freeze and inspect in-flight effects
    RECONCILE_REQUIRED --> CANCELLED: cancellation reconciliation complete
    STOP_FOR_AUTHORITY --> VALIDATE_AUTHORITY: external grant or decision recorded
    COMPLETE --> [*]
    FAIL_PROGRAM --> [*]
    CANCELLED --> [*]
```

`VALIDATE_AUTHORITY` is a mandatory entry and re-entry guard, not a model
judgment. No `CONTINUE` transition is legal until the current contract, active
grant, principal/executor, anti-replay, budget, and gate bindings verify.

### 9.1 `CONTINUE`

The controller selects another legal program action. That action may be
implementation, repair, retry, reroute, verification, reconciliation,
checkpoint, or opening a distinct authorized successor.

### 9.2 `WAIT`

An external dependency or steward-held action is expected and already modeled.
No new task definition is needed. A watcher or later invocation re-evaluates the
predicate and automatically resumes only after revalidating activation,
remaining consumption, non-retirement, non-revocation, expiry, subject,
principal/executor, transfer, and anti-replay bindings. Each wait names its
owner, observation source, timeout, denied/unavailable path, and whether expiry
means another wait, an authority stop, cancellation, or terminal failure.

### 9.3 `STOP_FOR_AUTHORITY`

Progress requires authority or a product decision absent from the current
contract. This is the primary user handback state. It must cite the exact stop
predicate and authority request packet.

### 9.4 `COMPLETE`

All terminal positive and negative witnesses exist at immutable coordinates,
reconciliation passes, and any residuals satisfy the declared residual policy.

### 9.5 `FAIL_PROGRAM`

The objective is impossible or invalid under the declared terminal policy—for
example, an unrecoverable provenance failure or a required invariant that
cannot be satisfied without a forbidden effect. Failure is recorded truthfully;
it is not converted into completion.

### 9.6 `RECONCILE_REQUIRED` and `CANCELLED`

`RECONCILE_REQUIRED` is a nonterminal incident state for unknown effects,
checkpoint/provider disagreement, or an event with no safe current
classification. It blocks new program work and unrelated mutations while
permitting bounded observational calls and separately authorized
reconciliation/compensation needed to establish truth; it is not an authority
expansion. `CANCELLED` is terminal only after in-flight effect reconciliation
and an immutable cancellation report.

### 9.7 Event classification table

| Observed event | Default program decision | When it becomes a stop |
|---|---|---|
| Test or CI failure | Reproduce, repair, verify, record, continue | Repair requires out-of-scope effect or hard budget extension |
| B.1/D.2 review requests changes | Consolidate, run B.3/D.3 materiality adjudication, batch only accepted material blockers, then run one exact-target delta if warranted | Material product decision lies outside policy, budget is exhausted, or an exceptional extra round lacks an external grant |
| D.5 product verifier requests changes | Close/fail the work unit or route to a matching externally authorized successor; never loop backward through D.3 | No active successor authority exists |
| Post-D.5 evidence/test-harness defect | Preserve failed runs; apply only a separately authorized narrow correction, invalidate affected evidence, and re-run its exact gates | Correction touches product semantics, exceeds its grant, or needs another product round |
| Provider/route refusal | Reroute; use warning-only fallback only when the named external exception is active | Required assurance cannot be obtained and no authorized honest fallback exists |
| Circuit breaker trips | Close that route/work unit; classify successor or terminal policy | Continuing needs a new budget grant or prohibited route |
| Work-unit budget exhausted | Preserve exhaustion; close unit; open only a successor matching an externally preauthorized and activated rule | No matching active external successor grant/policy exists |
| Stale/falsified premise | Invalidate dependent state; replan and re-review only under an exact externally approved source-precedence/decision rule | No such rule, irreconcilable sources, or objective/scope change |
| Material architecture/product fork | Apply only an exact externally approved decision rule, then invalidate/re-review affected evidence | No matching rule or decision exceeds its scope |
| Dirty ambient checkout | Isolate in a dedicated worktree and continue | Safe isolation cannot be established without destructive cleanup |
| Context/account transfer | Freeze exact state; resume only if grant transfer binding and author lineage both verify | Executor/account transfer is not allowed or checkpoint integrity cannot be established |
| Generated merge conflict | Regenerate and verify | Resolution changes non-generated semantics outside policy |
| Non-generated merge conflict | Invoke an externally authorized integration rule; invalidate and re-review the resulting tree | No precedence rule, merge grant, or material decision policy exists |
| External dependency pending | `WAIT` with authority retained | Dependency resolution changes scope or grant expires |
| Failed external workflow | Reconcile actual mutations before retry/reversal | State cannot be determined or reversal needs new authority |
| Grantable but withheld credential, spend, legal, destructive, or live action | `STOP_FOR_AUTHORITY` or declared steward `WAIT` | Until a valid external grant and activation exist |
| System/tool/program-prohibited effect | Replan without the effect or fail truthfully | Never converted into permission by user-response inference |
| Required terminal evidence missing | Produce or measure it; otherwise report `NOT_MEASURED` | Evidence cannot be produced within contract and is terminal-required |

“Request changes,” “red CI,” and “reviewer unavailable” are therefore inputs to
the controller, not permission questions. A B.1/D.2 verdict label is also not
canonical blocker status: B.3/D.3 must adjudicate exact findings before its
repair loop. D.5 follows its own terminal/successor rule.

## 10. Programs, work units, and governance profiles

Continuous execution should not force every work unit into one oversized
lifecycle or erase useful review boundaries. The program chooses a declared
profile for each node.

### 10.1 Full lifecycle

The default for product, security, framework, and other substantive changes.
It preserves Phase 0/A/B/C/D/merge/E, strict role separation, review budgets,
and all required receipts.

### 10.2 Program milestone lifecycle

Several tightly coupled implementation grains may share one reviewed milestone
when the spec declares their combined judgment surface. Intermediate commits
remain visible, but formal board gates occur at named milestone boundaries.
This profile must not be selected merely to avoid negative reviews.

### 10.3 Mechanical or records-only lifecycle

For exact-SHA records, generated indexes, checkpoint packets, or other bounded
non-product surfaces. It uses proportionate verification and cannot silently
certify product behavior.

### 10.4 Human-held live-operation node

The program prepares inputs and waits for a named steward or authorized system
to perform the effect. The node's completion evidence comes from the
authoritative provider/object, not from an LLM assertion.

### 10.5 Profile constraints

- The program contract names each profile before execution or uses a reviewed
  expansion rule.
- Minimum assurance follows risk and artifact type, not convenience.
- strict-P3 semantics and family cardinality remain unchanged.
- A provider-limited path changes certification state honestly; it does not
  relabel a weaker profile as strict-P3, and it is available only under an
  active external `provider-limited-review-exception` grant.
- `full_lifecycle` is certification-eligible only after the unchanged predicate
  passes. A milestone profile is eligible only if it maps an exact combined
  judgment surface to every unchanged review/receipt requirement. A
  mechanical/records-only profile is never product or strict-P3 certification.
- Allowed claim vocabulary is profile-bound: product implementation,
  repository records closure, provider-limited warning-only review, and
  strict-P3 certification remain distinct claims.
- A single program may mix profiles while preserving separate state axes.

## 11. Durable state, checkpoints, and resumption

The existing v2 state spine should be extended with a program layer, not
replaced.

### 11.1 Minimum checkpoint

A resumable checkpoint records:

- program, contract version, and authority grant hashes;
- repository, branch, upstream, commit, and tree coordinates;
- complete worktree inventory, ownership, expected lifetime, and scoped dirty
  state;
- active work unit, lifecycle phase, and completed predicates;
- product/integration/assurance/strict-P3/live/authority axes;
- cumulative program, work-unit, phase, route, and tuple budgets;
- open findings and their stable identities;
- last-green and accepted-red witnesses;
- in-flight dispatches/effects and their idempotency keys;
- author/orchestrator lineage across sessions;
- unresolved external dependencies and watcher predicates;
- the next legal controller action and why no stop predicate holds;
- any uncertainty requiring reconciliation before further effects.

### 11.2 Freeze

Freeze is an internal recovery action, not necessarily a program stop. It writes
the checkpoint, prevents new effects, and establishes whether in-flight
operations completed, failed, or remain unknown.

### 11.3 Resume

Resume verifies the contract, authority, exact repository state, budget ledger,
and provider operations. It does not trust the checkpoint's prose summary when
mechanical state disagrees. If the expected tree has moved, the controller
reconciles or invalidates affected evidence before continuing.

### 11.4 Idempotency and duplicate prevention

Every effect gets a stable operation key. Retrying after interruption first
asks the adapter whether that key already produced a provider object or
mutation. Unknown is a first-class result; it is never assumed to mean “did
nothing.”

### 11.5 Author lineage

Account or model-session transfer preserves the logical implementation author
lineage. It cannot manufacture an independent review family. The checkpoint
records both logical role continuity and actual executor identity; permission
still depends on the separate grant-transfer binding in Section 8.3.

## 12. Autonomy budgets and circuit breakers

The main safety control for continuous development is bounded search.

`company-os` provides a clear counterexample: one review loop consumed 21
iterations, nearly 28 hours, 84 internal agent seats, and 33 commits with no
product-file changes. The cause was not too much authority to edit; it was an
unbounded definition of “try again.”

### 12.1 Required budget dimensions

- target and hard maximum review rounds;
- per `(work-unit, phase, role, family)` tuple attempts;
- falsification batches;
- elapsed wall time;
- compute/cost where available;
- changed files/lines or other search-surface proxy;
- product additions versus support/evidence-only additions;
- model/agent-seat count, commit count, and material-blocker trend;
- proof-layer level and assurance gained per round;
- concurrent workers and provider operations;
- successor count and program-wide cumulative ceiling.

### 12.2 Dispatch transaction and attempt consumption

Target rounds, tuple attempts, and pre-spend reservations are different
counters. All non-mutating readiness/capability checks occur before the atomic
claim. The controller then checks and durably claims a tuple attempt before
wrapper dispatch. Once that claim commits or wrapper dispatch begins, failed,
aborted, empty, no-verdict, shape-invalid, verifier-rejected, and timed-out
outcomes consume the tuple budget even if the provider binary never starts or
no receipt is produced. A provider-free readiness probe that proves a route
unavailable before the claim consumes zero attempts. Finding identity supports
convergence analysis but never partitions or resets this tuple budget.

Before and after every review dispatch or falsification batch, the controller
emits a cumulative budget report and reconciles it against append-only intent,
result, attempt, and receipt history. Exhaustion must produce a machine-readable
nonzero `review-budget-exhausted` refusal before provider invocation. A model's
belief that another try is useful cannot bypass that transaction.

### 12.3 Initial plus delta review

The default should be one full initial review and one delta review of the
adjudicated repair. Every B.1/D.2 finding first passes through B.3/D.3; only
accepted material blockers are batched for repair. A D.5 product rejection
closes/fails the work unit or routes to an externally authorized successor; it
does not reopen D.3. A third B/D review round always
requires a new external grant naming the phase, exact SHA/tree, one reproduced
material defect class, and exactly one extra round. No fourth round is allowed
under that grant. A newly exposed surface triggers rescope/split or an authority
request; it is not self-authorizing. Every round states what changed and why the
prior round did not already cover it.

### 12.4 Stable finding identity

Breakers operate on unresolved defect classes, not adjacent artifact IDs. A
reviewer cannot evade convergence accounting by renaming the same issue. New
material findings remain possible, but their materiality must be demonstrated.

### 12.5 Materiality

Before reopening a loop, the controller asks whether the finding:

1. names the exact violated invariant;
2. names the exact product, security, custody, boundary, oracle, or
   implementability seam;
3. supplies an executable reproducer, trace, or semantic contradiction;
4. shows plausible in-scope impact not already excluded by the primary proof.

Non-duplication with an existing finding and projected cost versus remaining
budget are secondary triage checks; they do not replace the four-part
materiality proof.

Style preferences and speculative completeness do not automatically reopen a
closed assurance surface.

### 12.6 No hidden reset

Exhausted counters are immutable historical facts. An externally preauthorized
successor has a new work-unit ID, issue/evidence boundary, rationale, and budget.
Creating an issue supplies identity and accounting, not authority; the
successor must match an active external successor grant or a program policy that
was itself externally approved and activated. The old unit stays failed or
exhausted. A budget extension is a new, externally sourced, non-renewing
capability grant with explicit scope, activation, and retirement.

### 12.7 Breaker result

A breaker closes a search route. The program controller then chooses among:

- alternate authorized mechanism;
- honest degraded assurance state;
- matching externally preauthorized and activated successor;
- wait for a modeled dependency;
- stop for a new budget or authority grant;
- terminal program failure.

It does not automatically mean “ask the user what to do next.”

## 13. Evidence, provider truth, and negative witnesses

### 13.1 Typed operation grain

The operation ledger should distinguish at least:

- program transition;
- work-unit transition;
- dispatch and model attempt;
- provider run, job, build, or deployment;
- receipt and verification;
- refusal and timeout;
- mutation and no-op;
- reversal/compensation;
- human/steward action;
- correction or supersession.

Counting documents or declared seats is not the same as counting executed,
receipt-bearing operations.

Every program metric must name its cohort, denominator, time/coordinate
boundary, inclusion/exclusion rule, and overlap policy. Run, job, build,
attempt, receipt, mutation, reversal, and human-action populations may overlap
and must not be summed as though they were disjoint. Corrections preserve the
original reported value and append the corrected ontology/result.

### 13.2 Provider authority joins

When a provider is authoritative for an effect, a repository record must join
to an immutable provider object: run/job/build/deployment ID, digest, review
object, approval object, or equivalent. Repository metadata may explain or
index provider truth; it cannot override it.

A fake, mock, emulator, or local harness must publish a versioned provider-
parity contract. It identifies whether it models retirement, optimistic
readiness, zero-traffic revisions, asynchronous settlement, IAM-condition
support, deletion protection, approval semantics, and other known drift
surfaces. “Green against a fake” may certify only the declared parity surface,
not the real provider behavior it omits.

Each live adapter must also publish a versioned drift-surface coverage registry
with observed, current, and desired projections for every required provider
field plus a closure check over registry completeness. A field absent from the
registry cannot be proven clean; a provider field added or changed without a
registered projection fails coverage rather than silently producing
`clean: true`.

### 13.3 Non-vacuity

Every important positive control needs a negative or sensitivity witness. A
test that passes only on the repaired tree proves less than a test that also
fails on the pre-fix or planted-failure tree for the intended reason.

Where practical, gates should use a typed assertion DSL with executed mutation
witnesses. Free-form shell remains possible but carries a weaker assurance
classification because its substrate, parsing, and failure semantics are less
constrained.

Examples include:

- replaying a historical `base..reviewed_tip` range in a detached worktree and
  demonstrating that a relevant planted or known-bad mutation fails there;
- asserting an accepted-red fixture stays red;
- planting a known-invalid approval or receipt and observing rejection;
- demonstrating an exact-digest mismatch fails before deployment;
- proving a verifier observes a real provider tuple rather than an empty
  population.

High-assurance replay should also run from a clean clone/worktree on a
separately trusted runner with content-addressed prompt/input, raw output,
stderr, artifact, environment, and attested receipt records. Provider joins
establish external-object truth; they do not alone establish independent
execution or receipt authenticity.

### 13.4 Failed workflows may mutate

The controller never infers no mutation from a failed status. It separately
records traffic, provider state, resource mutation, and reversal. Before retry,
it reconciles actual state and either continues from it or performs an
authorized compensating action.

### 13.5 Exact identity and rollback/roll-forward

Build and deployment evidence binds to content identity, preferably exact
digest rather than a movable tag. A reversal records what was restored and the
provider coordinate proving it. A subsequent roll-forward is a distinct
operation, not a rewritten history.

### 13.6 Preserve strict-P3 meaning

Program Mode may improve scheduling and make honest fallback less disruptive,
but it must not change what strict-P3 certifies. The preserved core requires
verified receipt evidence from at least three distinct non-author families
across B.1/B.2/D.2/D.5, provider-distinct adversarial evidence, verifier-derived
trust, no undeclared self-review, and one-role-per-session separation. Program
scheduling, account transfer, or advisory routes cannot manufacture any of
those facts.

A “delta review” remains a complete authorized board round over the exact delta
and affected judgment surface; it is not permission to use fewer required
seats. Budget exhaustion can stop autonomous search, but it cannot convert an
unresolved blocker, missing receipt, or failed verifier into approval.
Provider-limited evidence stays provider-limited. A dedicated scoped gate may
establish a different fact, but the generic verifier remains truthfully nonzero
when its own invariant is not met.

### 13.7 Terminal reconciliation

Before completion, the controller compares:

- program contract and tracker;
- Git commits, trees, branches, tags, and pull requests;
- declared reviews and actual receipt inventory;
- provider objects and repository joins;
- approval provenance;
- work-unit and program budgets;
- promised Phase E and final-approval artifacts;
- open findings, residuals, and reversals.

PR #26 exposed why this must be mechanical: a manifest could name final
approval and Phase E artifacts while those files were absent and its formal
`review_rounds` ledger stayed empty, even though separate comment-based
falsification occurred. A final narrative cannot cure that mismatch.

Terminal records must avoid self-reference. They distinguish the immutable
subject SHA/tree, the readiness/dispatch head, and the later final-records head.
Hosted run IDs and results are measured only after the readiness head exists and
are recorded in a descendant record; no commit is required to contain its own
future provider coordinates.

### 13.8 Prompt, harness, and environment truth

An umbrella directive should compile into lean, stage-specific dispatches that
reference durable program documents. It should not become one ever-growing
static prompt. Adopter retros found that large repeated prompts exhausted
provider budgets while short document-first prompts remained operational.

The output contract must be presented before a provider call and validated at
the boundary. A shape-invalid artifact is not repaired by merely describing the
schema afterward. Raw transcripts and provider records should be retained when
the curated artifact omits relevant evidence; later extraction is recorded as
an append-only correction, not a silent rewrite.

Environment identity is part of evidence: interpreter/runtime version,
dependencies, invoked command, working tree, and relevant configuration. A
green command without non-vacuity or the intended environment proves less than
its label suggests. Review counts should therefore count validated receipts
and authoritative operations, not documents, declared seats, or session names.

## 14. Phase E as an executable learning loop

The framework already asks strong retrospective questions. v3 should add a
reviewed promotion path:

```text
observed lesson
  -> candidate invariant
  -> proposed framework primitive or policy
  -> mandatory negative witness
  -> reviewed adoption decision
  -> cross-program adoption and recurrence measurement
```

### 14.1 Machine-readable candidate register

Each Phase E may emit zero or more candidates with:

- source program/work-unit and immutable evidence;
- defect or success pattern;
- recurrence key and affected framework surface;
- proposed primitive, template rule, guard, or metric;
- falsifier and negative witness;
- expected benefit and potential overconstraint;
- disposition: proposed, accepted for experiment, adopted, rejected, or
  superseded.

### 14.2 No automatic doctrine by anecdote

The controller may carry a candidate into the next program's context, but it
cannot silently make it normative. Adoption requires framework review and an
executable witness. This prevents one unusual program from permanently
hard-coding an overfitted rule.

### 14.3 Recurrence measurement

Later programs record whether the same recurrence key appeared, whether the
primitive activated, whether it prevented or detected the issue, and what it
cost. Phase E then measures learning rather than merely collecting prose.

### 14.4 Evidence-preserving field-study method

For major framework research, v3 should adopt the useful PR #26 pattern:

1. freeze participant testimony and source hashes;
2. author independent synthesis as a child without editing the source packet;
3. run a separately recorded falsification/recomputation pass and authenticate
   its reviewer provenance when claiming family independence;
4. record corrections append-only;
5. integrate only after source, synthesis, and falsification coordinates are
   stable.

This separates experience from interpretation and makes later disagreement
auditable.

## 15. Conceptual framework interfaces

Exact CLI syntax is not decided here. The framework nevertheless needs a
coherent public surface roughly equivalent to:

```text
llm-dev program init       # compile a proposed contract
llm-dev program validate   # validate graph, authority, budgets, and witnesses
llm-dev program status     # report all state axes and open operations
llm-dev program next       # explain the deterministic next legal action
llm-dev program drive      # execute authorized actions until wait/stop/terminal
llm-dev program checkpoint # freeze durable state
llm-dev program resume     # reconcile and continue from a checkpoint
llm-dev program verify     # verify program and work-unit invariants
llm-dev program reconcile  # compare repository/provider/tracker/evidence state
llm-dev program cancel     # revoke future execution and reconcile in-flight work
llm-dev program report     # emit terminal or authority-request handback
```

`status` and `next` should work read-only before autonomous `drive` is enabled.
Every mutating command should support dry-run/decision explanation and emit the
same controller decision that an automated host would consume.

The conceptual API should also expose:

- validate contract;
- ingest externally signed/recorded authority grant or revocation;
- observe event;
- evaluate guards;
- plan next effect;
- commit effect result;
- freeze/resume;
- reconcile;
- generate steward request or terminal report.

Hosts may wrap these operations, but they should not reimplement their
semantics differently in every adopter repository.

## 16. Compatibility and migration

### 16.1 Legacy behavior

A v1/v2 deliverable manifest translates to a single-node program using the
legacy adapter: a defined decision table that preserves current checkpoint,
halt, merge, and resumption behavior. Existing authority boundaries, receipts,
and strict-P3 verdicts remain unchanged unless the adopter explicitly selects
Program Mode with a valid authority contract.

### 16.2 Prompt compatibility

Template 24 remains useful as a human-readable export and compatibility launch
surface. In v3 it should be generated from the program contract rather than
serving as the only machine-readable source of truth.

### 16.3 State migration

The v2 run-state and evidence tables remain canonical inputs. v3 adds program,
grant, graph, budget, effect, checkpoint, and reconciliation records plus links
to existing run/dispatch/attempt/receipt IDs. Historical receipts are not
restamped or upgraded into new assurance.

### 16.4 Controller boundary

The v2 “no engine embedded” rule remains true for v2. v3 intentionally revisits
it. The recommended target is a small deterministic reference controller and
headless driver in the framework, with model/provider/host adapters outside the
kernel. This avoids both extremes: another prose-only contract and a monolithic
provider-specific agent platform.

### 16.5 Default flip

Program Mode should remain opt-in until shadow decisions match expected
framework decisions across the acceptance corpus, recovery tests pass, and at
least two adopters complete end-to-end repository-only pilots, including at
least one strict-P3-capable program that actually satisfies the unchanged core
predicate. Two provider-limited pilots are not enough for a default flip or
general-availability assurance claim. The v3 release may ship Program Mode
without making every legacy invocation autonomous.

## 17. Delivery sequence

This proposal recommends staged implementation with explicit evidence at each
stage.

### Wave 0 — Contract and decision-table freeze

- settle program, authority, budget, checkpoint, and event semantics;
- map every current halt to continue, wait, stop, or terminal behavior;
- state precedence between v2 work-unit FSM and v3 program controller;
- build fixtures from the `company-os` and stanza failure histories.

### Wave 1 — Read-only compiler and shadow controller

- compile existing handoffs into proposed program contracts;
- implement `validate`, `status`, and `next`;
- compare shadow decisions with actual lifecycle history;
- prohibit effects.

### Wave 2 — Durable program state and resumption

- add graph, grant, budget, checkpoint, operation, and reconciliation records;
- implement freeze/resume and author-lineage checks;
- prove crash safety, idempotency, and duplicate prevention.

### Wave 3 — Repository-only autonomous drive

- allow isolated worktrees, scoped edits, tests, reviews, repair, commits,
  pushes, and draft-PR updates when explicitly granted;
- resolve/bootstrap the pinned framework deterministically in a fresh worktree
  without mutating the shared checkout;
- retain D.6/live/steward checkpoints as declared;
- run two-adopter pilots.

### Wave 4 — Multi-work-unit and multi-repository programs

- add DAG scheduling, dependency watches, program integration checks, bounded
  concurrency, and externally preauthorized/activated issue-backed successor
  semantics;
- prove exact continuation after work-unit failure and budget exhaustion.

### Wave 5 — Provider joins and human-held effects

- add authoritative provider adapters, immutable joins, uncertain-effect
  reconciliation, steward checkpoints, reversal records, and post-publication
  reconciliation;
- add route-readiness diagnostics, one-shot dry-run refusal composition,
  versioned fake/provider-parity declarations, clean-clone trusted replay, and
  receipt attestation;
- keep production mutations opt-in and separately authorized.

### Wave 6 — Phase E promotion and default-readiness review

- add candidate-invariant registry and recurrence metrics;
- measure interruption reduction, budget use, repair convergence, assurance,
  and false continuation/false stop rates;
- decide whether any invocation profile should default to Program Mode.

Each wave receives its own lifecycle, review, negative witnesses, and Phase E.
No wave inherits permission to execute the next wave's higher-risk effects.

## 18. Acceptance scenarios

The implementation is not complete until the following scenarios are
mechanically demonstrated.

### 18.1 Continuation and repair

1. A test fails, the defect is reproduced, repaired, falsified on the pre-fix
   tree, verified on the new tree, and the program continues without user input.
2. A B.1/D.2 review returns `Request changes`; stable finding IDs, budget
   consumption, B.3/D.3 materiality adjudication, accepted-blocker batching,
   delta repair, and any warranted complete redispatch are recorded without
   treating the label itself as a repair command or permission request.
3. A provider route refuses; the controller reroutes or records degraded
   assurance only under an active named provider-limited exception. Without
   that grant it enters the declared wait/authority path while preserving
   truthful strict-P3 state.
4. A stale premise invalidates downstream work; under a matching externally
   approved decision rule, affected evidence is revoked, the plan is recomputed
   within scope, and only affected surfaces are re-reviewed. Without that rule,
   the program enters `STOP_FOR_AUTHORITY`.
5. A dirty shared checkout causes isolated-worktree creation, not destructive
   cleanup or unnecessary program stop.

### 18.2 Wait and resume

6. A steward-held merge causes `WAIT`; after the exact merge appears, the
   program automatically reconciles and completes Phase E.
7. A context or account transfer resumes from exact SHA/tree only when the
   grant's principal/executor transfer rule verifies, preserves the same author
   lineage, and does not create a fake independent reviewer.
8. An external dependency remains pending across process restart; authority is
   retained, expiry/revocation is honored, and no duplicate effect occurs.

### 18.3 Budgets and successors

9. A review breaker closes an unproductive route after its cumulative limit.
10. A failed work unit remains budget-exhausted while a distinct successor
    opens with its own ID and budget only under a matching active external
    successor grant or externally approved/activated program policy; issue
    creation alone is rejected as authority.
11. The controller rejects any session-authored attempt to reset counters,
    extend a grant, or widen scope.

### 18.4 Authority

12. A repository-only program edits, tests, reviews, commits, and updates a
    draft PR under one grant without repeated confirmation.
13. The same program rejects credentials, billing, destructive cleanup, and
    production mutation because those effects were withheld.
14. Revocation prevents new effects immediately and reconciles in-flight
    operations.
15. An exact reviewed-head merge proceeds automatically only when an external
    grant matches repository, PR, base/head/tree, method/topology, D.6,
    coverage, assurance state, expiry, and the immediately revalidated
    branch-protection/ruleset/approval snapshot; a different head, policy drift,
    or repository-policy mutation is rejected.

### 18.5 Provider and evidence truth

16. An exact-digest deployment succeeds; a tag/digest mismatch fails before
    mutation.
17. A failed workflow that already mutated state is reconciled and reversed or
    continued explicitly before retry.
18. A positive verifier passes on the repaired tree and fails on a planted or
    historical bad tree for the intended reason.
19. A receipt that disagrees with authoritative provider state cannot certify
    the effect.
20. Missing population totals emit `NOT_MEASURED` and cannot be converted into
    a completion percentage.

### 18.6 Terminal reconciliation and compatibility

21. Reconciliation catches a declared-but-missing final approval, Phase E
    artifact, review round, provider object, or reversal.
22. Program completion requires both terminal positive and negative witnesses
    plus an allowed-residual decision.
23. strict-P3 fixtures produce identical core certification verdicts under the
    legacy and v3 paths.
24. A v2 manifest retains its existing halt/merge behavior unless Program Mode
    is explicitly selected.
25. Operation-ledger events cannot be counted as review evidence without valid
    evidence receipts and verifier-derived trust.

### 18.7 Controller, budget, and adapter hardening

26. A provider-executed, shape-invalid/verifier-rejected attempt consumes its
    tuple budget, as does any failure after the durable pre-spend claim even if
    the provider binary never starts; a provider-free unavailable probe before
    claim remains at zero. All decisions reconcile against
    intent/result/receipt history.
27. Every dispatch emits cumulative pre/post budget state, and an exhausted
    tuple fails nonzero with `review-budget-exhausted` before provider spend.
28. A grant record without its separate activation fact authorizes nothing;
    activation preserves historical counters and the grant retires at its
    exact terminal condition.
29. One non-mutating preflight reports all static, identity, approval, quota,
    policy, countability, and breaker failures before credentialed compute or
    mutation.
30. A fake lacking declared parity for retirement, readiness, traffic,
    settlement, IAM conditions, or deletion protection cannot certify that
    omitted real-provider behavior.
31. A fresh isolated worktree resolves the pinned framework and passes
    preflight without modifying the shared checkout or assuming an existing
    `.llm-dev/framework` directory.
32. A typed gate passes on the subject and fails under an executed mutation; a
    clean-clone trusted replay emits a content-addressed attested receipt.
33. Program checkpoints, transfers, and integration evidence write only to the
    authorized program namespace and do not violate a work unit's path scope.
34. Subject, readiness, and final-record coordinates remain distinct; later
    provider run IDs are recorded without self-referential commit requirements.
35. An unknown effect enters `RECONCILE_REQUIRED`, and cancellation reconciles
    in-flight operations before terminal `CANCELLED`.
36. A checkpoint or grant replayed under another program, principal, host/tool,
    account, or expired anti-replay context is rejected before any effect.
37. A D.5 product `Request changes` closes/fails the unit or opens only a
    matching externally authorized successor; a narrow post-D.5 evidence
    correction preserves failed runs, invalidates affected evidence, and never
    silently reopens product implementation.
38. A required provider field missing from or changed outside the versioned
    drift-surface registry fails reconciliation coverage; `clean: true` is
    rejected until observed/current/desired projections and closure exist.
39. A material product/architecture fork advances only through a matching
    externally approved decision rule; otherwise it enters
    `STOP_FOR_AUTHORITY` with the exact choice and affected evidence.

## 19. Risks and non-goals

### 19.1 Risks

**Authority confusion.** A verbose prompt may be mistaken for a grant.
Mitigation: immutable external grant references and a deterministic capability
check before every effect.

**Runaway repair.** Fewer human checkpoints can expose unbounded search.
Mitigation: cumulative multidimensional budgets, stable finding identity,
materiality tests, and non-renewing breakers.

**Unsafe resumption.** A checkpoint may be stale while external state changed.
Mitigation: exact coordinates, provider reconciliation, effect idempotency, and
an explicit unknown state.

**Assurance collapse.** Program speed may pressure teams to treat fallback as
certification. Mitigation: separate state axes and unchanged strict-P3 meaning.

**Controller/model confusion.** A model may persuade itself that an action is
legal. Mitigation: policy and transition decisions live in deterministic code;
the model supplies proposals and observations.

**Overfitting two adopters.** The evidence comes from related repositories and
one operator. Mitigation: opt-in shadow mode, falsification fixtures, and
cross-program recurrence measurement before default changes.

**Framework bloat.** The framework could become a provider platform.
Mitigation: keep the canonical kernel small and adapter-driven; provider
credentials, deployment systems, and UIs stay outside.

### 19.2 Non-goals

v3 does not propose:

- unbounded or irreversible autonomy;
- implied credential, spend, legal, destructive, or production authority;
- weakening strict-P3, reviewer independence, receipt trust, or role separation;
- one model session that must remain alive for the whole program;
- claiming every provider can support every effect;
- erasing failures, exhausted budgets, or historical evidence;
- automatic normative adoption of every Phase E lesson;
- replacing Git/provider truth with a framework narrative;
- forcing all adopters into Program Mode on day one;
- deciding the final storage schema, programming language, or host UI in this
  umbrella proposal.

### 19.3 Rejected alternatives

**A larger one-shot prompt only.** This repeats the current failure: authority,
state, and stop meaning remain locally reinterpretable.

**Host-only controllers.** This preserves divergent semantics and duplicated
work across adopter repositories—the v3 trigger already observed.

**One monolithic program lifecycle.** This reduces review ceremony but also
removes useful work-unit assurance and failure isolation.

**Ask at every gate.** This is the current over-stopping problem and turns the
user into a manual scheduler.

**Remove stop rules.** This trades interruption pain for uncontrolled authority
and is inconsistent with both field studies.

## 20. Semver decision

### 20.1 Proposal publication

Adding this proposed document alone requires no release bump. It is not a
runtime, template, manifest, or authority change.

### 20.2 Full implementation

The complete design should target **v3.0.0** because it changes:

- the normative meaning and routing of many lifecycle halts inside Program Mode
  and generated one-shot contracts, while retaining old behavior only through a
  legacy adapter;
- the one-shot handoff from prose contract to executable program;
- manifest/state contracts through program, grant, graph, budget, and effect
  objects;
- the current framework/engine boundary;
- D.6/merge/Phase E continuity semantics;
- cross-work-unit and cross-repository ownership;
- public CLI and host integration contracts.

The roadmap explicitly requires a major bump for breaking template or manifest
contracts, and its speculative v3 trigger is real multi-repository duplication.
Both tests are met. Program Mode may still be opt-in at first; a compatibility
adapter does not make the intentionally superseded v3 contracts into v2
contracts.

### 20.3 Optional v2 experiment

A **v2.2.0** experiment is defensible only if it is fully additive and opt-in:

- read-only compiler and shadow controller first;
- no change to legacy stop, merge, strict-P3, or authority defaults;
- repository-only effects behind an explicit experimental profile;
- v2 manifests continue to behave byte-for-byte as before;
- no claim that the v3 program contract is stable.

It should not consume v2.1.0, whose semantics and board debt are already
represented in current roadmap/spec work. It should also not be called a patch:
even an opt-in controller is a significant new capability.

## 21. Evidence limits and open decisions

### 21.1 Evidence limits

- PR #18 does not commit the exact initiating directive or canonical plan; it
  preserves host-local source hashes. Its report freezes a mid-program state.
- PR #26 does not contain the exact umbrella prompt or full execution
  transcript, so causal claims about prompt wording remain inference.
- Each PR is an uncontrolled single-program study; both come from the same
  repository/operator context and are not independent controlled comparisons.
- PR #26 reviewer-family attribution is recorded but not independently
  authenticated through separate GitHub identities; strict-P3 was not
  certified.
- Stanza main after PR #26 closes some operational residuals from the frozen
  `c56fc9c8da4eceeecc8a27b4f2c1dc8d0d905674` baseline, but the Phase 2
  manifest's formal review-ledger/final-approval/Phase E gap remains relevant
  evidence for terminal reconciliation.
- The full founder-source attachment referenced by `company-os` was no longer
  available at its recorded host path. This proposal relies on the
  repository-owned authorization excerpt and exact lifecycle records.
- The newest `company-os` P2A/P2B evidence was on an active remote branch, not
  merged main, when inspected.
- The current framework's full verification suite was not green in the local
  audit environment because `/opt/homebrew/bin/python3` 3.14.6 lacked PyYAML
  and no project virtual environment was active. Shell validation and many
  dependency-free fixtures passed; this is environment evidence, not a product
  verdict.

### 21.2 Open implementation decisions

The following belong to Phase A design work, not this umbrella decision:

- exact program-manifest schema and migration format;
- whether the reference controller is Python, another language, or a generated
  transition table consumed by multiple runtimes;
- signing/authentication method for external authority grants;
- canonical finding-identity and materiality algorithms;
- default budget values by risk/profile;
- scheduler/concurrency strategy;
- adapter protocol for GitHub, CI, build, and deployment providers;
- watcher ownership and expiry behavior for long waits;
- which repository-only merge classes, if any, may default to automatic after
  pilots;
- defaulting criteria for Program Mode after shadow evaluation.

These open decisions do not change the central architecture: a program contract
and deterministic authority-aware controller must exist above the lifecycle.

## 22. Recommendation

Approve this document as the v3 umbrella proposal and open a bounded Wave 0
design lifecycle.

The Wave 0 implementation prompt should not ask an agent to “be more
autonomous.” It should require the agent to turn the evidence in this proposal
into executable contracts for:

1. program state and terminal evidence;
2. externally sourced, non-self-expanding authority;
3. continue/wait/stop/complete decisions;
4. work-unit failure versus program terminality;
5. cumulative budgets and governed successors;
6. checkpoint, resumption, effect idempotency, and reconciliation;
7. provider truth, negative witnesses, and separate assurance axes;
8. Phase E lesson promotion and recurrence measurement;
9. externally approved decision rules—or mandatory authority stops—for
   falsified assumptions and material product/architecture forks.

The guiding sentence for v3 should be:

> **Inside valid program authority, continue through ordinary failure; wait
> without surrendering authority; stop only when the next required action needs
> a genuinely new grant or the program has reached a declared terminal state.**
