---
id: v2-wave-4-retrospective
deliverable_id: v2-wave-4
deliverable_id_note: "synthetic wave-rollup id; not a registered slice (rollup of the registered slice deliverable v2-c4 plus the Q6 ownership ruling landed this phase)"
phase: E
role: retrospective
family: claude
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-05
author_family: claude-opus
depends_on:
  - v2-implementation-tracker
  - v2-wave3-closure-report
---

# Retrospective — v2 Wave 4 (Shadow-Equivalence Capstone, V2-C4)

Phase-E retrospective (Template 08, `retro_shaped` per V2-I90 — NOT verdict-bearing).
Written after merge, reading the tracker, the canonical verdicts, the D.4 fix-summary, the D.6
gate, the closure report, and commit history. It documents orchestration learnings; it does
**not** re-review the code.

## Context

Wave 4 was the **single-team spine capstone**: **V2-C4 shadow-reconstruction equivalence** (Board
E) built the SC-4 comparison harness proving the emitter's read-only `shadow_projection(run_id)`
**==** an artifact reconstruction over a fixture corpus, bound exactly to the **frozen S5**
protocol. Author family `anthropic` was excluded from every reviewer slot; Board E ran **codex**
(openai) + **gemini-via-AGY** (google) + **attested-GLM** (`neuralwatt-opencode-glm-5-2-v1`) across
**B.1 + D.2 + D.5**. The wave was gated on a two-spec pre-step: **S4** (VSM transition table,
`v2-wave4-s4-vsm-transition-table-spec`, **#166 `2508efc7`**) and **S5** (SC-4 shadow-equivalence
protocol, `v2-wave4-s5-sc4-shadow-equivalence-spec`, **#165 `60ab9bdd`**) both froze before C4
convened. C4 merged **#168 `23ed1636`**; the Wave-4 orchestrator prompt + the **Q6 ownership
ruling** (addendum-2) merged **#167 `878e88b2`**; `main` at wave close is **`28f95127`**.
Reconstruction remains scheduling-authoritative; **C5 was never flipped or pre-blessed**. **On C4
merge the spine is built: C1 (#118) + C3 (#160) + C4 (#168).**

## Metrics

- **Phases executed:** spec pre-step (S4 + S5 author → adversarial pre-review → freeze,
  #165/#166) → Q6 ownership ruling (addendum-2, #167) → scope-lock → Phase-C author → **Board E
  (B.1 + D.2 + D.5, 3-family)** → D.3 consolidate → D.6 gate → **post-D.6, pre-merge cross-provider
  PR review on the OPEN PR** (found one P1) → D.4 fix + **D.2/D.5 re-run 3-family** → integration
  merge → E (this retro).
- **Slices merged:** 1 strict-P3 build slice (C4) + the Wave-4 prompt/Q6-ruling docs PR (#167).
- **Board:** **Board E** (B.1 + D.2 + D.5, 3-family, `anthropic` excluded, glm attested
  `neuralwatt-opencode-glm-5-2-v1`). Reached machine status **`strict_p3_review_complete`**; D.6
  gate PASSED (`verify-d6-gate --strict-p3` exit 0) — on the original board tree and again on the
  re-certified tree.
- **Halts (Template-00 classes):** 0 blocking. The reconstruction-source ambiguity was gated as a
  potential `spec-defect` before authoring and cleared (the S5 compared-field subset is trivially
  constructible from a hand-authored input) — it did not fire.
- **Dispatches:** 9 at the initial board (3 families × B.1/D.2/D.5); + 6 at the D.4 re-run (D.2 +
  D.5 × 3 families) after the pre-merge P1 fix. B.1 stood — not re-run.
- **Real defects caught:** the pre-board 3-lens adversarial pass caught a **same-source vacuity**
  (reconstruction re-derived from the store-seed events), a `route_resolution_id` corpus coverage
  hole, and a `recovery_states`-omission fail-closed gap — all fixed before Board E. Board E itself
  was unanimous Approve (no preserved blocker). The **post-D.6, pre-merge** cross-provider PR review
  then caught one **P1** the board and the orchestrator both missed (recovery_states `{}` bypass —
  see What hurt).
- **Fix loops:** 0 D.4 rounds at the board; **1 D.4 round post-D.6, pre-merge** (the P1 fix +
  D.2/D.5 re-verification).
- **Final-approval gate outcome:** PASSED (`verify-d6-gate --strict-p3` exit 0; delegated
  `verify-lifecycle --mode strict-p3` = `strict_p3_review_complete`), re-confirmed on the fixed
  tree.

## What went well

- **Observation: the frozen-S5 pre-step gave Board E a falsifiable acceptance gate — the single
  highest-leverage guardrail this wave.** S5 froze, BEFORE C4 built anything, the four things a
  shadow-equivalence board needs to be falsifiable: the reading of **`==`** (field-equal over an
  RFC-8785/JCS canonical projection, exact field subset `run_id`/`sequence`/`event_type`/
  `emitted_at` + optionals, absent optionals omitted-not-null), the required **fixture-corpus**
  composition (all four S1 recovery classes + retry/fallback spine + partial store +
  known-divergent pairs), the **divergence classification** (blocker / recorded-delta /
  unclassified → fail-closed), and the **V2-I125 vacuity guard**. **Evidence:** S5 register row
  (frozen #165); Board E's B.1 was a design-vs-S5 review against those frozen rules. Contrast
  **Wave 1**, which shipped only the read-only `shadow_projection()` interface and *no* comparator
  — an equivalence gate with an undefined equivalence is unfalsifiable; addendum §6 flagged this as
  the addendum's single hardest sequencing claim, and freezing S5 first is what discharged it.
  **Generalizable?** yes — freeze the acceptance predicate before building against it; carry the
  author → adversarial-pre-review → freeze pre-step forward as a first-class phase.

- **Observation: the SC-4 vacuity guard is the load-bearing win — the comparator is provably
  non-vacuous, and this finally discharges the RP-3 Falsifier-B / V2-I125 "no-op'd control"
  anti-pattern on the spine.** The known-divergent negative control is a **hand-authored,
  independent literal** golden projection that diverges from the store's true projection in
  **exactly one selected field** (`route_resolution_id`: `rr0` vs `rr-DIVERGENT`), NOT re-derived
  from the same source; the comparator blocks it and the report NAMES the field. **Evidence:**
  neutering the comparator makes BOTH the fixture suite AND `scripts/verify-c4-shadow-equivalence.sh`
  fail; the suite explicitly rejects same-source and before==after controls as non-discharging
  *because* the comparator demonstrably fails a one-field mutation; the passing goldens carry a
  genuine provenance asymmetry (the shadow side is machine-produced by the real `shadow_projection`
  over a gated-writer-seeded store, never hand-retyped). This is exactly the failure class S5's
  §4.5 guard was written to prevent — the RP-3 Falsifier-B control (Wave 3) was a vacuous
  `before==after` that could never fail; C4's is a mutant proof that can. **Generalizable?** yes —
  "mandatory negative fixture present" and "mandatory negative fixture demonstrably non-vacuous"
  are two different gates; the second is the real signal.

- **Observation: the post-D.6, pre-merge cross-provider PR review net worked again — a real P1 was
  caught and closed BEFORE the tree reached `main`.** The 3-family board (and the orchestrator's
  own pre-board pass) approved a `compare_projections` fail-closed invariant that still had a hole;
  cross-provider PR review found it while the PR was open, and it was fixed and re-certified before
  merge (git ancestry: the fix `70849326` and the re-cert `2a10172d` are ancestors of the #168
  merge `23ed1636`). **Evidence:** the closure report's "what changed after the boards" section +
  the D.4 fix-summary. **Generalizable?** yes — this is the second consecutive wave where
  unstructured, un-preflighted cross-provider PR review caught what the structured board missed
  (Wave 3 = Falsifier-B; Wave 4 = the recovery-coverage bypass). Keep it as a standing post-D.6
  pass, and promote every catch into a permanent regression fixture (done — the bypass is now a
  live negative in the suite).

- **Observation: the Q6 ownership ruling landed cleanly in the same phase and unblocks V2-LCP
  without touching the spine.** **Evidence:** addendum-2 (`v2-addendum-2-q6-vsm-ownership-ruling`,
  #167 `878e88b2`) records the ruling — **llm-dev owns the canonical VSM workflow definition (S4 is
  canonical); the fsm engine is a runtime that consumes it; strict-P3 gate evaluation stays in
  llm-dev** — with S4 frozen (#166) as its required input. **Generalizable?** yes — a governance
  ruling with a frozen spec as its input is a clean, auditable artifact; it is a Move-6 enabler,
  not a Wave-4 code dependency.

- **Observation: the author-excluded 3-family roster held up again on a subtle correctness surface.**
  **Evidence:** codex/gemini/attested-GLM independently confirmed the §4.5 non-vacuity at D.2 (the
  D.2 attested-GLM peer traced the provenance asymmetry line-by-line); the roster was inherited
  verbatim from Wave 3. **Generalizable?** yes — inherit the roster verbatim for the post-spine
  work.

## What hurt

- **Observation: the board — and the orchestrator's own pre-board pass — missed a fail-closed
  bypass; it was caught POST-D.6 but PRE-MERGE by cross-provider PR review, so it never reached
  `main`.** **Evidence:** `compare_projections` failed closed only when `recovery_states is None`;
  an explicit empty map `{}` was accepted (falsy, so a bare `if recovery_states:` silently skipped
  it), which for a non-empty projection would have let a byte-equal `terminal-unrecoverable`
  (corrupt) store pass and a partial store report `partial=False` — for direct callers of the
  lower-level API. Reproduced against the corpus (`terminal-unrecoverable via {} -> passed=True,
  blockers=0`). **Root cause:** the pre-board fix closed the `None` case but left the `{}` residual;
  the board prompts were design/spec-scoped and leading, so no reviewer was directed to probe the
  invariant that the author believed already closed. **Mitigation applied (pre-merge):** enforce
  per-run recovery coverage — collect every compared `run_id` from both normalized projections and
  RAISE `ShadowEquivalenceError` on any missing class; `{}` is accepted only for a no-run
  comparison. The `_cmp` unit shim was changed to supply a covering map (it no longer teaches the
  bypass), and regressions were added (`{}`-over-non-empty, missing-run, and terminal-unrecoverable
  / partial-store `{}` all RAISE). Fixed `70849326`; **D.2 + D.5 re-run 3-family** and re-certified
  `2a10172d`; **B.1 stood** (S5 binding unchanged; the fix strengthens an existing §4.2 invariant
  all three D.2 reviewers had endorsed). Frame this as the **post-D.6 net working**, not a defect
  that reached `main`. **Framework update:** the durable learning is a review-discipline one — the
  board's adversarial slot should be **deliberately under-briefed** (give it the diff and the spec,
  withhold the "already verified" preflight facts, and tell it to break the fail-closed invariants);
  a leading, confirm-framed prompt gets confirmation of what you asked about, not the gap you didn't.

- **Observation: I over-generalized `verify-all: green`.** **Evidence:** the initial §9 report
  claimed a blanket `verify_all: green`; a maintainer showed that the full suite's result is
  **environment-dependent** for two live/local-state legs. **Root cause:** `verify-all` mixes
  deterministic legs with live/local-state-sensitive ones. **Mitigation applied:** corrected the
  claim to name the legs explicitly (see Surprises). **Framework update:** state `verify-all`
  posture as "green on the credential-free/deterministic subset" and name the env-dependent legs;
  never blanket-claim green (carried to the closure report and recommendations).

## Surprises

- **Observation: the most dangerous defect this wave was — again — not a wrong assertion but a
  guard that could quietly not fire.** **Evidence:** the `{}` recovery-coverage bypass is a
  fail-closed GAP (a control silently skipped), the same shape as Wave 3's vacuous Falsifier-B (a
  control that could not fail) and the Wave-3 D.6 `G-blocker` narrow-range silent-pass — three
  consecutive waves where the load-bearing miss was a **silently-non-firing guard**, not a false
  claim. **Implication:** invariant coverage counts are a weak signal; a guard's *ability to fire*
  is the real one — for every fail-closed guard, pin a test that proves it fires (a mutant / a
  known-bad input), not just that it exists.

- **Observation: `verify-all` is not deterministic across environments, so "full verify-all green"
  is not by itself a well-posed merge gate.** **Evidence:** the C4 leg
  (`verify-c4-shadow-equivalence.sh`) is deterministic and passes bare, but two legs —
  `model-routing-neuralwatt-opencode-live-probe.py` (needs a fresh `XDG_DATA_HOME`) and
  `model-routing-strict-p3-attestation-fixture.py` — are live/local-state sensitive and pass in one
  environment while failing in another (and on `origin/main`), byte-identical and untouched by C4.
  **Implication:** gate on the deterministic subset + no-new-failure-vs-merge-base, and treat the
  live legs as advisory; the attestation-fixture's cross-environment non-determinism is a separate
  engineering-health item (filed for triage), not a C4 regression.

## Framework learnings (7 subsections)

### 1. Token-fill friction
Low. The manifest/artifact tokens were reused from the Wave-2/Wave-3 v1.14.0 patterns; the
`sole-writer + forbidden_paths byte-unchanged` scope pattern carried the C1-spine discipline
mechanically. As in Waves 2–3, this retro uses the `retro_shaped` validator's recognized headings
(`## What went well | ## What hurt | ## Carry-forward`) rather than Template 08's prose headings —
the Template-08 ↔ validator heading reconciliation remains an open carry-over.

### 2. Template gaps
One recurring gap. No template step requires a fail-closed guard to ship with a **test that proves
it fires** (a mutant / known-bad input). The `{}` recovery-coverage bypass, Wave-3's vacuous
Falsifier-B, and Wave-3's D.6 narrow-range silent-pass are the same class: a mandatory guard that
silently does not fire. A "prove-it-fires" authoring step would have caught all three. Separately,
the board dispatch template's adversarial branch should be able to opt OUT of the shared
orchestrator-preflight facts, so the adversarial slot is genuinely under-briefed.

### 3. Multi-family dispatch friction
codex (openai): reliable; hardcode `family: codex`; caught the P1 in PR review. gemini-via-AGY:
file-reads-only, no shell, frontmatter-first; never echo `direct-run`/`orchestrator`/`preflight`.
attested-GLM: strong adversarial signal (the D.2 peer traced the non-vacuity provenance in detail)
but discipline-fragile — **two new GLM gotchas this wave** (both fixed in-flight, saved to memory):
(a) a long board `deliverable_id` pushed the attested GLM `dispatch_id` over the ≥32-char
route-redaction threshold at cert (re-keyed `v2-wave4-c4-shadow-equivalence` → `v2-c4-shadoweq`;
only attested legs are scanned); (b) GLM narrates tool-use as prose preamble on multi-read
(code-review) dispatches and pastes long identifiers into its verdict — hardened the GLM prompts
with preflight facts, "read AT MOST N files silently", an explicit no-narration rule, and a
no-token-over-~24-chars rule.

### 4. Verify-script accuracy
`verify-d6-gate --strict-p3` + the delegated `verify-lifecycle --mode strict-p3` gated the honest
cert (`strict_p3_review_complete`, D.6 exit 0) on the original AND the re-certified tree — accurate
and load-bearing. `verify-c4-shadow-equivalence.sh` is deterministic and credential-free. The
accuracy gap was operator-side, not in a shipped verifier: `verify-all` mixes deterministic and
live/local-state legs, so a blanket "green" claim is imprecise across environments (subsection
Surprises #2).

### 5. Manifest / schema ergonomics
Good. The `sole-writer + forbidden_paths byte-unchanged` scope pattern held the C1 spine and the
frozen contracts mechanically — `route_trust.py`, `strict_p3_core`, the run-state store/schema/
recovery modules, and the S1–S5 specs are all byte-unchanged through C4. The SC-2 harness wall
(the comparison report is never receipt evidence and never raises `evidence_trust_tier`) was
enforced by manifest scope + a report-content test, not by trust in the author.

### 6. Concrete v(N+1) recommendations (ranked)
1. Target: the fixture/verify authoring template. Change: require a **"prove-it-fires" test for
   every fail-closed guard** (a mutant or known-bad input that the guard must reject). Rationale:
   the `{}` bypass + Wave-3 Falsifier-B + Wave-3 D.6 narrow-range are the same silently-non-firing
   class.
2. Target: the board dispatch template's adversarial branch. Change: let the adversarial slot opt
   OUT of the shared orchestrator-preflight facts and add a "try to break the fail-closed
   invariants; do not confirm the author's claims" stance. Rationale: the leading, confirm-framed
   D.2 prompts are why the board missed the `{}` bypass; the un-briefed PR review caught it.
3. Target: closure-report / §9 doctrine. Change: state `verify-all` posture as "green on the
   deterministic/credential-free subset" and name the env-dependent legs; never blanket-claim
   green. Rationale: the corrected `verify_all` claim this wave.
4. Target: the board dispatch template's GLM branch. Change: inline the two new GLM gotchas
   (short `deliverable_id` so attested `dispatch_id` < 32 chars; no-narration + no-long-token rules
   for multi-read dispatches) alongside the carried-over Wave-2 GLM checklist.
5. Target: `templates/08-retrospective`. Change: reconcile its prose headings with the
   `retro_shaped` validator vocabulary (carried over from Waves 2–3, still unaddressed).

### 7. Parallel-execution friction (v1.3+)
Minimal — Wave 4 was a **single-team serial spine slice** on `wt-c1-state`, so there was no
parallel-slice scope-isolation risk. The only serialization tax was the attested-GLM mkdir-mutex
(`/tmp/llm-dev-glm-dispatch.lock`), which held per-dispatch and dominated board wall-clock as in
Waves 2–3. The C4 board artifacts (manifest, intents, prompts, receipts, sidecars) are a single
deliverable's files, so no shared-register conflict arose this wave.

## Recommended framework updates

1. **Fixture/verify authoring template** — require a **"prove-it-fires" test for every fail-closed
   guard**; a guard that ships without a mutant/known-bad input that it must reject is presumptively
   untested (the `{}` recovery-coverage bypass; Wave-3 Falsifier-B; Wave-3 D.6 narrow-range).
2. **Board dispatch template (adversarial branch)** — allow the adversarial slot to opt out of the
   shared preflight facts and adopt a falsify-don't-confirm stance; the un-briefed cross-provider
   PR review caught what the leading board prompts missed, two waves running.
3. **Closure-report / §9 doctrine** — `verify-all` posture is "green on the deterministic/
   credential-free subset"; name the env-dependent legs (live-probe, attestation-fixture); never
   blanket-claim green.
4. **Board dispatch template (GLM branch)** — inline the two new GLM gotchas (short `deliverable_id`
   for attested `dispatch_id` < 32 chars; no-narration + no-long-token rules for multi-read
   dispatches) with the carried-over Wave-2 GLM checklist.
5. **Template 08** — reconcile prose headings with the `retro_shaped` validator vocabulary (carried
   over from Waves 2–3).

## Recommended manifest inheritance

Move 6 (and any future strict slice) should inherit: (a) the `sole-writer + forbidden_paths
byte-unchanged` scope pattern (C1 spine + frozen contracts held again); (b) code-only-grep
`cardinality_assertions`; (c) author-family exclusion + the 3-family (codex / gemini-via-AGY /
attested-GLM) roster; (d) the **freeze-before-consume** spec pre-step (author →
adversarial-pre-review → freeze); (e) the SC-2 evidence wall as a manifest-level expectation. It
should change: budget for GLM serial wall-clock (unchanged); keep `deliverable_id` short so attested
`dispatch_id`s stay under the redaction threshold; and require a "prove-it-fires" test for every
fail-closed guard.

## Carry-forward (open items)

- **Move 6 — post-spine backlog, design-first — is now UNBLOCKED** by the spine-built milestone
  (C1+C3+C4). It opens the design-first backlog (V2-I95 Artifact Library, V2-LCP, V2-FSM-GOV #74,
  #126 author-side, #66 implementation, and the light backlog I94/#94, I122-tactical,
  #121/#123/#125, EH-9/#138, EH-12, and the era-gated verifier follow-ups #149/#153/#150). **V2-LCP
  is additionally unblocked by the Q6 ruling** (llm-dev owns the canonical VSM; addendum-2).
- **C5 stays deferred** — the scheduling-authority flip is NOT on any critical path; it needs C4
  (done) PLUS a separate strict-P3-capable board sign-off, and was never pre-blessed at Board E.
  Reconstruction remains scheduling-authoritative.
- **Three disclosed C4 observations — carried as notes, not defects** (all reviewer-flagged as
  defensible; none merge-blocking): **(a)** the divergence classifier's Phase-2 event pairing uses
  a greedy single-run heuristic — correct for C4 (single-run comparisons; every real divergence
  still becomes a blocker), revisit if a future batch/C5 comparison pairs across many runs;
  **(b)** `canonical_bytes` reuses the frozen L1 §4.1 JCS idiom and does not apply RFC-8785 §3.2.2
  NFC string normalization — not exercised (all projection strings are ASCII), documented in the
  code with the `unicodedata.normalize("NFC", …)` fix should non-ASCII identifiers ever be admitted;
  **(c)** the `_cmp` test shim supplies a default covering recovery map — scaffold convenience for
  the pure-unit tests only, not a production path (production callers use `compare_run`, which
  derives recovery itself).
- **`verify-all` cross-environment determinism** — the `model-routing-strict-p3-attestation-fixture`
  leg passes in one environment and fails in another (and on `origin/main`), independent of C4;
  filed as a separate engineering-health triage item.
- **Waves 2–3 carry-overs still open** — the Template-08 ↔ `retro_shaped` heading reconciliation
  and the inline GLM prompt-discipline checklist remain unaddressed and carry into Move 6.

## Q-decisions and deviations ratified this wave (for the record)

- **Q6 ownership ruling — RULED** (addendum-2, #167 `878e88b2`): llm-dev owns the canonical VSM
  workflow definition (S4 is canonical); the fsm engine is a runtime that consumes it; strict-P3
  gate evaluation stays in llm-dev. S4 (#166 `2508efc7`) frozen as its required input. Unblocks
  V2-LCP in Move 6; no V2-LCP/FSM-runtime work opened this wave.
- **Reconstruction-source reading (C4)** — adjudicated: with no artifact-reconstruction engine in
  existence and S5 forbidding building one, each fixture supplies its reconstruction side as an
  independent hand-authored input; the S5 §3 spec-defect halt was held as the fallback and did not
  fire (the compared-field subset is trivially constructible). Board E's B.1 endorsed the reading.
- **Post-D.6, pre-merge P1 fix (C4)** — the `recovery_states={}` fail-closed bypass was closed
  before merge (fixture + harness only; now RAISES), and D.2 + D.5 were re-run 3-family to
  re-certify (B.1 stood). Adjudicated a pre-merge hardening surfaced by cross-provider PR review,
  not a post-merge change to behavior (git ancestry: `70849326`, `2a10172d` are ancestors of the
  #168 merge `23ed1636`).
