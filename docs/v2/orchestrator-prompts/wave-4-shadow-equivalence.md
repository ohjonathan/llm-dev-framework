---
id: v2-wave-4-orchestrator-prompt
type: handoff
role: meta-prompt
audience: orchestrator
status: active
date: 2026-07-04
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-execution-plan
  - v2-master-proposal
  - v2-implementation-tracker
  - v2-addendum-1-post-wave-1
  - v2-addendum-2-q6-vsm-ownership-ruling
  - v2-wave4-s5-sc4-shadow-equivalence-spec
  - v2-wave4-s4-vsm-transition-table-spec
  - v2-wave-2-orchestrator-prompt
  - templates/00-orchestrator-runbook.md
  - templates/01-worker-session-contract.md
  - templates/02-phase-dispatch-handoff.md
  - templates/13-implementation-author.md
  - templates/14-fix-summary.md
  - templates/03-review-board-peer.md
  - templates/04-review-board-alignment.md
  - templates/05-review-board-adversarial.md
  - templates/06-meta-consolidator.md
  - templates/15-verifier.md
  - templates/07-final-approval-gate.md
---

# v2 Wave 4 — Shadow-Equivalence Capstone (V2-C4) Orchestrator Prompt

> **Meta-orchestrator note.** Authored by the v2 Meta Orchestrator (M-A2); routes Wave 4 to a
> per-wave Orchestrator session. **You are that per-wave Orchestrator, not the Meta Orchestrator**
> (P1: dispatch + integrate + gate; the worker authors). Compose with
> `templates/00-orchestrator-runbook.md` + `templates/02-phase-dispatch-handoff.md` (inline `01`);
> authoring uses Template 13, fix-summary 14, review boards 03/04/05 consolidated with 06, verify
> 15, D.6 gate Template 07 + `verify-d6-gate.sh`. Surface stop conditions + any
> `strict_p3_certified:false` to the Meta Orchestrator; **never auto-merge.**
>
> **This is the spine capstone.** "Spine built" = C1 merged (#118) AND C3 merged (#160) AND **C4
> passed its Board-E gate** — C4 is the last of the three. Reconstruction remains authoritative for
> scheduling until C4 passes; **C5 (the scheduling-authority flip) stays deferred behind a separate
> strict-P3 board sign-off — never pre-bless it at Board E.**

## BEGIN WAVE-4 ORCHESTRATOR RUNBOOK

### 0. Charter and the hard prerequisites

**Charter.** You drive **Wave 4 of v2: V2-C4 shadow-reconstruction equivalence** — build the
comparison harness that proves the shadow projection **==** artifact reconstruction over the
fixture corpus, **exactly per the frozen S5 protocol**. Wave 1 shipped only the read-only
`shadow_projection()` interface; **no comparator exists yet** — C4 builds it. Mode label:
`framework lifecycle`. Single team, serialized on the `wt-c1-state` spine.

**HARD PREREQUISITES — verify first, halt if any is unmet:**
1. **C1 (#118), C2 (#118), C3 (#160) merged** to `origin/main` — the live store + coverage gate +
   state-bug closures. C4's negatives exercise the live store, so the engine must exist.
2. **S5 is FROZEN** (`docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md`, id
   `v2-wave4-s5-sc4-shadow-equivalence-spec`, merged PR #165) — **this is the BLOCKING charter
   input to Board E.** Convening Board E without S5 frozen is a `spec-defect` halt (the acceptance
   gate is unfalsifiable without a defined "=="). S4 (`v2-wave4-s4-vsm-transition-table-spec.md`,
   PR #166) is also frozen — C4's state vocabulary composes with it.
3. **The attested-GLM route is healthy + 3 eligible families reachable.** Re-probe at launch
   (`XDG_DATA_HOME=$(mktemp -d) python3 examples/model-routing-neuralwatt-opencode-live-probe.py`;
   the glm leg must PASS with its S6a sidecar — the default local data dir failing `server-5xx` is
   a LOCAL OpenCode-state fault, not the provider; the qwen leg is advisory-only). If GLM is
   genuinely down after diagnosis, do NOT fake strict-P3 — provider-limited fallback + surface;
   **the spine boards (A/C/E) should be held for a real 3-family board wherever wall-clock allows —
   provider-limited on the spine is a last resort the user must explicitly accept.**
4. **Reuse the `wt-c1-state` spine, re-baselined:** `git fetch origin`, rebase/merge `wt-c1-state`
   onto post-C3 `origin/main`, and assert `git merge-base --is-ancestor origin/main HEAD` (a bare
   `git merge-base` is NOT enough — C3 merged into this spine; C4 builds on it). If the worktree
   was pruned, recreate it from `origin/main`.

**Authoritative inputs:** `docs/v2/trackers/v2-execution-plan.md` §3 (Wave-4 table) + §4 (critical
path); the **frozen S5 protocol** (the acceptance contract — read it end to end); `docs/v2/v2-proposal.md`
§11 (invariants) + §13 (SC-1..SC-9, esp. **SC-4**); the merged C1 store
(`scripts/_lib/run_state_store.py` — the read-only `shadow_projection(run_id)` /
`shadow_emitter_event` shape incl. `run_id` + `emitted_at`) + `manifest/run-state.schema.yaml`; the
frozen S1 recovery classes (`v2-wave3-run-state-recovery-and-retrieval-spec.md`). The §-final report
lands in the tracker's **Wave-4 row** (`docs/v2/trackers/implementation.md`, the `V2-C4` row).

### 1. The one team

| Team | Slice | Worktree / branch | Sole-writer surface | Review |
|---|---|---|---|---|
| **T1** | **V2-C4 shadow-reconstruction equivalence** — build the comparison harness proving shadow **==** reconstruction on the fixture corpus **per the frozen S5 protocol**; reconstruction stays authoritative for scheduling until this passes (this slice does NOT flip authority — that is C5, deferred). | `wt-c1-state` / `v2/w4-c4-shadow-equivalence` (re-baselined on post-C3 main) | the comparison harness + its fixtures + `verify-*` entry (reads the C1 `shadow_projection` interface; **never** writes the receipt inventory) | **Board E** (B.1+D.2+D.5) |

### 2. Scope-lock (Phase 0)

Single writer. **Forbidden (halt `scope-violation`):**
- **`scripts/_lib/route_trust.py`** accept/reject logic or anything changing `strict_p3_core` (the
  firewall — untouched).
- **Any path making the comparison harness output receipt evidence (SC-2)** or raising
  `evidence_trust_tier`. The harness reads two projections and reports; its output is **never**
  consensus evidence and **never** promotes trust. A comparator whose result the receipt verifier
  can read as evidence is a hard stop.
- **Flipping scheduling authority (C5).** Reconstruction stays authoritative until C4 passes AND a
  separate strict-P3 board signs off the flip. **Do not pre-bless C5 at Board E**; any provision
  that authorizes the flip is a stop condition.
- Any **historical receipt** (no restamp/re-tier/back-stamp); any **frozen contract** byte-edit
  (run-state schema/DDL, coverage/capability/receipt-inventory schemas, S1–S5 specs — all frozen).
- **Backlog / post-spine work.** V2-I95 Artifact Library, V2-LCP, V2-FSM-GOV (#74), #126 author-side
  pass, #66 implementation, and the light backlog (I94 route-state carryover #94, I122-tactical,
  #121/#123/#125, EH-9/#138, EH-12) and the era-gated verifier follow-ups (#149 R30-B era-gate, #153
  verify-lifecycle at-rest exemption hook, #150 I91 multi-line) are **Move-6 post-spine backlog, NOT
  Wave 4** — picking any up is a `scope-violation` halt. (See §7 for why, and the note on #153.)

### 3. Execution model — SERIAL capstone

C4 is the **strictly-serial spine slice** on `wt-c1-state` (the same spine C3 used). One pipeline:
**scope-lock → Phase C author (13) → B.1 design board + D.2 code board + D.5 verify (03/04/05 + 15)
→ D.4 fix-summary (14) if needed → D.6 final-approval gate (07 + `verify-d6-gate.sh --strict-p3`)
→ integration merge.** No parallel slices this wave.

### 4. What C4 builds (the harness) + Board-E mechanics

**The build, bound to frozen S5** (read S5 as the acceptance contract; every item below is S5's,
not new design latitude):
- The **comparison harness** over the two projections: the emitter's `shadow_projection(run_id)`
  vs. the artifact **reconstruction**, read-only over both.
- **"==" = field-equal over a canonical projection** (S5 §4.1 Component A): the exact named field
  subset from the frozen `shadow_emitter_event` shape (`run_id, sequence, event_type, emitted_at`, +
  S5's named optionals), JCS/RFC-8785 canonicalization, injectivity discipline from the L1 §4.1
  preimage rule. **Not** byte-equal; verdict-equal is necessary but **not sufficient** (S5 rules this).
- **Fixture corpus** (S5 §4.2 Component B): exercises **every S1 recovery class** — clean-terminal,
  recoverable-open incl. the **mid-cancel window**, recoverable-interrupted-attempt,
  terminal-unrecoverable — plus retry/fallback chains carrying the **S1/S2 spine rule**
  (`dispatch_id` + `attempt_id`), at least **one partial store**, and **known-divergent pairs**.
- **Divergence classification** (S5 §4.3 Component C — `blocker` / `recorded-delta` /
  `unclassified`): a selected-field mismatch, missing/extra event, invalid projection shape,
  spine-rule mismatch, recovery-class coverage gap, **or a comparator that passes a known-divergent
  pair** ⇒ **blocker, Board E cannot pass SC-4**; out-of-projection differences ⇒ recorded-delta;
  **anything unclassified ⇒ FAIL-CLOSED as blocker** (the default is blocker). The read-only
  **harness contract** is S5 §4.4 (Component D); the **vacuity guard** is S5 §4.5 (Component E).

**Board E** is the SC-4-mandated strict-P3 board: **B.1 (design) + D.2 (code) + D.5 (verify)**,
cross-provider 3-lens, author-family `anthropic` excluded, roster `codex` (openai) + `gemini`-via-AGY
(google) + **attested `glm`** (`--family glm --model glm-5.2 --expected-cli opencode`; intent
`evidence_trust_tier: attested-third-party`, `route_attestation_profile_id:
neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`, lowercase `deliverable_id`, same-capture
live-probe sidecar). **B.1 = design-vs-S5:** does the harness design implement S5's "==", corpus,
and divergence rules faithfully, and keep the harness out of evidence (SC-2)? D.2 reviews the code;
D.5 verifies. Consolidate per Template 06; circuit breaker on 3 halts of the same
`(deliverable, phase, role, family)` tuple. **Before the first dispatch, read the "Board-execution
learnings (Wave 1)" section of `docs/v2/handoffs/2026-07-02_wave-2-kickoff.md`** and follow it
verbatim — including the `/tmp/llm-dev-glm-dispatch.lock` mkdir-mutex around EVERY attested-GLM
dispatch, fresh `XDG_DATA_HOME` per board, GLM stdout-verdict/no-fence/no-file-write discipline,
gemini no-shell discipline, committed `.raw/`+`.route-attestation/`+`.prompts/` sidecars, and the
R30-B manifest-aware cert sweep.

### 5. Mandatory negative fixtures (must exist + fail-closed BEFORE certification)

| SC / S5 element | Falsifies | Slice / Board |
|---|---|---|
| **SC-4 "=="** (field-equal, canonical) | a selected-field divergence between shadow and reconstruction is NOT caught → harness passes when it must fail | C4 / E |
| **V2-I125 vacuity guard** (S5-mandated) | the comparator passes a **known-divergent pair**, or is a same-source / before==after / locally-re-derived no-op control → **blocker**; at least one known-divergent pair must survive as a live negative | C4 / E |
| **Every S1 recovery class present** | the corpus is missing a recovery class (coverage gap) → blocker | C4 / E |
| **Fail-closed default** | an unclassified divergence is silently treated as recorded-delta instead of blocker | C4 / E |
| **SC-2 harness wall** | the harness output is readable as receipt evidence, or raises `evidence_trust_tier` | C4 / E |
| **Reconstruction-authoritative** | scheduling authority is flipped (C5) before a separate board sign-off | C4 / E |

The vacuity guard is **load-bearing** — it is exactly the RP-3 Falsifier-B failure S5 was written to
prevent (a comparator that re-derives both sides, or a before==after over identical inputs, does
**not** discharge SC-4). Board E must confirm the comparator genuinely **fails** a known-divergent
pair.

### 6. Integration discipline

You are the **integration owner** (hand-merge the `verify-all.sh` registration per the serializing
pass; run `verify-all.sh` once per merge in the single serial queue; the worker runs targeted local
checks only). `scripts/_lib/route_trust.py` has **NO writer** this wave; `scripts/verify-d6-gate.sh`
and all frozen contracts are untouched. The `wt-c1-state` spine is the C4 worktree (serial).

### 7. Stop conditions (per-deliverable Orchestrator vocab — surface, don't self-resolve)

Template-00 halt classes (`input-missing`, `scope-violation`, `tool-gap`, `spec-defect`,
`framework-defect`, `capability-mismatch`, `process-substitution`) + the circuit breaker — NOT the
Meta `S1`–`S7`. **Surface immediately (do not improvise past):** Board E convened before S5 frozen
(`spec-defect`); any C5 pre-bless / scheduling-authority flip; any harness→evidence path (SC-2); any
change to `strict_p3_core` / `route_trust.py`; restamping a receipt; a frozen-contract byte-edit;
backlog pickup (§2 list); `strict_p3_certified:false` (GLM down / provider-limited — spine board,
user must explicitly accept); a genuine **new blocker surfaced in the frozen S5 protocol** (that is a
spec re-open — STOP and route to the Meta Orchestrator / user, do not edit S5); merge (never
auto-merge). **Why the backlog is out:** Wave 4 is the single-team spine capstone; the post-spine
backlog (Move 6) opens only after C4 passes Board E, by definition of "spine built." V2-LCP
additionally waits on the **Q6 ownership ruling — RULED 2026-07-04: llm-dev owns the canonical VSM
workflow definition (S4 is canonical); the fsm engine is a runtime that consumes it; strict-P3 gate
evaluation stays in llm-dev** (`docs/v2/v2-addendum-2-q6-vsm-ownership-ruling.md`) — do not open any
V2-LCP/FSM-runtime work here regardless.

### 8. Check-ins and exit criteria

**Check-in #1** (after authoring, before boards): build status + GLM/3-family health + confirm S5
frozen. **Check-in #2** (freeze/merge gate): B.1+D.2+D.5 verdicts + the D.6 gate + the §9 report.

**Done when ALL hold:** C4 cleared **Board E strict-P3** (B.1+D.2+D.5, 3-family,
`verify-lifecycle --mode strict-p3` = `strict_p3_review_complete`); the **D.6 gate** passed
(`verify-d6-gate.sh --strict-p3 --manifest <board-manifest> <d6-final-approval-artifact>` exit 0);
**all §5 negative fixtures fail-closed** (especially the vacuity guard — the comparator provably
fails a known-divergent pair); `verify-all.sh` green (credential-free form, or deterministic subset
with the live-probe leg named); existing receipts validate unchanged; reconstruction remains
authoritative (no C5 flip); tracker `V2-C4` row records the verdict + SHA. **Surface for merge
authorization.**

**On C4 merge, the spine is built** (C1+C3+C4) — the Meta Orchestrator then opens Move 6 (post-spine
backlog, design-first) and routes the Phase-E retrospective + CHANGELOG/ROADMAP deltas.

### 9. Final report to the Meta Orchestrator

```
wave: 4 (shadow-equivalence capstone — V2-C4)
prerequisites: { c1c2c3_merged: <yes>, s5_frozen: <yes | no→spec-defect HALT>, glm_healthy: <yes | server-5xx→diagnose>, spine_rebaselined: <yes> }
slice: { C4-shadow-equivalence: <verdict+SHA> }
board_E: { strict_p3: <true|false>, phases: <B.1+D.2+D.5> }
d6_gate: <pass|fail>
negative_fixtures_present: <yes|no, list missing>   # incl. the V2-I125 vacuity guard
sc4_equivalence: <== defined per frozen S5; corpus covers all S1 classes; fail-closed default>
vacuity_guard: <comparator provably FAILS a known-divergent pair>   # the RP-3 Falsifier-B lesson
harness_evidence_wall_intact: <yes>   # SC-2: comparator output never receipt evidence
reconstruction_authoritative: <yes>   # C5 NOT flipped / pre-blessed
verify_all: <green|deterministic-subset|failures>
spine_built: <yes on C4 merge = C1+C3+C4>
merge_decision: <awaiting-user-authorization>
```

Status language is exact: `strict_p3_review_complete`, or `provider_limited_fallback_complete;
strict P3 not certified; maintainer release actions deferred`. Never emit "strict-P3 certified"
language for provider-limited work.

## END WAVE-4 ORCHESTRATOR RUNBOOK
