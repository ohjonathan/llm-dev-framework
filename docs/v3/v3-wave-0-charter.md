---
id: v3-program-mode-wave-0-charter
type: spec
role: framework-wave-charter
bundle: llm-dev-v3
status: proposed
normative: false
target_release: v3.0.0
date: 2026-08-15
depends_on:
  - v3-program-orchestration-continuous-development-authority
  - v3-program-mode-field-evidence
  - v2-loop-engineering-control-plane-proposal
  - v2-wave0-l1-run-state-contract-spec
canonical_sources:
  - docs/v3/v3-proposal.md
  - docs/v3/v3-field-evidence.md
  - docs/v2/loop-engineering-control-plane-proposal.md
  - manifest/run-state.ddl.sql
  - scripts/dispatch-family-review.sh
  - scripts/verify-circuit-breaker.sh
---

# Proposed v3 Program Mode Wave 0 charter

> **Status.** This is a non-normative proposed charter and fixture backlog. The
> v3 umbrella board may approve opening Wave 0 without approving the candidate
> field lists, algorithms, CLI spellings, or defaults below. Wave 0 must run its
> own governed lifecycle before any of these mechanics become framework
> contract.

## 1. Outcome and boundary

Wave 0 freezes the semantic boundary between an externally authorized program,
its per-work-unit lifecycle kernels, and the deterministic controller that
routes a governed event stream. It produces reviewable contracts and fixtures,
not a mutating autonomous driver.

Wave 0 must answer:

1. what state and event facts are canonical;
2. where authority lives so an executor with repository write access cannot
   mint it;
3. which event transitions continue, wait, notify, pause, request authority,
   reconcile, cancel, complete, or fail;
4. how work-unit and program states compose under concurrency and preemption;
5. how v2.0.4's shipped review-spend controls compose with program ceilings;
6. which default profile makes repository-only operation practical without
   bespoke policy authoring;
7. which durability substrate to adopt rather than accidentally rebuilding it;
8. which fixtures prove fewer accidental stops without permitting false
   continuation.

Out of scope are repository mutation, automatic merge, credentials, production
effects, a default-mode flip, and any strict-P3 semantic change.

## 2. Required deliverables

### W0-D1. Program, event, and state contract

Define the program identity/version, terminal objective and witnesses, work
graph, governance profiles, state axes, typed event envelope, per-work-unit FSM,
derived program join, collision boundaries, cancellation latch, and terminal
reconciliation semantics.

The accepted governed-event envelope must bind the raw-observation reference,
mechanical pre-classification results, any accepted model classification,
governing policy/version, and confidence or disagreement record. It must not
contain its own chosen transition. The deterministic reducer emits a separate
append-only decision/transition record binding source state, ordered guards,
immutable contract/policy/reducer versions, the exact authority-validation
snapshot/hash/freshness record, exact unit target, program-overlay/pause effect,
and planned action or evidence.
The controller is deterministic over the accepted event stream; it is not
claimed to make model-produced classifications end-to-end deterministic.

### W0-D2. Authority and capability contract

Define an agent-inaccessible trust anchor, grant lifecycle, activation,
attenuation, consumption, retirement, revocation, anti-replay, transfer, and
freshness semantics. Compare standard caveat-based signed capabilities and
provider-verified authority objects before inventing a bespoke token format.

`VALIDATE_AUTHORITY` is the sole component allowed to convert an authority
object plus activation/revocation facts into an active runtime permission. A
repository mirror written by the executing principal is evidence/indexing only.

### W0-D3. Canonical repository-only solo-operator profile

Ship a reviewed profile template rather than requiring each operator to author
every situation rule. The profile must include:

- standard grant and activation text;
- an explicit rule for every reachable canonical compiled-table row; an
  explicit `STOP_FOR_AUTHORITY` counts as coverage and any excluded row requires
  a machine proof that it is unreachable;
- repository/path/worktree/branch limits;
- default review, tuple-attempt, elapsed, compute/cost, changed-surface,
  successor, and transient-infrastructure ceilings;
- notification override-window, rate, outstanding-count, and deduplication
  budgets;
- explicit withheld credentials, billing, destructive cleanup, release,
  production, and live-provider effects;
- exact behavior for S1 falsified premises, S3 architecture forks, conflicts,
  provider limitations, D.5 rejection, and post-D.5 evidence correction;
- revocation freshness and cancellation-drain policy;
- one authenticated steward command that atomically creates a program-specific
  grant and activation through a channel the executing agent cannot invoke.

Framework review approves the profile semantics. It does not activate any
particular program. A distinct authenticated operator action instantiates and
activates the profile for an exact program, principal, scope, and expiry.

Candidate field-derived defaults for the profile are initial review plus one
delta, no ordinary fourth round, and at most one exact externally granted third
round. Wave 0 must test and ratify or change those values; they are not universal
Program Mode constants merely because they appear here.

### W0-D4. Grant-coverage lint and stop-surface report

The read-only validator must evaluate every canonical compiled-table row against
the selected contract/profile and report:

- covered transition and policy source;
- uncovered event that would become `STOP_FOR_AUTHORITY`;
- contradictory or shadowed rule;
- authority object referenced but not externally verifiable;
- missing activation, revocation source, transfer rule, or freshness bound;
- budget without an absolute ceiling;
- effect class whose adapter cannot reconcile uncertainty.

Validation fails when any reachable row lacks an explicit route. An explicit
`STOP_FOR_AUTHORITY` is covered and appears in the predicted stop surface; only
a machine-proved unreachable row may be excluded. The report is produced before
execution, so autonomy does not become “same stops, better paperwork.”

### W0-D5. Durability build-versus-adopt decision

Write an ADR comparing at least:

- the current SQLite/run-event substrate extended with an event-sourced fold;
- a durable-execution engine that already supplies signals, waits, timers,
  replay, idempotent activities, cancellation, and compensation;
- a bespoke controller.

The authority/governance semantics are framework-specific. Durable execution is
not assumed to be. The operation ledger is the fixed semantic source of
controller truth; state snapshots/checkpoints are derived caches that must
reproduce from it. Wave 0 chooses the storage/runtime implementation, not
whether projections are derived. A snapshot-primary design would require an
explicit amendment to the umbrella and is not a conforming Wave 0 choice.

Canonical accepted-event and decision history must use a controller-mediated
append API outside the executor's rewrite scope, or a cryptographically
tamper-evident/provider-backed log with equivalent protection. The executor may
submit observations; it may not rewrite, delete, reorder, or replace accepted
events or controller decisions.

### W0-D6. Total decision table and fixture corpus

Compile the umbrella routing obligations into one canonical machine-consumable
artifact. It must expand every reachable `source state × typed event × ordered
guard` combination to exactly one immediate unit target, one program-overlay/
pause effect, and one action/evidence record. Every prose rendering must be
generated from or checked against that artifact. Build fixtures from the
company-os and Stanza histories plus synthetic authority, cancellation,
provider, concurrency, and Phase E cases.

### W0-D7. Shadow-controller measurement contract

Define the Wave 1 denominators and gates:

- `authority_stops / classified_events`;
- historical human interruptions over the same fixture event corpus;
- false continuations at genuine authority boundaries;
- unhandled reachable event classes, with a required count of zero;
- unclassified and disputed high-consequence classifications;
- budget consumption, reroutes, waits, notifications, and resumptions;
- profile coverage before and after grant lint.

Wave 1 may not proceed to durable-effect work unless shadow
`STOP_FOR_AUTHORITY` frequency is no higher than historical human-interruption
frequency on the frozen corpus, every stop has a typed predicate, and false
continuation is zero on authority-boundary fixtures. A lower stop count never
compensates for one unsafe continuation.

## 3. Candidate semantic contracts for Wave 0 to settle

This section relocates mechanical detail from the umbrella. It is a design
backlog, not ratified schema.

### 3.1 Candidate program contract fields

- immutable program identifier and contract version;
- objective, success, allowed residual, terminal failure, and cancellation;
- repository/root/framework pins and source precedence;
- terminal positive and negative witnesses;
- work graph, dependencies, profiles, collision boundaries, and successors;
- references to external authority objects and activation facts;
- effect partitions and continuation rules;
- budget policy and absolute ceilings;
- distinct product, integration, lifecycle, assurance, strict-P3, live,
  authority, and terminal state axes.

Graph expansion requires a matching externally approved and activated rule. A
new issue or agent-authored tracker row supplies identity, never permission.

### 3.2 Candidate grant lifecycle

A grant object may need to bind:

- immutable issuer/source and verifier;
- program, optional work unit, principal, role, executor class, account, host,
  and tool audience;
- permitted resources/effects plus denied or steward-held effects;
- branch, environment, provider, risk/reversibility, and contract version;
- attempts, uses, time, cost, and maximum revocation staleness;
- delegation/transfer caveats, nonce/audience, activation, expiry, revocation,
  consumption, and retirement.

The final representation should prefer standard attenuated/caveat semantics
where they satisfy these requirements. The executing principal must not possess
the signing key or provider role that establishes issuer truth. Protected
GitHub approvals/environments or another provider-verified distinct account are
valid trust-anchor candidates; an ordinary repository file authored by the
agent is not.

Grant presence is not activation. An externally sourced activation fact must
match the exact predicate. Authority records may be mirrored in Git for audit,
but `VALIDATE_AUTHORITY` consults the external verifier and is the only runtime
component that may establish activation and anti-replay validity.

### 3.3 Exact-head and class merge capabilities

Wave 0 must model two honest choices:

1. **Exact-head grant.** Issued after the head/tree exists. It binds repository,
   PR, base, head/tree, method/topology, D.6/coverage/assurance facts, policy
   snapshot, and expiry. This is a cheap steward grant followed by automatic
   merge reconciliation and Phase E; it is not up-front preauthorization.
2. **Pre-authorable class grant.** Issued before the head exists and binds a
   subject selector plus mechanical predicates: exact program/PR/base,
   descendant/lineage rule, contract/policy version, D.6, reviewed-tree
   coverage, assurance state, merge method, and immediate policy revalidation.
   At use it atomically binds the current base OID, head/tree, method/topology,
   policy snapshot, and expected resulting merge tree; the adapter verifies the
   actual provider result against that consumption record. It never claims
   exact-head binding. A different predicate or result/policy drift fails
   closed into reconciliation.

Legacy behavior remains steward-held unless a selected governance profile
explicitly supports one of these classes. Neither class permits changing
branch protection, rulesets, CODEOWNERS, approvals, bypasses, releases, or live
effects.

### 3.4 Candidate checkpoint and event-source fields

The append-only operation ledger must record every transition, observation,
attempt, refusal, wait, effect, steward action, reversal, and controller
decision. Evidence receipts remain a separate assurance ledger.

A derived checkpoint may cache:

- program/contract/authority hashes;
- repository, branch, upstream, commit, tree, and worktree inventory;
- per-unit state, derived program join, completed predicates, and state axes;
- cumulative budgets, open stable finding identities, and accepted-red/last-green
  witnesses;
- in-flight effects and idempotency keys;
- author/executor lineage and external dependency predicates;
- next legal action plus policy source;
- uncertainty and collision-boundary quarantine.

Resume replays or verifies the ledger, contract, authority, repository, budget,
and provider objects. A narrative checkpoint never overrides mechanical state.

### 3.5 Budget transaction and limits

Reuse v2.0.4's shipped issue-#228 gate-and-claim mechanism rather than
reimplementing it. Extend it with program/work-unit identities and cumulative
ceilings.

- phase target rounds, tuple attempts, provider-call attempts, transient
  infrastructure retries, and pre-spend claims are distinct counters;
- tuple identity is `(work-unit, phase, role, family)`; finding class never
  partitions or resets it;
- provider-free deterministic readiness/capability checks precede the atomic
  claim and consume zero;
- once a claim commits, it is append-only and never refunded;
- failed, aborted, empty, no-verdict, shape-invalid, verifier-rejected, and
  timed-out outcomes consume the applicable claimed-attempt/time/cost/provider
  counters even when they yield no receipt;
- a mechanically authenticated transient rate-limit/capacity/network class may
  use a separately bounded retry/backoff allowance, but it never mints or
  resets a substantive tuple attempt, completes a review round, or creates
  evidence;
- pre/post budget reports reconcile intent, result, attempt, and receipt
  history; exhaustion refuses before another provider invocation;
- stable finding identity supports convergence analysis only.

Each profile declares a normal round budget and an absolute round ceiling.
Consumption is cumulative. An externally activated extension may raise the
effective budget only to that ceiling and cannot reset prior spend. Sequential
extensions cannot exceed it. Raising the absolute ceiling requires an
externally approved new program-contract version and fresh activation, not an
ordinary extension.

Before a B.1/D.2 repair loop, findings undergo B.3/D.3 materiality adjudication.
The materiality record must name the exact invariant, affected product/security/
custody/boundary/oracle/implementability seam, executable reproducer/trace or
semantic contradiction, and plausible in-scope impact not excluded by primary
proof. D.5 product rejection never silently loops back through D.3.

Budgets deliberately trade an unbounded repair treadmill for an earlier,
cheaper, resumable stop or successor decision. Program Mode seeks fewer
**accidental** interruptions, not monotonic reduction of every stop.

### 3.6 Revocation freshness and long-running effects

Every effect-adapter preflight invokes `VALIDATE_AUTHORITY` using an
expiry/revocation observation no older than the grant's
`max_revocation_staleness`. A long effect declares push versus poll
observation, maximum poll interval, and cancel/drain/reconcile behavior. If
freshness cannot be established, no new effect starts. In-flight work follows
its declared policy and is reconciled. Irreversible/live effects require a
fresh provider-authoritative observation rather than a generic cached grant.

### 3.7 Effect adapters and provider truth

An adapter declares operation and authority class, preconditions, idempotency,
provider result coordinates, success/failure/timeout/cancellation mutation
semantics, reconciliation, and compensation.

Pre-dispatch diagnostics classify authentication, entitlement, countable versus
advisory eligibility, policy refusal, quota/capacity, breaker, identity, and
approval readiness. Post-dispatch classification handles provider refusal or
timeout, artifact-written/nonzero exit, verifier rejection, advisory result,
and countable completion.

Provider-authoritative effects join to immutable provider objects. Fakes and
emulators certify only a declared parity surface. Adapter/adopter guidance may
define versioned observed/current/desired drift registries and closure checks;
the core contract requires explicit coverage and fail-closed absence without
requiring v3 itself to become a provider-specific drift engine.

### 3.8 Candidate read-only and later mutating interfaces

Wave 0 defines semantics, not final CLI spelling. The public surface needs
equivalents of:

```text
program init / validate / status / next
steward authorize / activate / revoke / pause / resume / cancel
program checkpoint / reconcile / drive / report
program self-quiesce / request-cancel
```

`validate`, `status`, and `next` are read-only and land before `drive`.
All `steward` operations require an authenticated steward role unavailable to
the executor. Executor self-quiescence and a cancellation request are distinct
events, not steward pause/cancel commands. Every mutating operation exposes
dry-run/decision explanation and records the same controller decision an
automated host consumes.

## 4. FSM requirements

### 4.1 Per-work-unit state and program join

Program state is not one scalar under concurrency. Every work unit owns its
state. The program exposes a derived join over active units, authority,
cancellation, and terminal predicates. `RECONCILE_REQUIRED` quarantines the
affected collision boundary; unrelated units may continue only when the graph
and policy prove no shared resource/evidence/authority collision.

Wave 0 must freeze precedence when revocation, cancellation, scoped pause, or
budget exhaustion arrives during a work-unit phase: preempt, latch, drain, or
reconcile must be explicit per effect class.

### 4.2 Cancellation latch

Cancellation creates an irreversible program latch. It freezes new ordinary
effects and enters `CANCELLATION_DRAINING`. That state may inspect, wait for, or
reconcile in-flight effects and may emit a residual/authority packet, but it
cannot transition back to ordinary `CONTINUE`. Its only terminal exit is
`CANCELLED` after the immutable cancellation report is complete.

### 4.3 Notify and steward pause

`NOTIFY_STEWARD` is a non-blocking side-channel event, not authority inference.
The controller applies an already approved default, emits a compact provisional
decision packet, and accepts an authenticated steward override within the
declared window as a typed replan event. Each rule declares a stable
deduplication key, observation source, override window/expiry event, maximum
rate, and outstanding-count budget. Override revalidates authority and
reconciles any effect already begun. Expiry is an identity transition that
closes the notice and retains the approved default; a late response is a new
decision and cannot be backdated. Budget exhaustion coalesces or suppresses
duplicates without changing authority or the selected transition. Without an
approved default the controller stops instead.

An authenticated steward pause sets an orthogonal scoped latch from every
nonterminal unit state. It suspends new effects without revoking grants or
cancelling the program, and every validation exit/effect preflight checks it
first. The controller persists the pre-pause target. Authenticated resume
re-enters `VALIDATE_AUTHORITY` and returns only to that target if still valid or
to a safer reducer-derived target; it never implies `CONTINUE`. Cancellation
takes precedence. Executor `self_quiesce` and `request_cancel` remain distinct
typed events and cannot impersonate the steward.

### 4.4 Classification integrity

Mechanical classifiers run before model judgment where possible. A model may
classify the semantic effect type, material fork, materiality, stale premise,
or terminal-evidence claim; only deterministic policy composed with
`VALIDATE_AUTHORITY` decides whether an effect is prohibited or permitted.
High-consequence model classifications use conservative defaults, retain the
raw event, and require an independent second-family classification or an
explicit policy exception when the consequence would silently continue across
a high-risk boundary. Disagreement enters the narrow incident state rather
than being averaged away.

## 5. Wave 0 fixture backlog

The umbrella owns a small semantic acceptance set. Wave 0 owns the detailed
mechanical fixtures below.

### Authority and trust

- a repository file authored by the executor cannot establish or activate a
  grant;
- a provider-verified distinct steward object can activate only its exact
  program/principal/scope/audience;
- activation, retirement, revocation, expiry, consumption, transfer, and
  anti-replay mismatch all fail in `VALIDATE_AUTHORITY` before an effect;
- an exact-head merge grant rejects another head, while a class grant accepts
  only a mechanically matching future head and never claims exact-head review;
- cached revocation state older than the grant bound prevents the next effect;
- revocation during a long-running effect is observed within its declared
  push/poll bound and follows its declared cancel/drain/reconcile policy;
- an authority denial closes its request and routes a predeclared replan, unit
  failure/successor, or program failure instead of repeating the same request;
- agent-authored issue, tracker, policy, or budget records never widen scope.
- executor attempts to rewrite, delete, reorder, or replace accepted events or
  controller decisions are rejected or detected before replay accepts them.

### FSM and interruption behavior

- wait predicate satisfaction revalidates authority before continuation;
- wait expiry can self-wait, stop for authority, request cancellation, fail
  terminally, or enter reconciliation exactly as declared;
- an unknown in-flight effect discovered while waiting enters reconciliation;
- cancellation cannot escape through stop/validation into continuation;
- steward pause from each nonterminal unit state retains grants and starts no
  new effects; resume validates and returns only to the still-valid prior target
  or a safer derived state;
- `NOTIFY_STEWARD` continues only on an approved default and records later
  override; its window expiry retains that default, late response is not
  backdated, and rate/outstanding/deduplication budgets coalesce duplicates;
- per-unit reconciliation does not freeze an unrelated non-colliding unit;
- an unclassified or disputed high-consequence event enters the incident state.

### Budgets and review

- v2.0.4 issue-#228 fixtures retain their verdicts under the program wrapper;
- failed/aborted/empty/no-verdict post-claim outcomes remain append-only spend;
- provider-free preclaim unavailability consumes zero;
- exhausting one tuple or provider-attempt breaker blocks that matching dispatch
  without resetting spend or failing the unit while a policy-valid different
  route or remaining-budget phase resolution exists; absolute work-unit
  exhaustion takes the declared terminal unit route;
- transient infrastructure uses a separate hard-capped retry allowance and
  cannot create evidence or reset a tuple attempt;
- renamed findings cannot mint budget;
- sequential extensions cannot exceed the contract's absolute ceiling;
- initial-plus-delta and any exact third-round behavior matches the selected
  profile rather than a universal hidden constant;
- D.5 product rejection marks the current work unit `UNIT_FAILED`; the program
  continues only through an active authorized successor, otherwise it reaches
  `STOP_FOR_AUTHORITY` or `FAIL_PROGRAM` per terminal policy; a narrow post-D.5
  evidence correction preserves failed runs and re-runs affected gates.

### Provider, evidence, and reconciliation

- failed workflow mutation is reconciled before retry or compensation;
- replay refuses a decision whose contract/policy/reducer version or exact
  authority-validation snapshot/hash/freshness reference is absent or mismatched;
- an operation-ledger event cannot count as review evidence without a valid
  receipt and verifier-derived trust;
- subject, readiness, hosted-run, and final-record coordinates avoid
  self-reference;
- provider/repository disagreement follows provider truth;
- a fake cannot certify behavior outside its declared parity surface;
- required provider coverage omitted by an adapter fails closed, while
  provider-specific drift-registry mechanics remain adapter tests;
- exact digest mismatch fails before deployment and reversal is a new operation;
- missing population emits `NOT_MEASURED` rather than estimated success.

### Governance profiles and Phase E

- mechanical/records-only output is rejected as product or strict-P3 evidence;
- provider-limited output remains non-certifying unless the unchanged core
  predicate separately passes;
- a Phase E candidate cannot become normative without reviewed adoption and a
  negative witness;
- later programs record recurrence-key presence, primitive activation,
  prevention/detection result, and cost;
- grant lint reports every compiled-table row left uncovered by the authored
  contract/profile;
- the repository-only profile covers every row and withholds all named live,
  secret, spend, destructive, and production effects.

### Shadow metrics

- the frozen historical corpus yields no more authority stops than historical
  human interruptions;
- every authority stop has an enumerated predicate and minimal request packet;
- genuine authority-boundary fixtures yield zero false continuation;
- every reachable typed event is handled; the unhandled-event count is zero;
- classification error/disagreement is counted separately from controller
  transition error.

## 6. Wave 0 exit criteria

Wave 0 closes only when:

1. the routing obligations compile to one canonical machine-readable total
   decision table, with zero reachable unhandled combinations;
2. every state/edge, including wait expiry and cancellation drain, is reachable
   and has a typed guard/target;
3. authority placement prevents repository-write self-grant;
4. the solo-operator profile and one-command external activation ceremony are
   reviewable and grant lint reports complete coverage;
5. the budget model reuses v2.0.4 controls, defines non-chainable ceilings, and
   has no refund/reset path;
6. the build-versus-adopt ADR preserves the fixed event-source/projection
   semantics and selects a conforming persistence/runtime implementation;
7. per-unit state, collision quarantine, pause, notify, and classification
   integrity have negative-witness fixtures;
8. Wave 1 measurement denominators and stop/false-continuation gates freeze;
9. strict-P3, provider-limited, records-only, and Phase E claim boundaries are
   mechanically represented without semantic relaxation.

Wave 0 approval authorizes a read-only Wave 1 compiler/shadow controller only.
It grants no repository mutation, merge, provider, credential, or live effect.
