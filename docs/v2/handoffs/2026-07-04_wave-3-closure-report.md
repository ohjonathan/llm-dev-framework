---
id: v2-wave3-closure-report
type: log
status: active
date: 2026-07-04
depends_on:
  - v2-implementation-tracker
  - v2-wave-3-retrospective
---

# v2 Wave 3 — §9 Closure Report (merged)

Per-wave Orchestrator closure for v2 Wave 3 (route-resolution FSM + state-bug closures). Slices
merged individually to `main` 2026-07-04 in the order #160 (C3) → #161 (RP-3) → #162 (tracker)
last, on maintainer authorization (never auto-merged). Author family `anthropic` excluded from
every reviewer slot; boards = codex (openai) + gemini-via-AGY (google) + attested-GLM
(`neuralwatt-opencode-glm-5-2-v1`) across B.1 + D.2 + D.5. Both build slices consumed the freshly
**frozen S1/S2/S3** specs (C3 ← S1; RP-3 ← S2+S3).

## §9 fields

| Field | Status |
|---|---|
| **prerequisites** | all met. wave2_merged: yes (#144/#145/#146/#147); rp3_eh2_gate: EH-2 re-ratification cleared before RP-3's B.1; s1_s2_s3_frozen: yes (freeze-before-consume — C3 ← S1 #156; RP-3 ← S2 #157 + S3 #158; freeze gate caught 4 spec majors BEFORE consumption); glm_healthy: yes (live-probe PASS); worktrees_fresh: yes. |
| **slices** | **C3 state-bug closures** (Board C) — strict-P3 CERTIFIED (machine status `strict_p3_review_complete`), **merged `9d2e99ab` (PR #160)**. **RP-3 route-resolution FSM** (Board C) — strict-P3 CERTIFIED (machine status `strict_p3_review_complete`), **merged `0b26c464` (PR #161)**. Tracker rows — **merged `09436120` (PR #162)**. |
| **boards** | Both slices ran **Board C** = **B.1 (design) + D.2 (code) + D.5 (verify)**, 3 families each, **`anthropic` excluded**, glm **attested** (`neuralwatt-opencode-glm-5-2-v1`); both reach `strict_p3_review_complete`. Genuine blockers closed across the D.4 rounds + the post-D.6, pre-merge cross-provider review (see below). |
| **d6_gates** | **Both clear D.6.** `verify-d6-gate --strict-p3` **exit 0** on both slices + delegated `verify-lifecycle --mode strict-p3` = `strict_p3_review_complete`. The D.6 `G-blocker` gate was **widened to scan B.1+D.2** on both slices (it had scanned only D.2 via a vacuous `awk 'start,/^## /'` range, which let a B.1-preserved blocker slip). |
| **d4_rounds_and_blockers** | **C3 — 1 D.4 round + 1 post-D.6, pre-merge review fix.** D.4 closed **D2-1** (recovery classifier under-detected 4 structural-corruption classes vs S1 §4.1.1) + **D2-2** (posture silent-green) → fixed `e4cc0dad`; the writer-side spine rule was wired into `append_event`, closing should-fix **B1-1**. Post-D.6 (pre-merge, on the open PR): **B1-2** (posture created + false-greened a *missing* store — S1 §4.3 silent-green + read-only violation, surfaced by cross-provider PR review) → fixed `edb1e3c8` (fail-closed exit 1, no file creation, fixture #8) + **`0d1ba7de`** (close + re-verify); D.6 gate widened to B.1+D.2 in the same fix. Both B.1 blockers RESOLVED (`preserved_blocker_ids: []`). **RP-3 — 2 D.4 rounds + 1 post-D.6, pre-merge review fix.** Round 1: **D5-BLK-01** (nested `evidence_trust_tier` in `execution_policy` — recursive wall) + **D5-BLK-02** (derived-trust certifying halt) → `a45096c5`. Round 2: **CF** (approval-only certifying-fallback release predicate) + **CP** (exact five-key `execution_policy` mint shape) → `0b85cdea`. Post-D.6 (pre-merge): **B1-BLK-01 re-adjudicated** (= D5-BLK-02, closed there, not double-counted); the mandatory **Falsifier-B** fixture hardened from a vacuous `before==after` control into a live one (real `strict_p3_core` derivation via `route_trust.derive_route_trust_tier` + resolver-in-between + widen/narrow mutant proofs + native SC-9; fixture-only **`9698f833`**) → **D.5 re-verified 3-family `335075df`**. |
| **glm_attesting** | YES for both slices — glm receipts carry `evidence_trust_tier: attested-third-party` (`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`) with committed live-probe + `.raw/*` sidecars. No provider outage this wave. |
| **negative_fixtures** | All present + fail-closed (verified in verify-all + post-merge). C3 pins the classifier structural-corruption classes, the posture missing-store fail-closed case (fixture #8), and the spine-rule append_event path. RP-3 pins the recursive-wall (D5-BLK-01), the derived-trust certifying halt (D5-BLK-02), the certifying-fallback approval predicate (CF), the five-key mint shape (CP), the resolver→`route_resolutions` one-directional interface negative, and the **hardened Falsifier-B live control** (now non-vacuous: two mutant proofs each flip the verdict + a native SC-9 case). |
| **three_mechanisms_separate** | **YES.** RP-3's wall is enforced as **three separate mechanisms**, not one collapsed check: the recursive execution-risk wall (D5-BLK-01), the derived-trust-tier certifying halt (D5-BLK-02), and the certifying-fallback approval predicate + exact five-key mint shape (CF/CP). Each has its own negative fixture; none subsumes another (#125 defense-in-isolation held). |
| **two_ledger_wall_and_one_directionality** | **INTACT.** RP-3's two-ledger wall holds and the resolver→`route_resolutions` interface is **one-directional by verifier** — lifecycle-layer code has no write path to `route_resolutions` (attempted write → rejected by the negative fixture). |
| **c1_integrity_intact** | YES — C1 runtime integrity gates **g1–g3 PASS** pre- and post-merge; the C1 spine held under C3's recovery-classifier + posture wiring. |
| **spec_freeze_intact** | YES — the frozen S1/S2/S3 contracts were byte-unchanged through consumption; the freeze-before-consume ordering held (C3 branched after S1 froze; RP-3's B.1 convened after S2+S3 froze). |
| **verify_all** | **Green on the credential-free subset** post-merge (sole non-green = operator-local `model-routing-neuralwatt-opencode-live-probe.py`). Both slices' negative fixtures run green on the merged tree. |
| **merge_decision** | **MERGED 2026-07-04 on maintainer authorization** (order #160 → #161 → #162 tracker last; merge-commit convention; never auto-merged). `main` @ `09436120` at wave close. |

## What changed after the boards (post-D.6, pre-merge cross-provider review — folded into the OPEN PRs before merge)

Both post-board changes came from **cross-provider PR review** acting as a post-D.6 net — the
3-family board and the orchestrator missed both.

1. **C3 B1-2 (post-D.6, pre-merge PR review).** Cross-provider review surfaced that the posture path
   *created and false-greened a missing store* (S1 §4.3 silent-green + read-only violation) — a
   **B.1**-preserved blocker that had slipped the D.6 `G-blocker` gate because the gate scanned
   only the D.2 verdict via a vacuous `awk 'start,/^## /'` range. Fixed `edb1e3c8` (fail-closed
   exit 1, no file creation; fixture #8 pins it) + `0d1ba7de` (close + re-verify), and the D.6
   gate was **widened to scan B.1+D.2** so a B.1 blocker can no longer slip.

2. **RP-3 Falsifier-B (pre-merge PR review).** The mandatory Falsifier-B negative fixture was a
   **silently-no-op'd control (#125 anti-pattern):** it re-implemented `strict_p3_core` locally and
   asserted `before == after` over two IDENTICAL calls (no resolver ran between), so it could never
   fail — and both the board and the orchestrator missed it. Hardened into a LIVE control
   (`9698f833`, fixture-only): the predicate is computed from tiers **DERIVED** by the real
   `route_trust.derive_route_trust_tier`, the resolver runs between before/after, and non-vacuity is
   PROVEN by two mutant controls (widening / narrowing a route's tier each flips the verdict) plus a
   native SC-9 case; **D.5 re-verified 3-family** on the hardened tree (`335075df`). This validates
   cross-provider PR review as a genuine post-D.6 net.

## Documented residuals (should-fix, none merge-blocking)

- **D.6 blocker-gate default** — both slices widened the `G-blocker` scan to B.1+D.2 by hand; the
  **scaffolding template should emit the widened gate by default** so no future slice re-inherits
  the narrow `awk 'start,/^## /'` range (which closes on its own header line). Recommendation-only;
  carried in the retro.
- **Mandatory-fixture non-vacuity** — Falsifier-B was hardened in-slice; the durable follow-up is a
  template step requiring a **mutant / non-vacuity proof for every mandatory negative fixture** (a
  control that reimplements the unit locally and asserts over identical inputs is presumptively
  vacuous).
- **Shared register / tracker custody** — the three parallel spec PRs (#156/#157/#158) conflicted on
  the shared deferred-spec register row-block, and the tracker branch picked up a concurrent commit
  (`2a498f01`) mid-edit (built on cleanly, no clobber). Follow-up: single-writer / serialized custody
  — meta owns cross-deliverable rows, per-slice rows route to the owning session.
- **Wave-2 carry-overs** — the GLM prompt-discipline checklist inline (Template 03) and the
  Template-08 heading reconciliation remain unaddressed and carry forward.

## Merge outcome

| PR | Slice | Merge commit |
|---|---|---|
| #160 | V2-C3 state-bug closures (#88/#89/#93) | `9d2e99ab` |
| #161 | V2-RP-3 route-resolution FSM (three separate mechanisms) | `0b26c464` |
| #162 | Wave-3 tracker rows + real merge SHAs | `09436120` |

`main` @ `09436120`. Phase-E retrospective: `docs/v2/retros/v2-wave-3-retrospective.md`.

## Ready for Wave 4

- **C3 merged → C4's state prerequisite met; still gated on S5 freeze.** C4 (shadow-equivalence) has C1/C2/C3 as its state
  prerequisites; with C3 merged, C4's state dependency is met, but **C4 cannot convene until S5 is
  frozen** — **S5** (`v2-wave4-sc4-shadow-equivalence-protocol-spec.md`, to be authored — the SC-4
  shadow-equivalence protocol) is a **BLOCKING input to Board E / C4**.
- **Wave 4 is gated on the S4 + S5 spec freeze** (the Wave-4 pre-step): **S4**
  (`v2-wave4-vsm-transition-table-spec.md`, to be authored) = the VSM transition table **and the required input to the Q6 ownership ruling that must land before any V2-LCP / FSM-runtime work opens**; **S5** = the
  SC-4 shadow-equivalence protocol and blocks Board E / C4. Run the same author →
  adversarial-pre-review → freeze pre-step before Board E.
- **C5 stays deferred** — never pre-blessed; not on the Wave-4 critical path.
