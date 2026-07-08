---
id: meta-orchestrator-role-spec
deliverable_id: meta-orchestrator-role
role: spec-author
family: claude-opus
version: 1.0
revision: r2
status: completed
risk_level: medium
target_release: v1.4.2
phase: A
mode_label: framework lifecycle
depends_on:
  - framework.md
  - playbook.md
  - templates/00-orchestrator-runbook.md
  - templates/02-phase-dispatch-handoff.md
  - templates/08-retrospective.md
  - templates/11-continuation-prompt.md
  - templates/16-proposal-review.md
  - tokens.md
inputs:
  - docs/proposals/2026-04-28_meta-orchestrator-role-proposal.md
  - docs/proposals/2026-04-28_fsm-layering-architecture-note.md
  - docs/trackers/meta-orchestrator-role.md
  - docs/.project-internal/reviews/meta-orchestrator-role-proposal-verdict.md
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

- **Cluster A — Roles doctrine** *(Phase C work).* `framework.md` § Roles gains a
  new row for Meta Orchestrator. The row contains both a positive
  definition (what the role owns) and a negative constraint (what it
  does NOT own). No existing row is modified or removed.
- **Cluster B — Playbook invocation rules** *(Phase C work).* `playbook.md` gains a
  new section "Meta-orchestrator role — framework continuity"
  describing invocation triggers, non-triggers, standard outputs, stop
  conditions, meta-lifecycle / resumption / cleanup / stale-assumption
  entrypoint guidance, and Template 24 composition rules. An
  entry-points table row is added for Template 24.
- **Cluster C — Template 24** *(Phase C work).* New template
  `templates/24-meta-orchestrator-kickoff.md` follows the existing
  template house style (Templates 02, 08, 16): YAML frontmatter
  including `id`, `version`, `role: meta-prompt`, `audience`,
  `required_tokens`, `optional_tokens`, `depends_on`; opening prose;
  BEGIN/END block; halt catalog; version footer.
- **Cluster D — Public docs** *(Phase C work).* README banner bumped to v1.4.2;
  CHANGELOG `## v1.4.2 — Released 2026-04-28` entry; ROADMAP v1.4.2
  release entry plus explicit v1.4.2-vs-v1.5.0 split reaffirmation;
  PROVENANCE template-enumeration update (Template 24 added).
- **Cluster E — Manifest enum** *(Phase C work).*
  `manifest/deliverable-manifest.schema.yaml` `manifest_version` enum
  widened by one entry (`"1.4.2"`), additively, per release-discipline
  §1 of `framework.md` and the `verify-version-bump.sh` rule.
- **Cluster F — Tokens glossary update** *(Phase C work; new in r2 per ALIGN-1).*
  `tokens.md` gains entries for the new Template 24 tokens
  (`<META_CYCLE_ID>`, `<INVOCATION_TRIGGER>`, `<SPANNING_DELIVERABLES[]>`,
  `<EXPECTED_OUTPUTS[]>`, `<SCOPE_LOCK_PATHS[]>`,
  `<PRIOR_HALT_STATE_REF?>`, `<RELEASE_LINE_DECISION?>`,
  `<PROPOSED_RESUMPTION_PROMPT?>`) so `verify-tokens.sh` can resolve
  them. Additive only; no rename or removal of existing tokens.
- **Cluster G — Verifier-coverage audit** *(Phase A activity, recorded in §8;
  no Phase C work product).* Phase A audits whether any existing
  `verify-*.sh` script detects a missing or malformed Template 24.
  Result is recorded in §8.1; no new verifier is added in this
  deliverable.
- **Cluster H — Lifecycle backing artifacts** *(produced across the
  full lifecycle; not a single Phase C task).* Required by P18
  (lifecycle-backing integrity) for any deliverable claiming
  `mode_label: framework lifecycle`: this spec (Phase A), B.1 family
  review-board artifacts + B.3 canonical verdict (Phase B), D.6
  final-approval gate, retrospective with backing artifact citations
  (Phase E), merge archive log.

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
| Meta Orchestrator | Owns cross-deliverable continuity, release-line custody, scope-lock recovery between deliverables, stale-assumption audits across cycles, halt-resume escalation hand-off. **Does not** replace the Orchestrator, override lifecycle gates, author per-phase product implementation, merge `llm-dev` and FSM into one system, or extend its authority beyond the active invocation-trigger scope. | claude-opus or codex (any framework-supported family). Family rotation enforced per §3.2 — see family-rotation-rule. |

### 3.2 Authority surface (normative)

Meta Orchestrator authority is **framework-native by role** within its
invocation-trigger scope (per pre-A canonical verdict §4.1 resolution
of U2). The role's authority is bounded by **scope**, not by user
delegation per invocation.

**Family rotation rule (normative, promoted from §3.1 table cell per
PEER-6).** The Meta Orchestrator session for any meta-cycle MUST be
authored by a family that did **not** author the meta-cycle's primary
input artifact (the spec being closed out, the deliverable that
parked the halt-state, the deliverable whose architectural fork is
being escalated, etc.). Same-family rotation across consecutive
meta-cycles is not required, but same-family authorship of the
primary input AND the meta-cycle session in the same cycle is
forbidden. Enforcement: orchestrator preflight check at Template 24
kickoff time; halt and re-route if violated.

**Scope note (normative).** The family-rotation rule above binds only
the **Meta Orchestrator session itself**. It does **not** impose a
family constraint on a downstream per-deliverable Orchestrator parent
session opened by the kickoff. Downstream family rotation resumes at
the actual authoring/review/verifier roles (Phase A spec author, Phase
B / D.2 reviewers, D.5 verifiers, and any other role explicitly named
by the framework).

### 3.2.1 Kickoff / dispatch guardrails (normative)

A Meta Orchestrator kickoff and any downstream prompt packet authored
from that kickoff MUST obey the following guardrails:

1. **Scope-true family rotation.** Do not extrapolate the Meta
   Orchestrator family-rotation rule onto downstream per-deliverable
   Orchestrator parent sessions. Parent-session family is
   unconstrained unless another framework rule explicitly says
   otherwise.
2. **No invented halts.** Kickoff or dispatch prompts may introduce
   only halt conditions already defined by the framework (for example
   S1–S7, a per-deliverable halt catalog, or another cited normative
   rule) or explicitly user-stated for the current task. Risk notes
   that are not framework halts must be phrased as guidance, not as
   prompt-local stop conditions.
3. **Verified authority citations.** If a kickoff/dispatch cites a
   framework rule as authority for a constraint, the author MUST
   re-read the cited source section before writing the constraint. Do
   not defend or propagate a rule whose scope has not been verified.
4. **Single canonical prompt surface.** If a kickoff references a
   standalone next-session prompt file and also includes inline prompt
   text, the standalone file is canonical unless the kickoff says
   otherwise explicitly. Conflicting dual prompt surfaces are invalid;
   either embed byte-identical text or replace the kickoff body with a
   short handoff to the canonical file.
5. **Merge-authority hygiene.** A kickoff/dispatch MUST NOT invent
   merge, push, or PR-merge authority. Those steps require explicit
   current-task user authorization; otherwise the session surfaces at
   the relevant gate instead of auto-merging.
6. **Implementation lifecycle delegation.** A downstream
   implementation-orchestrator handoff MUST NOT imply that the
   Meta Orchestrator personally runs a per-deliverable strict-P3 board
   by default. By default, the implementation orchestrator owns the
   slice lifecycle end-to-end, including deterministic validation,
   external board dispatch as lifecycle dispatcher/operator,
   receipt/artifact collection, implementation/fix-author work,
   redispatch, D.6, and Phase E. The handoff MUST distinguish lifecycle
   dispatcher/operator, implementation author/fix-author, and external
   review/verifier/final-approval seats. Dispatching a review is not
   occupying the review seat: the implementation orchestrator may run
   external board dispatches as dispatcher, but MUST NOT count its own
   family as a review/verifier seat.

Concretely, the Meta Orchestrator may:

- M-A1. **Halt its own session** on detection of a falsified inherited
  assumption, scope violation, architectural fork, provenance
  contamination, or cross-provider model-pin exception. (Tightened in
  r2 per ADV-6: a Meta Orchestrator MAY NOT directly halt a sibling
  Meta Orchestrator session — sibling halts route through user
  routing, never agent-to-agent halt authority. This prevents the
  authority-deadlock failure mode where two concurrent Meta
  Orchestrators halt each other in a loop.)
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

- T1. **Closeout cycle spanning ≥2 prior or concurrent deliverables**
  (broadened in r2 per ADV-4 to include concurrent-collision cases).
  Example: the v1.4.1 patch-line closeout cycle reconciled
  `framework-integrity-remediation` plus PR #68 Gemini wrapper
  maintenance plus public release surfaces into a single coherent
  v1.4.1 narrative (`docs/proposals/2026-04-27_llm-dev-v1-4x-closeout-proposal.md`).
  Concurrent collision example: two active deliverables conflict on
  the same path during Phase C; neither per-deliverable Orchestrator
  has authority to resolve the cross-cut. T1 fires.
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
- T5. **Architectural-fork escalation** (tightened in r2 per ADV-3 to
  prevent self-escalation abuse). An "architectural fork" requires
  ALL of the following:
  1. The decision affects **≥2 distinct architectural layers** as
     defined in §5.1 (`llm-dev`, FSM, Johnny-OS, Ontos), OR a
     framework-wide doctrine principle (P1–P18+).
  2. The decision touches a **layer-boundary contract** or
     framework-wide doctrine that no single deliverable owns.
  3. The decision **cannot be solved inside any one deliverable's
     spec** — i.e. no candidate per-deliverable Orchestrator can
     resolve it without violating its own scope-lock.
  Subjective / convenience escalations do NOT qualify; a Meta
  Orchestrator MUST refuse a T5 invocation that fails any of these
  three tests and route the work back to the per-deliverable
  Orchestrator(s) per Q2.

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

### 3.4.1 Template 24 mandate (normative; added in r2 per ADV-1)

When Q3 returns YES, the Meta Orchestrator session **MUST** be opened
with `templates/24-meta-orchestrator-kickoff.md`. Opening a meta-
cycle with any other template (00 orchestrator-runbook, 02 phase-
dispatch-handoff, 11 continuation-prompt, etc.) constitutes a P1
anti-collapse violation: the role's authority surface (M-A1..M-A4,
M-NA1..M-NA5) is encoded in Template 24's authority block (§6.2
section 5), and using a different template detaches the session from
that authority surface.

Enforcement is doctrinal at v1.4.2 (the structural verifier is
recorded as O-I 1; mechanical enforcement is deferred to a future
v1.4.x patch). The doctrinal enforcement points are:

- a. **Template 24's first action** is a self-check: the session
  reads back its own template identity from the kickoff document's
  frontmatter `id:` field and halts (S7) if the value is not
  `meta-orchestrator-kickoff` (the canonical `id` declared by §6.1's
  frontmatter schema; matches the file
  `templates/24-meta-orchestrator-kickoff.md`). The self-check
  targets the existing `id:` key — no new frontmatter key is added.
- b. **Playbook §"Meta-orchestrator role — framework continuity"**
  explicitly mandates Template 24 for any meta-cycle and lists
  alternative-template usage as a halt-trigger.
- c. **Phase E retrospective** for any cycle invoking Meta
  Orchestrator MUST cite the Template 24 kickoff path in its
  lifecycle backing artifacts; absence of that citation is a P18
  hollow-backing violation under `verify-lifecycle-claim.sh`.

The combination of (a) + (b) + (c) closes the ADV-1 loophole at the
doctrine level: an agent that bypasses Template 24 fails self-check
(a), fails playbook-conformance audit (b), and fails P18 backing
integrity (c). Mechanical enforcement remains a follow-up open item
(O-I 1).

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
| Single-deliverable Phase C worker halt resumed via Template 11 continuation prompt | **Regular Orchestrator** | Q1 looks YES on T3 (parked halt-state) but Q2 NO: per-deliverable Orchestrator owns Phase C dispatch + Template 11 continuation; there is no cross-deliverable continuity work to do |
| Single-deliverable stale-assumption discovered mid-Phase A by the spec author | **Regular Orchestrator** | Q1 looks YES on T4 (stale-assumption) but Q2 NO: the per-deliverable Orchestrator handles falsified-assumption halt inside its own Phase A. Meta Orchestrator is invoked only when the stale assumption is **inherited from a prior cycle** and resolution requires touching that prior cycle's artifacts |

### 3.5.1 Scope-lock manifest constraints (normative; added in r2 per ADV-2 blocker)

A Meta Orchestrator session's scope-lock manifest (whether emitted as
O5 or as the in-Template-24 `<SCOPE_LOCK_PATHS[]>` block) is subject
to a mandatory **forbidden-paths** constraint that S2 enforces
**before** an edit is attempted, not after the manifest is written.
The forbidden-paths constraint closes the ADV-2 loophole where a
hostile or careless meta-cycle could whitelist product code in its
own manifest and then exploit S2's "edit allowed if in allowlist"
semantics.

A meta-cycle scope-lock manifest MUST NOT include any of:

- F-1. **Per-deliverable product code paths.** Anything outside
  `docs/`, `frameworks/llm-dev-v1/` doctrine/playbook/template/
  public-doc surfaces, or other recognized framework-meta paths.
  Specifically forbidden: `src/`, `core/`, `lib/`, `app/`, any code
  directory belonging to a host product (Johnny-OS, FSM, Ontos
  source, etc.).
- F-2. **Per-deliverable tracker rows.** Per N6, tracker writes
  belong to the per-deliverable Orchestrator that owns the tracker.
  A meta-cycle that needs a per-deliverable tracker updated MUST
  route the update to that per-deliverable Orchestrator session, not
  edit the tracker directly.
- F-3. **Per-phase artifacts under another deliverable's review-board
  path.** A meta-cycle does not author per-phase artifacts for OTHER
  deliverables (per M-NA2). Including
  `frameworks/llm-dev-v1/review-board/<other-deliverable>-*` paths
  in a meta-cycle's allowlist is a violation. **Carve-out (added in
  r2 per ADV-7 watch):** the meta-cycle's *own* review-board entries
  — `frameworks/llm-dev-v1/review-board/<meta-cycle-id>-*` — are
  permitted (proposal reviews, kickoff verdicts, the meta-cycle's
  own D.6, etc.). Same shape as F-4's D.6 carve-out.
- F-4. **D.6 final-approval gate paths** for any deliverable other
  than the meta-cycle's own (if the meta-cycle itself has a D.6, it
  is at `frameworks/llm-dev-v1/review-board/<meta-cycle-id>-D.6-orchestrator-gate.md`).

Enforcement: a Meta Orchestrator session preflighting its scope-lock
manifest MUST check each entry against F-1–F-4 BEFORE the manifest
is committed. Any forbidden entry triggers S2 + S7 with a self-
incident log entry, and the session halts before any edit is
attempted. This makes the manifest itself unable to bypass M-NA1 /
M-NA2 / M-NA3 / M-NA5.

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
- O5. A **cross-deliverable** scope-lock manifest — i.e. a manifest
  whose allowlist spans paths owned by ≥2 distinct deliverables. (A
  single-deliverable scope-lock manifest remains the per-deliverable
  Orchestrator's artifact per P11; PEER-3.)
- O6. A release-line decision artifact (e.g. "this work ships as
  v1.4.2; v1.5.0 stays reserved").
- O7. A one-shot implementation-orchestrator handoff prompt that routes
  a deliverable to its owning implementation orchestrator. The prompt
  is a control-plane artifact: it may delegate end-to-end execution to
  the implementation orchestrator, but it does not make the Meta
  Orchestrator the default board runner and does not let the
  implementation author family count as a review/verifier seat.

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
- S5. **Cross-provider model-pin exception** — per P14 and the
  framework's model-selection-exclusion rule, a Meta Orchestrator
  session of **any family** must not hardcode model versions for
  another provider's CLI; if a CLI returns a model-deprecation error
  or persistent capacity-exhaustion (429) on its default model and
  the session is tempted to substitute a foreign-family model, halt
  and surface. Same-family fallback via the documented
  `dispatch-family-review.sh` `fallback_models[]` mechanism is
  permitted; cross-family substitution is not.
- S6. **Destructive repository operation requested or implied** — force
  push to a protected branch, history rewrite, or any equivalent
  high-blast-radius operation halts and routes to the user.
- S7. **Crossed authority line** — any in-session attempt to violate
  M-NA1 / M-NA2 / M-NA3 / M-NA4 / M-NA5 halts immediately with a
  self-incident log entry. (M-NA4 added per peer-review §4 coherence
  audit; absence from S7 was a coherence gap, not an exploit.)

## 4. Separation from existing Orchestrator (normative boundary table)

| Concern | Orchestrator (existing) | Meta Orchestrator (new) |
|---|---|---|
| Scope | One deliverable's lifecycle | Cross-deliverable continuity / release-line custody / halt-resume / stale-assumption audits / architectural forks |
| Phase ownership | Phase 0 → Phase E inside the deliverable | No per-deliverable phase ownership |
| Dispatch authority | Workers, review-board families, verifiers, D.6 gate. For one-shot implementation-orchestrator handoffs, the implementation orchestrator owns external board dispatch as lifecycle dispatcher/operator; that dispatcher role is not a review/verifier seat, and the implementation author's own family remains excluded from review/verifier counting. | Meta-cycle dispatchers only — i.e. dispatching another Meta Orchestrator session or dispatching a Worker (e.g. claude-sonnet, codex, gemini) **specifically to author a meta-cycle artifact** (cross-deliverable verification ledger, cross-deliverable scope-lock manifest, meta-cycle proposal review). Meta Orchestrator does **not** dispatch per-phase workers (spec-author, peer/alignment/adversarial reviewers, implementers, fix-authors) for any single deliverable unless a slice explicitly delegates that execution role; per-phase dispatch is the per-deliverable Orchestrator's job. |
| Artifact authoring | Per-deliverable tracker, **single-deliverable** scope-lock manifest, dispatch-intent/result, canonical verdicts, final-approval gate, per-deliverable retrospective | Meta-cycle proposal/handoff/closeout/kickoff, cross-deliverable verification ledger, **cross-deliverable** scope-lock manifest (i.e. allowlist spans paths owned by ≥2 deliverables), release-line decision |
| Halt authority | Halts inside its own deliverable's lifecycle (including B-round circuit-breaker after 3 same-tuple halts per playbook §"Halt circuit breaker") | Halts inside its own meta-cycle scope only; never halts another deliverable's lifecycle from outside; never overrides another deliverable's circuit-breaker. Meta Orchestrator's own meta-cycle is itself subject to the playbook's circuit-breaker (3-round limit on the same `(meta-cycle-id, role, family)` tuple). |
| Gate authority | Owns D.6 final-approval | Does not author D.6 verdicts; does not override lifecycle gates |
| Continuation default | Clean-boundary continuation (per playbook) | Same default; Meta Orchestrator is invoked only at meta-decision boundaries |
| User-routing requirement | Halt for real decision boundary (per playbook clean-boundary continuation rules) | Halt only for stop conditions S1–S7 (§3.8) **plus** circuit-breaker triggers — i.e. 3-round-same-tuple meta-cycle halt — at which point user routing is mandatory |

## 5. FSM future-consumer relationship

`llm-dev` defines workflow semantics; FSM is a future external engine
that may execute those semantics. This deliverable does **not**
specify any `llm-dev`/FSM RPC, API, schema, or wire format.

If a future cycle decides to open an FSM component, Meta Orchestrator
**is the natural owner candidate** for the cross-system contract
design across the two systems — but this deliverable does NOT
designate Meta Orchestrator as the contract owner today, and it does
NOT commit `llm-dev` to that role. Until the FSM cycle opens and
formally assigns ownership, any reference here to a Meta-Orchestrator-
owned contract should be read as **conditional candidate ownership**,
not a current commitment. (Tightened in r2 per ADV-5: the prior
phrasing "is intended to own" was less conditional than "is the
natural owner candidate when".)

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
   The Charter section's first paragraph MUST state the **template
   self-check** (added in r2 per ADV-1 mitigation §3.4.1.a). The
   session's first action is to verify its own kickoff document's
   frontmatter `id` field equals `meta-orchestrator-kickoff`. If the
   self-check fails, halt under S7 with a self-incident log entry;
   do not proceed. Encoding the self-check as a Charter-paragraph
   sentence (rather than its own section) keeps the §6.2 section
   list flat with 12 top-level entries.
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
    `01-worker-session-contract.md` § final-report schema. The Meta
    Orchestrator session emits the standard final-report fields plus
    these **Meta-Orchestrator-specific fields** (normative
    enumeration; PEER-5):
    - `meta_cycle_id` — string, the meta-cycle's id (matches
      `META_CYCLE_ID` token).
    - `invocation_trigger_fired` — one or more of T1..T5.
    - `spanning_deliverables` — list of deliverable IDs the meta-cycle
      touched.
    - `outputs_produced` — list of standard outputs (O1..O6) actually
      written.
    - `routing_handoffs` — list of per-deliverable Orchestrator
      sessions the meta-cycle routed work back to (if any).
    - `circuit_breaker_state` — round number consumed of the 3-round
      same-tuple budget; `0` if first run.
    - `release_line_decision` — present when O6 was produced; the
      release-line stamp the meta-cycle authoritatively chose.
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

When Template 24 exports a downstream next-session prompt, the kickoff
must preserve a **single canonical prompt surface** per §3.2.1:

- either the kickoff embeds the full prompt and no separate prompt file
  exists, or
- the kickoff provides a short handoff to a standalone canonical prompt
  file.

Do not maintain conflicting inline and standalone prompt bodies for the
same downstream session.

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

### 8.1 Existing verifier coverage (audit; corrected per ALIGN-2 direct-run findings)

`bash frameworks/llm-dev-v1/scripts/verify-all.sh` runs:

- `verify-schema.sh` — validates manifest schema; will exercise the
  enum widening.
- `verify-tokens.sh` — validates that every `<ANGLE_UPPER>` token in
  any template body is defined in `tokens.md` (and vice versa, modulo
  `<FINAL_REPORT_SCHEMA>`). **Load-bearing for Cluster F**: if Phase C
  ships Template 24 with new tokens that are NOT also added to
  `tokens.md`, this check fails. Direct-run reproduction of an
  un-added token confirmed the failure mode (codex ALIGN-1 evidence).
- `verify-frontmatter.sh` — validates the **frontmatter ↔ body token
  parity** invariant (every `required_tokens`/`optional_tokens` entry
  appears in the body and vice versa). It does **NOT** validate that
  the frontmatter declares `id`, `version`, `role: meta-prompt`,
  `audience`, or any other key/value schema; it does **NOT** validate
  Template 24's mandatory section list. Direct-run with a Template-24
  fixture carrying `role: bogus-role` and `audience: bogus-audience`
  passed without flagging (codex ALIGN-2 evidence). Coverage
  correction: this verifier is a token-parity check, not a
  frontmatter-shape validator.
- `verify-p3.sh` — three-family floor; engaged at Phase B/D.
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
  Direct-run on a temp-simulated CHANGELOG + enum widening passed
  (codex §5 evidence).
- `verify-watch-item.sh` — watch-item carry-forward.
- `verify-self-review-caveat.sh` — self-review caveat.
- `verify-advisory-stress-test.sh` — advisory-adversarial stress.
- `verify-d6-gate.sh` (fixture) — bundle fixture, gates structural
  D.6 schema.
- `verify-lifecycle-claim.sh` — lifecycle-backing-artifact integrity
  for retros / archives / D.6 claims; expects Phase B canonical
  backing to be `role: meta-consolidator`, `phase: B.3` (codex
  ALIGN-3 evidence). Resolved via §13 explicit-path enumeration.

**Audit result (corrected).** Existing verifier coverage of Template
24 is **narrower than initially stated**:

- `verify-tokens.sh` enforces token-parity; new tokens MUST land in
  `tokens.md` (Cluster F).
- `verify-frontmatter.sh` enforces frontmatter ↔ body token parity
  ONLY; it does NOT enforce frontmatter key/value shape (e.g.
  `role: meta-prompt`) or mandatory section presence.
- No existing verifier checks **Template 24 file existence**,
  **playbook section presence**, **Roles-table row content**, or
  **Template 24 frontmatter shape beyond token parity**.

The structural gaps (file existence; section presence; Roles-row
content; frontmatter-key validation) are therefore broader than the
proposal-stage estimate. They are recorded as known limits in §11
(Open items O-I 1, O-I 5).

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

- O-I 1. **Template-24 mechanical-presence + mechanical-usage
  verifier (raised in r2 per ADV-1 blocker mitigation).** No
  existing `verify-*.sh` script detects whether Template 24 exists
  on disk, whether it is referenced from the playbook entry-points
  table, or whether a meta-cycle dispatch actually opened with
  Template 24 (vs Template 00/02/11). Mitigations applied
  doctrinally in §3.4.1, but the structural-verifier gap remains.
  Strong candidate for the next v1.4.x patch: extend
  `verify-lifecycle-claim.sh` (or add a small `verify-meta-cycle-
  template.sh`) that checks any cycle whose tracker declares
  `mode_label: framework lifecycle` AND whose `deliverable_id`
  patterns indicate a meta-cycle has a Template-24 backing path in
  its lifecycle inventory. Out of scope for this v1.4.2 deliverable.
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
- O-I 5. **Frontmatter-shape validator gap (added in r2 per ALIGN-2).**
  `verify-frontmatter.sh` enforces token-parity only, not
  frontmatter key/value shape (e.g. `role: meta-prompt`,
  `audience: orchestrator`) or mandatory section presence in
  templates. A future v1.4.x patch could extend the verifier with a
  per-template schema check. Out of scope for this deliverable. The
  acceptance test for Template 24's frontmatter shape (Success
  Criterion 4) is therefore performed by Phase D peer/alignment
  reviewers reading the file directly, not by a mechanical check.

## 12. Halt catalog (carry-forward to Template 24)

Per spec §3.8, the meta-orchestrator-kickoff template (Template 24)
extends the contract's halt catalog with seven halt classes (S1–S7).
Phase C implementation MUST encode these halts verbatim in Template
24's halt catalog section. Phase B reviewers MUST attack any
weakening of the halt catalog (e.g. softening "halt at the assumption
line" to "raise a flag for the user to consider").

## 13. Lifecycle backing artifacts (P18 inventory; corrected per ALIGN-3 + PEER-4)

Per P18 (lifecycle-backing integrity), this deliverable claiming
`mode_label: framework lifecycle` MUST be backed by these explicit
paths (no prose substitutes; `verify-lifecycle-claim.sh` consumes the
exact paths):

| Artifact role | Required path | Required frontmatter `role:` | Required frontmatter `phase:` |
|---|---|---|---|
| Phase A spec | `frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md` | `spec-author` | `A` |
| Phase B family verdicts (final round; r1 + r2 all preserved) | `frameworks/llm-dev-v1/review-board/meta-orchestrator-role-B.1-r2-claude-sonnet-peer.md`; `…-B.1-r2-codex-alignment.md`; `…-B.1-r2-gemini-adversarial.md` (final-round Approve set; r1 needs-fixes artifacts also retained at unsuffixed `…-B.1-claude-sonnet-peer.md`, `…-B.1-codex-alignment.md`, `…-B.1-gemini-adversarial.md` for audit) | `peer-reviewer` / `alignment-reviewer` / `adversarial-reviewer` | `B.1` |
| Phase B canonical verdict (B.3 meta-consolidator output) | `frameworks/llm-dev-v1/review-board/meta-orchestrator-role-B.3-verdict.md` | `meta-consolidator` | `B.3` |
| Phase D.5 codex verifier | `frameworks/llm-dev-v1/review-board/meta-orchestrator-role-D.5-codex-verifier.md` | `verifier` | `D.5` |
| Phase D.5 gemini verifier | `frameworks/llm-dev-v1/review-board/meta-orchestrator-role-D.5-gemini-verifier.md` | `verifier` | `D.5` |
| Phase D.6 final-approval gate | `frameworks/llm-dev-v1/review-board/meta-orchestrator-role-D.6-orchestrator-gate.md` | `final-approval-gate` | `D.6` |
| Phase E retrospective | `docs/retros/meta-orchestrator-role-retro.md` | `retro-author` | `E` |
| Merge archive log | `docs/logs/2026-04-2X_meta-orchestrator-role-merge-archive.md` (date filled at merge time) | `merge-archive` | `merge` |

The Phase B canonical backing path is `B.3-verdict.md` (meta-
consolidator output), not a B.1 family-verdict file (codex ALIGN-3
direct-run evidence). `verify-lifecycle-claim.sh` rejects a B.1 family
verdict in the `phase_b_canonical_verdict_path` slot with
`invalid-backing-frontmatter` for role/phase mismatch.

## 14. Revision history

### r1 (2026-04-28, original)
Initial Phase A spec. Reviewed by claude-sonnet (peer), codex
(alignment), gemini (adversarial) at B.1 round 1.

- Sonnet: Approve with watch-items (PEER-1..PEER-7).
- Codex: Needs Fixes (ALIGN-1..ALIGN-3 should-fix; ALIGN-5..ALIGN-8
  info clears).
- Gemini: Needs Fixes (ADV-1..ADV-2 blockers; ADV-3..ADV-6 lesser).
  Initial gemini dispatch failed with 429 capacity exhaustion;
  retry succeeded after capacity cleared.

### r2 (2026-04-28, this revision)
Applies all r1 should-fix items, both r1 blockers (ADV-1, ADV-2), and
r1 watches/nits. Specific changes:

- **ALIGN-1 (codex blocker → resolved):** New scope cluster F adds
  `tokens.md` Category 14 with 8 new Template 24 tokens. New tracker
  scope item S13. Spec §6.1 unchanged.
- **ALIGN-2 (codex should-fix → resolved):** §8.1 corrected to be
  honest about `verify-frontmatter.sh`'s actual coverage (token-
  parity only, not frontmatter-shape validation). Verifier-coverage
  gap broader than initially documented; recorded in §11 O-I 5.
- **ALIGN-3 (codex should-fix → resolved):** §13 P18 backing
  inventory now uses explicit paths and names a B.3 meta-consolidator
  canonical verdict path (not B.1-r1).
- **ALIGN-4 (codex watch → resolved):** §3.5 worked examples gained
  two negative examples (single-deliverable Phase C worker halt;
  single-deliverable stale-assumption mid-Phase A).
- **PEER-1 (sonnet should-fix → resolved):** §3.8 S5 universalized;
  removed "Claude" qualifier; matches P14 universality.
- **PEER-2 (sonnet should-fix → resolved):** §4 boundary table
  expanded with circuit-breaker routing in halt-authority and
  user-routing rows.
- **PEER-3 (sonnet should-fix → resolved):** §3.7 O5 + §4 explicitly
  mark scope-lock manifest as "cross-deliverable" for Meta Orch and
  "single-deliverable" for Orchestrator.
- **PEER-4 (sonnet should-fix → resolved):** §13 explicit file paths;
  resolves at the same time as ALIGN-3.
- **PEER-5 (sonnet nit → resolved):** §6.2 section 11 enumerates
  Meta-Orchestrator-specific final-report fields.
- **PEER-6 (sonnet nit → resolved):** §3.2 promotes the family
  rotation rule from §3.1 table cell to a normative paragraph.
- **PEER-7 (sonnet nit → resolved):** §2 removed `[ ]` checkboxes
  from clusters that aren't Phase C tasks; relabeled cluster phases.
  Cluster F → tokens.md (Phase C); old F renamed to G (Phase A
  audit); old G renamed to H (full-lifecycle).
- **§4 M-NA4 coherence note (sonnet § audit → resolved):** §3.8 S7
  now lists M-NA4 in its enforcement set.
- **ADV-1 (gemini blocker → mitigated doctrinally):** §3.4.1
  Template 24 mandate added with 3-part doctrinal enforcement
  (self-check + playbook mandate + P18 backing). Mechanical
  verifier remains O-I 1 for follow-up v1.4.x patch.
- **ADV-2 (gemini blocker → resolved):** §3.5.1 scope-lock manifest
  forbidden-paths constraint (F-1..F-4). S2 enforcement now happens
  at **manifest commit time** (i.e. before any edit is attempted),
  closing the loophole. The two phrasings — "manifest commit time"
  and "before any edit is attempted" — are equivalent: the meta-
  cycle's manifest is committed before any per-path write.
- **ADV-3 (gemini should-fix → resolved):** §3.3 T5 tightened with
  3-part architectural-fork test (≥2 layers, layer-boundary
  contract, non-resolvable in one deliverable's spec).
- **ADV-4 (gemini should-fix → resolved):** §3.3 T1 broadened from
  "prior" to "prior or concurrent" deliverables; concurrent-collision
  example added.
- **ADV-5 (gemini nit → resolved):** §5 "is intended to own"
  softened to "is the natural owner candidate when".
- **ADV-6 (gemini should-fix → resolved):** §3.2 M-A1 tightened to
  prevent Meta Orchestrator from halting sibling Meta Orchestrators
  directly; sibling halts route through user.

### r2-polish (2026-04-28, post-r2-review-feedback)

Same-revision tightenings applied after sonnet r2 + gemini r2
landed; not a new revision because the changes are local fixes to
the r2 fix-pass itself, not a new round of review findings.

- **NEW-1 (sonnet r2 should-fix → resolved):** §3.4.1(a) self-check
  now references the existing `id:` frontmatter key (value
  `meta-orchestrator-kickoff`) instead of a phantom `template:` key.
  No new frontmatter key is added.
- **NEW-2 (sonnet r2 nit → resolved):** §14 ADV-2 explainer now
  reconciles "manifest commit time" with "before any edit is
  attempted" — both phrasings refer to the same point in the
  meta-cycle's lifecycle (manifest committed BEFORE per-path
  writes).
- **NEW-3 (sonnet r2 nit → resolved):** §6.2 keeps a flat 12-section
  list. The Template-24 self-check is folded into the Charter
  section's first paragraph rather than a fractional "1.1"
  subsection.
- **ADV-7 (gemini r2 watch → resolved):** §3.5.1 F-3 now carves out
  the meta-cycle's *own* review-board entries
  (`<meta-cycle-id>-*`), matching F-4's D.6 carve-out. F-3 still
  forbids inclusion of OTHER deliverables' review-board paths.
- **ALIGN-R2-W1 (codex r2 watch → resolved):** §13 family-verdict
  row now references the final-round r2 paths and notes that the
  r1 unsuffixed Needs Fixes artifacts are retained for audit.

## 15. Phase B review-board obligations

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
