---
id: meta-orchestrator-role-spec
deliverable_id: meta-orchestrator-role
role: spec-author
family: claude-opus
version: 1.0
status: draft
risk_level: medium
target_release: v1.4.2
phase: A
mode_label: framework lifecycle
depends_on:
  - docs/proposals/2026-04-28_meta-orchestrator-role-proposal.md
  - docs/proposals/2026-04-28_fsm-layering-architecture-note.md
  - docs/trackers/meta-orchestrator-role.md
  - docs/.project-internal/reviews/meta-orchestrator-role-proposal-verdict.md
  - frameworks/llm-dev-v1/framework.md
  - frameworks/llm-dev-v1/playbook.md
  - frameworks/llm-dev-v1/templates/00-orchestrator-runbook.md
  - frameworks/llm-dev-v1/templates/02-phase-dispatch-handoff.md
  - frameworks/llm-dev-v1/templates/08-retrospective.md
  - frameworks/llm-dev-v1/templates/11-continuation-prompt.md
  - frameworks/llm-dev-v1/templates/16-proposal-review.md
---

# Spec v1.0 — meta-orchestrator-role

## 1. Overview

This deliverable adds **Meta Orchestrator** to `llm-dev-v1` as a new
framework-native pilot role, separate from the existing **Orchestrator**
role and explicitly bounded against per-deliverable lifecycle work.
The role formalizes a pattern already proven in practice (Phase 3
incident #1; meta-consolidator dispatches; v1.4.1 patch-line closeout
cycle; halt-resume custody from prior cycles) but currently
unrecognized in framework doctrine.

The shipping surface is narrow:

- one new row in `framework.md` § Roles
- one new section in `playbook.md` ("Meta-orchestrator role — framework
  continuity"), inserted between `## Mode-label discipline (v1.4.1+)`
  (line 547) and `## Review board — strict three-lens composition`
  (line 582)
- one new playbook entry-points-table row referencing Template 24
- one new template, `templates/24-meta-orchestrator-kickoff.md`
- updates to `README.md`, `CHANGELOG.md`, `ROADMAP.md`, `PROVENANCE.md`
  to reflect v1.4.2 and the new role
- additive enum widening (`"1.4.2"`) in
  `manifest/deliverable-manifest.schema.yaml`

This deliverable does **not** add any new verifier script, change any
existing role definition, change the phase state machine, change any
existing verifier signature, or alter the manifest schema beyond the
single additive enum entry. No FSM engine code is introduced; no
Johnny-OS Phase 4 / Phase 5 product work is opened; no Ontos source is
changed.

A reviewer should be able to summarize the deliverable in one sentence:
*the framework gains a named role, an invocation playbook, and a
kickoff template that together make cross-deliverable continuity
custody an explicit framework-native responsibility instead of a tacit
side-job of whichever Orchestrator session happens to be open.*

Risk is rated **medium**: there is no incident the deliverable repairs,
but the role's authority surface (halt-resume custody, scope-lock
recovery, stale-assumption audits) is real and could expand
operationally if the spec is loose. Phase B reviewers must therefore
specifically attack two failure shapes: (a) **paper-distinction** —
the role becomes a label retroactively applied to ordinary Orchestrator
behavior, and (b) **scope-creep** — Meta Orchestrator drifts into
per-deliverable phase dispatch.

Target release: **`llm-dev-v1` v1.4.2**, the next patch on the v1.4
line. The `v1.5.0` slot is **not** consumed by this deliverable; it
remains reserved for spinoff / extraction prep work tracked in
`project_v1_5_spinoff_prep`.

## 2. Scope

### In scope

- [ ] **Cluster A — Roles doctrine.** `framework.md` § Roles gains a
  new row for Meta Orchestrator. The row contains both a positive
  definition (what the role owns) and a negative constraint (what it
  does NOT own). No existing row is modified or removed.
- [ ] **Cluster B — Playbook invocation rules.** `playbook.md` gains a
  new section "Meta-orchestrator role — framework continuity"
  describing invocation triggers, non-triggers, standard outputs, stop
  conditions, meta-lifecycle / resumption / cleanup / stale-assumption
  entrypoint guidance, and Template 24 composition rules. An
  entry-points table row is added for Template 24.
- [ ] **Cluster C — Template 24.** New template
  `templates/24-meta-orchestrator-kickoff.md` follows the existing
  template house style (Templates 02, 08, 16): YAML frontmatter
  including `id`, `version`, `role: meta-prompt`, `audience`,
  `required_tokens`, `optional_tokens`, `depends_on`; opening prose;
  BEGIN/END block; halt catalog; version footer.
- [ ] **Cluster D — Public docs.** README banner bumped to v1.4.2;
  CHANGELOG `## v1.4.2 — Released 2026-04-28` entry; ROADMAP v1.4.2
  release entry plus explicit v1.4.2-vs-v1.5.0 split reaffirmation;
  PROVENANCE template-enumeration update (Template 24 added).
- [ ] **Cluster E — Manifest enum.**
  `manifest/deliverable-manifest.schema.yaml` `manifest_version` enum
  widened by one entry (`"1.4.2"`), additively, per release-discipline
  §1 of `framework.md` and the `verify-version-bump.sh` rule.
- [ ] **Cluster F — Verifier-coverage audit.** Phase A spec audits
  whether any existing `verify-*.sh` script detects a missing or
  malformed Template 24. If none, the spec records the gap as a known
  limit; no new verifier is added in this deliverable.
- [ ] **Cluster G — Lifecycle backing artifacts.** Required by P18
  (lifecycle-backing integrity) for any deliverable claiming
  `mode_label: framework lifecycle`: this spec, B.1 review-board
  artifacts, D.6 final-approval gate, retrospective with backing
  artifact citations, merge archive log.

### Out of scope (reaffirmed)

- FSM build, FSM repository scaffolding, any `llm-dev`/FSM RPC, API,
  schema, or wire format.
- Johnny-OS Phase 4 implementation; Johnny-OS Phase 5 implementation.
- Ontos source changes (Ontos_Context_Map.md regenerates as a side
  effect, but Ontos's source is untouched).
- Broad v1.6+ framework redesign or role-model rewrite.
- Removal or rename of any existing role, principle, or template.
- New verifier scripts (Cluster F audits coverage; does not author a
  new verifier).
- Changes to the phase state machine (A → B → C → D → E remains
  unchanged; meta-cycles are framed as standalone meta-cycles, not
  new phase suffixes).
- Bumping framework bundle version to `v1.5.0`. The `v1.5.0` slot
  remains reserved for spinoff / extraction prep work.

## 3. Role definition

### 3.1 Roles-table row (normative)

The `framework.md § Roles` table shall gain a new row whose Purpose
cell satisfies the **Success-Criterion-1 acceptance rule** (positive
definition + negative constraint):

| Role | Purpose | Authored by |
|------|---------|-------------|
| Meta Orchestrator | Owns cross-deliverable continuity, release-line custody, scope-lock recovery between deliverables, stale-assumption audits across cycles, halt-resume escalation hand-off. **Does not** replace the Orchestrator, override lifecycle gates, author per-phase product implementation, merge `llm-dev` and FSM into one system, or extend its authority beyond the active invocation-trigger scope. | claude-opus or codex (rotate per cycle); never the same family that authored the meta-cycle's primary input artifact |

### 3.2 Authority surface (normative)

Meta Orchestrator authority is **framework-native by role** within its
invocation-trigger scope (per pre-A canonical verdict §4.1 resolution
of U2). The role's authority is bounded by **scope**, not by user
delegation per invocation.

Concretely, the Meta Orchestrator may:

- M-A1. **Halt** a meta-cycle session (its own session, or a sibling
  meta-cycle dispatch) on detection of a falsified inherited assumption,
  scope violation, architectural fork, provenance contamination, or
  cross-provider model-pin exception.
- M-A2. **Author** meta-cycle proposal/handoff/closeout artifacts, and
  Template 24 instances.
- M-A3. **Coordinate** custody across deliverables (e.g. update a
  release-line tracker that spans multiple deliverables).
- M-A4. **Escalate** architectural-fork decisions to the user.

Meta Orchestrator may **not**:

- M-NA1. Halt a per-deliverable Orchestrator session inside that
  deliverable's lifecycle gates (Phase 0, A, B, C, D.1–D.6, E). Per-
  deliverable halt remains the per-deliverable Orchestrator's
  responsibility.
- M-NA2. Author per-phase product artifacts (specs, implementation,
  fix-summaries, peer/alignment/adversarial reviews, verifier outputs,
  retrospectives) for any single deliverable. Those remain the
  per-deliverable Orchestrator's and per-phase Workers'
  responsibility.
- M-NA3. Author or rule on D.6 final-approval gates (gate authority
  remains with the per-deliverable Orchestrator unless explicitly
  user-delegated for a specific cycle).
- M-NA4. Merge `llm-dev` and FSM, Ontos, or Johnny-OS into one system
  by override.
- M-NA5. Override the framework's circuit-breaker, P5 evidence-weighted
  consensus, or any lifecycle-gate exit criteria.

The boundary is operational, not aspirational: Phase B reviewers MUST
attack any spec language that lets Meta Orchestrator slip across the
M-NA1 / M-NA2 / M-NA3 / M-NA5 lines.

### 3.3 Invocation triggers

A Meta Orchestrator session is invoked **only** when one or more of the
following triggers fire:

- T1. **Closeout cycle spanning ≥2 prior deliverables.** Example: the
  v1.4.1 patch-line closeout cycle reconciled
  `framework-integrity-remediation` plus PR #68 Gemini wrapper
  maintenance plus public release surfaces into a single coherent
  v1.4.1 narrative (`docs/proposals/2026-04-27_llm-dev-v1-4x-closeout-proposal.md`).
- T2. **Release-line stamping.** Choosing whether work ships as
  `vX.Y.Z` patch vs `vX.Y+1.0` minor vs `vX+1.0.0` major when the
  decision spans multiple per-deliverable cycles or interacts with a
  reserved release slot (e.g. v1.5 spinoff/extraction reservation).
- T3. **Resumption after a session-spanning halt.** A halted state
  parked on a branch that a later session must safely resume (e.g.
  `project_phase_3_b1_r4_halt`).
- T4. **Stale-assumption audit.** A new session inherits a prompt or
  plan that may carry falsified assumptions from a prior cycle (per
  `feedback_verify_halt_plans` and
  `feedback_halt_at_falsified_assumption`).
- T5. **Architectural-fork escalation.** A deliverable surfaces a
  decision that exceeds its own scope (e.g. the FSM layering question
  surfaced during Phase 3 retros).

Triggers compose. A single Meta Orchestrator session may fire on more
than one trigger simultaneously.

### 3.4 Decision procedure (normative): Meta Orchestrator vs Orchestrator continuation

The decision procedure carries the spec's anti-paper-distinction
guarantee. Use this procedure verbatim before opening any Meta
Orchestrator session:

```
Q1. Does the planned work touch ≥2 distinct deliverables, OR a
    release-line decision that spans deliverables, OR a parked
    halt-state from a prior session, OR an architectural fork that
    exceeds a single deliverable's scope, OR a stale-assumption audit?
    NO  → not a Meta Orchestrator session. Continue with regular
          Orchestrator work in the active deliverable's lifecycle.
    YES → proceed to Q2.

Q2. Is the per-deliverable Orchestrator for the affected deliverable(s)
    able to handle the work inside its own Phase 0–E lifecycle without
    crossing M-NA1 (halting another deliverable's lifecycle), M-NA2
    (authoring another deliverable's per-phase artifacts), or M-NA3
    (issuing another deliverable's D.6 verdict)?
    YES → not a Meta Orchestrator session. Route the work to the
          per-deliverable Orchestrator(s).
    NO  → proceed to Q3.

Q3. Is the work bounded to **meta-cycle artifacts only** (proposal /
    handoff / closeout / kickoff / cross-deliverable verification ledger
    / scope-lock manifest spanning deliverables) — i.e. not
    per-deliverable product code or per-phase artifacts?
    NO  → re-scope before opening the session. Meta Orchestrator MUST
          NOT author per-deliverable product artifacts.
    YES → open the Meta Orchestrator session with Template 24 kickoff.
```

### 3.5 Worked examples

The following examples calibrate the decision procedure:

| Scenario | Decision | Reason |
|---|---|---|
| v1.4.1 patch-line closeout (reconciled framework-integrity-remediation + PR #68 + public release surfaces) | **Meta Orchestrator** | T1 fires (≥2 deliverables); Q2 NO (no single per-deliverable Orchestrator owns the public release narrative); Q3 YES (only meta-cycle artifacts are produced — proposal, retro restoration, public-doc closeout) |
| D7 secrets-management deliverable Phase E retrospective | **Regular Orchestrator** | Q1 NO (single deliverable, single lifecycle) |
| Phase 3 B.1 r4 halt-resume after Option B authorization | **Meta Orchestrator** | T3 fires (parked halt-state, session-spanning); Q2 NO (the Phase 3 deliverable's Orchestrator session ended with the halt); Q3 YES (resumption-routing artifacts only) |
| D8 runtime-state-dispatch-intent.yaml fixture review | **Regular Orchestrator** | Q1 NO (single deliverable) |
| Choosing whether Meta Orchestrator role itself ships as v1.4.2 vs v1.5.0 vs v2.0.0 | **Meta Orchestrator** (this very deliverable's pre-A) | T2 fires (release-line decision involving reserved v1.5.0 slot); Q3 YES (release-line decision is itself a meta-cycle artifact) |
| Routine reviewer rotation on a Phase B board | **Regular Orchestrator** | Q1 NO; rotation is per-deliverable |

### 3.6 Non-triggers (normative)

A Meta Orchestrator session is **not** invoked for:

- N1. A clean per-deliverable cycle. The Orchestrator handles its own
  Phase 0 → Phase E close.
- N2. Routine reviewer rotation within an existing review board.
- N3. Single-phase artifact authoring (a Worker role suffices).
- N4. Unanimous-Approve advancement between phases. The Orchestrator
  advances automatically (per playbook clean-boundary continuation).
- N5. Routine dependency bumps, typo fixes, or documentation typo
  corrections inside one deliverable.
- N6. Side-effect updates to a per-deliverable tracker row when a
  closeout cycle crosses it. Tracker writes belong to the per-
  deliverable Orchestrator session that owns that tracker; the Meta
  Orchestrator session **routes** the work, it does not directly
  edit the tracker row.

### 3.7 Standard outputs (normative)

A Meta Orchestrator session produces one or more of:

- O1. A meta-cycle proposal under `docs/proposals/`.
- O2. A meta-cycle handoff under `docs/handoffs/`.
- O3. A meta-cycle kickoff document instantiated from Template 24.
- O4. A cross-deliverable verification ledger.
- O5. A scope-lock manifest covering more than one deliverable.
- O6. A release-line decision artifact (e.g. "this work ships as
  v1.4.2; v1.5.0 stays reserved").

It does **not** produce per-deliverable product implementation,
per-phase artifacts (specs, peer/alignment/adversarial reviews,
implementations, fix-summaries, verifier outputs, D.6 verdicts), or
per-deliverable retrospectives.

### 3.8 Stop conditions (normative)

A Meta Orchestrator session must halt at:

- S1. **Falsified inherited assumption** — any prompt-inherited claim
  that proves false on direct verification halts the session at the
  assumption line, not after it (per
  `feedback_halt_at_falsified_assumption`).
- S2. **Scope violation** — a would-be edit outside the active
  scope-lock allowlist halts and surfaces a routing decision.
- S3. **Architectural fork** — a decision that branches the architecture
  (e.g. the FSM layering decision) halts and routes to the user.
- S4. **Provenance contamination** — detected mixing of prior-version
  or unrelated artifacts in the active workspace halts.
- S5. **Cross-provider model-pin exception** — per
  `feedback_model_selection_bias`, a Claude Meta Orchestrator must
  not hardcode model versions for other providers; if a CLI returns a
  model-deprecation error, halt and surface.
- S6. **Destructive repository operation requested or implied** — force
  push to a protected branch, history rewrite, or any equivalent
  high-blast-radius operation halts and routes to the user.
- S7. **Crossed authority line** — any in-session attempt to violate
  M-NA1 / M-NA2 / M-NA3 / M-NA5 halts immediately with a self-incident
  log entry.

## 4. Separation from existing Orchestrator (normative boundary table)

| Concern | Orchestrator (existing) | Meta Orchestrator (new) |
|---|---|---|
| Scope | One deliverable's lifecycle | Cross-deliverable continuity / release-line custody / halt-resume / stale-assumption audits / architectural forks |
| Phase ownership | Phase 0 → Phase E inside the deliverable | No per-deliverable phase ownership |
| Dispatch authority | Workers, review-board families, verifiers, D.6 gate | Meta-cycle dispatchers (other Meta Orchestrators or Workers authoring meta-cycle artifacts) only |
| Artifact authoring | Tracker, scope-lock manifest, dispatch-intent/result, canonical verdicts, final-approval gate, retrospective | Meta-cycle proposal/handoff/closeout/kickoff, cross-deliverable verification ledger, cross-deliverable scope-lock manifest, release-line decision |
| Halt authority | Halts inside its own deliverable's lifecycle | Halts inside its own meta-cycle scope; never halts another deliverable's lifecycle from outside |
| Gate authority | Owns D.6 final-approval | Does not author D.6 verdicts; does not override lifecycle gates |
| Continuation default | Clean-boundary continuation (per playbook) | Same default; Meta Orchestrator is invoked only at meta-decision boundaries |
| User-routing requirement | Halt for real decision boundary | Halt for: stop conditions S1–S7 only |

## 5. FSM future-consumer relationship

`llm-dev` defines workflow semantics; FSM is a future external engine
that may execute those semantics. This deliverable does **not**
specify any `llm-dev`/FSM RPC, API, schema, or wire format.

When the FSM repository is opened, Meta Orchestrator **is intended to
own** the cross-system contract design across the two systems. Until
then, Meta Orchestrator is purely a `llm-dev` doctrine + playbook +
template artifact, and any reference to a Meta-Orchestrator-owned
contract should be read as **conditional future intent**, not a current
commitment.

The Layer fence (next subsection) records the layering this deliverable
**adopts** as its operating assumption. The FSM-layering note
(`docs/proposals/2026-04-28_fsm-layering-architecture-note.md`,
status: draft) is supplementary rationale, not ratified pre-existing
doctrine.

### 5.1 Layer fence (this deliverable's operating assumption)

This deliverable adopts the following layering as its operating
assumption (verbatim mirror of FSM-layering note §2; treated here as
proposal-level layering claim, not as ratified pre-existing doctrine
per pre-A canonical verdict §4.2 resolution of U3):

| Layer | Responsibility | What it is not |
|---|---|---|
| **`llm-dev`** | Doctrine, lifecycle semantics, roles, gates, templates, playbook rules, **Meta Orchestrator pattern**. | Not the runtime engine that schedules and resumes workflow instances. |
| **FSM** | Reusable workflow engine: state transitions, pause/resume, dispatch, approvals, retries, recovery, execution contracts. | Not the place where Johnny-OS-specific product policy or project docs live. |
| **Johnny-OS** | Host product/control plane: surfaces, ledger, runtime registry, notifications, workspace selection, authority enforcement, integration with Ontos and FSM. | Not the canonical home for generic workflow-engine logic if FSM is externalized. |
| **Ontos** | Reference graph and context system: documents, context bundles, project/workspace registry, graph query. | Not the workflow engine or approval state machine. |

The Meta Orchestrator role lives in the **`llm-dev`** layer.

## 6. Template 24 schema (normative)

The new template `frameworks/llm-dev-v1/templates/24-meta-orchestrator-kickoff.md`
shall conform to the existing template house style (Templates 02, 08,
16). The required structure is:

### 6.1 Frontmatter (mandatory)

```yaml
---
id: meta-orchestrator-kickoff
version: 1.0.0
role: meta-prompt
audience: orchestrator
required_tokens:
  - META_CYCLE_ID
  - INVOCATION_TRIGGER
  - SPANNING_DELIVERABLES
  - EXPECTED_OUTPUTS
  - SCOPE_LOCK_PATHS
optional_tokens:
  - DATE
  - PRIOR_HALT_STATE_REF
  - RELEASE_LINE_DECISION
  - PROPOSED_RESUMPTION_PROMPT
depends_on:
  - framework.md
  - playbook.md
  - 01-worker-session-contract.md
  - 02-phase-dispatch-handoff.md
---
```

### 6.2 Top-level sections (mandatory)

In order:

1. **Charter** — 1–3 sentences: this is a Meta Orchestrator session;
   it is bounded to meta-cycle work; it does not replace per-deliverable
   Orchestrators.
2. **Invocation trigger** — exactly one of T1–T5 (or a composition);
   evidence locator.
3. **Spanning deliverables** — list of deliverable IDs the meta-cycle
   touches; each entry references its own tracker.
4. **Scope-lock manifest** — paths the meta-cycle MAY write,
   forbidden-paths, cardinality.
5. **Authority block** — the M-A1…M-A4 / M-NA1…M-NA5 surface from
   spec §3.2, restated verbatim.
6. **Decision procedure recap** — Q1/Q2/Q3 from spec §3.4, restated
   verbatim, with the YES/NO that opened *this* session.
7. **Expected outputs** — list of O1–O6 the session intends to
   produce.
8. **Stop conditions** — S1–S7 from spec §3.8, restated verbatim, with
   any cycle-specific additions.
9. **Composition notes** — how this kickoff composes with Templates
   00, 02, 11 (see §6.3).
10. **Halt catalog** — extending the contract's meta-orchestrator
    entry; one halt class per stop condition.
11. **Final report schema reference** — points to
    `01-worker-session-contract.md` § final-report schema, with the
    Meta Orchestrator-specific fields enumerated.
12. **Version footer** — `v1.0.0` (template's own version).

### 6.3 Composition with Templates 00, 02, 11

Template 24 is a **kickoff** (opens a meta-cycle), not a substitute for:

- Template 00 (Orchestrator runbook) — Template 24 does NOT define the
  per-deliverable phase machine. The meta-cycle's downstream
  per-deliverable Orchestrators continue to use Template 00.
- Template 02 (Phase dispatch handoff) — Template 24 does NOT dispatch
  phase work. When a meta-cycle needs to dispatch into a per-
  deliverable phase (e.g. trigger a Phase E retro on a stalled
  deliverable), it routes to a per-deliverable Orchestrator session
  that uses Template 02.
- Template 11 (Continuation prompt) — Template 24 does NOT continue a
  worker session. Continuation lives at the worker level. Template 24
  may **reference** a continuation-prompt artifact in its
  `PROPOSED_RESUMPTION_PROMPT` token when the trigger is T3
  (resumption after halt), but the continuation prompt itself is
  authored separately under Template 11.

The composition rule is: Template 24 opens the meta-cycle scope,
identifies what is in scope and what is not, and routes work back to
the appropriate per-deliverable Orchestrator(s) for execution.

## 7. Public-doc impact (concrete diff intent)

### 7.1 README.md

- Change the version banner from `v1.4.1` to `v1.4.2`.
- Add Meta Orchestrator to the Roles summary block (one bullet line).
- Add Template 24 to the templates summary block.
- Add a one-sentence note: "v1.4.2 ships the Meta Orchestrator pilot
  role; v1.5.0 stays reserved for spinoff/extraction prep."

### 7.2 CHANGELOG.md

- Insert `## v1.4.2 — Released 2026-04-28 (PR #<TBD>)` entry above the
  `v1.4.1` entry. Body: 3-paragraph summary covering (a) what shipped
  (Roles row, playbook section, Template 24, public-doc updates,
  manifest enum), (b) reaffirmation that no FSM build / Phase 4/5 /
  Ontos work is opened, (c) explicit reaffirmation that v1.5.0 is
  reserved for spinoff/extraction prep.
- The PR number replaces `<TBD>` once the PR is opened.

### 7.3 ROADMAP.md

- Add a `## v1.4.2 — Released 2026-04-28` entry above v1.4.1.
- The entry MUST contain the explicit split reaffirmation:
  - `v1.4.2` = **Meta Orchestrator pilot** (this deliverable)
  - `v1.5.0` = **spinoff / extraction prep** (per
    `project_v1_5_spinoff_prep`)
- This guards against future drift where additive features
  accidentally consume the v1.5.0 slot.

### 7.4 PROVENANCE.md

- Update the template enumeration to include Template 24 (currently
  enumerates 00–23 implicitly via the directory glob; add an explicit
  one-line note that the bundle has 24 normative templates as of
  v1.4.2).
- Reaffirm v1.4.2 as the patch-line release-line; do not promote
  v1.5.0.

## 8. Verifier impact

### 8.1 Existing verifier coverage (audit)

`bash frameworks/llm-dev-v1/scripts/verify-all.sh` runs:

- `verify-schema.sh` — validates manifest schema; will exercise the
  enum widening.
- `verify-tokens.sh` — validates token usage; Template 24's tokens
  must be in the tokens glossary or declared as new.
- `verify-frontmatter.sh` — validates template frontmatter; Template
  24's frontmatter must conform.
- `verify-p3.sh` — three-family floor; not engaged at pre-A.
- `verify-pre-a.sh` — pre-A entry-point validation.
- `verify-gate-categories.sh` — gate-category coverage.
- `verify-artifact-paths.sh` — artifact-path conformance.
- `verify-portability.sh` — adopter-portability.
- `verify-circuit-breaker.sh` — circuit-breaker prose checks.
- `verify-family-dispatch.sh` — defaults to allow-pending; does not
  fail without an intent file.
- `verify-shellcheck.sh` — no shell scripts added by this
  deliverable.
- `verify-version-bump.sh` — REQUIRES `"1.4.2"` in
  `manifest_version` enum once CHANGELOG carries `## v1.4.2 —
  Released ...`. This is the load-bearing check for Cluster E.
- `verify-watch-item.sh` — watch-item carry-forward.
- `verify-self-review-caveat.sh` — self-review caveat.
- `verify-advisory-stress-test.sh` — advisory-adversarial stress.
- `verify-d6-gate.sh` (fixture) — bundle fixture, gates structural
  D.6 schema.

**Audit result.** No existing verifier specifically checks **Template
24 presence**, **playbook section presence**, or **Roles-table row
content**. `verify-frontmatter.sh` will catch a malformed Template 24
frontmatter; `verify-tokens.sh` will catch an unrecognized token.
Mechanical structural conformance is therefore *partially* covered:
Template 24's existence and presence in the playbook entry-points
table are **not** mechanically verified.

### 8.2 Resolution of verifier gap

This deliverable accepts the gap as a **known limit**. Adding a new
verifier script to detect Template 24 presence is out of scope per §2;
a structural check for "every template referenced in the entry-points
table must exist on disk" would be a useful future v1.4.x patch but
not strictly required by this deliverable's success criteria. The
gap is recorded in §11 (Open items) so a later cycle can address it.

`verify-all.sh` itself MUST stay green on the merged tree (Success
Criterion 6). Phase D.5 verifiers (codex + gemini) re-run it against
the merged tree.

## 9. Manifest enum widening (normative)

`frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml`
`manifest_version` enum is extended **additively** with the single
entry `"1.4.2"`. The existing entries (`"1.0.0"`, `"1.1.0"`, …,
`"1.4.0"`, `"1.4.1"`) are unchanged. `"1.5.0"` is **not** added.

Per `verify-version-bump.sh` semantics, this widening is required
because CHANGELOG.md gains a `## v1.4.2 — Released 2026-04-28` entry
in Cluster D.

## 10. Success criteria

S-C 1. `framework.md` has a Meta Orchestrator row in the Roles table.
The row's Purpose cell contains both a positive definition AND a
negative constraint (positive: what the role owns; negative: what it
does NOT own). The acceptance test is a `grep -E
"Meta Orchestrator.*Does not"` on the rendered Roles section.

S-C 2. `playbook.md` contains a "Meta-orchestrator role — framework
continuity" section between `## Mode-label discipline (v1.4.1+)` and
`## Review board — strict three-lens composition`. The section
contains all six required parts: invocation triggers (T1–T5),
non-triggers (N1–N6), standard outputs (O1–O6), stop conditions
(S1–S7), meta-lifecycle/resumption/cleanup/stale-assumption entrypoint
guidance, Template 24 reference.

S-C 3. `playbook.md` § "Entry points" gains a row referencing Template
24 with trigger phrase "Need to coordinate cross-deliverable continuity
/ release-line / halt-resume / stale-assumption / architectural fork."

S-C 4. `templates/24-meta-orchestrator-kickoff.md` exists and conforms
to spec §6 schema (frontmatter shape, all 12 mandatory sections,
BEGIN/END block, halt catalog, version footer).

S-C 5. README, CHANGELOG, ROADMAP, PROVENANCE honestly reflect v1.4.2
and the Meta Orchestrator role; ROADMAP includes the explicit
v1.4.2-vs-v1.5.0 split reaffirmation.

S-C 6. `bash frameworks/llm-dev-v1/scripts/verify-all.sh` PASSES on
the final merged tree (no `failed` entries; expected-skipped entries
acceptable).

S-C 7. `manifest_version` enum widened to include `"1.4.2"`; `"1.5.0"`
not added.

S-C 8. D.6 final-approval gate at
`frameworks/llm-dev-v1/review-board/meta-orchestrator-role-D.6-orchestrator-gate.md`
passes per `verify-d6-gate.sh` fixture schema.

S-C 9. Fresh-clone merge into `main` lands cleanly with `--no-ff` and
no merge conflicts.

S-C 10. Phase E retrospective at `docs/retros/meta-orchestrator-role-retro.md`
exists, cites all lifecycle backing artifacts (per P18), and includes
≥6 framework-learnings items (per `feedback_handoff_framework_learnings`).

## 11. Open items (recorded; not blocking)

- O-I 1. **Template-24 mechanical presence verifier.** No existing
  `verify-*.sh` script detects whether Template 24 exists or whether
  it is referenced from the playbook entry-points table. Future v1.4.x
  patch could add a generic "every template referenced in playbook
  entry-points must exist on disk" check. Out of scope for this
  deliverable.
- O-I 2. **Decision-procedure self-test.** Spec §3.4's decision
  procedure is prose. A future cycle could encode it as a static-
  inspection helper. Out of scope.
- O-I 3. **FSM future-consumer formalization.** When FSM is later
  opened, a separate cycle will turn §5's conditional intent into a
  concrete contract.
- O-I 4. **Layer fence promotion.** If the FSM-layering note is later
  promoted from `status: draft` to a ratified strategy doc, the spec
  §5.1 wording can be updated from "operating assumption" to "ratified
  layering". Tracked in `project_v1_5_spinoff_prep` rationale chain.

## 12. Halt catalog (carry-forward to Template 24)

Per spec §3.8, the meta-orchestrator-kickoff template (Template 24)
extends the contract's halt catalog with seven halt classes (S1–S7).
Phase C implementation MUST encode these halts verbatim in Template
24's halt catalog section. Phase B reviewers MUST attack any
weakening of the halt catalog (e.g. softening "halt at the assumption
line" to "raise a flag for the user to consider").

## 13. Lifecycle backing artifacts (P18 inventory)

Per P18 (lifecycle-backing integrity), this deliverable claiming
`mode_label: framework lifecycle` MUST be backed by:

- this spec (Phase A)
- `frameworks/llm-dev-v1/review-board/meta-orchestrator-role-B.1-r1-verdict.md` (Phase B canonical verdict)
- `frameworks/llm-dev-v1/review-board/meta-orchestrator-role-D.6-orchestrator-gate.md` (Phase D.6 final approval)
- D.5 verifier outputs (codex + gemini)
- `docs/retros/meta-orchestrator-role-retro.md` (Phase E)
- merge archive log under `docs/logs/`

`verify-lifecycle-claim.sh` (added by framework-integrity-remediation
in v1.4.1) will mechanically validate this inventory.

## 14. Phase B review-board obligations

Phase B's three-family review board (claude-sonnet peer + codex
alignment + gemini adversarial) MUST specifically attack:

- B-A1. **Paper-distinction failure shape.** Where in §3 / §4 / §5
  does the spec language let the Orchestrator/Meta Orchestrator
  distinction collapse back into "the role is whichever Orchestrator
  session does meta work"?
- B-A2. **Scope-creep failure shape.** Where in §3.4 / §3.7 / §6 does
  the spec language let the Meta Orchestrator drift into per-
  deliverable phase dispatch (M-NA1 / M-NA2 / M-NA3 / M-NA5)?
- B-A3. **Authority-block tightness.** Are M-A1…M-A4 sufficient and
  M-NA1…M-NA5 sufficiently bounded? Is any halt-authority phrasing
  ("framework-native by role within invocation-trigger scope")
  exploitable?
- B-A4. **Layer-fence honesty.** Is §5 / §5.1 honest about FSM not
  being committed to here? Is "operating assumption" wording sticky
  enough that future readers can't cite the Layer fence as ratified
  doctrine?
- B-A5. **Decision-procedure crispness.** Does spec §3.4's Q1/Q2/Q3
  have any false-positive or false-negative case the worked examples
  miss?
- B-A6. **Verifier-gap risk.** Is §8's "accept the gap" rationale
  sound, or does it leave a load-bearing structural check out?
