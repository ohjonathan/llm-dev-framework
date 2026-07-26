---
phase: D.2
role: alignment
family: glm
deliverable_id: wave-1-dispatch-controls
status: completed
---

# D.2 Alignment Review — wave-1-dispatch-controls (#228, #246)

Static inspection of `45acba3` (Lane B delta `git diff 55d6cf5 45acba3`; correction delta `63b3ea3..b1aa367`). Every fixture below was executed in-tree against the corrected verifier, and the pre-correction verifier (`git show 63b3ea3:scripts/verify-circuit-breaker.sh`) was restored for non-vacuity delta checks. Scratch fixtures were created, run, and removed; no tracked file was modified.

## 1. #228 pre-spend gate — INTEGRATED (discharges headline P1)

- The gate lives in `scripts/dispatch-family-review.sh:3894-3945` and the `invoke_cli_attempt` call it must precede is at `:3977`. Confirmed: gate precedes the provider call. B.1 baseline `55d6cf5` had **zero** `verify-circuit-breaker|CB-STATE` references in the wrapper; `45acba3` has 23.
- Fail-closed verified: unreadable manifest → `exit 3` (`:3918-3920`); verifier nonzero → `exit 3` (`:3937-3940`). Governing manifest resolves to `--circuit-breaker-manifest`, else `--manifest` (`:3913-3916`).
- **Disclosure 1 (version probe before the gate) — acceptable, not a finding.** The `--version` probe executes the binary at `:3024-3037` and the R-27 signature gate at `:3041-3146`, both before the gate at `:3894`. No prompt, no provider round-trip, no spend; this is a local capability probe. The author's "move it above the probe as a clean follow-up" framing is honest. The #228 budget governs provider spend, which the gate does bind.
- **Disclosure 2 (no manifest ⇒ `CB-GATE=not-enforced`) — acceptable P2 residual, not a blocker.** The bound is opt-in via flag, but the ungated posture is printed loudly (`:3944`), not silently assumed; the real dispatch path supplies `--manifest`. Residual, not a P1: the headline defect ("budget not on the path at all") is closed; what remains is "a dispatch can decline to declare history."

## 2. Phase-rotation evasion — HALTS (discharges codex P1 / the rotation finding)

- Reproduced `treadmill-phase-rotation.yaml` → `exit 3`, output byte-for-byte the author's claimed line: `CB-STATE=exhausted scope=treadmill reason=treadmill-budget unresolved_cycles=5 treadmill_budget=3 distinct_tuples=5 phases_in_streak=['B.1','B.2','D.2','D.5','E.1'] gated=yes`.
- Discrimination control `treadmill-multi-phase-converging.yaml` → `exit 0` ("treadmill clear"); a legitimate converged phase boundary is not false-flagged. `seat-rotation.yaml` (role/family rotation at fixed round) → `exit 3` via attempt-budget 9/9; `seat-fanout-ok.yaml` (8/9, 2 cycles) → `exit 0`.
- **Defeat attempts (four, run against the corrected verifier):**
  - Fake convergence (`preserved_blocker_ids: []` injected mid-streak) → **resets the streak, exit 0.** This is the *only* working defeat, and it requires falsifying the manifest — i.e. it is the conceded tamper-evidence boundary, not a new structural hole. The treadmill is structural: it defeats the honest rotation/renaming it was built for; it cannot survive a seat that lies about convergence.
  - Sibling-collapse with one converged + one unresolved child in the same `(phase,round)` → `exit 3`. `any(...)` is conservative; a converged sibling does not mask an unresolved one.
  - Re-numbered rounds (5,4,3,2,1) → `exit 3`. Round magnitude is irrelevant to the streak; only group-resolved-ness counts.
  - Rotate phase after staying under the 9-attempt ceiling (8 attempts @B.1 then B.2) → `exit 3`. The trailing-streak cycle counter crosses the phase boundary; phase rotation does not reset it.
- Net: three of four defeat vectors halt; the lone survivor is the conceded falsified-manifest case.

## 3. #246 parent-owned wave — RE-SCOPED honestly; requirement stated clearly enough that #246 cannot be mistakenly closed

- The verifier header (`scripts/verify-dispatch-wave.sh:74-122`) states plainly: shipped = (a) collision-proof per-invocation nonce (`dispatch-family-review.sh:308-331`), (b) the verifier as a parent-callable primitive, (c) cross-wave batch-id uniqueness. NOT shipped = parent-owned dispatcher, cross-worktree transport, any pre-flight before the first provider call. The header explicitly says **"#246 must not be closed on this lane alone"** and **steps i–iv are UNIMPLEMENTED; only step v exists today."**
- Future mechanism soundness: the proposed per-seat normalized intent digests → parent outside all seat roots binds them → pre-flight before release respects the actual containment. I verified `scripts/_lib/adopter_root.py` (`assert_path_contained`, walks up to `.git`/`manifests/`) and the wrapper's `v171_containment_check` (`:1356-1442`) genuinely confine seat artifact/result paths to the seat's own adopter root — so a parent reading N digests by path without crossing any seat's containment boundary is the correct isolation-respecting design. The mechanism is sound and actionable.
- `batch-id-collision.yaml` → `exit 3` (the collision that made sequential runs look concurrent). `concurrent-proven.yaml` + `--receipts` → `exit 0`, "CONCURRENT proven … receipts reconciled". `false-concurrency.yaml` → `exit 3`. `nonadvancing-clock.yaml` → `exit 3` (byte-identical child windows refused).

## 4. Override / receipts / clock / nonce hardening — all guards fire

- `applies_to` required (no broadcast): `override-missing-applies-to` → `exit 1`; `override-broadcast-blocked` → `exit 3` (override scoped to B.1 ONLY; D.2 still exhausted).
- Grant capped at `review_cycle_budget`, single mapping only (no N×grant): `override-grant-uncapped-rejected` → `exit 1`; `override-multiple-rejected` → `exit 1`.
- Window pinned to history via `authorized_at_completed_cycles` (`verify-circuit-breaker.sh:335-356, 488-532`): see item 5.
- `concurrent` REQUIRES `--receipts`, every child `capture_id`, each receipt-backed under the batch id; parent window re-checked against receipt-derived child windows (`verify-dispatch-wave.sh:549-583`). `parent-window-receipt-violation` → `exit 3`. `authorized-sequential-missing-caveat` → `exit 3`. `receipts-recon-mismatch` → `exit 3`. `legacy-unknown` → `exit 0` (advisory).
- `LLM_DEV_WAVE_NONCE_OVERRIDE` honored only under `--test-mode`; without it, hard refusal `exit 64`, no receipt written — reproduced: `dispatch-family-review: refusing — … requires --test-mode` then `EXIT=64` (`dispatch-family-review.sh:417-432`).

## 5. Rebuttals — adjudicated on merit

- **glm P2-1 "every run re-grants" framing — CONCEDE; the author is correct.** I restored the pre-correction verifier (`63b3ea3`) and ran `override-window-spent.yaml` twice: both runs printed `budgets raised by 2 (cycle 3→5)` and exited 0 identically — the grant does **not** accumulate across runs (each run recomputes a fixed `+2` from `consumed: false`; it is stateless). My "accumulates / unbounded re-grant" exploit framing was overstated. The *genuine* defect is narrower and exactly what was fixed: the override was never pinned to recorded history, so a single `consumed:false` authorization permanently widened the budget. The correction pins the window to `[n, n+k)` via `authorized_at_completed_cycles`; once recorded cycles pass `n+k` the verifier retires it ("human_override SPENT … grants 0 further cycles (non-renewing in state)"), forcing a fresh, separately-attributable authorization. Non-vacuity verified: old verifier on the fixture → `exit 0`; corrected → `exit 3`. P2-1 is discharged in substance; my framing was wrong.
- **codex "any per-tuple reset is illegitimate" — agreed too strong.** A converged phase boundary is legitimately a different review; `treadmill-multi-phase-converging.yaml` preserves it (`exit 0`). The fix discriminates (reset on convergence, not on rotation) rather than banning rotation outright. Correct.
- **Conceded-not-fixed residuals (no signed/anchored time; `review_rounds` no tamper-evidence; attribution unsigned).** Under the stated posture — **ADVISORY / provider-limited, NOT strict-P3; `strict_p3_claim:false`; certification HELD** — these are acceptable residuals with clear disclosure. They would be **blockers under a strict-P3 certifying gate**, which is exactly consistent with certification being HELD and the >=3-family quorum being structurally infeasible (gemini/AGY gated at 1.0.8 < 1.1.1). Track them as pre-certification gating items, not as findings against this lane. The treadmill's one working defeat (fake convergence, item 2) is the concrete instance of this same residual; it is bounded, not silent.

## 6. Non-vacuity + three-branch masking — claim verified, accurately characterized

- Both fixture drivers pass under the corrected verifier: `circuit-breaker-bound-fixture.sh` → `exit 0`; `dispatch-wave-fixture.sh` → `exit 0`; both wired into `scripts/verify-all.sh:2153-2164`.
- **Three-branch masking verified empirically** by neutering each receipt-binding sub-check (`not receipts_path`, `missing_caps`, `unbacked`) in isolation and together, then running `concurrent-proven.yaml` WITHOUT `--receipts`:
  - neuter **c1 only** → `exit 3` (c3 `unbacked` fires — masked by c3)
  - neuter **c2 only** → `exit 3` (c1 `no --receipts` fires — masked by c1)
  - neuter **c3 only** → `exit 3` (c1 fires — masked by c1)
  - neuter **all three** → `exit 0`, "CONCURRENT proven" (label-only returns)
- The author's characterization is accurate and honest: a single neutered sub-branch is DOS-covered by the others, so proving non-vacuity requires neutering all three (at which point label-only `exit 0` returns). This is defense-in-depth across distinct failure modes, not a silent-rot hazard: each sub-branch has its own with-receipts failure mode (c2 = missing `capture_id`; c3 = `capture_id` not in inventory) where it fires independently, so a regression in any one is detectable in isolation. No P-level finding.

## Discharge of my B.1 findings

- **P1-1 (label-only concurrency w/o `--receipts`)** — DISCHARGED. `concurrent` now requires `--receipts` + `capture_id` + receipt-backed; without `--receipts` → `exit 3`.
- **P1-2 / codex P2 (#246 parent-owned wave not delivered)** — OPEN, by design and honestly carried. Not discharged (no parent-owned dispatcher / pre-flight shipped), and the author agrees and states plainly #246 must not be closed on this lane. The residual requirement is recorded clearly; #246 cannot be mistakenly closed.
- **P2-1 (override renewable)** — DISCHARGED (window pinned to history). My "re-grants every run" exploit framing was overstated; conceded above.
- **P2-2 (override forgeable/unbounded)** — DISCHARGED (`applies_to` required, single mapping, grant ≤ `review_cycle_budget`). Residual = operator write-access to author a fresh override (the tamper-evidence class).
- **P2-3 (parent window outside receipt cross-check)** — DISCHARGED (parent window re-checked against receipt-derived child span; `parent-window-receipt-violation` → `exit 3`).
- **P2-4 (non-advancing / identical timestamps)** — DISCHARGED (zero-duration and byte-identical child windows refused; `nonadvancing-clock` → `exit 3`).
- **P2-5 (nonce override silent escape hatch)** — DISCHARGED (hard refusal `exit 64` without `--test-mode`).

## Residuals carried (not blockers under advisory posture)
- #246 parent-owned wave remains OPEN; must not be closed on this lane. Steps i–iv unimplemented; only step v exists.
- Tamper-evidence gap: `review_rounds` has no signature/hash chain; deleting rounds / fabricating convergence defeats the structural bounds. Pre-certification gating item; certification correctly HELD.
- #228 gate is opt-in via manifest flag; ungated default is printed (`CB-GATE=not-enforced`), not silent.
- Version probe precedes the gate (no spend); clean follow-up to hoist the gate above it.

## Verdict
Concur
