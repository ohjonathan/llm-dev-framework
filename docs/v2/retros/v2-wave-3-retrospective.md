---
id: v2-wave-3-retrospective
deliverable_id: v2-wave-3
deliverable_id_note: "synthetic wave-rollup id; not a registered slice (rollup of the registered slice deliverables v2-c3 and v2-rp-3)"
phase: E
role: retrospective
family: claude
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-04
author_family: claude-opus
depends_on:
  - v2-implementation-tracker
  - v2-wave-2-closure-report
---

# Retrospective — v2 Wave 3 (Resolver-State + State-Bug Closures)

Phase-E retrospective (Template 08, `retro_shaped` per V2-I90 — NOT verdict-bearing).
Written after merge, reading the tracker, canonical verdicts, fix summaries, the D.6 gates,
the Meta adjudications, the S1/S2/S3 freeze-gate corrections, and commit history. It
documents orchestration learnings; it does **not** re-review the code.

## Context

Wave 3 built the two Wave-3 build slices against the freshly-frozen S1/S2/S3 specs: **C3**
(`V2-C3`, Board C) closed the #88/#89/#93 state bugs — prior-round artifact rebinding, the
in-flight dispatch registry, the repo-root `.framework-version` lock — and wired a
recovery-state classifier + posture into the C1 spine (consumes frozen **S1**); **RP-3**
(`V2-RP-3`, Board C) shipped the deterministic route-resolution FSM + dispatch-attempt state
machine with a two-ledger wall and a one-directional resolver→`route_resolutions` interface
(consumes frozen **S2+S3**). Author family `anthropic` was excluded from every reviewer slot;
both boards ran **codex** (openai) + **gemini-via-AGY** (google) + **attested-GLM**
(`neuralwatt-opencode-glm-5-2-v1`) across **B.1 + D.2 + D.5**. Merged 2026-07-04 as PRs
#160 (`9d2e99ab`), #161 (`0b26c464`), and the tracker #162 (`09436120`).

## Metrics

- **Phases executed:** spec pre-step (S1/S2/S3 author → adversarial pre-review → freeze,
  PRs #156/#157/#158) → C (author) → B.1 + D.2 + D.5 (both strict slices) → D.3 (consolidate)
  → D.4 (fix) → D.6 (gate) → **post-D.6 cross-provider PR review on the OPEN PRs** (B1-2
  on C3; Falsifier-B on RP-3 — folded in pre-merge) → integration merge → E (this retro).
- **Slices merged:** 2 strict-P3 build slices (C3, RP-3) + the tracker docs PR.
- **Boards:** both **Board C** (B.1 + D.2 + D.5, 3-family, `anthropic` excluded, glm attested
  `neuralwatt-opencode-glm-5-2-v1`). Both reached `strict_p3_review_complete`; both D.6 gates
  PASSED (`verify-d6-gate --strict-p3` exit 0).
- **Halts (Template-00 classes):** 0 blocking. No `scope-violation` / `spec-defect` / `tool-gap`
  halt fired at implementation — the four spec majors were caught at the **freeze** gate, before
  code (see What went well #1).
- **Dispatches:** ~9 dispatches/slice at initial board + the D.4 re-runs (C3: 1 D.4 round;
  RP-3: 2 D.4 rounds).
- **Real defects caught:** **4 spec majors caught pre-freeze** (S1/S2/S3 adversarial pre-review),
  plus genuine blockers closed at board + post-review — C3: D2-1, D2-2, B1-2; RP-3: D5-BLK-01,
  D5-BLK-02, CF, CP, Falsifier-B (hardened from a vacuous control). C3 B1-1 (spine-rule wiring)
  closed as a should-fix.
- **Fix loops:** C3 = 1 D.4 round + 1 post-D.6, pre-merge review fix (B1-2). RP-3 = 2 D.4 rounds + 1
  post-D.6, pre-merge review fix (Falsifier-B hardening).
- **Final-approval gate outcome:** PASSED (both slices; D.6 `G-blocker` gate widened to scan
  B.1+D.2 on both — see the framework-learnings D.6-gate note).

## What went well

- **Observation:** The spec-freeze pre-step worked exactly as designed — **four majors were
  caught BEFORE freeze, so none reached implementation.** The S1/S2/S3 adversarial pre-review
  + freeze gate (PRs #156/#157/#158) caught: **(a)** forced-cancel must record an attempt's
  terminal outcome as an EVENT, never mutate `attempts.terminal_status` (the frozen
  `attempts_no_update` / GLM-004 trigger); **(b)** `estimated_duration` is advisory,
  operator-local dispatch input — NOT a run-state schema field (adding it would have breached
  the frozen L1 contract); **(c)** the recovery-state classifier must be mutually-exclusive
  **AND total** over any structurally-valid store (enum-totality — else silent-green gaps);
  **(d)** the **writer-side dispatch-chain spine rule** — the frozen event matrix permits
  `retry_scheduled` / `fallback_selected` without a `dispatch_id`, so a chain event would
  vanish from receipt→attempt-chain retrieval unless the writer fails closed. **Evidence:**
  S1/S2/S3 register rows (tracker "Deferred-spec register"); freeze-gate corrections then
  added hardening — S2's P14 operator-owned cross-family pin + the P3 ≥3-family floor restated;
  S3's normative execution-risk defaults + a replayable §11.9 wall fixture + the Q10
  conservative-ceiling copy-step. **Generalizable?** yes — **freeze-before-consume paid off:**
  a spec defect is far cheaper caught at the freeze gate than at D.2/D.5, and cheaper still than
  once code has shipped. Keep the author → adversarial-pre-review → freeze pre-step as a first-class phase,
  not an optional nicety.

- **Observation:** The shared **writer-side spine rule** was a genuine cross-spec coordination
  win — one invariant, specified in two frozen specs, implemented consistently in two parallel
  slices with no drift. **Evidence:** the same fail-closed rule appears as S1 §4.4
  retrieval-completeness AND as S2's `chain-fallback-missing-dispatch-id` negative, and was
  implemented consistently in BOTH slices — C3 wired it into the gated `append_event` producer
  path (`e4cc0dad`, closing should-fix B1-1); RP-3 enforced it on the dispatch-attempt path.
  A single fail-closed rule, no divergence across specs or across slices. **Generalizable?**
  yes — when one invariant lands in two specs, name it identically in both and pin a negative
  fixture on each side; cross-spec naming discipline is what prevented two parallel
  interpretations.

- **Observation:** Cross-provider PR review caught a **silently-no-op'd control** (the #125
  defense-in-isolation anti-pattern) that BOTH the 3-family board and the orchestrator missed.
  **Evidence:** RP-3's mandatory Falsifier-B negative fixture re-implemented `strict_p3_core`
  locally and asserted `before == after` over two IDENTICAL calls (no resolver ran between) —
  it could never fail. It was hardened pre-merge into a LIVE control (`9698f833`, fixture-only):
  it now computes the predicate from tiers **DERIVED** by the real
  `route_trust.derive_route_trust_tier`, runs the resolver between before/after, and PROVES
  non-vacuity with two mutant controls (widening / narrowing a route's tier each flips the
  verdict) plus a native SC-9 case; D.5 was re-verified 3-family on the hardened tree
  (`335075df`). **Generalizable?** yes — this is precisely what #125 exists to prevent, and it
  validates cross-provider PR review as a genuine post-D.6 net; a mandatory negative fixture
  that reimplements the unit-under-test locally and asserts over identical calls is the tell.

- **Observation:** The Board-C 3-family author-excluded roster held up again on hard invariant
  surfaces. **Evidence:** codex/gemini/attested-GLM converged the wall blockers on RP-3
  (D5-BLK-01 recursive-wall, D5-BLK-02 derived-trust certifying halt; CF/CP mint-shape) in two
  D.4 rounds, all real; C3's classifier under-detection (D2-1, four structural-corruption
  classes vs S1 §4.1.1) and posture silent-green (D2-2) were both board-found. **Generalizable?**
  yes — inherit the roster verbatim for Wave 4.

## What hurt

- **Observation:** A **B.1-preserved blocker could slip past the D.6 `G-blocker` gate** because
  the gate scanned only the D.2 verdict via a vacuous `awk 'start,/^## /'` range (the range
  closed on the very header line). **Evidence:** C3's B1-2 (posture created + false-greened a
  *missing* store — S1 §4.3 silent-green + read-only violation) and RP-3's B1-BLK-01 were both
  **B.1**-preserved; a B.1 blocker was not in scope of the D.6 gate scan. **Root cause:** the
  scaffolded `G-blocker` awk range was anchored on the D.2 header and closed on the next
  `^## ` — it never reached the B.1 block. **Mitigation applied:** widened the gate on BOTH
  slices to a flag-based scan of **B.1 + D.2** (C3 `edb1e3c8`; RP-3's gate widened alongside its
  post-review cleanup); C3's B1-2 was then closed fail-closed (exit 1, no file creation) with
  fixture #8 pinning it. Both slices' `preserved_blocker_ids: []` after the fix.
  **Framework update:** recommend the scaffolding template emit the **widened B.1+D.2 gate by
  default** (see recommendations) — the narrow range is a latent silent-pass on every future
  slice.

- **Observation:** **Falsifier-B was a silently-no-op'd control** and both the board and I
  missed it. **Evidence:** the vacuous `before == after` over identical calls (What went well #3).
  **Root cause:** the fixture reimplemented `strict_p3_core` locally and never ran the resolver
  between the two calls, so it asserted a tautology; a mandatory-fixture checkbox was satisfied by
  a control that could not fail. **Mitigation applied:** hardened to a live control with real
  derivation + resolver-in-between + two mutant proofs + a native SC-9 case (`9698f833`), D.5
  re-verified 3-family (`335075df`). **Framework update:** none in a single template — the
  durable learning is a review-discipline one (a mandatory negative fixture that reimplements the
  unit locally and asserts over identical inputs is presumptively vacuous; require a mutant proof),
  plus the #125 anti-pattern reference (saved to memory). Cross-provider PR review is the net that
  caught it; keep it as a standing post-D.6 pass.

- **Observation:** **Shared register / tracker files invite merge conflicts under parallel
  editing.** **Evidence:** the deferred-spec register + the Wave-3 tracker rows are a SHARED
  file; the three parallel spec PRs (#156/#157/#158) each edited the register → merge conflicts
  on the shared row-block; and during close-out the tracker branch even picked up a concurrent
  commit (`2a498f01`) mid-edit. **Root cause:** multiple sessions writing the same row-block of
  one file with no single-writer discipline. **Mitigation applied:** each conflict was reconciled
  by hand at merge and `2a498f01` was built on cleanly (no clobber). **Framework update:** prefer
  single-writer or serialized edits for shared register/tracker files — the **meta-orchestrator
  owns cross-deliverable custody rows; per-slice rows route to the owning session** (saved to
  memory; carried forward below).

- **Observation:** GLM (attested tier) remained a strong adversarial signal but operationally
  expensive and discipline-fragile, as in Wave 2. **Evidence:** attested-GLM again produced
  real adversarial signal on the wall invariants but under the serial mkdir-mutex it dominated
  board wall-clock. **Root cause:** attested-tier redaction + strict verdict shape vs a chatty
  model + serial lock. **Mitigation applied:** re-used the Wave-2 GLM prompt-discipline checklist
  (frontmatter-first, no ≥40-char fixture-filename tokens, verdict-to-stdout-only). **Framework
  update:** already folded into memory; the standing recommendation to inline the GLM checklist
  into the dispatch template's GLM branch carries over from Wave 2.

## Surprises

- **Observation:** The most dangerous defect in the wave was **not a wrong assertion — it was a
  control that couldn't assert anything** (Falsifier-B). **Evidence:** the vacuous
  `before == after` fixture. **Implication:** mandatory-fixture coverage counts are a weak
  signal; a fixture's *ability to fail* (non-vacuity) is the real signal, and only a mutant proof
  demonstrates it. The framework should treat "mandatory negative fixture present" and "mandatory
  negative fixture demonstrably non-vacuous" as two different gates.

- **Observation:** A **B.1** blocker — the earliest, most-scrutinized board phase — is exactly
  what the D.6 gate's narrow range let through. **Evidence:** C3 B1-2 / RP-3 B1-BLK-01 were
  B.1-preserved yet invisible to the D.2-only `G-blocker` scan. **Implication:** a scaffolded
  awk range that "looks right" can be structurally vacuous (closes on its own anchor line); the
  same silent-range failure mode as Falsifier-B, one layer up in the gate itself.

## Framework learnings (7 subsections)

### 1. Token-fill friction
Low. The manifest/artifact tokens were reused from the Wave-2 v1.14.0 patterns. As in Wave 2, the
retro/final-approval templates use section names (`## What worked`) that are NOT the `retro_shaped`
validator's recognized set (`## What went well | ## What hurt | ## Carry-forward`) — this retro
again uses the recognized headings to satisfy V2-I90. The Wave-2 recommendation to reconcile
Template 08's prose headings with the validator vocabulary still stands (unaddressed this wave).

### 2. Template gaps
Two real gaps this wave. **(a)** The scaffolded D.6 `G-blocker` gate ships with a narrow
`awk 'start,/^## /'` range that scans only the D.2 verdict and closes on its own header line — a
**B.1**-preserved blocker slips past (C3 B1-2; RP-3 B1-BLK-01). Both slices widened it by hand to
a flag-based B.1+D.2 scan; the scaffolding template should emit the widened gate by default.
**(b)** No template step requires a mandatory negative fixture to prove **non-vacuity** — the
Falsifier-B vacuous control satisfied a coverage checkbox while asserting a tautology; a "mutant
proof required for mandatory negative fixtures" step would have caught it at authoring time.

### 3. Multi-family dispatch friction
codex (openai): reliable; converged the RP-3 wall blockers (D5-BLK-01/02, CF, CP) in two D.4
rounds, all real; hardcode `family: codex`. gemini-via-AGY: file-reads-only, no shell,
frontmatter-first (unchanged from Wave 2). attested-GLM: strong adversarial signal on the wall
invariants but slow under the serial mkdir-mutex — it dominated board wall-clock, the same
Wave-2 wall-clock tax. No provider outage this wave. The important dispatch learning is negative:
**neither the 3-family board NOR the orchestrator caught the vacuous Falsifier-B control** — the
board-count did not save it; **cross-provider PR review** did.

### 4. Verify-script accuracy
`verify-d6-gate --strict-p3` + the delegated `verify-lifecycle --mode strict-p3` gated the honest
cert on both slices (both `strict_p3_review_complete`, both D.6 exit 0) — accurate and
load-bearing. `verify-all` stayed **green on the credential-free subset** (sole non-green =
operator-local NeuralWatt live-probe). The one real accuracy gap was in a *scaffolded* gate, not
a shipped verifier: the `G-blocker` narrow-range silent-pass (subsection 2a) — a false negative
that let a B.1 blocker through until widened. `verify-all` did not surface it (it runs
self-fixtures, not per-slice D.6 gate ranges).

### 5. Manifest / schema ergonomics
Good. The Wave-2 `sole-writer + forbidden_paths byte-unchanged` scope pattern carried the C1-spine
discipline mechanically (C1 g1–g3 intact; two-ledger wall + resolver one-directionality preserved).
The frozen S1/S2/S3 contracts were byte-unchanged through consumption — the freeze gate did its
job. The residual ergonomic friction was the shared register/tracker file (subsection 7), not the
manifest schema.

### 6. Concrete v(N+1) recommendations (ranked)
1. Target: the D.6 scaffolding template (the `G-blocker` gate emitter). Change: emit the **widened
   flag-based B.1+D.2 blocker scan by default** (not the narrow `awk 'start,/^## /'` range).
   Rationale: C3 B1-2 / RP-3 B1-BLK-01 slipped the D.2-only range.
2. Target: `templates/08-retrospective` (or the fix-summary/verify template). Change: require a
   **mutant / non-vacuity proof for every mandatory negative fixture** (a control that reimplements
   the unit locally and asserts over identical inputs is presumptively vacuous). Rationale:
   Falsifier-B.
3. Target: framework doctrine + tracker/register convention. Change: name **single-writer /
   serialized custody** for shared register + tracker files — meta owns cross-deliverable rows,
   per-slice rows route to the owning session. Rationale: #156/#157/#158 register conflicts +
   `2a498f01` mid-edit pickup.
4. Target: `templates/03-phase-dispatch` GLM branch. Change: inline the GLM prompt-discipline
   checklist (carried over from Wave 2, still not landed). Rationale: repeated GLM wall-clock +
   F35 fragility.
5. Target: `templates/08-retrospective`. Change: align its prose headings with the `retro_shaped`
   validator vocabulary. Rationale: subsection 1 (carried over from Wave 2).

### 7. Parallel-execution friction (v1.3+)
The two build slices (C3, RP-3) pipelined off the shared frozen S1/S2/S3 base and ran concurrently;
the three spec-author sessions (S1/S2/S3) also ran in parallel. The main friction was **the shared
deferred-spec register + Wave-3 tracker rows**: the three parallel spec PRs (#156/#157/#158) each
edited the register → merge conflicts on the shared row-block, and during close-out the tracker
branch picked up a concurrent commit (`2a498f01`) mid-edit (built on cleanly, no clobber). The
writer-side spine rule needing consistent implementation across two parallel slices was handled by
naming the invariant identically in S1 §4.4 and S2's negative (no drift). No scope-isolation
near-miss; C1 spine byte-unchanged. Lesson: shared register/tracker files want single-writer or
serialized edits (subsection 6, item 3).

## Recommended framework updates

1. **D.6 scaffolding template** — emit the widened flag-based **B.1+D.2** `G-blocker` scan by
   default; the narrow `awk 'start,/^## /'` range is a latent silent-pass that let C3 B1-2 /
   RP-3 B1-BLK-01 slip.
2. **Template 08 / fix-summary** — require a **non-vacuity (mutant) proof for every mandatory
   negative fixture**; a fixture that reimplements the unit locally and asserts over identical
   inputs is presumptively vacuous (Falsifier-B).
3. **Doctrine / tracker convention** — single-writer / serialized custody for shared register +
   tracker files; meta owns cross-deliverable rows, per-slice rows route to the owning session.
4. **Template 03** — inline the GLM prompt-discipline checklist (carried over from Wave 2).
5. **Template 08** — reconcile prose headings with the `retro_shaped` validator vocabulary
   (carried over from Wave 2).

## Recommended manifest inheritance

Wave 4 should inherit: (a) the `sole-writer + forbidden_paths byte-unchanged` scope pattern (C1
spine held again); (b) code-only-grep `cardinality_assertions`; (c) author-family exclusion + the
3-family (codex / gemini-via-AGY / attested-GLM) Board-C roster; (d) the **freeze-before-consume**
spec pre-step (author → adversarial-pre-review → freeze) — it caught four majors before code and is
the single highest-leverage guardrail this wave; (e) the **widened B.1+D.2 D.6 blocker gate** as a
manifest-level expectation. It should change: budget for GLM serial wall-clock (unchanged from
Wave 2); mandate single-writer custody for the shared register/tracker; and require a non-vacuity
proof for any mandatory negative fixture.

## Carry-forward (open items)

- **S4 / S5 freeze gates Wave 4.** Wave 4 (C4 shadow-equivalence + LCP/FSM) is gated on the
  **S4 + S5** spec freeze. **S5** (`v2-wave4-sc4-shadow-equivalence-protocol-spec.md`, to be authored)
  is the SC-4 shadow-equivalence protocol and is a **BLOCKING input to Board E / C4 — C4 cannot
  convene without S5 frozen**. **S4** (`v2-wave4-vsm-transition-table-spec.md`, to be authored) is the
  VSM transition table **and the required input to the Q6 ownership ruling that must land before any V2-LCP/FSM work opens**. Run the same author → adversarial-pre-review → freeze pre-step before Board E.
- **C5 stays deferred** — never pre-blessed; not on the Wave-4 critical path.
- **D.6 blocker-gate widening** — landed in both Wave-3 slices by hand; the scaffolding-template
  default is the follow-up (recommendation #1) so no future slice re-inherits the narrow range.
- **Mandatory-fixture non-vacuity** — Falsifier-B hardened in-slice; the template step that would
  require a mutant proof at authoring time is the follow-up (recommendation #2).
- **Shared-register custody** — single-writer / serialized convention is a doctrine follow-up
  (recommendation #3); this wave reconciled by hand.
- **Wave-2 carry-overs still open** — the GLM prompt-discipline checklist inline (Template 03) and
  the Template-08 heading reconciliation both remain unaddressed and carry into Wave 4.

## Q-decisions and deviations ratified this wave (for the record)

- **B1-BLK-01 re-adjudicated (RP-3)** — re-adjudicated as equivalent to **D5-BLK-02** (the
  derived-trust certifying halt); closed there, not double-counted. Recorded to the tracker.
- **Falsifier-B hardening (RP-3)** — the mandatory Falsifier-B fixture was hardened from a vacuous
  `before == after` control into a live one (real `strict_p3_core` derivation via
  `route_trust.derive_route_trust_tier` + resolver-in-between + widen/narrow mutant proofs + a
  native SC-9 case), fixture-only at `9698f833`; D.5 re-verified 3-family at `335075df`. Adjudicated
  a pre-merge hardening (cross-provider PR review), not a post-D.6 code change to behavior.
- **S2 freeze-gate corrections** — P14 operator-owned cross-family pin + the P3 ≥3-family floor
  restated at freeze (before RP-3's B.1 consumed S2).
- **S3 freeze-gate corrections** — normative execution-risk defaults + a replayable §11.9 wall
  fixture + the Q10 conservative-ceiling / copy-step added at freeze (before RP-3 consumed S3).
