---
id: v2-wave-4-spec-prestep-kickoff
type: handoff
role: handoff
status: active
date: 2026-07-04
authored_by: meta-orchestrator (claude-fable)
depends_on:
  - v2-addendum-1-post-wave-1
  - v2-implementation-tracker
  - v2-execution-plan
  - v2-continuation-meta-orchestrator-prompt
  - v2-wave-3-spec-prestep-kickoff
---

# v2 Wave 4 — Spec Pre-Step (S4/S5 Spec-Author Session Kickoffs)

> **Move 5 of the continuation prompt.** The Meta Orchestrator ROUTES deferred-spec authoring and
> never authors the specs (M-NA2). **Entry state (verified 2026-07-04, `main` @ `09436120`):**
> Wave 3 merged + certified (C3 #160 `9d2e99ab`, RP-3 #161 `0b26c464`); spine = C1 ✓ C3 ✓, **C4 is
> the capstone**. Per the deferred-spec register: **S4 must freeze before any Wave-4 / V2-LCP FSM
> work opens** (it is the required input to the **Q6 ownership ruling**, which the maintainer rules
> on before LCP work), and **S5 is the BLOCKING input to Board E — C4 cannot convene without S5
> frozen** (Wave 1 shipped only the read-only `shadow_projection()`; no comparison harness exists;
> an equivalence gate with an undefined equivalence is unfalsifiable — addendum §6 calls this the
> addendum's single hardest sequencing claim, and it is deliberate).

## Shared rules (both sessions — the proven Move-3 pattern)

- **Role:** per-deliverable spec author (Phase A), composing `templates/12-spec-author.md`
  (tokens: `DELIVERABLE_ID`, `FAMILY`, `ARTIFACT_OUTPUT_PATHS`) over
  `templates/01-worker-session-contract.md`. One spec each; you are not the Meta Orchestrator.
- **Output paths fixed by the register**: the spec file named below + ONLY your own S-row of the
  deferred-spec register in `docs/v2/trackers/implementation.md` (S4 and S5 rows are adjacent —
  the second PR to merge will need a one-hunk union rebase; that is expected and benign).
- **Docs-only PR**: a spec SPECIFIES. No engine/verifier/schema/fixture changes; the implementing
  Wave-4 slice ships code against your frozen spec.
- **Frontmatter conventions (Wave-3 lessons, apply from the start):** `status: active` (freeze
  state lives in the register row, never in the doc status); `id` = `deliverable_id` = the S-slug
  below; `depends_on` uses declared doc ids, not filename stems; every normative claim about a
  frozen contract must cite a field/state/event that EXISTS in that contract (grep it — the Wave-3
  freeze review confirmed 4 majors of exactly this class).
- **Review → freeze:** Template-12 authoring → cross-provider docs/schema review round (≥2
  non-author families; fix confirmed findings) → register row `authored · PR #N · freezes at
  merge` → **frozen on the user-authorized merge**. Never auto-merge; never pre-mark frozen.
- **Walls verbatim** (`docs/v2/v2-proposal.md` §11 + §13): receipts are the only evidence ledger;
  shadow/run-state/route/capability data never becomes receipt evidence and never raises
  `evidence_trust_tier`; family is the sole strict-P3 cardinality axis; `strict_p3_core`
  accept/reject meaning never changes; historical receipts never restamped; **scheduling
  authority does NOT flip in these specs — C5 remains deferred behind Board-E sign-off and is
  never pre-blessed** (SC-4 passing is a *precondition* C5 would later cite, not a flip).
- Worktrees fresh from `origin/main`; assert `git merge-base --is-ancestor origin/main HEAD`.
- Validation: `git diff --check`, `bash scripts/verify-frontmatter.sh`,
  `bash scripts/verify-portability.sh`.

## How to start (two fresh sessions; parallel-safe except the adjacent register rows)

### Session S4 — VSM transition-table spec (freezes → Q6 ruling → Wave-4/LCP may open)

> You are the **per-deliverable spec author for S4**,
> `docs/v2/specs/v2-wave4-vsm-transition-table-spec.md` (deliverable_id
> `v2-wave4-s4-vsm-transition-table-spec`) — Phase A, Template 12, docs-only. Read FIRST:
> `docs/v2/handoffs/2026-07-04_wave-4-spec-prestep-kickoff.md` (shared rules);
> `docs/v2/v2-proposal.md` **§6.4** (the ten-state vocabulary and the D5 diagram — strict-P3 is a
> GATE CONDITION expressed as `waiting_on_gate`, never a phase) and **§6.5** (the
> three-separate-mechanisms rule); the MERGED RP-3 dispatch-attempt machine (as built:
> `selected → submitted → running → succeeded|failed|cancelled`, no `retrying` state, retry = new
> attempt + new `route_resolution`); the frozen S1 recovery classification
> (`docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` §4.1 — your table must
> compose with its recoverable/terminal classes and the mid-cancel window); the C1 event
> vocabulary (`manifest/run-state.schema.yaml`); `docs/meta-orchestrator-role-spec-v1.0.md` §5
> (no llm-dev↔FSM RPC/API/schema is asserted anywhere — do not invent one). SPECIFY: (1) the
> **formal state×event→state table** over the ten-state vocabulary — every defined transition
> explicit, every undefined cell an explicit REJECT (total-by-construction, no implicit
> transitions); (2) **guard predicates** per gated transition (strict-P3 quorum, D.6 gate,
> coverage_complete — additive gates only; guards never relax `strict_p3_core`); (3)
> **re-entrance rules** (which states are re-enterable and under what event, e.g. D.4 fix rounds
> re-entering review); (4) the **halt-reason vocabulary**, composed with the Template-00 halt
> classes (`templates/00-orchestrator-runbook.md`: `input-missing` / `scope-violation` /
> `tool-gap` / `spec-defect` / `framework-defect` / `capability-mismatch` /
> `process-substitution` — confirm this enumeration against that file at authoring time), S1's
> terminal states, and the circuit-breaker tuple; (5) the A/B/C/D/E + Phase-0 +
> pre-A mapping notes. EXPLICIT NON-GOALS you must state: this table does NOT absorb the
> dispatch-attempt machine or the RP-3 resolver FSM (§6.5 — three separate mechanisms, no merged
> FSM); it asserts NOTHING about the `ohjonathan/fsm` seed engine's internal states (proposal
> §6.4's own caveat); and it makes NO Q6 ownership ruling — your spec is the required INPUT to
> that ruling, which the maintainer makes after your freeze and before any V2-LCP work. Update
> ONLY the S4 register row. Surface the PR for merge authorization — freeze happens at merge.

### Session S5 — SC-4 shadow-equivalence protocol spec (freezes → Board E / C4 may convene)

> You are the **per-deliverable spec author for S5**,
> `docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md` (deliverable_id
> `v2-wave4-s5-sc4-shadow-equivalence-spec`) — Phase A, Template 12, docs-only. **Your spec is the
> BLOCKING input to Board E: C4 cannot convene without it frozen.** Read FIRST:
> `docs/v2/handoffs/2026-07-04_wave-4-spec-prestep-kickoff.md`;
> `docs/v2/v2-addendum-1-post-wave-1.md` **§6** (the three candidate "==" readings — byte-equal /
> field-equal-over-canonical-projection / verdict-equal — with field-equal flagged likely and
> verdict-equal explicitly necessary-but-NOT-sufficient for a scheduling flip); the L1 §4.1
> content-address preimage discipline (JCS/RFC-8785; injectivity — length-prefix or JCS, never
> raw delimiting); the merged `shadow_projection()` /
> `shadow_emitter_event` shape in `manifest/run-state.schema.yaml` (includes `run_id` +
> `emitted_at` — the S1 correction round pinned this); the frozen S1 recovery classes + the
> S1/S2 shared writer-side spine rule; proposal §2.1 (Falsifier-B discipline) and the
> `V2-I125` defense-in-isolation convention. SPECIFY: (1) **the "==" decision** — choose ONE
> reading with rationale against the other two (if field-equal: the EXACT named field subset,
> JCS canonicalization, and the injectivity discipline of the preimage rule; state explicitly
> why verdict-equal alone cannot gate a scheduling flip); (2) **fixture-corpus composition** —
> the corpus MUST exercise every S1 recovery class (clean-terminal, recoverable-open incl. the
> mid-cancel window, recoverable-interrupted-attempt, terminal-unrecoverable), retry/fallback
> chains carrying the S1/S2 spine rule, and at least one partial store; (3) **divergence
> classification** — blocker vs recorded-delta, with an explicit FAIL-CLOSED default for any
> unclassified divergence; (4) the **comparison-harness contract** — read-only over both
> projections; harness output is NEVER receipt evidence (SC-2) and NEVER raises any trust tier;
> reconstruction remains authoritative for scheduling until C4 passes AND C5 is separately
> approved (which this spec does not do); (5) **the vacuity guard** — the protocol MUST require
> negative fixtures proving the comparator FAILS on a known-divergent pair; a comparator that
> re-derives both sides from the same source, or a before==after run over identical inputs, does
> not discharge SC-4 (this is the `V2-I125` no-op'd-control anti-pattern, caught live in RP-3's
> original Falsifier-B fixture — do not repeat it). Update ONLY the S5 register row. Surface the
> PR for merge authorization — freeze happens at merge.

## Freeze gate (Meta Orchestrator holds this)

| Spec | Freeze deadline | Consumer |
|---|---|---|
| S4 | before any Wave-4 / V2-LCP FSM work opens | Q6 ownership ruling (maintainer) → C4/LCP |
| S5 | **before Board E convenes — C4 hard-blocked** | Board E (C4 shadow equivalence) |

After both freeze: the maintainer makes the **Q6 ownership ruling** (S4 in hand), then the Meta
Orchestrator authors the **Wave-4 orchestrator prompt** (M-A2): C4 capstone (Board E gated on
frozen S5), explicit in/out placement of the deferred backlog (I94 route-state carryover /#94,
I122-tactical, I121/#121, I123/#123, I125/#125, EH-9/#138, EH-12, era-gated #149/#153, #150),
and the standing walls (C5 deferred behind Board-E sign-off — never pre-blessed; frozen
contracts byte-stable; strict-P3 roster + GLM lock discipline as in Waves 2–3).

## Stop conditions (each session — surface, don't improvise)

Any provision changing `strict_p3_core` accept/reject meaning or weakening a §11 invariant; any
evidence path for shadow/run-state/route/capability data; any pre-blessing of C5 / scheduling
authority flip; any merged-FSM provision collapsing the three separate mechanisms (§6.5); any
asserted llm-dev↔FSM interface (role spec §5); code/schema/fixture changes smuggled into a spec
PR; sibling register-row edits; the circuit breaker (3 halts, same
`(deliverable, phase, role, family)` tuple). Never auto-merge.
