---
id: guided-workflow-facade-and-adapter-proposal
type: spec
role: architecture-proposal
status: proposed
date: 2026-07-15
depends_on:
  - v2-master-proposal
  - runtime-overlay-architecture
  - v2-artifact-library-proposal
  - v2-goal-mode-integration-proposal
  - v1.12.0-dynamic-workflow-substrate-spec
  - v2-wave4-s4-vsm-transition-table-spec
  - v2-addendum-2-q6-vsm-ownership-ruling
canonical_sources:
  - framework.md
  - playbook.md
  - docs/runtime-overlay-architecture.md
  - manifest/generator-spec.md
  - manifest/run-state.schema.yaml
  - docs/v2/specs/v2-wave4-vsm-transition-table-spec.md
---

# Guided Workflow Facade and Provider-Neutral Adapter Proposal

## 1. Executive decision

llm-dev-framework should add a **single generated, task-level guided workflow
facade** over its existing lifecycle and should generalize runtime-specific
workflow experiments into a **provider-neutral workflow-recipe contract**.

The proposal borrows the best product lesson from TRIP-workflow — a memorable,
progressively disclosed happy path — without importing TRIP's assurance,
release, state, or portability mechanics.

The decision has five parts:

1. Generate one `llm-dev-flow` skill that presents the existing lifecycle as
   three operator-facing stages: **Plan, Build, Certify**.
2. Give that facade read-only `status`, `next`, and `resume` behavior before it
   gains any execution behavior.
3. Generate a source-bound adopter context capsule from structured project
   profile data and canonical documentation, using Ontos when available.
4. Define provider-neutral **workflow recipes** for advisory, author-support,
   and canonical-driver use without defining another lifecycle state machine.
5. Preserve strict-P3, receipt, D.5, D.6, route, VSM, and merge-authority
   semantics exactly as they exist today.

This is a proposal-only document. It does not register a tracker slice, assign
a release, authorize implementation, modify the current sequential-control
order, or claim that `scripts/llm-dev run` is implemented.

## 2. Motivation

The framework has strong machinery but a high operator-discovery cost. The
portable bundle exposes Phase 0, pre-A entry points, A/B/C/D/E, multiple review
lenses, strict-P3 cardinality, D.5/D.6, receipts, routing, recovery, and a broad
CLI. That detail is necessary for correctness, but it should not be the first
mental model an adopter must memorize.

The current generated overlays expose five role-oriented skills:

- `llm-dev-orchestrator`;
- `llm-dev-dispatch`;
- `llm-dev-review-board`;
- `llm-dev-verifier`;
- `llm-dev-adopter`.

They help an informed operator perform specialist work. They do not yet provide
one task-level entry point that answers:

- Where am I?
- What remains blocked?
- What is the next safe action?
- What context must a resumed session load?

TRIP-workflow demonstrates that a three-action facade can make a disciplined
agent workflow approachable. Its useful lesson is the facade, bounded review
loops, project-aware initialization, visible test debt, and explicit separation
between advice and approval. Its scripts and prose are not an assurance model
for llm-dev-framework.

## 3. Governing boundaries

### 3.1 The facade is a view, not a lifecycle

`Plan`, `Build`, and `Certify` are operator-facing groupings. They MUST NOT be
added to the canonical VSM state vocabulary or receipt phase vocabulary.

The existing lifecycle remains canonical:

- Phase 0 and optional pre-A entry points;
- Phase A and the Phase-B specification board;
- Phase C and Phase-D implementation/review/fix/verification work;
- D.6 final approval;
- Phase E retrospective.

### 3.2 S4 remains the only lifecycle workflow definition

The S4 state-by-event table is the canonical VSM workflow definition, and the
Q6 ruling assigns its ownership to llm-dev. This proposal therefore uses the
term **workflow recipe** for an execution aid.

A workflow recipe MAY order advisory tasks, author-side work, deterministic
gates, or canonical dispatch-wrapper calls. It MUST NOT:

- define lifecycle states or transitions;
- redefine an S4 guard;
- write route resolutions directly;
- create or alter receipt semantics;
- decide strict-P3, D.5, D.6, merge, or release authority.

### 3.3 Output A and Output B remain separate

The first facade is generated Output B:

```yaml
lifecycle_effect: none
evidence_effect: none
evidence_role: none
strict_p3_evidence: false
```

It may read canonical state, explain it, compose context, and point to canonical
commands. Its output does not prove that any worker ran, any gate passed, or
any review seat exists.

Only the existing evidence path, or a separately implemented future Output-A
runner, may compile hash-bound prompts, dispatch families, collect artifacts,
and append receipt data.

### 3.4 Advice, work, evidence, and authority stay distinct

The contract recognizes four non-interchangeable meanings:

| Meaning | May influence work | May block by policy | May satisfy a receipt/gate | May authorize merge/release |
| --- | ---: | ---: | ---: | ---: |
| Advisory | Yes | No | No | No |
| Author-side work | Yes | No | No | No |
| Canonical review/verification | Yes | Yes | Only through existing evidence machinery | No |
| D.6 / maintainer authority | Yes | Yes | As already defined | Only within existing authority rules |

Agreement between agents is weak evidence. Disagreement can be useful
advisory input, but no advisory thread is promoted into a review seat.

## 4. Proposed user experience

### 4.1 One generated task-level skill

The overlay generator should add one small skill:

```text
llm-dev-flow
```

It should load short generated references for the current stage rather than
replicate framework doctrine in its `SKILL.md`. The canonical portable bundle
remains the source of truth.

The facade presents three stages:

| Facade stage | Canonical lifecycle view | Completion meaning |
| --- | --- | --- |
| Plan | Phase 0, optional pre-A, Phase A, Phase B | Scope/specification is approved under existing rules. |
| Build | Phase C, D.1, D.2, D.3, D.4 | Implementation and required fix rounds are ready for verification. |
| Certify | D.5, D.6, authorized post-D.6 steps, Phase E | Existing verification and authority gates determine the outcome. |

`Certify` is deliberately not named `Release`. A facade must not imply that a
successful agent loop can commit, tag, push, merge, or publish. After D.6 it may
present the already-authorized post-D.6 procedure and stop at any remaining
human or maintainer decision.

### 4.2 Initial command behavior

The first implementation should expose a read-only wrapper shape such as:

```text
scripts/llm-dev flow status <manifest>
scripts/llm-dev flow next <manifest>
scripts/llm-dev flow resume <manifest>
```

Exact command naming is implementation-spec territory, but the behavior is
normative:

- `status` reports the current canonical phase/VSM state, last validated
  evidence boundary, open dispatches, unmet gates, halts, and authority holds.
- `next` emits one safe next action and its canonical command or dispatch
  preparation path. In Output B it has no side effects.
- `resume` emits a bounded context packet from durable local state and source
  documents. It does not treat a provider thread's memory as durable truth.

Every output should visibly distinguish:

- `verified` facts read from canonical artifacts or successful verifiers;
- `recorded` operational facts read from run state;
- `advisory` recommendations inferred by the facade;
- `unknown` or stale facts that require operator action.

The facade MUST NOT convert missing evidence into a warning-only success. A
missing required artifact, skipped review, stale tree binding, or withheld gate
remains a blocker or explicitly named assurance gap under existing doctrine.

## 5. Architecture

```mermaid
flowchart TD
  CANON["Canonical bundle and S4 VSM"]
  STATE["C1 run state and receipt inventory"]
  PROFILE["Structured adopter profile"]
  CAPSULE["Generated context capsule"]
  FLOW["Output-B llm-dev-flow facade"]
  RECIPE["Provider-neutral workflow recipe"]
  WRAP["Canonical dispatch and gate wrappers"]
  EVIDENCE["Hash-bound Output-A evidence"]

  PROFILE --> CAPSULE
  CANON --> CAPSULE
  CAPSULE --> FLOW
  CANON --> FLOW
  STATE --> FLOW
  FLOW -. "advice and command selection only" .-> RECIPE
  RECIPE -->|"Mode C invokes wrappers only"| WRAP
  WRAP --> EVIDENCE
  EVIDENCE --> STATE
```

### 5.1 Generated facade package

The generated facade should contain:

```text
skills/llm-dev-flow/SKILL.md
references/flow-stage-map.md
references/flow-evidence-boundary.md
references/flow-command-map.md
references/project-context-capsule.md       # when configured
```

The generator manifest must name every canonical source and retain the normal
generated-ownership sentinel. Runtime-specific packages may wrap the same
portable content but may not fork stage mappings or evidence rules.

### 5.2 Structured adopter profile and context capsule

The project-aware initialization lesson should be implemented as structured
data, not by rewriting generated skills or adding a competing architecture
document.

A future implementation spec should define a schema-backed profile, with an
adopter path such as `.llm-dev/project-profile.yaml`, containing at least:

- architecture and context entry points;
- Ontos activation/map location when Ontos is present;
- lint, typecheck, unit, integration, and full-verification command references;
- integration-test trigger rules;
- default branch, version source, and branch/worktree conventions;
- protected/no-touch paths;
- canonical configuration and manifest locations;
- source path, source digest, and `last_verified` for derived facts.

The generated context capsule is a bounded projection of that profile and its
canonical sources. It MUST:

- carry source paths and digests;
- declare its generation time and framework version;
- fail or label itself stale when a source digest changes;
- prefer an Ontos context bundle when available;
- remain replaceable and generated;
- never become a second architecture authority.

### 5.3 Provider-neutral workflow-recipe contract

The existing Claude Dynamic Workflows draft should be generalized by extracting
a provider-neutral recipe contract. Claude Dynamic Workflows then become one
runtime adapter for that contract, not its owner.

An illustrative recipe shape is:

```yaml
workflow_recipe_version: 1
recipe_id: <stable-id>
mode: advisory | author_support | canonical_driver
lifecycle_effect: none
evidence_role: none
canonical_evidence_path: prohibited | required
nodes:
  - node_id: <stable-id>
    kind: advisory_model | author_model | canonical_dispatch | deterministic_gate | operator_wait
    depends_on: []
    inputs: []
    outputs: []
    failure_behavior: halt | report | follow_canonical_policy
```

The three modes are:

| Mode | Intended use | Evidence behavior |
| --- | --- | --- |
| `advisory` | Research, discovery, plan stress-testing, repository mapping | All recipe output is non-evidence. |
| `author_support` | Partitioned implementation, mechanical migration, localized checks | Output is author-side work and must pass the normal downstream lifecycle. |
| `canonical_driver` | Coordinate existing dispatch/gate wrappers | Only wrapper-produced, hash-bound artifacts may enter evidence; the recipe remains non-evidence. |

For recipes, `lifecycle_effect: none` means the recipe artifact cannot advance
or certify lifecycle state. An authorized `author_model` node may still edit
the scoped worktree in `author_support` mode; those bytes remain ordinary
author-side work until the canonical lifecycle reviews and verifies them.

Mode C from the Dynamic Workflows draft maps to `canonical_driver`. The recipe
does not invoke provider CLIs directly for evidence-bearing work; it invokes the
canonical wrapper, which retains route resolution, model/family provenance,
prompt hashes, transcript capture, retries, and receipts.

Recipes MUST NOT add arbitrary task-node fields to the closed run-state event
schema. If recipe-local persistence is required, it must use a separately
versioned adapter-state contract keyed to canonical `run_id`, `dispatch_id`,
and `attempt_id` values. Adapter state carries no trust, evidence, verdict, or
certification fields and is never authoritative over C1 state.

### 5.4 Durable continuity

Provider thread IDs and session handles may improve resume behavior, but they
are operational metadata only.

Any persistent continuity mechanism must:

- append rounds rather than overwrite prior event streams or reports;
- bind each promoted review artifact to repository identity, base/head commit,
  diff or reviewed-tree digest, prompt hash, review-profile version, and model
  provenance where applicable;
- apply existing secret and path-redaction rules;
- tolerate a missing or expired remote thread by reconstructing from durable
  local artifacts;
- keep raw local state out of commits unless an explicit redacted artifact is
  approved for promotion.

Thread continuity cannot satisfy a review seat, establish family independence,
or make stale findings current.

### 5.5 Testability-debt guidance

A later Artifact Library tranche should add a non-gating testability-debt
accelerator. Planning and fix-summary guidance may use this seam ladder:

1. exported pure helper;
2. injectable client or adapter;
3. module-level mock at a stable seam;
4. integration test, emulator, or real boundary.

When immediate coverage is impossible, the artifact should record the affected
behavior, attempted seams, reason for deferral, risk, owner, expiry/revisit
trigger, and intended regression. Safety-critical or certification-critical
paths cannot use the ledger to defer required testing.

This accelerator has `lifecycle_effect: none`; it makes debt visible but never
converts debt into test evidence.

## 6. Safety and failure contract

The implementation MUST fail closed against the defect classes exposed by the
TRIP review:

- no `git add -A`, unscoped tag push, direct default-branch merge, or automatic
  branch deletion;
- no assumption that a clean review summary proves the underlying commands
  ran;
- no pipeline whose status can hide a failed lint/typecheck/test command;
- no affected-tests-only rule that suppresses the canonical full verifier when
  that verifier is required;
- no hardcoded model IDs, provider families, default branch, `.claude` paths,
  or GNU-only date behavior;
- no destructive skill upgrade or LLM-authored Markdown surgery to preserve
  adopter configuration;
- no `PROMOTION_READY`-style status that conflates archival readiness with
  approval;
- no silent downgrade when a required review, receipt, or test result is
  absent.

The project profile, facade, and recipes must be portable across supported
runtimes and must reuse route resolution rather than selecting another
family's model on the user's behalf.

## 7. Proposed implementation tranches

Each tranche requires a separately authorized execution handle and its normal
review tier. This proposal does not assign their sequence.

### Tranche 0 — design freeze

- review and approve/revise this boundary proposal;
- choose a tracker identifier and GitHub execution handle;
- decide whether the facade extends V2-I96 or becomes a sibling adapter slice;
- confirm that the provider-neutral extraction supersedes only the generic
  portions of the Dynamic Workflows draft.

No runtime, schema, verifier, or CLI implementation is part of Tranche 0.

### Tranche 1 — generated Output-B facade

- generate `llm-dev-flow` for every supported overlay target;
- render the Plan/Build/Certify stage map from canonical sources;
- add read-only `status`, `next`, and `resume` behavior;
- emit verified/recorded/advisory/unknown labels;
- add golden-output and no-evidence-claim validation.

### Tranche 2 — adopter profile and context capsule

- freeze the project-profile schema;
- add source discovery, user confirmation, and `doctor` validation;
- generate a bounded, digest-bound capsule;
- prove source changes produce a stale result rather than trusted old context.

### Tranche 3 — provider-neutral recipe contract

- freeze the recipe schema and Mode A/B/C mapping;
- define runtime adapter conformance;
- pilot `advisory` only;
- keep `author_support` behind normal downstream review;
- keep `canonical_driver` non-executable until the canonical wrapper mapping is
  specified and tested.

### Tranche 4 — future Output-A runner alignment

Only after the reserved Output-A generator/runner exists may a
`canonical_driver` recipe coordinate evidence-producing work. That tranche
must prove byte-stable rendered prompts, canonical wrapper invocation,
append-only receipt behavior, provider/family separation, failure provenance,
and unchanged D.6 authority.

## 8. Acceptance criteria

### 8.1 Facade boundary

- One generated `llm-dev-flow` skill exists; three hand-authored runtime forks
  do not.
- Plan/Build/Certify are documented as views over existing phases, never new
  phases or VSM states.
- `status`, `next`, and `resume` are read-only in the Output-B tranche.
- Every persisted facade artifact declares `lifecycle_effect: none`,
  `evidence_effect: none`, and `evidence_role: none`.
- No facade output claims a gate passed without reading a canonical successful
  verifier result or artifact.

### 8.2 Context boundary

- The project profile is schema-valid and user-reviewable.
- Every derived capsule fact has a source path/digest or is labeled advisory.
- A changed source invalidates or visibly stales the capsule.
- Ontos remains the document-graph/context authority when present.
- Generated skill text is not mutated to store adopter customization.

### 8.3 Recipe boundary

- The schema defines the three modes and closed node-kind vocabulary.
- Every recipe declares `evidence_role: none`.
- `canonical_dispatch` can target only a registered canonical wrapper.
- A recipe cannot write receipts, route resolutions, strict-P3 results, D.6
  results, or merge/release authority fields.
- Claude, Codex, AGY, or another runtime can implement the same recipe semantics
  without changing canonical lifecycle meaning.
- S4 remains the sole lifecycle workflow definition.

### 8.4 Continuity and provenance

- Review/advisory rounds are append-only.
- Promoted artifacts are bound to tree/diff, prompt, profile, and model
  provenance appropriate to their role.
- Expired thread state reconstructs from local artifacts or fails visibly.
- Raw state is ignored by default and cannot be swept into a release commit.

### 8.5 Assurance and authority

- Strict-P3 family cardinality and provider-separation rules are unchanged.
- No advisory or author-side node satisfies a review seat.
- Existing receipt and D.5/D.6 verifiers remain authoritative.
- Merge, tag, push, publication, and release actions retain their existing
  human/maintainer gates.

## 9. Validation plan for future implementation

The implementation specs should require at least:

- generated-overlay golden tests for every supported target;
- a no-doctrine-fork check comparing stage maps and evidence-boundary text;
- fixtures for created, ready, running, waiting, paused, held, failed, and
  completed runs;
- negative fixtures for missing receipts, skipped reviews, stale coverage,
  withheld D.6, stale capsules, expired threads, and dirty worktrees;
- proof that `next` emits no mutation in Output B;
- macOS and Linux shell portability checks;
- exact exit-status preservation through logging pipelines;
- redaction tests for thread/session metadata and adopter profiles;
- a Mode-C negative test proving direct provider invocation cannot enter the
  evidence inventory;
- a regression proving facade success text cannot upgrade an advisory or
  author-side artifact into evidence.

## 10. Alternatives considered

### 10.1 Import TRIP-workflow as a dependency

Rejected. The reviewed repository is a useful design reference, but it is
young, primarily prose-enforced, has no upstream tests or CI in the inspected
tree, and has no actual license file despite its README badge. The framework
should reimplement independently understood ideas rather than copy scripts or
templates.

### 10.2 Add three new lifecycle commands named Plan, Implement, Release

Rejected. Three independent commands invite semantics drift and `Release`
implies authority the facade does not own. One generated skill with three views
keeps the mental model simple while preserving one canonical implementation.

### 10.3 Add a second lifecycle/workflow-definition schema

Rejected. S4 already defines the VSM and llm-dev owns it. Recipes describe
execution composition only.

### 10.4 Add a monolithic `ARCHI.md`

Rejected. A second manually maintained context authority would drift from
Ontos, manifests, and adopter configuration. A generated, digest-bound capsule
provides the useful bounded-context behavior without duplicating truth.

### 10.5 Build the Output-A runner now

Rejected. The generator specification reserves the interface, but the current
implementation provides Output B only. Advancing directly to execution would
mix ergonomics, state, evidence, and authority before their compiler contract
is frozen.

### 10.6 Store recipe nodes directly in run-state events

Rejected. The C1 event alphabet and S4 transition table are closed contracts.
Adapter-local state must remain separately versioned and non-authoritative.

## 11. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Simple UX conceals real assurance gaps | Always surface blockers, evidence posture, and the canonical next command. |
| Plan/Build/Certify becomes a second lifecycle | Treat stages as generated views; mechanically reject new phase/state claims. |
| Recipe runtime launders output into evidence | Keep every recipe non-evidence; allow evidence only from registered wrappers. |
| Context capsule becomes stale authority | Bind every fact to source digests and fail/label stale. |
| Persistent threads expose secrets or stale conclusions | Redact, append, bind promoted output, and reconstruct locally. |
| Runtime-specific behavior forks doctrine | Generate all adapters from one portable recipe/facade source. |
| Facade expands the already-large command surface | Add one task-level entry point; keep specialist commands in progressive references. |
| Proposal bypasses current sequencing | Require a future tracker decision and execution handle; this document authorizes no build. |

## 12. Sequencing and decision requested

Current sequential control remains governed by the post-v2.0.1 sequencing
roadmap. This proposal does not insert itself into the active queue, reopen a
completed slice, or begin Move 5/Move 6 work.

The maintainer decision requested is:

1. approve, revise, or reject the architectural boundary;
2. decide whether Tranche 1 extends V2-I96 or receives a new adapter slice;
3. assign an execution handle and review tier when sequencing permits;
4. keep Tranches 2-4 independently authorizable so facade value can land
   without pre-authorizing a runner or evidence change.

## 13. Research provenance

This proposal is grounded in the repository review recorded in
`docs/logs/2026-07-14_review-trip-workflow-applicability.md` and in
TRIP-workflow `master` at pinned commit
[`02b93a05927f6179c7f3fd386eb6fc2c74d87b18`](https://github.com/PiLastDigit/TRIP-workflow/commit/02b93a05927f6179c7f3fd386eb6fc2c74d87b18).

Useful upstream concepts were independently evaluated rather than adopted as
authority:

- the three-action facade and project initialization;
- bounded plan and review loops;
- advisory second opinions that do not approve work;
- persistent per-target threads;
- test seam and coverage-debt guidance;
- promotion of transient review work into a durable record.

The framework's canonical sources, verifiers, and approved v2 contracts win if
any upstream pattern conflicts with them.
