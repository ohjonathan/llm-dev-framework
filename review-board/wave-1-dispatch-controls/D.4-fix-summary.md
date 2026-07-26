---
id: wave-1-dispatch-controls-D.4-fix-summary
deliverable_id: wave-1-dispatch-controls
phase: D.4
role: fix-author
family: claude
status: completed
deliverable_manifest_path: manifests/wave-1-dispatch-controls.yaml
canonical_verdict_path: review-board/wave-1-dispatch-controls/route-readiness.yaml
fix_commits:
  - b1aa3675c12562b40a511469d96168f6ff5fa709   # D.4 pass 1 — closes the B.1 findings
  - 68b41d53e8e91059868f680b0f114a7d09befd11   # D.4 pass 2 — closes the D.2 P1
reviewed_at:
  b1: 31a5417dbfe1e81811597d9459a69a61a36d2ef1
  d2: 45acba36d68af1267bcca22f98dd38b2707d9484
  d5: 39b68a0c254c13d1ab3019f6ee30c418cea7a9e6
---

# D.4 Fix Summary — wave-1-dispatch-controls (#228, #246)

This lane ran TWO D.4 fix passes, because the board consumed all three of its
rounds and each of the first two returned `Request changes`:

| Fix pass | Closes findings from | Fix commit | Next round target |
|---|---|---|---|
| D.4 pass 1 | B.1 (codex peer + glm adversarial, 15 findings) | `b1aa367` | `45acba3` (D.2) |
| D.4 pass 2 | D.2 (codex adversarial, 1 P1) | `68b41d5` | `39b68a0` (D.5, terminal) |

Every finding filed by any seat in any round is reconciled below to exactly
one disposition: **FIXED**, **FIXED WITH STATED LIMIT**, **RETRACTED BY THE
FILER**, **RE-SCOPED AND LEFT OPEN**, or **ACKNOWLEDGED, NOT FIXED**. No
finding is silently dropped. The terminal round filed zero new findings.

`b1aa367`'s direct parent is `63b3ea3` (the B.1 target) and `68b41d5`'s direct
parent is `b1aa367`; all three remain unmodified ancestors of the lane head, so
each round's reviewed bytes are still reachable.

## 1. B.1 findings — codex / peer (5)

| ID | Severity | Finding | Disposition | Fix + evidence |
|---|---|---|---|---|
| codex-B1-P1-1a | P1 | The #228 budget is not on the provider dispatch path at all — `rg` found zero `verify-circuit-breaker` / `CB-STATE` / `circuit_breaker` references in `scripts/dispatch-family-review.sh` while the wrapper invoked the provider. | **FIXED** (by integration, not by retraction) | `dispatch-family-review.sh` now runs `verify-circuit-breaker.sh` in `--gate` mode BEFORE the provider attempt and exits 3 (`CB-GATE=blocked`) when the gated scope is exhausted. B.1's zero integration references became 23 at `45acba3` (counted independently by the D.2 glm seat). Proven by `examples/circuit-breaker-bound-fixture.sh`, where the fake CLI touches a marker file only on the dispatch path: exhausted history ⇒ exit 3, no marker; within-budget control ⇒ marker present; schema-invalid history ⇒ fail closed. |
| codex-B1-P1-1b | P1 | `phase` was part of the counter key, so one semantically identical blocker renamed through B.1/B.2/D.2/D.5/E.1 returned exit 0 "next dispatch permitted" five times. | **FIXED** | A deliverable-wide TREADMILL bound counts consecutive unresolved review cycles with phase/role/family removed from the key; a genuinely converged cycle resets it. `treadmill-phase-rotation.yaml` now exits 3 with `CB-STATE=exhausted scope=treadmill reason=treadmill-budget unresolved_cycles=5 phases_in_streak=['B.1','B.2','D.2','D.5','E.1']`; the discrimination control `treadmill-multi-phase-converging.yaml` still exits 0. Seat rotation at a fixed round is bounded by a companion treadmill attempt budget (`treadmill-seat-rotation.yaml` ⇒ 3; `treadmill-seat-fanout-ok.yaml` ⇒ 0). Both D.2 seats reproduced this. |
| codex-B1-P1-1c | P1 | The filer's accompanying framing that ANY per-tuple / per-phase reset is illegitimate. | **RETRACTED BY THE FILER** | At D.2 the same seat wrote: "A record declaring a fully converged cycle breaks the streak … That is correct discrimination for honest history and corrects my overly broad B.1 framing: not every tuple/phase reset is illegitimate." The glm alignment seat independently agreed the broader ban would false-flag legitimate converged phase boundaries. No code change; the retraction is recorded rather than quietly absorbed. |
| codex-B1-P1-2 | P1 | The human override is renewable, forgeable and effectively unbounded: free-form attribution, no cap (1,000,000 cycles accepted), consumption never persisted. | **FIXED WITH STATED LIMIT** | `applies_to` is now mandatory and single-tuple; the grant is capped at `review_cycle_budget` (so the 1,000,000-cycle grant is now a schema violation, exit 1); the grant window is pinned to recorded history via `authorized_at_completed_cycles` and self-retires (`override-window-spent.yaml` ⇒ exit 3, `human_override SPENT`). **Limit stated, not fixed:** attribution is still an unsigned free-form string and anyone with manifest write access can author a fresh override. There is no signing substrate in this repo. See §5 residual `unsigned-free-form-override-attribution`. |
| codex-B1-P1-3 | P1 | The concurrency "proof" trusts the same self-declared timestamps it is meant to verify; a ledger describing two actually-sequential seats with fabricated overlapping intervals exited 0 with `CONCURRENT proven`. | **FIXED WITH STATED LIMIT** | A `concurrent` claim now REQUIRES `--receipts`, requires every child to carry a non-empty `capture_id`, and requires each `capture_id` to be receipt-backed under the wave's batch id; the parent envelope is re-checked against receipt-DERIVED child timestamps. `false-concurrency.yaml` ⇒ exit 3. **Limit stated:** receipts are written by the same seat wrapper, so a coordinator that forges ledger AND receipts consistently still passes; no external time anchor exists. See §5 residual `no-signed-or-anchored-time-source`. |
| codex-B1-P2-1 | P2 | Auto batch IDs distinguish ordinary separate wrapper processes but do not themselves construct or authenticate a wave; genuine siblings share an id only if an external parent supplies one. | **RE-SCOPED AND LEFT OPEN** (folded into the #246 residual) | Accepted as accurate. The per-invocation nonce is a collision-prevention primitive, not a wave constructor. What is missing is the parent that allocates and binds the id — which is exactly the OPEN part of #246. Recorded in the `verify-dispatch-wave.sh` header as step iii of the unimplemented mechanism. |
| codex-B1-P2-2 | P2 | Item 6 is a real design failure under mandatory per-seat worktree isolation: adopter-root discovery stops at each worktree's `.git` and artifact/result paths are realpath-confined to that root, so a parent-owned operation is deliverable only in a shared worktree or via an unimplemented trusted coordinator. | **RE-SCOPED AND LEFT OPEN** — this is the #246 residual | Accepted in full and NOT worked around. The lane ships only the building blocks; the `verify-dispatch-wave.sh` header now states plainly what shipped, what did not (parent-owned dispatcher, cross-worktree ledger transport, any pre-flight before the first provider call), that the requirement stays OPEN, and that **#246 must not be closed on this lane**. Steps i–iv of the satisfying mechanism are labelled UNIMPLEMENTED; only step v exists. Both D.2 seats and both D.5 seats independently confirmed this cannot be misread as closed. |

## 2. B.1 findings — glm / adversarial (10)

| ID | Severity | Finding | Disposition | Fix + evidence |
|---|---|---|---|---|
| glm-B1-P1-1 | P1 | Without `--receipts` the #246 concurrency proof is a label-only claim at a different layer: overlap is read straight from the ledger YAML and `--receipts` is optional, so nothing forces the truthful posture. | **FIXED** | Same fix as codex-B1-P1-3: `concurrent` now hard-requires `--receipts` plus per-child `capture_id` plus receipt backing under the batch id. Without `--receipts` a `concurrent` ledger exits 3. The filer verified the discharge itself at D.2: "DISCHARGED." |
| glm-B1-P1-2 | P1 | The lane delivers concurrency-by-construction BUILDING BLOCKS only, not the mandated parent-owned wave; the auto `dispatch_batch_id` derivation runs at receipt-write time (after the provider call) and there is no pre-flight before the first provider call. | **RE-SCOPED AND LEFT OPEN** — merged with codex-B1-P2-2 into the single #246 residual | Accepted. The filer restated at D.2: "OPEN, by design and honestly carried. Not discharged (no parent-owned dispatcher / pre-flight shipped)." |
| glm-B1-P2-1 | P2 | The override is stateless across verifier runs, so "non-renewing" is operator bookkeeping, not a verifier guarantee; every run with `consumed: false` re-grants. | **FIXED**, and the filer's exploit framing **RETRACTED BY THE FILER** | Fixed by the history pin (`authorized_at_completed_cycles`), non-vacuity shown by restoring the pre-correction verifier (exit 0) against the corrected one (exit 3). At D.2 the filer restored `63b3ea3`'s verifier, ran `override-window-spent.yaml` twice, observed an identical stateless `+2` grant both times, and wrote: "My 'accumulates / unbounded re-grant' exploit framing was overstated… P2-1 is discharged in substance; my framing was wrong." The genuine defect was narrower — consumption was never pinned to recorded history — and that is what was fixed. |
| glm-B1-P2-2 | P2 | A single override BROADCASTS across every `(phase, role, family)` tuple in a manifest, so the runtime effect is N × grant rather than one extension. | **FIXED** | `applies_to` is now required and single-tuple, so the effective budget is raised for one tuple only. `override-missing-applies-to` ⇒ exit 1; `override-broadcast-blocked` ⇒ exit 3 (override scoped to B.1 only; D.2 still exhausted). |
| glm-B1-P2-3 | P2 | The parent window is self-declared in the ledger and outside the receipt cross-check; a ledger author can envelope any children, real or fabricated. | **FIXED FOR THE DIRECTION THAT MATTERS; LIMIT STATED** | The envelope is now re-checked against receipt-derived child timestamps (`parent-window-receipt-violation` ⇒ exit 3). **Limit stated:** a parent window WIDER than reality still passes, because no parent-side receipt exists to bind it. See §5 residual `parent-window-wider-than-reality`. |
| glm-B1-P2-4 | P2 | Non-advancing / identical timestamps produce false-positive concurrency; the brief's "non-advancing clock" state is mechanically conflated with genuine concurrency. | **FIXED** | For a `concurrent` claim, zero-duration windows and byte-identical child windows are refused as `wave-nonadvancing-clock` (`nonadvancing-clock.yaml`, `zero-duration-child.yaml` ⇒ exit 3). Documented remedy for a genuinely concurrent wave at 1-second resolution: sub-second timestamps, or declare `authorized-sequential`. |
| glm-B1-P2-5 | P2 | `LLM_DEV_WAVE_NONCE_OVERRIDE` is a silent production escape hatch that reproduces the exact collision #246 exists to prevent. | **FIXED** | Honored only under `--test-mode`; set without it the wrapper refuses with exit 64 and writes no receipt. Reproduced by both D.2 seats. |
| glm-B1-P3-1 | P3 | Vacuity sweep: the corpus as a whole is non-vacuous, but happy-path fixtures are vacuous w.r.t. their own guard (each is paired with a FIRE fixture). | **ACKNOWLEDGED, NO CODE CHANGE** | The filer's own conclusion was "the corpus AS A WHOLE is non-vacuous; no individual uncatchably-vacuous assertion was found." No fix was warranted. Recorded so the absence of a change is deliberate rather than overlooked. |
| glm-B1-P3-2 | P3 | Receipt reconciliation silently skips empty/missing `capture_id` (`if cap and …`) — an unpackaged escape hatch. | **NARROWED, NOT CLOSED IN GENERAL** | For `concurrent` waves every child must now carry a non-empty `capture_id` and be receipt-backed, so the skip is unreachable on the path that matters. It remains tolerated for legacy/advisory wave states. The D.2 codex seat additionally confirmed the dedicated missing-`capture_id` fixture is independently load-bearing: with that branch disabled, empty capture IDs are ignored by generic reconciliation and the wave exits 0. |
| glm-B1-P3-3 | P3 | `authorized-sequential` admits overlap and has no negative-overlap assertion, so it doubles as an escape from the harder concurrency proof. | **ACKNOWLEDGED, NOT FIXED** | Judged intentional (sequential with accidental overlap is still sequential) and left in place. Recorded in the packet's `acknowledged_not_fixed` list rather than closed. Neither D.2 nor D.5 escalated it. |
| glm-B1-Item-1 | (note, not P-rated) | The #228 bound is real and structural, but has no tamper-evidence: an operator who edits past rounds out of `review_rounds[]` reduces `len(entries)` and defeats it. | **ACKNOWLEDGED, NOT FIXED** — promoted to a named pre-certification blocker | Recorded as `no-tamper-evidence-over-review_rounds`. Both D.2 seats confirmed fabricated convergence (empty `preserved_blocker_ids`) is the ONE surviving defeat of the treadmill bound and that the verifier cannot distinguish it from genuine convergence. See §5. |

## 3. D.2 findings — codex / adversarial (1 P1 + 2 non-blocking items)

| ID | Severity | Finding | Disposition | Fix + evidence |
|---|---|---|---|---|
| codex-D2-P1 | P1 | A governing breaker manifest was OPTIONAL on review dispatches: omitting both `--manifest` and `--circuit-breaker-manifest` printed `CB-GATE=not-enforced` and continued into the provider attempt, so #228 remained opt-in in practice. Reproduced through **Lane B's own** `run_auto_dispatch` fixture, which passed `--phase B.1 --round 1` with no manifest flag, executed the fake provider, wrote receipts, and exited 0. | **FIXED, FAIL-CLOSED** | Any invocation declaring a non-empty `--phase` OR `--append-receipt` is now a REVIEW DISPATCH and must name a readable governing manifest; supplying neither is a usage error — exit 64, `CB-GATE=no-governing-manifest` — raised before CLI binary resolution, so before any local binary execution and before any provider call. A narrow `NON-REVIEW-DISPATCH` carve-out (neither flag) is labelled `CB-GATE=not-applicable` and is unreachable from a review dispatch via a two-step chain with no third door: `--append-receipt` requires `--phase`, and `--phase` requires a manifest. 13 fixture invocation sites were migrated off the bypass onto `examples/cb-gate-within-budget.yaml`, a LIVE within-budget history the gate evaluates on every run. Dual-marker must-fire proof in `examples/circuit-breaker-bound-fixture.sh` case 15 (neither probe nor provider marker, no receipt) with case 15b the byte-identical governed control. Non-vacuity: swapping in the pre-correction wrapper from `b1aa367` makes the corpus FAIL. Both D.5 seats probed five edge cases (non-enum phase, empty-string phase, nonexistent manifest, mode-000 unreadable manifest, `--append-receipt` without `--phase`) and found no spend escape. |
| codex-D2-item-probe-order | not a defect in the budget claim; "a separate local-side-effect hardening item" | The gate sat AFTER the wrapper's local `--version` / `--help` capability probe, so an untrusted binary executed locally before the gate. Both seats agreed this did not break the pre-*spend* property. | **FIXED NOW rather than deferred** | The gate moved from immediately-before `invoke_cli_attempt` to immediately-before CLI binary resolution, so it precedes EVERY local execution of the provider binary (the `--version` probe, the `claude --help` alias probe, the AGY help/version/auth-status probes, and the R-27 signature gate) as well as the round-trip. Proven by a SECOND fixture marker the fake CLI touches on `--version`/`--help`: absent on a blocked dispatch (case 14a), present on the within-budget control (case 14b). **Disclosed consequence:** the gate's role token is the caller's unvalidated `--lens`; a mismatched lens cannot reach spend because the intent cross-check refuses first, and the always-scoped deliverable-wide treadmill bound catches role/family rotation. Both D.5 seats verified the ordering and accepted the consequence. |
| codex-D2-item-246-sequencing | forward requirement for the OPEN #246, not a defect in shipped behavior | Sequencing ambiguity in the specified follow-up: step i digested a "declared batch id" while step iii had the parent assign it. Also asked that target commit / worktree identity / freshness be bound, not only the listed fields. | **SPECIFICATION CORRECTED; STILL UNIMPLEMENTED** | The `verify-dispatch-wave.sh` header now specifies an explicit TWO-PHASE binding — the seat digest carries NO batch id and binds deliverable/phase/round/role/family/prompt hash plus target-commit sha, worktree/adopter-root identity and the digest's own generation timestamp; the parent then allocates the shared batch id and each child attests it into its receipt. The D.5 glm seat confirmed the ambiguity is resolved and that steps i–iv remain labelled UNIMPLEMENTED requirements, not shipped behavior. |

### D.2 severity split and its resolution

The D.2 board **split on severity** over `codex-D2-P1`. The record is preserved
because the resolution is what produced the D.5 fix:

1. **glm rated the ungated gate P2** — an acceptable residual, reasoning that
   "the ungated posture is printed loudly, not silently assumed; the real
   dispatch path supplies `--manifest`."
2. **codex rated it P1** and demonstrated an **executable bypass through Lane
   B's own `run_auto_dispatch` fixture**.
3. **The Meta Orchestrator sided with codex and required the fix.** A bound a
   caller can silently decline is not a bound; the reproduction came from the
   lane's own fixture; and #228/#246 govern every later certification wave, so
   an opt-in control structurally weakens all of them.
4. **At D.5 glm conceded:** "my D.2 call was too lenient… P1 was the correct
   severity and the meta-orchestrator was right to require the fix."
5. **The corrected fail-closed gate then required `--circuit-breaker-manifest`
   for the D.5 dispatch itself.** The fix constrained the orchestrator
   dispatching it — the control's first governed subject was its own author's
   next dispatch.

## 4. D.2 findings — glm / alignment, and D.5 (terminal)

| Round / seat | Findings | Disposition |
|---|---|---|
| D.2 glm / alignment | none filed (verdict `Concur`) | Nothing to fix. The seat discharged six of its own seven B.1 findings, conceded that its P2-1 exploit framing was overstated, agreed codex's "any per-tuple reset is illegitimate" framing was too strong, and ran four defeat attempts against the treadmill bound (three halt; the survivor is the conceded fabricated-convergence case). |
| D.5 codex / verifier | none (`Approve`) | Zero new findings. Two **imprecisions in the author's own packet** were flagged and are corrected here rather than left standing: (a) the "non-enum phase" wording was slightly overstated — the earlier phase validator reports the invalid phase rather than the gate's reason, though there is no spend escape; (b) the literal "exactly five" case-15 assertion count is imprecise, because two further expected assertions fire outside that list, while the non-vacuity claim itself is sound. |
| D.5 glm / verifier | none (`Concur`) | Zero new findings. Independently counted the mutation as producing five failures across cases 15a **and 14a**, which is the precise form of the count codex called imprecise. |

## 5. Residuals carried forward — acknowledged, NOT fixed

Both D.2 seats and both D.5 seats accepted these ONLY as disclosed residuals
under this lane's advisory, provider-limited, non-strict-P3 posture, and both
terminal seats stated they are **BLOCKERS under a strict-P3 certifying gate**.

| id | Residual | Why it is not fixed here |
|---|---|---|
| `no-tamper-evidence-over-review_rounds` | `review_rounds` carries no signature and no hash chain. Deleting rounds, raising a declared budget, or fabricating a converged cycle defeats the #228 bound. | No signing substrate exists in this repo. The D.2 mandatory-manifest correction removes SILENT OMISSION, not manifest dishonesty. |
| `no-signed-or-anchored-time-source` | No externally anchored or signed timestamp exists; receipt cross-checking raises the cost of forging a wave's timing claim but cannot make it unforgeable. | Requires an external time anchor the repo does not have. |
| `unsigned-free-form-override-attribution` | `human_override.authorized_by` is an unsigned free-form string; the grant is single-tuple, capped and history-pinned, but anyone with manifest write access can author a fresh, differently-attributed override. | Same missing signing substrate. |
| `manifest-integrity-boundary` | Naming a manifest that records no history still clears the gate. | Ruled directly by both terminal seats. codex: "a recorded pre-certification blocker, not an approval of strict-P3" — the current fix "closes silent omission; it does not establish trustworthy history." glm: naming a history-less manifest is "a visible, attributable lie" (durable, auditable) as against the silent omission that was removed, and requiring the gate to prove the manifest carries THIS deliverable's history would need a deliverable-to-manifest binding this architecture lacks and would block legitimate first dispatches of a new phase or round. |
| `parent-window-wider-than-reality` | A parent window WIDER than reality still passes. | No parent-side receipt exists to bind it. |

## 6. Issue disposition produced by these fixes

- **#228 — closable after merge.** The pre-spend bound is now fail-closed and
  mandatory; both terminal seats probed for a bypass and found none. Closure
  itself is maintainer-deferred and follows merge.
- **#246 — REMAINS OPEN.** Parent-owned dispatch-wave construction remains
  unimplemented because the repo-boundary / per-seat-isolation constraint
  prevents this lane from truthfully satisfying it. Steps i–iv stay
  UNIMPLEMENTED; only step v exists. No artifact of this deliverable carries a
  GitHub closing keyword bound to issue 246, and none may.

## 7. Regression coverage (EH-15-A) — deliberately absent, and why

This summary carries **no** `## Regression Coverage (EH-15-A)` section. That is
a deliberate, disclosed omission, not an oversight:

- Every fix above is covered by a runnable fixture — `examples/circuit-breaker-bound-fixture.sh`
  (31 assertions) and `examples/dispatch-wave-fixture.sh` (22 assertions) —
  and both are registered in `scripts/verify-all.sh`'s general fixture surface,
  so they run on every `verify-all` invocation.
- Neither is registered in the `eh15a_regression_fixtures` array in
  `scripts/verify-all.sh`, which is the specific registry
  `scripts/verify-fix-summary-regressions.sh` consults. Adding them there would
  mean editing a script that is itself part of this lane's reviewed delta,
  AFTER the terminal round, with no review of that edit. That trade is refused.
- The non-code escape hatch (`no fixture — documented`) is unavailable, and
  would be dishonest here: the D.4 commits touch code.
- Consequence, stated rather than hidden: the no-argument, content-first scan
  that `scripts/verify-all.sh` performs SKIPS this summary (it has no EH-15-A
  section), and `scripts/verify-d6-gate.sh` requires an EH-15-A row only under
  `--strict-p3`, which this deliverable does not and cannot run. A future
  strict-P3 certifying wave for this deliverable must register the two fixture
  drivers in `eh15a_regression_fixtures` and add this section. That is recorded
  as part of the upgrade path in `docs/retros/wave-1-dispatch-controls-retro.md`.

## 8. Scope discipline

No forbidden path was touched in either fix pass. The cumulative delta
(`4e3330c` → `68b41d5`, 48 files) is confined to `scripts/verify-circuit-breaker.sh`,
`scripts/verify-dispatch-wave.sh`, `scripts/dispatch-family-review.sh`,
`scripts/verify-all.sh` (fixture registration only), the two fixture drivers
plus their fixture-data directories, `examples/cb-gate-within-budget.yaml`, the
six existing fixtures migrated onto the governing manifest, and
`manifests/wave-1-dispatch-controls-review-packet.yaml`. No run-state,
receipt-schema, trust-tier, route-attestation, certification or schema-version
change was made in any pass.

## 9. What this summary is not

It is not a certification. It is not a claim of strict-P3, of external-family
review completeness, or of provider diversity. Only two distinct non-author
families ever occupied seats; the gemini/AGY family was version-gated below the
1.1.1 certifying gate in every round. Certification is HELD and merge, release
and issue closure remain maintainer-deferred.
