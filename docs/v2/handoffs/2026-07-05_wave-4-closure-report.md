---
id: v2-wave4-closure-report
type: log
status: active
date: 2026-07-05
depends_on:
  - v2-implementation-tracker
  - v2-wave-4-retrospective
---

# v2 Wave 4 — §9 Closure Report (merged) — SPINE BUILT

Per-wave Orchestrator closure for v2 Wave 4 (the shadow-equivalence capstone, **V2-C4**). Merged to
`main` 2026-07-05 on maintainer authorization (never auto-merged), in the order **#167 → #168**:
the Wave-4 orchestrator prompt + the **Q6 ownership ruling** (addendum-2) first as the record
(**`878e88b2`**), then C4 (**`23ed1636`**); the session archive fast-followed. `main` at wave close
is **`28f95127`**. Author family `anthropic` was excluded from every reviewer slot; **Board E** =
codex (openai) + gemini-via-AGY (google) + attested-GLM (`neuralwatt-opencode-glm-5-2-v1`) across
**B.1 + D.2 + D.5**. C4 built against the freshly **frozen S4 + S5** specs. **On C4 merge the spine
is built: C1 (#118) + C3 (#160) + C4 (#168)** — the continuation prompt's exact definition of "spine
built" — which opens **Move 6** (post-spine backlog, design-first).

## §9 fields

| Field | Status |
|---|---|
| **prerequisites** | all met. c1_c2_c3_merged: yes (C1/C2 #118 `e2e57e05`; C3 #160 `9d2e99ab`). s4_s5_frozen: yes (freeze-before-consume — **S5** `v2-wave4-s5-sc4-shadow-equivalence-spec` #165 `60ab9bdd` is the BLOCKING Board-E input; **S4** `v2-wave4-s4-vsm-transition-table-spec` #166 `2508efc7` is the VSM table + Q6 input). glm_healthy: yes (live-probe PASS, glm-5.2 + S6a sidecar). spine_rebaselined: yes (`wt-c1-state` re-baselined on post-C3 `origin/main`; `git merge-base --is-ancestor origin/main HEAD` held). reconstruction-source `spec-defect` gate: cleared (did not fire). |
| **slice** | **V2-C4 shadow-reconstruction equivalence** (Board E) — strict-P3 CERTIFIED (machine status **`strict_p3_review_complete`**), **merged `23ed1636` (PR #168)**. The Wave-4 orchestrator prompt + Q6 ownership ruling (addendum-2) — **merged `878e88b2` (PR #167)**. |
| **board** | **Board E** = **B.1 (design-vs-S5) + D.2 (code) + D.5 (verify)**, 3 families, **`anthropic` excluded**, glm **attested** (`neuralwatt-opencode-glm-5-2-v1`); reaches **`strict_p3_review_complete`**. Board E was **unanimous Approve, 9/9** (no preserved blocker, no D.4 round at the board). All three D.2 reviewers independently confirmed the S5 §4.5 non-vacuity. |
| **d6_gate** | **Cleared.** `verify-d6-gate --strict-p3 --manifest manifest/v2-c4-shadoweq.yaml review-board/v2-c4-shadoweq-final-approval.md` **exit 0** (8 gate rows PASSED) + delegated `verify-lifecycle --mode strict-p3` = **`strict_p3_review_complete`** — on the original board tree AND re-confirmed on the re-certified tree. |
| **post_d6_pre_merge_review** | **1 P1, caught by cross-provider PR review on the OPEN PR, closed PRE-MERGE.** The 3-family board and the orchestrator's own pre-board pass both missed a `compare_projections` fail-closed bypass: `recovery_states={}` (falsy) was accepted, so for a non-empty projection a byte-equal `terminal-unrecoverable` store could pass and a partial store report `partial=False`. Fixed by enforcing per-run recovery coverage (RAISE on any missing class; `{}` only for a no-run comparison) with `_cmp`-shim + regression updates — fixture/harness only, **`70849326`**; **D.2 + D.5 re-run 3-family** and re-certified **`2a10172d`** (B.1 stood — S5 binding unchanged). Git ancestry proves it was pre-merge: `70849326` and `2a10172d` are ancestors of the #168 merge `23ed1636`. This is the post-D.6 net working, not a defect that reached `main`. |
| **vacuity_guard** | **Discharged (V2-I125, S5 §4.5).** The SC-4 comparator is **provably non-vacuous**: the known-divergent negative control is a **hand-authored independent literal** golden diverging from the store's true projection in exactly one selected field (`route_resolution_id`), NOT re-derived from the same source; the comparator blocks it and NAMES the field. Neutering the comparator makes BOTH the fixture suite (209 checks) AND `verify-c4-shadow-equivalence.sh` fail; same-source and before==after controls are explicitly rejected as non-discharging. This discharges the RP-3 Falsifier-B / V2-I125 "no-op'd control" anti-pattern on the spine. |
| **glm_attesting** | YES — glm receipts carry `evidence_trust_tier: attested-third-party` (`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`) with committed live-probe + `.raw/*` + `.route-attestation/*` sidecars. No provider outage. Two GLM operational gotchas were fixed in-flight (a long `deliverable_id` re-keyed `v2-wave4-c4-shadow-equivalence` → `v2-c4-shadoweq` so the attested `dispatch_id` stayed under the ≥32-char route-redaction threshold; GLM narration/long-token discipline hardened for the D.2 code-review dispatches). |
| **sc2_wall_intact** | YES — the comparison report is **never** receipt evidence and **never** raises `evidence_trust_tier` (SC-2); the harness is read-only over both sources (asserted by a report-content test + a no-mutation test). |
| **reconstruction_authoritative** | YES — reconstruction stays scheduling-authoritative; **C5 was NOT flipped or pre-blessed** at Board E. C5 remains deferred behind C4 + a separate strict-P3-capable board sign-off. |
| **frozen_contracts_intact** | YES — `route_trust.py`, `strict_p3_core`, the run-state store/schema/recovery modules, and the S1–S5 specs are **byte-unchanged** through C4 (`git diff --name-only origin/main..HEAD` on those paths is empty). |
| **verify_all** | **Green on the credential-free / deterministic subset.** The C4 leg `verify-c4-shadow-equivalence.sh` is deterministic and passes bare and is registered in `verify-all.sh`. Two legs are live/local-state sensitive and **environment-dependent** — `model-routing-neuralwatt-opencode-live-probe.py` (fresh `XDG_DATA_HOME`) and `model-routing-strict-p3-attestation-fixture.py`; both are byte-identical to `origin/main` and untouched by C4, and the attestation-fixture leg fails on `origin/main` too → **no C4 regression**. Not a blanket "green" claim; the attestation-fixture cross-environment non-determinism is filed as a separate engineering-health triage item. |
| **merge_decision** | **MERGED 2026-07-05 on maintainer authorization** (order #167 → #168; merge-commit convention; never auto-merged). `main` @ **`28f95127`** at wave close. |

## What changed after the boards (post-D.6, pre-merge cross-provider review — folded into the OPEN PR before merge)

Board E passed unanimously (9/9 Approve, no D.4 round). The single post-board change came from
**cross-provider PR review** acting as a post-D.6 net — the 3-family board and the orchestrator both
missed it, and it was closed **before** the tree reached `main`.

1. **C4 recovery-coverage P1 (post-D.6, pre-merge PR review).** `compare_projections` failed closed
   only on `recovery_states is None`; an explicit `{}` was falsy and silently skipped, so for a
   non-empty projection a byte-equal `terminal-unrecoverable` store could pass SC-4 and a partial
   store report `partial=False` (direct callers of the lower-level API; the harness-owned
   `compare_run` path was already safe). Reproduced against the corpus. Fixed by collecting every
   compared `run_id` from both normalized projections and **raising `ShadowEquivalenceError`** on
   any missing recovery class (`{}` accepted only for a no-run comparison); the `_cmp` unit shim was
   changed to supply a covering map so unit tests no longer teach the bypass, and regressions were
   added (`{}`-over-non-empty, missing-run, and terminal-unrecoverable / partial-store `{}` all
   RAISE). Fixture + harness only — **`70849326`**; **D.2 + D.5 re-run 3-family** and re-certified
   **`2a10172d`**; **B.1 stood**. Two reviewer nits were applied (a `verify_all` claim-precision
   correction; an RFC-8785 NFC docstring note), two others flagged defensible and carried as notes.
   This validates cross-provider PR review as a genuine post-D.6 net for the **second consecutive
   wave**.

## Documented residuals (should-fix / notes, none merge-blocking)

- **Fail-closed guards need a "prove-it-fires" test.** The `{}` recovery-coverage bypass, Wave-3's
  vacuous Falsifier-B, and Wave-3's D.6 narrow-range silent-pass are the same class: a mandatory
  guard that silently does not fire. Follow-up: an authoring-template step requiring a mutant /
  known-bad input that each fail-closed guard must reject. Carried in the retro.
- **Under-brief the board's adversarial slot.** The leading, confirm-framed D.2 prompts are why the
  board missed the `{}` bypass; the un-briefed cross-provider PR review caught it. Follow-up: the
  dispatch template's adversarial branch should opt out of the shared preflight facts and adopt a
  falsify-don't-confirm stance.
- **`verify-all` posture is subset-scoped.** State it as "green on the deterministic/credential-free
  subset" and name the env-dependent legs; never blanket-claim green. The attestation-fixture
  cross-environment non-determinism is a separate engineering-health triage item.
- **Three disclosed C4 observations — carried as notes, not defects:** greedy single-run event
  pairing (fine for C4; revisit for future batch/C5); NFC normalization not applied (not exercised
  on ASCII; documented in code); the `_cmp` test-shim default (scaffold only — production uses
  `compare_run`).
- **Waves 2–3 carry-overs** — the Template-08 ↔ `retro_shaped` heading reconciliation and the inline
  GLM prompt-discipline checklist remain unaddressed and carry into Move 6.

## Merge outcome

| PR | Content | Merge commit |
|---|---|---|
| #167 | Wave-4 orchestrator prompt (`v2-wave-4-orchestrator-prompt`) + Q6 ownership ruling (addendum-2, `v2-addendum-2-q6-vsm-ownership-ruling`) | `878e88b2` |
| #168 | V2-C4 shadow-reconstruction equivalence harness + Board-E strict-P3 artifacts + D.4 fix | `23ed1636` |

`main` @ `28f95127` (session archive fast-followed the C4 merge). Phase-E retrospective:
`docs/v2/retros/v2-wave-4-retrospective.md`.

## Spine built — Move 6 opens

- **SPINE BUILT = C1 (#118) + C3 (#160) + C4 (#168)** — the exact continuation-prompt definition.
  With C4 merged and Board-E-passed, reconstruction remains authoritative but the store's shadow
  projection is proven equivalent over the fixture corpus; the precondition C5 would later cite is
  established.
- **Move 6 (post-spine backlog, design-first) is now UNBLOCKED.** It opens the design-first backlog
  (V2-I95 Artifact Library, V2-LCP, V2-FSM-GOV #74, #126 author-side, #66 implementation, and the
  light backlog I94/#94, I122-tactical, #121/#123/#125, EH-9/#138, EH-12, era-gated #149/#153/#150).
  **V2-LCP is additionally unblocked by the Q6 ruling** (llm-dev owns the canonical VSM; addendum-2,
  #167).
- **C5 stays deferred** — the scheduling-authority flip needs C4 (done) PLUS a separate
  strict-P3-capable board sign-off; it is not on any critical path and was never pre-blessed.
