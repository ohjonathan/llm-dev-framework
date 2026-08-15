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
  - v3-program-mode-field-evidence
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
  - docs/v3/v3-field-evidence.md
  - docs/v2/v2-proposal.md
  - docs/v2/loop-engineering-control-plane-proposal.md
  - docs/v2/goal-mode-integration-proposal.md
  - docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md
---

# LLM Dev Framework v3: Program Mode

> **Status banner.** This is a proposal, not an authority grant or an
> implementation. It changes no current runtime, merge rule, live-operation
> permission, or strict-P3 result. `PROVENANCE.md` classifies it as
> non-normative until a reviewed release lifecycle adopts it.
>
> **Thesis.** One-shot development is a compiled, resumable program: a terminal
> objective, governed work graph, externally verifiable authority, deterministic
> transition reducer over governed events, cumulative budgets, and immutable
> evidence. Inside that envelope, ordinary failures route to bounded repair,
> rerouting, or an authorized successor; they do not become permission requests.

## Table of contents

1. [Executive decision](#1-executive-decision)
2. [Research basis and evidence boundary](#2-research-basis-and-evidence-boundary)
3. [What one-shot means](#3-what-one-shot-means)
4. [Current framework gap and supersession](#4-current-framework-gap-and-supersession)
5. [Program Mode principles](#5-program-mode-principles)
6. [Proposed architecture](#6-proposed-architecture)
7. [Program contract](#7-program-contract)
8. [Program-level authority](#8-program-level-authority)
9. [Continue, wait, stop, reconcile, and terminate](#9-continue-wait-stop-reconcile-and-terminate)
10. [Work units and governance profiles](#10-work-units-and-governance-profiles)
11. [Event history, checkpoints, and resumption](#11-event-history-checkpoints-and-resumption)
12. [Autonomy budgets and circuit breakers](#12-autonomy-budgets-and-circuit-breakers)
13. [Evidence and provider truth](#13-evidence-and-provider-truth)
14. [Phase E learning loop](#14-phase-e-learning-loop)
15. [Framework interfaces](#15-framework-interfaces)
16. [Compatibility and migration](#16-compatibility-and-migration)
17. [Delivery sequence](#17-delivery-sequence)
18. [Semantic acceptance intents](#18-semantic-acceptance-intents)
19. [Risks, non-goals, and alternatives](#19-risks-non-goals-and-alternatives)
20. [Semver and roadmap decision](#20-semver-and-roadmap-decision)
21. [Evidence limits and open decisions](#21-evidence-limits-and-open-decisions)
22. [Recommendation](#22-recommendation)

---

## 1. Executive decision

Add a first-class **Program Mode** above the existing per-deliverable
Phase 0/A/B/C/D/merge/E lifecycle. The current lifecycle remains the governed
kernel for one work unit. Program Mode owns the larger objective, graph,
authority, budgets, cross-unit evidence, and terminal contract.

The intended operating equation is:

```text
one externally authorized umbrella contract
  + many native work units, attempts, reviews, repairs, waits, and resumptions
  + steward action only at declared authority or product-decision boundaries
  = continuous governed development
```

This is bounded autonomy, not authority by implication. Humans retain every
credential, spend, destructive, legal, live, merge, or product choice the
selected contract withholds.

The existing roadmap trigger—duplicated friction across two or more adopter
repositories—has fired across the related `company-os` and
`stanza-deployment-platform` programs. Firing the trigger reopens the roadmap;
it does not silently adopt the old speculative candidate list. This proposal
replaces that list with Program Mode as the proposed v3 scope. Older candidates
remain deferred unless a reviewed roadmap update carries them forward.

## 2. Research basis and evidence boundary

The full coordinates, file inventory, measurements, and attribution limits are
in [the non-normative field-evidence record](v3-field-evidence.md). The
decision-relevant observations are:

- current `llm-dev` is a strong work-unit kernel but has no executable program
  controller or program CLI;
- both adopter programs built a controller above it from one umbrella
  directive, Git history, trackers, receipts, and explicit human-held limits;
- continuous repository authority coexisted with withheld live, secret,
  destructive, spend, and product-decision authority;
- ordinary CI/review failures were repeatedly at risk of being mislabeled as
  program stops;
- durable program state and terminal reconciliation were reconstructed from
  prose and could drift from actual repository/provider state;
- safe continuation depended on hard cumulative budgets, not repeated
  conversational checkpoints;
- repository records could not synthesize provider truth, reviewer
  independence, merge authority, or missing lifecycle evidence.

Evidence is classified as **observed** repository/provider fact, **reported**
testimony or attribution, **inferred** causality/generalization, and **proposed**
framework design. The studies are related, uncontrolled, and non-certifying.
They justify a proposal and shadow experiment, not a default flip.

## 3. What one-shot means

A one-shot program begins with one umbrella contract and may contain many work
units, sessions, accounts, commits, PRs, builds, failures, reviews, waits,
resumptions, and explicit steward actions. It remains one shot because ordinary
next actions do not require a new task definition or permission grant.

```text
failure != permission request
```

Failure is an observation. The controller classifies it against the accepted
event contract, authority, prerequisites, and cumulative budgets, then routes
repair, retry, fallback, successor, wait, reconcile, stop, or termination.

One-shot does not mean one prompt string, one process, one attempt, one model
authoring and certifying itself, unbounded retries, implied credentials, or
silence-as-consent. When new authority is required, the program pauses with an
exact request and remains resumable; it does not falsely complete or lose its
already valid authority.

## 4. Current framework gap and supersession

The missing abstraction is an authoritative program contract whose typed
routing obligations compile into a total decision table, not more emphatic
prompt prose.

| Current rule or asset | Program Mode decision | Preserved boundary |
|---|---|---|
| v2 names state but embeds no engine | v3 owns program semantics and a headless reference driver/runtime SPI | Host credentials, UIs, schedules, and provider wiring remain pluggable |
| Template 24 is the prompt-level one-shot contract | Program contract is canonical; Template 24 becomes an export/legacy launch surface | Legacy invocations retain current behavior |
| User routing halts and has no auto-resume | A declared dependency enters `WAIT`; resume revalidates authority | Scope/authority change still stops |
| Template 24 S1 falsified premise routes to user | Replan only through an exact externally approved source/decision rule | Otherwise `STOP_FOR_AUTHORITY` |
| Template 24 S3 architecture fork routes to user | Select only through an exact externally approved architecture rule | Otherwise `STOP_FOR_AUTHORITY` |
| Merge is human-held by default | A selected profile may reference an exact-instance or pre-authorable class grant | No grant is inferred; legacy default remains human-held |
| Non-generated conflict halts | Resolve only under an exact integration rule and re-review the resulting tree | No self-authored precedence |
| Proposed v2 rejects autonomous indefinite loops | v3 permits continuous **bounded** programs | No unbounded loop, counter reset, self-renewal, or self-expansion |
| Provider-limited fallback requires its named exception | Program Mode may carry an externally activated exception | Route failure cannot synthesize it or strict-P3 |
| strict-P3, P1/P10, receipt trust | Unchanged | Scheduling cannot manufacture evidence or independence |

The current promise that one orchestrator owns work through Phase E conflicts
with a universal stop at exact merge. Program Mode resolves this honestly in
two ways: an exact-head merge remains a per-instance steward grant after the
head exists, or a steward may pre-authorize a mechanically defined merge class.
If neither grant exists, the program waits with authority retained and resumes
post-merge reconciliation/Phase E after observing the steward action.

## 5. Program Mode principles

- **V3-PROG-01 — Terminal objective.** A slice, verdict, merge, or failed attempt
  is intermediate unless the contract names it terminal.
- **V3-PROG-02 — External authority.** The program may use, attenuate, consume,
  or retire authority; it may never mint or widen it.
- **V3-PROG-03 — Continue by rule.** Authorized work advances when guards and
  budgets pass and no stop predicate holds.
- **V3-PROG-04 — Wait is not stop.** A modeled dependency may suspend work while
  authority remains valid and continues aging normally.
- **V3-PROG-05 — Work-unit failure is not program failure.** A failed unit stays
  failed while a matching externally authorized successor may continue.
- **V3-PROG-06 — Budgets, not checkpoints.** Search is bounded cumulatively by
  attempts, rounds, time, cost, surface, successors, and materiality.
- **V3-PROG-07 — Provider truth.** Repository claims cannot overrule an
  authoritative provider or replace negative witnesses.
- **V3-PROG-08 — Separate axes.** Product, integration, lifecycle, assurance,
  strict-P3, live, authority, and terminal states are not one boolean.
- **V3-PROG-09 — Replay-safe effects.** Every external effect is idempotent,
  reconcilable, compensatable, or explicitly uncertain.
- **V3-PROG-10 — Reviewed learning.** Phase E emits candidates; only reviewed
  adoption with a negative witness changes doctrine.

## 6. Proposed architecture

```mermaid
flowchart LR
    ST["Steward / external trust root"] --> GV["Canonical grant verifier"]
    RAW["Raw repository, provider, and model observations"] --> OL["Immutable observation log"]
    OL --> CG["Risk-tiered classification gate"]
    CG --> EV["Accepted governed-event stream"]
    EV --> RED["Deterministic transition reducer"]
    GV --> RED
    RED --> DL["Append-only controller decisions and transitions"]
    DL --> UF["Per-work-unit supervisory states"]
    UF --> JOIN["Derived program join, DAG scheduler, collision locks"]
    JOIN --> PLAN["Typed effect plan"]
    PLAN --> GV
    GV --> AD["Effect adapter preflight and execution"]
    AD --> RAW
    DL --> CP["Derived checkpoints and status views"]
    AD --> EVID["Separate evidence ledger and provider joins"]
    RT["Pluggable durable runtime"] --- EV
```

### 6.1 Compiler, classifier, and reducer

The compiler turns the umbrella directive and selected governance profile into
a versioned program contract. Validation proves graph integrity, complete event
coverage, explicit authority references, terminal witnesses, and finite
budgets before effects are possible.

An accepted governed event contains the raw-observation reference, mechanical
results, accepted classification, governing policy/version, and confidence or
disagreement record. It does not contain its own chosen transition. The reducer
emits a separate append-only decision/transition record binding the source
state; immutable contract, policy, and reducer versions; the exact
authority-validation snapshot/hash/freshness record; ordered guards; exact unit
target; program-overlay effect; and planned action or evidence.

Determinism applies to that reducer over the same accepted event stream, policy
version, authority snapshot, and reducer version. It does not apply to raw
model judgment. Materiality, stale-premise, and architecture-fork labels can be
wrong. Raw observations and accepted classifications therefore remain linked;
mechanical extraction runs first; high-consequence model classifications use a
conservative default and independent corroboration; disagreement enters a
narrow incident state.

### 6.2 Hierarchical execution

Each work unit has a supervisory state around the existing lifecycle kernel.
Program status is a derived join, not one scalar enum. Reconciliation
quarantines the affected unit and collision boundary; it becomes program-wide
only when authority, integration, evidence, or provider effects are shared.

The implementation orchestrator proposes work, repairs, and observations. It
does not decide its own authority, grant itself reviewer independence, or
rewrite controller policy.

### 6.3 Runtime and effect boundary

The framework owns domain events, the reducer, authority semantics, effect
contracts, and conformance tests. Timers, signals, persistence, scheduling,
cancellation, and compensation may use the current SQLite spine or a mature
durable-execution engine. Wave 0 must make that build-versus-adopt decision; the
umbrella does not preselect a language or vendor.

Adapters expose authority class, composed preconditions, idempotency,
provider coordinates, mutation semantics on every result class, reconciliation,
and compensation. Pre-dispatch readiness and post-dispatch outcome
classification are separate operations.

Two ledgers remain load-bearing: the operation/event ledger records every
accepted observation, controller decision, transition, and effect; the evidence
ledger records only verified assurance receipts. Canonical controller history
uses a controller-mediated append boundary outside the executor's rewrite
scope, or an equivalently tamper-evident/provider-backed log. The executor may
submit observations but cannot rewrite accepted events or decisions. Neither
ledger automatically proves the other's facts.

## 7. Program contract

The contract must semantically identify:

- program/version, objective, repositories, roots, pins, and source precedence;
- positive, negative, allowed-residual, failure, cancellation, and terminal
  witnesses;
- work graph, dependencies, governance profile, collision boundary, and
  successor/expansion policy;
- references to externally verifiable grants and activation facts;
- typed effect partitions and continuation rules;
- cumulative budgets and absolute ceilings;
- separate product, integration, lifecycle, assurance, strict-P3, live,
  authority, and terminal state axes.

Effects are `automatic`, `steward_checkpoint`, or `prohibited`.
`steward_checkpoint` is grantable but currently withheld. `prohibited` is
denied by contract or higher policy and cannot become legal through agent
inference. System/tool prohibition routes replan or truthful failure, not a
request pretending a user can override system policy.

Graph expansion and successors require matching externally approved and
activated rules. An issue or tracker row supplies identity and accounting, not
authority. Exact schema and candidate field mechanics belong to the
[Wave 0 charter](v3-wave-0-charter.md).

## 8. Program-level authority

### 8.1 Effective authority

```text
permitted effect =
  system/tool policy
  INTERSECT externally verified active grant and caveats
  INTERSECT program and work-unit scope
  INTERSECT current gate state
  INTERSECT unexpired cumulative budgets

executable effect = permitted effect INTERSECT runtime/provider capability
```

Capability limits feasibility; it never grants permission. Every layer may
narrow authority. Only an authorized external actor may widen it.

### 8.2 Trust root and validation

The authority root must live outside the executing principal's writable
domain: for example, a steward signature from a key unavailable to the agent or
a provider-verified approval/environment object from a distinct account.
Repository copies are caches or audit references only. A prompt, commit,
manifest exception, issue, or tracker row written by the agent cannot establish
issuer truth.

`VALIDATE_AUTHORITY` is the sole verifier of issuer trust, activation,
attenuation/caveats, subject/principal/executor/audience binding, anti-replay,
transfer, consumption, retirement, expiry, and revocation. Grant presence is
not activation. Exact authentication algorithms remain a Wave 0 design choice;
placement outside agent control does not.

Every effect preflight revalidates against a revocation observation no older
than the grant's declared maximum staleness. Long effects declare push/poll
observation, maximum interval, and cancel/drain/reconcile behavior. If freshness
cannot be established, no new effect starts. Irreversible or live effects
require a fresh provider-authoritative observation.

Process restart preserves authority only when the same binding verifies.
Account, host, tool, or executor transfer requires an explicit transfer caveat;
author lineage alone is not permission and never creates an independent review
family.

### 8.3 Merge capability

An **instance grant** is issued after a candidate exists and binds the exact
repository, PR, base, head/tree, method/topology, D.6/coverage/assurance facts,
policy snapshot, and expiry. It is a per-merge steward action.

A **class grant** may be pre-authored. It binds a program/PR/base selector,
lineage rule, contract and repository-policy versions, mechanical
D.6/coverage/assurance predicates, method, max use, and expiry. At consumption,
the current base OID, head/tree, method/topology, policy snapshot, and expected
resulting merge tree are bound atomically. The adapter then verifies the actual
provider merge result against that consumption record. Base, head, policy, or
result drift invalidates the consumption and enters reconciliation. A class
grant never claims prior exact-head review.

Neither grant permits branch-protection/ruleset/CODEOWNERS/approval mutation,
bypass, tag, release, deployment, secrets, billing, cloud, or production
effects. The legacy and recommended initial profile keep merge steward-held.
After observing a steward merge, the program revalidates, reconciles, and may
continue Phase E without a new task prompt.

### 8.4 Authority handback

`STOP_FOR_AUTHORITY` emits the exact effect/resource, unsatisfied predicate,
evidence and alternatives exhausted, blast radius/reversibility, requested
duration/budget, and deterministic continuation after grant or denial. It asks
for one decision rather than asking the user to reconstruct the program.
User handback is required only when that stop blocks the current authorized
frontier or terminal objective; non-colliding units may continue when the graph
and policy prove they do not share its authority, resource, or evidence seam.

## 9. Continue, wait, stop, reconcile, and terminate

The first diagram is the supervisory FSM for one work unit. Unit success or
failure is not program success or failure. Program disposition is a derived
join across unit states, graph readiness, collision boundaries, shared
authority, and terminal witnesses.

```mermaid
stateDiagram-v2
    [*] --> UNIT_VALIDATE_AUTHORITY
    UNIT_VALIDATE_AUTHORITY --> UNIT_CONTINUE: bindings and budgets pass
    UNIT_VALIDATE_AUTHORITY --> UNIT_STOP_FOR_AUTHORITY: permission missing or invalid
    UNIT_VALIDATE_AUTHORITY --> UNIT_FAILED: recorded denial makes unit impossible
    UNIT_CONTINUE --> UNIT_CONTINUE: authorized work, repair, reroute
    UNIT_CONTINUE --> UNIT_WAIT: modeled dependency or steward effect pending
    UNIT_WAIT --> UNIT_WAIT: declared renewed-wait policy
    UNIT_WAIT --> UNIT_VALIDATE_AUTHORITY: predicate satisfied
    UNIT_WAIT --> UNIT_RECONCILE_REQUIRED: unknown effect or observation conflict
    UNIT_WAIT --> UNIT_STOP_FOR_AUTHORITY: declared expiry or scope rule
    UNIT_WAIT --> UNIT_FAILED: declared unit-terminal expiry
    UNIT_CONTINUE --> UNIT_RECONCILE_REQUIRED: unknown effect or integrity incident
    UNIT_RECONCILE_REQUIRED --> UNIT_VALIDATE_AUTHORITY: reconciled
    UNIT_RECONCILE_REQUIRED --> UNIT_STOP_FOR_AUTHORITY: new decision or effect required
    UNIT_RECONCILE_REQUIRED --> UNIT_FAILED: required unit truth cannot be satisfied
    UNIT_CONTINUE --> UNIT_STOP_FOR_AUTHORITY: next effect exceeds envelope
    UNIT_STOP_FOR_AUTHORITY --> UNIT_VALIDATE_AUTHORITY: grant or denial decision recorded
    UNIT_CONTINUE --> UNIT_SUCCEEDED: unit exit contract satisfied
    UNIT_CONTINUE --> UNIT_FAILED: unit impossible or budget-terminal
    UNIT_SUCCEEDED --> [*]
    UNIT_FAILED --> [*]
```

The second diagram is a monotonic program-terminal overlay. `PROGRAM_OPEN` is
not a scalar scheduling state; the reducer derives runnable/waiting/blocked/
reconciling disposition from the unit join above.

```mermaid
stateDiagram-v2
    [*] --> PROGRAM_OPEN
    PROGRAM_OPEN --> COMPLETE: all terminal witnesses satisfied
    PROGRAM_OPEN --> FAIL_PROGRAM: objective impossible under terminal policy
    PROGRAM_OPEN --> CANCELLATION_REQUESTED: authorized or persisted cancellation
    CANCELLATION_REQUESTED --> CANCELLATION_DRAINING: latch terminal intent
    CANCELLATION_DRAINING --> CANCELLATION_DRAINING: observe and reconcile effects
    CANCELLATION_DRAINING --> CANCELLED: immutable cancellation report complete
    COMPLETE --> [*]
    FAIL_PROGRAM --> [*]
    CANCELLED --> [*]
```

`WAIT` names owner, observation source, timeout, unavailable/denied path, and
an explicit expiry target: renewed wait, authority stop, cancellation,
reconciliation, or terminal failure. Authority ages while waiting. Resume
always passes through `VALIDATE_AUTHORITY`.

A persisted cancellation intent is monotonic and takes precedence over every
otherwise valid unit transition.

`RECONCILE_REQUIRED` permits bounded observation and separately authorized
compensation, not ordinary mutation. `CANCELLATION_DRAINING` is distinct: once
latched, no edge returns to ordinary work.

A steward pause is an orthogonal scoped latch, not one edge out of
`UNIT_CONTINUE`. An authenticated steward may latch it from every nonterminal
unit state. Every new-effect preflight and every validation exit checks it
first. The controller persists the pre-pause target; authenticated resume
revalidates authority and state, then returns only to that target when it is
still valid or to a safer reducer-derived target. It never resumes directly to
`CONTINUE` merely because the latch cleared. Cancellation takes precedence.
`NOTIFY_STEWARD` is a non-blocking output event only when a reversible default
was already approved; silence is never consent. Its rule declares a stable
deduplication key, maximum rate/outstanding count, observation source, and
override window. A timely authenticated override is a typed replan event that
revalidates authority and reconciles any effect already begun. Window expiry is
a typed identity transition that closes the notice and leaves the approved
default in force; a late response is a new steward decision, never backdated.
Budget exhaustion coalesces or suppresses duplicate notices without changing
authority or the already selected transition.

An authority denial closes the pending request. After revalidation, the unit
must follow a predeclared denial/replan rule, become `UNIT_FAILED` so the
program can choose an authorized successor, or make the program reach
`FAIL_PROGRAM`. It may not loop through the identical request without a
material new fact and a newly valid rule.

### 9.1 Typed routing obligations

For compactness in this table, `VALIDATE_AUTHORITY`, `CONTINUE`, `WAIT`,
`RECONCILE_REQUIRED`, and `STOP_FOR_AUTHORITY` name their exact `UNIT_*` states
from the first diagram. Program-overlay and pause-latch targets retain their
full names.

| Observed event | Default target state | If default guard fails → target |
|---|---|---|
| Test or CI failure | `CONTINUE` through reproduce/repair/verify | Out-of-scope repair → `STOP_FOR_AUTHORITY`; impossible required invariant → `FAIL_PROGRAM` |
| B.1/D.2 requests changes | `CONTINUE` through B.3/D.3 adjudication, accepted-blocker batch, and profile-budgeted delta | New product decision or budget → `STOP_FOR_AUTHORITY` |
| D.5 product requests changes | work unit `UNIT_FAILED`; program continues only to an active authorized successor | Missing successor grant → `STOP_FOR_AUTHORITY` or `FAIL_PROGRAM` per terminal policy |
| Post-D.5 evidence/harness defect | `CONTINUE` only under an externally approved and activated narrow correction rule; preserve failed runs and rerun affected evidence | Product-semantic change or absent rule → `STOP_FOR_AUTHORITY` |
| Provider/route refusal | `CONTINUE` by reroute, or `WAIT` under bounded transient policy | New exception/assurance choice → `STOP_FOR_AUTHORITY`; impossible terminal assurance → `FAIL_PROGRAM` |
| Review-dispatch/tuple/provider-attempt breaker exhausted | refuse before provider invocation; `CONTINUE` only through a different honestly eligible route or a predeclared remaining-budget phase-resolution/adjudication path | Required evidence impossible or no valid unit path → `UNIT_FAILED`; new budget/exception → `STOP_FOR_AUTHORITY` |
| Work-unit absolute budget exhausted | `UNIT_FAILED`; program continues only through an active authorized alternate work unit/successor | New budget/successor authority → `STOP_FOR_AUTHORITY`; no valid path → `FAIL_PROGRAM` |
| Stale or falsified premise | `RECONCILE_REQUIRED`, then `CONTINUE` only under exact source/decision rule | Missing rule or scope change → `STOP_FOR_AUTHORITY` |
| Material architecture/product fork | `CONTINUE` only under exact externally approved choice rule | No matching rule → `STOP_FOR_AUTHORITY` |
| Dirty ambient checkout | `CONTINUE` in isolated worktree | Isolation requires destructive cleanup → `STOP_FOR_AUTHORITY` |
| Context/account transfer | freeze, then `VALIDATE_AUTHORITY` | Invalid transfer or checkpoint → `STOP_FOR_AUTHORITY` |
| Generated conflict | `CONTINUE` through regenerate/verify | Non-generated semantic change → `RECONCILE_REQUIRED`; a later classified event selects the integration rule |
| Non-generated conflict | `RECONCILE_REQUIRED`, then `CONTINUE` under exact integration rule and re-review | Missing precedence/merge/product rule → `STOP_FOR_AUTHORITY` |
| External dependency pending | `WAIT` | Declared expiry → exactly `WAIT`, `RECONCILE_REQUIRED`, `STOP_FOR_AUTHORITY`, `CANCELLATION_REQUESTED`, or `FAIL_PROGRAM` |
| Unknown in-flight effect, including while waiting | scoped `RECONCILE_REQUIRED` | New compensation/decision → `STOP_FOR_AUTHORITY`; impossible terminal truth → `FAIL_PROGRAM` |
| Failed external workflow | `RECONCILE_REQUIRED`, then explicit continue/compensate | Indeterminate state or new reversal authority → `STOP_FOR_AUTHORITY` |
| Grantable but withheld credential/spend/destructive/live effect | modeled steward action → `WAIT`; otherwise `STOP_FOR_AUTHORITY` | Unmodeled/denied steward action → `STOP_FOR_AUTHORITY`; no inference from silence |
| Grant/decision recorded after handback | `VALIDATE_AUTHORITY` | Invalid, inactive, stale, or mismatched fact → `STOP_FOR_AUTHORITY` |
| Authority request denied | `VALIDATE_AUTHORITY`, then `CONTINUE` under an exact denial/replan rule or `UNIT_FAILED` | Objective impossible → `FAIL_PROGRAM`; identical request cannot loop back to `STOP_FOR_AUTHORITY` without a material new fact |
| Grant expiry, revocation, or freshness failure | no new effect; `STOP_FOR_AUTHORITY` or `CANCELLATION_REQUESTED` exactly as the grant policy declares | Irreversible in-flight effect → `RECONCILE_REQUIRED` or `CANCELLATION_DRAINING` per its adapter policy |
| Unclassified event or high-consequence classifier disagreement | scoped `RECONCILE_REQUIRED` | New product/authority choice → `STOP_FOR_AUTHORITY`; terminal integrity failure → `FAIL_PROGRAM` |
| Marginal decision with approved reversible default | `CONTINUE` and emit `NOTIFY_STEWARD` | No approved default → `STOP_FOR_AUTHORITY` |
| Authenticated steward override before notification-window expiry | `VALIDATE_AUTHORITY`, then the exact policy-defined replan target | Affected effect already began or truth conflicts → `RECONCILE_REQUIRED` |
| Notification window expires | identity transition in the current unit state; close notice and retain the approved default | If acknowledgment was mandatory, the event was never eligible for `NOTIFY_STEWARD` and validation fails |
| System/tool/program-prohibited effect | `CONTINUE` by replan without it | Objective impossible without it → `FAIL_PROGRAM`, never permission inference |
| Required terminal evidence missing | `CONTINUE` to produce/measure; report `NOT_MEASURED` when optional | Required evidence impossible → `FAIL_PROGRAM` |
| Authenticated steward pause | set scoped `PAUSE_LATCHED`; preserve current unit state and pre-pause target | Cancel request → `CANCELLATION_REQUESTED` |
| Authenticated steward resume | `VALIDATE_AUTHORITY`, then the still-valid pre-pause target or a safer reducer-derived target | Failed validation → retain `PAUSE_LATCHED` or route to the exact safer state |
| Authorized cancellation | `CANCELLATION_REQUESTED` → `CANCELLATION_DRAINING` | No edge back to `CONTINUE`; only reconciled `CANCELLED` |

This is the board-level obligation set, not yet the executable decision table.
Wave 0 must compile every reachable `source state × typed event × ordered guard`
combination into exactly one immediate unit target, one program-overlay/pause
effect, and one action/evidence record. Missing or ambiguous combinations are
invalid, and prose is generated from or checked against that canonical source.
Verdict labels are observations, not canonical blocker status; B.3/D.3
adjudicates B.1/D.2 findings, while D.5 follows its terminal/successor rule.

## 10. Work units and governance profiles

Programs preserve review boundaries by assigning every work unit a reviewed
profile:

- **full lifecycle** for substantive product, security, or framework changes;
- **milestone lifecycle** for a declared combined judgment surface, never to
  avoid negative review;
- **mechanical/records-only** for exact-SHA records or generated indexes, never
  product or strict-P3 certification;
- **human-held live node** whose authoritative provider/steward evidence closes
  the node;
- **repository-only solo-operator** as a Wave 0/1 deliverable with complete
  routing-obligation defaults, standard grant text, hard budgets, withheld live
  effects, and one externally authenticated grant-plus-activation ceremony.

Framework review can approve a reusable profile template. It cannot grant
authority over future repositories. A steward still instantiates and activates
the profile for an exact program/resource through the external trust root.

The profile constrains claim vocabulary. Provider-limited, records-only,
product-complete, lifecycle-closed, and strict-P3 remain distinct. A program may
mix profiles without merging those state axes.

## 11. Event history, checkpoints, and resumption

Accepted governed events plus append-only reducer decision/transition records
are canonical controller history. Per-unit and program status are reducer
projections. Checkpoints are derived caches carrying event sequence, reducer
version, projection hash, exact repository/worktree coordinates, state axes,
budgets, findings, in-flight effect keys, lineage, dependency predicates, and
uncertainty.

Replay must reproduce a checkpoint from the event stream. Resume verifies the
contract, authority, budget history, Git state, and authoritative provider
objects before effects. Provider truth remains external; event sourcing removes
internal snapshot/narrative divergence, not stale or false external
observations.

Every effect has a stable idempotency key. Unknown is a first-class result and
must reconcile before retry. Historical v2 state imports through an explicit
grandfathered snapshot/import event because today's skeletal event rows cannot
reconstruct every old projection.

## 12. Autonomy budgets and circuit breakers

The motivating `company-os` Phase-A span was 27h52m47s; the repetitive B.1 loop
itself lasted 11h26m12s and consumed 21 iterations, 84 agent seats, and a
33-commit checkpoint with zero production-code files.

[Framework issue #228](v3-field-evidence.md#33-bounded-autonomy-and-issue-228)
was closed by PR #259 and released in v2.0.4. That release already provides a
canonical transactional pre-spend ledger, per-tuple cycle/attempt budgets, a
deliverable-wide bound, and one narrow non-renewing override. Program Mode must
reuse, not duplicate, it. V3 adds cross-unit/successor ceilings, externally
verifiable budget authority, elapsed/cost/surface/proportionality policy, and
program-terminal routing. Repository-writable v2 history and attribution remain
an explicit trust residual.

Each profile declares a normal budget and absolute ceiling. Consumption is
cumulative. Extensions cannot reset spend or chain past the ceiling. Raising
the ceiling requires an externally approved new contract version and fresh
activation. Initial-plus-delta, one exact third round, and no ordinary fourth
round are field-derived candidate defaults for the repository-only
full-lifecycle profile—not universal Program Mode constants.

Provider-free deterministic readiness/capability checks occur before atomic
claim and consume zero. A committed claim is never refunded: failures remain
append-only spend. A separately capped transient-infrastructure allowance may
back off/reroute mechanically authenticated rate-limit, capacity, or network
failures, but it cannot reset tuple attempts, complete review rounds, or create
evidence.

Budgets deliberately trade an unbounded repair treadmill for earlier, cheaper,
resumable stops or successors. The goal is fewer **accidental** interruptions,
not monotonic removal of every stop. Materiality requires an exact invariant,
affected seam, executable witness/contradiction, and plausible unexcluded
impact. Finding names never partition or reset `(work-unit, phase, role,
family)` attempt budgets.

## 13. Evidence and provider truth

Provider-authoritative effects join to immutable provider objects. Repository
records may index or explain them but cannot overrule them. Fakes and emulators
certify only a declared parity surface. Required provider coverage must be
explicit and absence fails closed; provider-specific observed/current/desired
drift registries belong to adapter/adopter guidance, not the core v3 completion
predicate.

Positive controls need sensitivity witnesses. Missing populations are
`NOT_MEASURED`, not estimated. Operation events cannot count as assurance
without valid receipts and verifier-derived trust.

### 13.1 Failed workflows may mutate

The controller never infers no mutation from a failed status. It separately
records traffic, provider state, resource mutation, and reversal. Before retry,
it reconciles actual state and either continues from it or performs an
authorized compensating action.

### 13.2 Preserve strict-P3 meaning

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

Terminal reconciliation compares contract/tracker, Git/PR, receipt inventory,
provider objects, approvals, budgets, promised Phase E/final-approval artifacts,
findings, residuals, and reversals. PR #26 established an empty Phase 2 formal
review ledger and missing canonical verdict; a separate exact-tree audit found
the manifest-declared final-approval and Phase E paths absent. A narrative
cannot cure either mismatch. Subject, readiness, provider-run, and final-record
coordinates stay distinct to avoid commit self-reference.

## 14. Phase E learning loop

```text
observed lesson
  -> candidate invariant with recurrence key
  -> proposed primitive and negative witness
  -> reviewed adoption decision
  -> cross-program adoption, recurrence, and cost measurement
```

Phase E may carry a candidate forward but cannot silently make it normative.
Later programs record whether the recurrence appeared, the primitive activated,
it prevented/detected the issue, and its cost. A mechanical/records-only Phase E
artifact cannot upgrade product or strict-P3 claims.

Major research preserves immutable participant source, separate synthesis and
falsification, append-only corrections, and authenticated reviewer provenance
when independence is claimed. Detailed field chronology lives in the evidence
record, not this board decision.

## 15. Framework interfaces

Wave 1 needs read-only equivalents of `program init`, `validate`, `status`, and
`next`. `validate` includes **grant lint**: for every reachable canonical
compiled-table row it reports the covering rule, predicted stop, contradiction,
unverifiable authority, missing activation/freshness/transfer fact, and
unbounded budget. Any reachable uncovered row fails validation. An explicit
`STOP_FOR_AUTHORITY` is covered and
appears in the stop surface; exclusion requires a machine proof that the row is
unreachable.

Later interfaces add authenticated steward-side
authorize/activate/revoke/pause/resume/cancel operations and executor-side
checkpoint/reconcile/drive/report plus distinct `self_quiesce` and
`request_cancel` events. The executor cannot call the authority issuer or
masquerade as a steward command. Every mutating operation explains its decision
and emits the same reducer result an automated host consumes. Exact syntax
belongs to Wave 0, not this umbrella.

## 16. Compatibility and migration

A v1/v2 manifest translates to a one-node legacy program preserving current
halt, merge, receipt, and strict-P3 behavior. Program Mode requires explicit
selection plus a valid external authority contract. Historical receipts are
never restamped into stronger evidence.

Template 24 remains a legacy launch/export surface generated from the program
contract when Program Mode is selected. The v2 state spine remains an import;
v3 adds program events, projections, grants, graphs, budgets, effects, and
reconciliation links.

The reference driver is invoked by a long-lived orchestrator. Project-specific
CI/CD pipeline wiring remains adopter-local, preserving the roadmap's current
boundary. Unattended pipeline execution would require a separate reviewed
roadmap change.

Program Mode stays opt-in until shadow conformance and at least two
repository-only pilots pass, including one program that actually satisfies the
unchanged strict-P3 core. Provider-limited pilots cannot justify a default flip.

## 17. Delivery sequence

### Wave 0 — contract freeze

Adopt the [separate charter](v3-wave-0-charter.md): trust root, hierarchical FSM,
total event contract, two merge-grant classes, repository-only profile, grant
lint, pause/notify, budget composition, and durability build-versus-adopt ADR.

### v2 doctrine bridge — next available v2 minor

After Wave 0 freezes the semantic table, run a separate normative lifecycle to
add `failure != permission request`, retained-authority waits, and
profile-bounded initial-plus-delta doctrine to Template 24 and `framework.md`.
The bridge consumes the frozen table as guidance but preserves legacy halt,
no-auto-resume, merge, authority, and strict-P3 defaults. Only an explicitly
selected continuous-program profile receives the new routing doctrine. This is
an additive v2.x bridge, provisionally v2.2.0 and subject to the existing v2.1.0
sequencing/board constraints; it does not consume the already represented
v2.1.0 scope or make the v3 contract stable. It also produces decision fixtures
for shadow comparison before any mutating runtime.

### Wave 1 — read-only compiler and shadow controller

Compile/lint the canonical profile; run `validate/status/next`; compare labeled
decisions with the historical corpus. Before Wave 2, require zero unsafe
continuations on authority fixtures, zero unhandled reachable event classes,
and false-stop frequency no worse than historical human-interruption frequency.

### Wave 2 — durable history and resumption

Implement versioned events, reducer projections, runtime conformance,
freeze/resume, idempotency, author lineage, and replay/crash-safety proofs.

### Wave 3 — repository-only drive

Permit only explicitly granted isolated worktrees, scoped edits, tests, bounded
review/repair, commits, pushes, and draft-PR updates. Run two-adopter pilots.

### Waves 4–6 — concurrency, providers, and learning

Wave 4 adds parallel/multi-repository scheduling without redesigning per-unit
state. Wave 5 adds provider joins, human-held effects, uncertainty, and
compensation. Wave 6 adds the Phase E candidate registry and decides default
readiness using interruption, classification, budget, assurance, false-stop,
and false-continuation measures.

Every wave has its own lifecycle and authority. No wave inherits permission for
the next wave's higher-risk effects.

## 18. Semantic acceptance intents

1. A reproducible in-scope test failure repairs and continues without a new
   permission prompt.
2. B.1/D.2 findings undergo materiality adjudication and profile-bounded delta
   review; D.5 never silently reopens product work.
3. Every wait-expiry outcome and unknown-effect path reaches its declared typed
   state, including reconciliation and terminal failure.
4. Cancellation latches and drains; no grant or reconciliation path can resume
   ordinary work afterward.
5. A grant written by the executor authorizes nothing; only the external trust
   root plus activation passes `VALIDATE_AUTHORITY`.
6. Exact-instance and pre-authorable class merge grants reject every head,
   policy, method, or assurance mismatch.
7. The repository-only profile covers every routing obligation, withholds live
   effects, and grant lint exposes the full predicted stop surface.
8. Post-claim failures remain spend; a capped infrastructure policy cannot
   reset attempts or manufacture evidence; extensions cannot exceed the
   contract ceiling.
9. Replay rebuilds the same projections, while provider disagreement still
   follows authoritative provider truth.
10. A failed external workflow is reconciled for mutation before retry or
    compensation.
11. Legacy and Program Mode paths produce identical strict-P3 core verdicts.
12. Terminal reconciliation detects missing review, provider, approval, Phase E,
    reversal, or final-record evidence.
13. A records-only profile is rejected as product or strict-P3 certification.
14. A Phase E candidate is rejected as normative absent reviewed adoption and a
    negative witness.
15. Recurrence-key measurement records occurrence, activation, outcome, and
    cost in later programs.
16. A steward pause from any nonterminal unit state starts no new scoped
    effects; resume returns only through validation to the still-valid prior or
    safer state. A non-blocking notification continues only on an already
    approved reversible default and has a typed, budgeted override/expiry path.

Detailed mechanical fixtures live in the Wave 0 charter so approval of this
umbrella does not freeze Phase-A algorithms.

## 19. Risks, non-goals, and alternatives

Key risks are authority forgery, classification error, runaway search, stale
revocation, unsafe resumption, assurance collapse, notification fatigue,
projection corruption, engine coupling, and overfitting two related adopters.
Mitigations are the external trust root, risk-tiered classification, cumulative
ceilings, pre-effect freshness, event replay, separate assurance axes,
notification budgets/defaults, runtime conformance, and shadow pilots.

V3 does not authorize unbounded or irreversible autonomy; imply credential,
spend, destructive, legal, merge, or production authority; weaken strict-P3 or
role separation; erase failures or budgets; make every Phase E lesson doctrine;
replace provider truth; force Program Mode on legacy users; or make the core a
provider-specific deployment platform.

Rejected as the full solution:

- **larger prompt only:** useful as the v2 doctrine bridge, but not durable or
  mechanically enforceable enough for the final architecture;
- **host-only controllers:** preserve divergent semantics and duplicated work;
- **one monolithic lifecycle:** removes useful assurance/failure isolation;
- **ask at every gate:** reproduces the user-as-scheduler failure;
- **remove stops:** converts interruption pain into uncontrolled authority;
- **silently build a bespoke durability engine:** duplicates mature execution
  substrates without an explicit build-versus-adopt case.

## 20. Semver and roadmap decision

This proposal-only PR requires no release bump because it changes no normative
contract.

The complete implementation targets **v3.0.0**. It changes lifecycle stop and
resumption semantics under Program Mode, makes the one-shot contract executable,
adds program/grant/graph/budget/effect state, revisits the no-engine boundary,
and adds public host integration. A legacy adapter does not make those changes
minor.

The doctrine bridge is separately eligible for an additive v2.x minor if it
preserves legacy authority/merge/strict-P3 defaults and ships through its own
reviewed lifecycle. The read-only shadow experiment may follow there; mutating
Program Mode and the default flip remain v3 decisions.

ROADMAP adoption must explicitly replace the old speculative v3 candidate
scope with Program Mode and preserve project-local CI/CD wiring unless that
boundary is separately reclassified.

## 21. Evidence limits and open decisions

The evidence record discloses exact limits: missing prompt/transcript sources,
related adopters, unauthenticated reviewer-family attribution, provider-limited
assurance, active-branch evidence, and an unavailable founder-source
attachment. None is silently converted into certification.

This umbrella closes three architecture questions: authority roots are outside
executor write control; controller truth is a versioned governed-event stream
with derived projections; and supervisory state is per work unit with a derived
program join.

Wave 0 still decides:

- grant authentication/token algorithm and trust-provider adapters;
- exact event/schema versioning and v2 import format;
- current-state/runtime extension versus durable-engine adoption;
- repository-only profile budget values and transient-infrastructure caps;
- high-consequence classification/corroboration rules;
- scheduler and collision-lock implementation;
- exact interface syntax and watcher ownership;
- which merge class, if any, may become non-steward-held after pilots.

Authority/cancellation fixtures that need cryptographic or provider validation
cannot become executable acceptance tests until the Wave 0 trust-root design
lands; the semantic intents above are nevertheless fixed.

## 22. Recommendation

Approve Program Mode as the v3 direction, authorize a separate v2 doctrine
bridge lifecycle, and open the bounded Wave 0 design lifecycle described in the
charter.

> **Inside valid program authority, continue through ordinary failure; wait or
> pause without surrendering authority; notify only on an approved default; and
> stop when the next required action needs a genuinely new grant or an
> externally held product decision.**
