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
| `manifest-integrity-boundary` | ~~Naming a manifest that records no history still clears the gate.~~ **SUPERSEDED 2026-07-26 — see §9 (P1-A).** The board treated this as a disclosure gap; the maintainer's falsification pass proved it was a live bypass, because an *unrelated but entirely truthful* manifest could authorize spend while the deliverable's own history was exhausted. | **Board reasoning, preserved verbatim (this row's acceptance was OVERRULED, not deleted):** ruled directly by both terminal seats. codex: "a recorded pre-certification blocker, not an approval of strict-P3" — the then-current fix "closes silent omission; it does not establish trustworthy history." glm: naming a history-less manifest is "a visible, attributable lie" (durable, auditable) as against the silent omission that was removed, and requiring the gate to prove the manifest carries THIS deliverable's history would need a deliverable-to-manifest binding this architecture lacks and would block legitimate first dispatches of a new phase or round. **Post-board finding:** both of the glm seat's objections were answerable. The deliverable-to-manifest binding it called architecturally absent is now built (manifest `id` ↔ intent `deliverable_id` ↔ receipt-inventory `deliverable_id`), and it does NOT block legitimate first dispatches — round 1 against an empty history is explicitly permitted, and history is only *required* for round ≥ 2 or where durable receipts already record attempts the manifest omits. What survives is the narrower `no-tamper-evidence-over-review_rounds` residual above. |
| `parent-window-wider-than-reality` | A parent window WIDER than reality still passes. | No parent-side receipt exists to bind it. |

## 6. Issue disposition produced by these fixes

- **#228 — closable after merge, on the §9 corrections rather than on the
  board's finding.** The board's own conclusion here did NOT hold: both terminal
  seats probed for a bypass and found none, and the maintainer's falsification
  pass then found one (§9, P1-A). The bound is closable now because that bypass
  is closed and proved closed by four must-fire fixtures; it was not closable at
  the board's terminal head. Closure itself is maintainer-deferred.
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

## 9. POST-BOARD CORRECTIONS — maintainer falsification pass, 2026-07-26

**These are NOT a Round 4.** The round ceiling of 3 is unchanged and
`round_4_run: false` still holds: no provider was dispatched, no seat was
occupied, no review round was opened. A **maintainer-run falsification review**
of PR #259 at head `6b9dceb` returned *Request changes* with two reproducible P1s
and two P2s, and the implementation orchestrator discharged them directly.
Certification remains **HELD**; strict-P3 is still not claimed; the
reviewer-overrule record is intact and the board's superseded reasoning is
preserved in §5 rather than rewritten.

Every finding was **reproduced before being fixed**, and every fix carries a
must-fire fixture that was proved non-vacuous by neutering the guard, watching
the fixture fail, and restoring it.

| # | Finding | Disposition |
|---|---|---|
| P1-A | **The circuit-breaker manifest was not identity-bound**, defeating #228. Any readable `--circuit-breaker-manifest` was accepted; its identity was never compared to the dispatch's `deliverable_id` and its `review_rounds` were never reconciled against durable history. Reproduced with this lane's own provider-free fake CLI: an EXHAUSTED real history for `cbgate` (independently exit 3 / `CB-STATE=exhausted`) while the dispatch NAMED the within-budget example manifest whose id is `currency-converter` — wrapper exit **0**, `CB-GATE=passed`, provider marker touched, `cbgate` receipt written. Strictly worse than the accepted manifest-dishonesty residual: no false manifest had to be authored, an unrelated TRUE one sufficed. | **FIXED.** `scripts/dispatch-family-review.sh` now runs a pre-spend, argument-and-file-derived binding above CLI binary resolution, refusing with wrapper exit 3 and a typed `CB-BIND=` token: **B1** the manifest must declare `id` (else `deliverable_id`) — an anonymous manifest cannot be shown to be this deliverable's evidence (`manifest-identity-absent`); **B2** that identity must equal the dispatched deliverable from the intent (`manifest-identity-mismatch`; a dispatch with no deliverable identity is refused as `dispatch-identity-unknown`); **B3** the `--append-receipt` inventory's top-level and per-receipt `deliverable_id` must agree (`receipt-inventory-identity-mismatch` / `receipt-identity-mismatch`); **B4** for every `(phase, role, family)` the receipts record, the manifest must declare at least as many covering rounds — UNDER-reporting refuses (`history-divergence`), over-reporting does not, because a manifest is cumulative while a per-seat inventory is legitimately a subset; **B5** round *N* ≥ 2 requires ≥ *N*−1 recorded rounds for the gated seat (`history-absent`), while round 1 against an empty history stays permitted so first dispatches are not blocked. Fixtures: `examples/circuit-breaker-bound-fixture.sh` cases 16a–16f. |
| P1-B | **Duplicate capture ids let one receipt certify two seats** — a laundering-class defect in #246's own verifier. Capture ids were reconciled by set membership and `by_cap[cap] = c` silently overwrote duplicates, so a ledger declaring two overlapping children (`peer/codex` + `adversarial/glm`) sharing ONE capture id, against an inventory holding ONE receipt, exited **0** with `CONCURRENT proven — 2 seats overlap` / `receipts reconciled (1 receipt(s))` / `OK (1/1 wave(s) truthful)`. | **FIXED.** `scripts/verify-dispatch-wave.sh` reconciliation is now an EXACT ONE-TO-ONE match over non-empty capture ids: unique on the ledger side (`wave-duplicate-child-capture`), unique on the receipt side (`wave-duplicate-receipt-capture`), equal cardinality (`wave-receipt-cardinality` — N seats require N receipts), and per matched pair batch id, **role**, **family**, `started_at` and `ended_at` must all agree (`wave-receipt-seat-mismatch`; role/family were carried in both artifacts and previously never compared). Receipts with an EMPTY capture id remain tolerated and excluded from matching — the pre-existing legacy allowance `parent-window-receipt-violation-receipts.yaml` depends on — because they cannot certify a seat precisely by being unmatchable. Fixtures: `duplicate-child-capture{,-receipts}.yaml`, `duplicate-receipt-capture.yaml`, `receipt-seat-mismatch.yaml`. |
| P2-A | **The governed review-budget report was absent.** On the pass path the verifier's output was captured into `$cb_gate_out` and DISCARDED; only `CB-GATE=passed` was printed, exposing no used/limit counters, no attempt count, no blocker count, no target SHA and no next action. #228's requested mandatory pre-dispatch budget reporting did not exist. | **FIXED.** `scripts/verify-circuit-breaker.sh` emits a machine-readable `CB-BUDGET` line in gate mode (cycles used/limit, attempts used/limit, unresolved blockers, deliverable-wide treadmill counters, recorded rounds, state, next action), reporting the TIGHTEST tuple that covers the gated seat so the report cannot flatter the caller. The wrapper surfaces it plus a `CB-REPORT` line naming deliverable, phase, role, family, round, **target SHA** (`intent.review_target_commit`, else checkout HEAD) and manifest, and echoes the verifier's full successful output instead of discarding it. The report is MANDATORY: absent a `CB-BUDGET` line the wrapper refuses with `CB-BUDGET=unavailable` rather than dispatching unreported. Fixture: case 16f. |
| P2-B | **D.6 branch hygiene was vacuous.** Row 30 recorded a bare `git diff --check`, which passes trivially on any clean checkout and had never inspected a committed byte. The maintainer verified the ranged form `git diff --check 4e3330c..HEAD` exits **2** on trailing whitespace in `review-board/wave-1-dispatch-controls/reviewed-input-*.diff`. | **FIXED.** Row 30 now runs the committed base-to-head range *and* the working tree. The archival captures are handled honestly: their bytes are hash-bound as `input_artifact_sha256` (row 18) and were **NOT rewritten**; instead a narrow recursive `review-board/**/*.diff -whitespace` exemption was added to `.gitattributes`, extending the identical precedent already there for `.raw/` transcripts and `.prompts/`. Non-vacuity re-verified after the exemption: deliberate trailing whitespace in `scripts/verify-dispatch-wave.sh` still exits 2, and `git check-attr whitespace` reports `unset` only for `.diff` captures while `scripts/` and `README.md` stay `unspecified`. |
| — | **Dangling artifact reference** (maintainer-disclosed as their own defect): four artifacts cite `docs/v2/handoffs/2026-07-25_per-seat-worktree-isolation-protocol.md`, which existed only as an untracked control-plane file. | **FIXED** by committing a byte-identical copy into this lane (sha256 `f2468aa8…3eaef`), so no artifact cites a path absent at HEAD. The referencing artifacts' bytes were not edited. |

### Collateral change the P1-A binding forced, and why it is the point

`examples/cb-gate-within-budget.yaml` was shared verbatim by **ten** fixtures
spanning ten different deliverable ids — which is precisely the "any readable
file will do" shape the binding forbids. Each caller now names a governing
manifest for its OWN deliverable under `examples/cb-gate-manifests/`, and two
review-dispatch fixtures (`i94-route-fixture.sh` [P14], `dispatch-timeout-fixture.sh`
Case G) turned out to declare no `deliverable_id` at all. That nothing had ever
noticed or cared which deliverable a governing manifest was about is the
clearest available statement of what P1-A was.

Stronger still: on its **first run**, the new `history-divergence` check found a
genuine under-reporting case in this repo's own corpus.
`model-routing-strict-p3-attestation-fixture.py` carries a real pre-existing
receipt inventory recording a complete 3-round / 9-seat board, and the
single-B.1-round governing manifest was refused — "declares 0 review round(s)
covering `D.2[adversarial/gemini]` but the append-only receipt history records 1
executed attempt". The manifest was made truthful (three converged rounds)
rather than the guard relaxed; see the header of
`examples/cb-gate-manifests/lifecycle-strict-happy-fixture.yaml`. A guard that
finds a real defect the moment it is switched on is not a theoretical guard.

### Two defects in the first cut of these corrections, disclosed

Both were found by the existing corpus and fixed before this record was written:

1. **P2-A demanded a budget report where none is owed.** The first cut required a
   `CB-BUDGET` line on every manifest-bearing dispatch. But the verifier only
   emits one in GATE mode, which requires `--phase`, so
   `examples/r27-version-signature-fixture.py` — whose `--manifest` dispatches are
   NON-REVIEW and exist only to supply a `cli_capability_matrix` — was refused
   with a spurious `CB-BUDGET=unavailable`. Both the binding and the report are
   now scoped to REVIEW dispatches, exactly matching how the pre-existing
   mandatory-manifest rule is already scoped. That scoping also makes the
   "mandatory" claim sound rather than merely asserted: a review dispatch always
   declares `--phase` (because `--append-receipt` requires it), so gate mode
   always ran and a missing `CB-BUDGET` line really is a gate defect. A
   non-review dispatch naming a manifest now reports `CB-BIND=not-applicable`,
   and the pre-existing "any exhaustion blocks" evaluation still applies to it
   unchanged.
2. **A caller class was missed in the initial survey.** The sweep looked only for
   `--circuit-breaker-manifest` and concluded no caller used `--manifest`; r27
   does, and `--manifest` is a documented fallback into the same gate. Recorded
   because the same omission would recur: the governing manifest has **two**
   entry points, and any future work on this gate must sweep for both.

## 9b. ROUND-2 POST-BOARD CORRECTIONS — maintainer falsification RE-REVIEW, 2026-07-26

**Also NOT a Round 4.** The maintainer re-ran the falsification review of PR #259
against head `d1cc7bd` — the head that carried §9 — and returned **Request
changes / do not merge** with **three P1s still open**, each reproduced with this
repo's own provider-free fake CLI. No provider was dispatched, no seat was
occupied, no review round was opened; the ceiling of 3 and `round_4_run: false`
are unchanged. `Closes #228` had been withdrawn again and is restorable only on
this evidence. Certification remains **HELD**, strict-P3 is still not claimed, the
`reviewer_overrule_record` and `board_outcome: HELD` are intact, and **#246 stays
open with no closing keyword anywhere in this deliverable.**

What §9 got wrong is worth stating plainly rather than softening: the P1-A fix
bound the *identity* of the governing manifest but left the *history it reads* to
a caller-chosen output path, and it counted only evidence that a SUCCESSFUL
dispatch writes. Both gaps were reproduced, not argued.

| # | Finding | Disposition |
|---|---|---|
| R2-P1-A | **The budget could be reset by PARTITIONING receipt history.** `dispatch-family-review.sh:1896-1954` reconciled only the inventory named by the current `--append-receipt`, and the history-less guard at `:1956-1971` ran only for a declared round ≥ 2. Reproduced: the SAME deliverable, SAME B.1/peer/claude seat, dispatched **three times with `--round 1`**, naming a **fresh nonexistent receipt inventory each time**, with **no manifest edit** — all three exited 0 with `CB-BIND=bound` / `CB-GATE=passed`, executed the provider stub and wrote a receipt, while the result inventory accumulated all three. The caller made every repeat look like the first by choosing which durable history the gate sees. | **FIXED.** Durable history is now the deduplicated union (keyed on capture id, falling back to run id) of FOUR sources: the **manifest-declared canonical inventory** (`lifecycle_receipt_inventory_path`; declared-but-unresolvable fails closed as `canonical-inventory-missing`), a **DERIVED CANONICAL SPEND LEDGER**, the caller-named `--append-receipt` inventory, and the caller-named `--result-file` attempt ledger. The spend ledger is the anchor that cannot be partitioned: its path is computed as *(directory of the dispatch intent)/(bound deliverable id)-cb-spend-ledger.yaml* — no flag names it, and the deliverable id is the one B1/B2 already proved the manifest and the intent agree on, so relocating it means relocating the whole dispatch bundle. **⚠ THIS CLAIM IS FALSE and is SUPERSEDED by §9c / R3-P1-1: relocating the bundle is one `cp`, it leaves the original in place, and the copy is still a valid intent. The anchor is now `<repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml`, a function of the adopter root and the bound deliverable id only. Preserved here unedited because the record of what round 2 asserted is itself evidence.** **B6 ROUND FLOOR:** a declared round must strictly EXCEED the COMPLETED rounds that canonical history records for the seat, else the gate refuses with `CB-BIND=round-misdeclared` at exit 3 before any local or provider execution. Completed rounds come from spend-ledger rows stamped `outcome: completed`, receipts, and result rows with `status=completed` + `exit_code=0`; a failed attempt is an attempt only, so a transient failure may still be retried at the same round under the attempt budget. Fixture: case **17** — the maintainer's exact three-dispatch replay, plus a fourth run that partitions the RESULT ledger as well and is refused too. |
| R2-P1-B | **Failed provider attempts never consumed the attempt budget.** Three same-seat malformed-artifact dispatches each passed the pre-spend gate, each reported `attempts_used=0` and each ran the provider; each wrapper invocation then failed and wrote **no receipt**, so the next again saw no attempt. #228 explicitly requires failed, aborted and no-verdict attempts to reach a machine-actionable boundary, and a success-only receipt inventory cannot enforce an attempt budget. | **FIXED.** The wrapper writes an **append-only PRE-SPEND attempt claim** to the canonical spend ledger on the last line before the first `invoke_cli_attempt`, so the attempt exists whether it then succeeds, fails, aborts, times out or kills the wrapper; a row with no completion is still a consumed attempt (the fail-closed direction). Failing to record the claim REFUSES the dispatch rather than spending unaccounted. `verify-circuit-breaker.sh` gains `--durable-attempts <n>` (gate mode only), folded in as a **floor** on the attempt count — never a substitute for the manifest's own accounting, so omitting it leaves every pre-existing path byte-identical — evaluated both per covering tuple and independently of the tuple loop, because a covering tuple that CONVERGED `continue`s before the exhaustion decision and a converged review cycle is not a licence for unbounded provider attempts. Exhaustion reports `CB-STATE=exhausted scope=durable-attempts reason=attempt-budget source=canonical-durable-history` and `CB-BUDGET` now carries `durable_attempts=`. Fixture: case **18** — `attempt_budget: 2`, attempts 1–2 reach the provider and write no receipt, attempt 3 refuses at exit 3 with BOTH markers absent; the control repeats the corpus at `attempt_budget: 4`, where the third attempt still dispatches. |
| R2-P1-C | **"Exact" receipt reconciliation treated a MISSING seat/timing field as agreement.** `verify-dispatch-wave.sh:631-661` compared `role`/`family`/`started_at`/`ended_at` only when BOTH sides were present. A proven-concurrent ledger with three distinct captures and one matched receipt reduced to its batch and capture ids — `role`, `family`, `started_at`, `ended_at` all omitted — matched one-to-one, satisfied cardinality, disagreed with nothing, and exited **0** with `CONCURRENT proven`, `receipts reconciled` and `OK`. A capture-id stub was certifying a seat AND its overlap window. | **FIXED.** Every MATCHED receipt must now carry all four fields as **non-empty** and, for the timestamps, **parseable**; each field is checked individually (`wave-receipt-field-absent`, `wave-receipt-field-unparseable`) and only then are they compared — unconditionally. The legacy tolerance for receipts with an EMPTY capture id is unchanged: they are excluded from matching and cannot certify any seat precisely by being unmatchable. Fixtures: `receipt-field-absent-{role,family,started-at,ended-at}.yaml` drop the fields **one at a time** so a partial regression restoring three of four is still caught, `receipt-field-absent-all.yaml` is the maintainer's four-field stub, and `receipt-field-unparseable-started-at.yaml` covers present-but-unusable. The laundered `receipts reconciled` / `truthful` lines are asserted GONE. |
| — | **Manifest self-consistency, surfaced by the same pass.** `manifests/wave-1-dispatch-controls.yaml` declared no `review_rounds` while its own `lifecycle_receipt_inventory_path` holds six receipts. Latent before; **load-bearing after R2-P1-A**, because the binding now reconciles the manifest-declared canonical inventory — all six seats were confirmed to trip `history-divergence` had this manifest ever governed a dispatch. | **FIXED TRUTHFULLY, not by relaxing the guard.** Three phase-only entries record the rounds the board actually ran: B.1 r1 carrying the seven P1s it left open, D.2 r2 carrying `codex-D2-P1`, D.5 r3 CONVERGED with zero findings. Phase-only is the correct shape — a 2-seat round is one review cycle, not two, and a phase-only entry covers every `(role, family)` in that phase. The breaker reads 1/3 cycles per tuple, D.5 `CONVERGED`, `treadmill clear`; the under-report simulation now reports no violations. |

### Non-vacuity of the round-2 guards

Each guard was neutered, the corresponding fixture case was confirmed to FAIL,
and the guard was restored. Assertions are on the refusal **token**, not merely
on a nonzero exit, because this lane already learned that cooperating branches
mask one another and a wrong-reason refusal would otherwise read as success.

* **R2-P1-A** round floor disabled → case 17 runs 2 and 3 return to exit 0, the
  provider marker APPEARS and receipts are written for the reset rounds; **10
  assertions fail**. Restored → 0 failures.
* **R2-P1-B** durable-attempt bound disabled in BOTH branches → the third failed
  attempt reaches the provider; **3 assertions fail**. Restored → 0 failures.
* **R2-P1-C** completeness requirement removed and the two both-present guards
  restored → all six field fixtures return to exit 0 and the stub wave is again
  reported `receipts reconciled`, i.e. the exact pre-correction behaviour; **7
  assertions fail**. Restored → 0 failures.
* **PARTIAL-REGRESSION proof for R2-P1-C**: dropping ONLY `role` from the
  completeness tuple fails **exactly one** case
  (`receipt-field-absent-role-fires`, on the missing diagnostic). That is why the
  four fields are tested individually and not only together.

### Residual left standing after round 2, stated not overclaimed

An operator with write access can still DELETE the canonical spend ledger and the
committed inventory from the working tree. That is evidence destruction inside a
git-tracked tree — visible and attributable — rather than the silent, edit-free
path-choice the maintainer reproduced, and the governing manifest's own
`review_rounds` (which B4 still reconciles in the under-report direction) survive
it. Separately, if the wrapper is killed between the provider returning and the
outcome stamp, the spend-ledger row keeps its pre-spend shape and counts as an
ATTEMPT but not as a completed round; nothing is laundered in that window because
no receipt was written either, but the round floor is permissive rather than
fail-closed there. `review_rounds` remain unsigned; HMAC / attestation is still
the CI hardening path. None of these is claimed as fixed.

## 9c. ROUND-3 POST-BOARD CORRECTIONS — maintainer instruction, 2026-07-26

**NOT a Round 4.** The maintainer reviewed head `58fb0a2` — the head that carried
§9b — and gave explicit, prescriptive instructions: **do not merge**, two P1
defects remain. No provider was dispatched, no seat was occupied and no review
round was opened for this correction; the ceiling of 3 and `round_4_run: false`
are unchanged. Certification remains **HELD**, strict-P3 is still not claimed,
`strict_p3_core` is untouched, the `reviewer_overrule_record` and
`board_outcome: HELD` are intact, and **#246 remains referenced with no closing
keyword anywhere in this deliverable or in any commit message.**

What §9b got wrong is worth stating plainly rather than softening. §9b's R2-P1-A
row (above) claims the spend-ledger anchor "cannot be partitioned" because
"relocating it means relocating the whole dispatch bundle." **That claim is
FALSE and is superseded by R3-P1-1 below.** Relocating the bundle was never a
barrier: it is one `cp`, it leaves the original bundle in place, and the copy is
still a valid intent. §9b also treated a lock taken at write time as making the
budget safe under concurrency; it did not, because the decision had already been
made. Both defects are reproduced below, not argued.

### STEP 0 — the lane was first brought onto the new main

`origin/main` advanced to `a34be9e` when Lane A (PR #258, wave-1-route-reliability)
merged. Lane B was updated by **`git merge origin/main`**, never a rebase, so all
seven prior lane SHAs (`63b3ea3`, `b1aa367`, `68b41d5`, `bc3cc07`, `6b9dceb`,
`d1cc7bd`, `58fb0a2`) remain ancestors and every round's reviewed bytes stay
reachable. One conflict, in `.gitattributes`: both lanes had independently added a
whitespace exemption for the archival `reviewed-input-*.diff` captures (Lane A's
P2-A, Lane B's P2-B). **Resolved by preserving BOTH sides.** The two lanes had
written the SAME four pattern lines and differed only in the rationale comment, so
the union of required patterns is exactly `review-board/*.diff` and
`review-board/**/*.diff` with `-whitespace` + `text=auto`; both rationale blocks
are kept verbatim and labelled by lane, because each names the receipt field and
board row that make its own lane's captures load-bearing. Verified afterwards that
both lanes' exemptions are still effective (`git check-attr whitespace` reports
`unset` for Lane A's two and Lane B's three capture files) and that the ranged
hygiene check `git diff --check origin/main..HEAD` exits **0**.

| # | Finding | Disposition |
|---|---|---|
| R3-P1-1 | **The canonical ledger identity was not canonical.** The anchor was `<dirname(--intent-file)>/<deliverable_id>-cb-spend-ledger.yaml` — derived from the **caller-selected intent directory**. Counterexample: `cp` the IDENTICAL, still-valid intent into another in-repository directory and dispatch the same deliverable, seat and round through the copy. Nothing is edited and nothing is forged; B1/B2 still pass, because they compare the manifest `id` against `intent.deliverable_id` and neither mentions a path. `dirname()` now yields a different directory, so a SECOND ledger is created, `durable_attempts` reads 0 and the budget is reset — with the original bundle left untouched so the tree looks clean. | **FIXED.** The location is now a function of the **adopter root** and the **bound deliverable id** and of nothing else: `<repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml`, computed by `scripts/_lib/cb_spend_ledger.py:canonical_ledger_path(repo_root, deliverable_id)` — a signature with **no parameter through which an evidence path can reach it**, so `--intent-file`, `--result-file` and `--append-receipt` cannot influence it. `.llm-dev/` is the repository's existing repo-controlled state root (the PRIMARY adopter marker, already home to `capability-runs/` and `goal-cards/`), so an existing root is reused rather than invented, and the ledger is a SIBLING of any `.llm-dev/framework/` checkout rather than inside it — the adopter-root boundary rule holds in adopter mode as well as self-test. **Containment + symlink safety:** the F26 rule is applied, rejecting a symlink at ANY existing component from `repo_root` down to the leaf (a leaf-only or realpath-only check would accept `.llm-dev -> /elsewhere`), then realpath containment under `realpath(repo_root)` is re-checked; the deliverable id is validated as one safe path token so `../../etc/passwd` is refused rather than traversed; all reads and writes use `O_NOFOLLOW`. **Identity verified before trust:** `load_verified()` now REQUIRES `deliverable_id` to be present and equal — §9b checked it only `if sl_did`, so an id-LESS ledger was believed wholesale, absence reading as agreement, the same failure mode as R2-P1-C in a different file — REQUIRES the document's self-recorded `canonical_path` to equal the location it was read from (a ledger copied or moved into place is refused, `ledger-relocated`), and requires every row that declares a deliverable to declare THIS one. **No manifest-declared location is accepted:** `manifest/deliverable-manifest.schema.yaml` declares no such field (it has no `circuit_breaker` property at all), so there is nothing to make required or schema-validate and the instruction's derivation fallback applies — which is also the safer branch, since a manifest-writable path field would re-introduce a caller-editable input to the identity this correction exists to make caller-independent. Fixture: case **19**. |
| R3-P1-2 | **Gate evaluation and claim creation were not atomic.** The order was: read ledger → compute durable history → run the budget gate → *~2300 lines of unrelated wrapper work* → acquire lock → append claim. The lock guarded the WRITE but not the DECISION, so two callers could both pass the gate before either took it. With `attempt_budget: 1`, two concurrent same-seat round-1 dispatches both cleared the gate and both reached the provider. A lock acquired after the check it is meant to guard is not a lock. | **FIXED — one transaction, in the instructed order.** (1) The canonical ledger lock is acquired **inside the identity binding, before any authoritative history is read**; the owner pid recorded is the WRAPPER's `$$`, not the python child's, because the lock must outlive the process that takes it (a child's pid would be reaped as stale the instant it exited — the same defect in a smaller window). (2) The ledger and all authoritative history are re-read **under the lock**. (3) Completed rounds and durable attempts are recomputed. (4) The round floor and the attempt budget are evaluated, the latter still by `verify-circuit-breaker.sh --durable-attempts`, invoked **while the lock is held**. (5) If exhausted, an EXIT trap releases the lock and the wrapper exits 3 **before the provider round-trip AND before the local `--version`/`--help` capability probe**. (6) If permitted, the pre-spend claim is appended and **durably written** (`O_EXCL|O_NOFOLLOW` tmp, `fsync`, `os.replace`, directory `fsync`) still holding the lock. (7) The lock is released. (8) Only then is the provider executed. **Outcome finalization also locks:** `finalize_outcome()` takes the same lock, re-reads the latest document under it, updates ONLY the matching `capture_id` row and atomically replaces the file — §9b's finalizer did none of that, so two concurrent finalizers each wrote back their own view of the base document and the second silently DISCARDED the first's outcome stamp, a permissive loss because an `outcome: completed` row is what stops a seat re-declaring a completed round. Fixtures: cases **20** and **21**. |
| — | **DISCLOSED CONSEQUENCE of closing the transaction above the probe.** The instruction requires the transaction to close before the provider is executed *or probed*, and the D.2 correction had already hoisted the gate above CLI binary resolution. So the pre-spend claim is now written before the local capability probe and before every later usage check — which means an attempt that subsequently dies on, say, a `--result-file` naming refusal (exit 64) still CONSUMES attempt budget. | **ACCEPTED as the fail-closed direction, not hidden.** It is the same accounting rule §9b already adopted for failed/aborted/no-verdict attempts: a claimed attempt with no matching outcome is spent budget. The alternative — claim later, after the probe — is precisely the non-atomic ordering R3-P1-2 removes. Documented at the claim site in `scripts/dispatch-family-review.sh` and observed directly in fixture case 19d, where the claim is recorded and the dispatch then exits 64. |
| — | **SELF-TEST FIXTURE IDEMPOTENCE, surfaced by R3-P1-1.** Three fixtures dispatch a SYNTHETIC deliverable against the real adopter root without `--adopter-root`: `v1_10_0-agy-substrate-fixture.py`, `model-routing-strict-p3-attestation-fixture.py`, `model-routing-opencode-fixture.py`. Under the old anchor each of their cases got its own ledger *for free*, because the ledger followed the per-case intent directory — that accidental isolation **was** the partitioning defect. With a repository-anchored ledger their spend accrues across cases and across runs, and their second run was refused on the round floor. Every other wrapper-driving fixture already passes `--adopter-root` into its own temporary tree and needed nothing. | **FIXED in the harness, not by weakening the gate.** `examples/_fixture_lib.reset_fixture_cb_ledger(bundle, deliverable_id)` removes a fixture's own canonical ledger; the agy fixture calls it before EVERY wrapper invocation (each of its cases is an independent scenario), the other two once per run, and all three clear it again on exit so no untracked ledger dirties the working tree. This is the same visible `rm` on a working-tree file that the standing #228 disclosure already names as the residual, performed by the harness on its own scratch deliverable — **not** a gate bypass: nothing in `dispatch-family-review.sh` or `cb_spend_ledger.py` reads any flag or environment variable that can relocate, clear or opt out of the ledger. The directory is deliberately **NOT** `.gitignore`d, because a real deliverable's ledger is committable durable evidence that must survive a fresh clone — gitignoring it would reset every budget on clone, which is the defect again. Verified by running all three fixtures TWICE in a row: `0/0`, `0/0`, `0/0`. |

### Non-vacuity of the round-3 guards

Each guard was neutered, the fixture case was confirmed to FAIL, the guard was
restored, and restoration was verified by **sha256 byte-identity** against the
pre-neuter file (`cb_spend_ledger.py` `d955608e…`,
`dispatch-family-review.sh` `00373f8c…`, `circuit-breaker-bound-fixture.sh`
`c0c15ddd…`). As in round 2, assertions are on tokens and on observable
side-effects, never merely on a nonzero exit.

* **R3-P1-1** — anchor reverted to a function of the intent directory. Case
  **19b** returns to **exit 0**: the relocated copy DISPATCHED, the provider
  marker appeared, the local-probe marker appeared, a receipt was written, and a
  SECOND ledger was created next to the relocated intent. 8 assertions fail
  (cases 20/21 also fail incidentally, since they assert on the canonical path).
  Restored → 0 failures.
* **R3-P1-2, transaction** — the `acquire` in the binding removed so the decision
  is unprotected. Race iterations 1 and 3 record **TWO pre-spend claims and TWO
  provider markers against `attempt_budget: 1`, with both invocations exiting 0**;
  iteration 2 happened to serialize. That single lucky serialization is exactly
  why the case runs the barrier-synchronized race **three times** — one iteration
  could pass by accident, three cannot. Restored → 0 failures.
* **R3-P1-2, finalization** — the lock removed from `finalize_outcome`. Case
  **21d** reports `alpha_outcome=None beta_outcome=completed`: one stamp was
  discarded by the concurrent write, and the unlocked finalizers additionally
  collided on the tmp file (`FileExistsError`). 4 assertions fail. Restored → 0
  failures.

### Residual left standing after round 3, stated not overclaimed

Unchanged from §9b, and now with the ledger in a fixed repository location it is
easier to name precisely: an operator with write access can still DELETE
`<repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml`. That is evidence
destruction inside a tracked tree — visible, attributable, and detectable by a
committed-inventory diff — rather than the silent, edit-free path-choice this
correction removes. The kill-window residual on the outcome stamp is unchanged
(the row keeps its pre-spend shape, counts as an ATTEMPT and not as a completed
round; nothing is laundered because no receipt was written either, but the round
floor is permissive in that window). The lock's stale-owner reaper trusts
`os.kill(pid, 0)`, so a recycled pid could make a dead owner look alive; the
effect is a fail-closed 20-second timeout, never a permitted double-spend.
`review_rounds` remain unsigned; HMAC / attestation is still the CI hardening
path. None of these is claimed as fixed.

## 9d. ROUND-4 POST-BOARD CORRECTIONS — maintainer instruction, 2026-07-26

**NOT a Round 4 review round.** The maintainer reviewed head `cedf47a` — the head
that carried §9c — and returned *Request changes* with three defects and explicit,
prescriptive instructions. **No provider was dispatched, no seat was occupied and
no review round was opened for this correction**; the ceiling of 3 and
`round_4_run: false` are unchanged. Certification remains **HELD**, strict-P3 is
still not claimed, `strict_p3_core` is untouched, the `reviewer_overrule_record`
and `board_outcome: HELD` are intact, and **#246 remains referenced with no
closing keyword anywhere in this deliverable or in any commit message.**

### What §9c got wrong, stated plainly

**§9c's own submitted fixtures falsified §9c's lock.** That is the finding to lead
with, because it is worse than a defect a reviewer had to construct: the evidence
was already in the box. The maintainer forced the stale-replacement interleaving
and **both contenders returned successfully from `acquire()`**, after which
contender 1 unlinked contender 2's live lock. The consequences reproduced in this
lane's own suites: the focused circuit-breaker fixture at **exit 1** with four
concurrency/finalization failures; the full `verify-all` at **exit 1**; cases
**20/2 and 20/3 entering `write_durable` concurrently** and colliding on `.tmp`;
and one focused run **losing a finalization outcome**. §9c's D.6 row 41 claimed
the transaction was safe under concurrency. It was not. A lock built on a pathname
plus a PID token cannot be made safe by a better staleness heuristic, so it has
been **replaced with a different primitive** rather than patched.

**§9c also chose the wrong side of a trade it did disclose.** The row above marked
"DISCLOSED CONSEQUENCE of closing the transaction above the probe" accepted that a
refusal which never reached a provider would consume attempt budget, on the
grounds that this was the fail-closed direction. Fail-closed is the right instinct
for an attempt that reached a provider; charging budget for a refusal that reached
*nothing* is a **denial-of-budget surface** — three malformed invocations could
exhaust a budget of three without a single provider round-trip. That row is
**superseded by R4-P1-3 below.**

### STEP 0 — the lane was brought onto the new main again

`origin/main` advanced to `35c2320` when PR #262 merged (it fixes the `killpg`
EPERM crash and makes the dispatch-timeout survivor sentinel provable). Lane B was
updated by **`git merge origin/main`**, never a rebase, so all ten prior lane SHAs
(`63b3ea3`, `b1aa367`, `68b41d5`, `bc3cc07`, `6b9dceb`, `d1cc7bd`, `58fb0a2`,
`f81931c`, `cedf47a`, `a34be9e`) remain ancestors and every round's reviewed bytes
stay reachable. The merge was clean; two files auto-merged
(`examples/dispatch-timeout-fixture.sh`, `scripts/_lib/process_timeout.py`).

| # | Finding | Disposition |
|---|---|---|
| R4-P1-1 | **The PID-file lock could admit two owners — and this lane's own fixtures proved it.** Three unsafe transitions, all inherent to a pathname-plus-token design: **(a)** a newly created lock exists **EMPTY** before its PID is written, and the reaper treated an empty owner as unattributable → stale → `unlink`, so a contender deleted a lock that had just been legitimately taken; **(b)** the reaper **read** an owner PID and later **unlinked** the pathname — two syscalls, between which the original owner can release and a third caller acquire, so the unlink destroyed a *different, live* lock; **(c)** `release()` unlinked the pathname unconditionally, so a late or replayed release from a former owner deleted its successor's lock. | **FIXED by replacing the primitive, not the heuristic.** The lock is now a **kernel-backed `fcntl.flock(LOCK_EX)`** on an open descriptor. **Ownership cannot be stolen because the protocol contains no pathname operation at all** — nothing unlinks the rendezvous file on any path: not acquisition, not stale recovery (which no longer exists), not release. (a), (b) and (c) are not mitigated, they are **unreachable**. **Staleness needs no PID heuristic:** a flock is owned by an OPEN FILE DESCRIPTION and the kernel releases it when the last descriptor on that description closes — on exit, on crash, on SIGKILL — so a dead owner cannot wedge the deliverable and a live owner can never be reaped. The PID still written into the lock file is **diagnostics only; nothing reads it to decide anything.** **How the lock outlives a python child:** the transaction spans bash, so **bash is the long-lived supervisor** — `exec 9>>"$lockfile"` holds the descriptor across read → decision → `verify-circuit-breaker.sh` → durable claim, and the short-lived python child inherits fd 9 and flocks it; because the flock attaches to the shared open file description, it survives the child exiting and is released by `exec 9>&-`. **There is consequently no lockfile to clean up and no EXIT trap** — which also removes the round-3 trap that would otherwise have clobbered the pre-existing `opencode_runtime_cleanup` EXIT trap now that the transaction sits lower in the script. **Unforgeable identity is still checked:** `fstat(fd)` must match `lstat(lock_path)` on `st_dev`/`st_ino`, so a descriptor that does not refer to the file currently at the canonical pathname is refused (`ledger-lock-identity`) rather than trusted; the binding re-runs that check against the rendezvous derived from the **verified** deliverable id. The lock is deliberately **repo-wide** (`<enforcement root>/.enforcement.lock`) rather than per-deliverable, because bash must open the descriptor *before* the id has been verified and a per-deliverable lock would let a caller-supplied intent choose the rendezvous; the disclosed cost is that two dispatches for different deliverables serialize through their gate transactions, a critical section that closes before any provider executes. `write_durable` additionally uses a **per-writer tmp name**, so a future bug degrades to two independent atomic writes instead of the `O_EXCL` collision the maintainer observed. Fixture: case **22**, three deterministic barriers. |
| R4-P1-2 | **"Canonical" history fragmented across worktrees.** Two protocol-compliant **detached worktrees at the exact same SHA**, same deliverable id, one claim written in worktree A: **A reported one attempt, B reported zero**, because §9c anchored the only ledger at `<adopter root>/.llm-dev/circuit-breaker/<id>.yaml` and the mandatory per-seat isolation protocol guarantees **every worktree is its own adopter root**. Spinning up a fresh per-seat worktree therefore reset the very bound later review waves must use. | **FIXED by separating two requirements §9c had conflated.** **Shared enforcement state** lives at `<git common dir>/llm-dev-circuit-breaker/<deliverable_id>.yaml`. `git rev-parse --git-common-dir` names the main repository's `.git` and is **identical in every worktree of that repository**, so all worktrees resolve the same enforcement ledger and take the same lock. It is derived, not argued: **no flag and no environment variable selects it**, and it is accepted only when `git rev-parse --show-toplevel` proves the adopter root *is* a worktree top of that repository — otherwise a scratch tree that merely sits inside some enclosing checkout would inherit that repository's enforcement state. **The committable evidence mirror** stays at `<adopter root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml`: in-tree, not `.gitignore`d, reviewable in a diff, surviving a fresh clone — which is what makes the ledger durable *review evidence* rather than machine-local scratch. It is written under the same lock, **after** the enforcement surface, so a crash between the two writes leaves "budget consumed, mirror behind" (fail-closed) rather than the reverse. **The budget is the UNION** of the two (plus receipts and the result ledger), deduplicated on `capture_id`: a fresh clone has no enforcement state but a committed mirror, a fresh worktree has no mirror but the shared enforcement state, and because it is a union **no caller can lower the count by choosing which surface to look at** — which is the defect class itself. `load_verified` now also REQUIRES `ledger_role` to name the surface it was read from, so the two cannot be substituted for one another, and validates `canonical_path` relative to that surface's own anchor. Where the adopter root is not a git worktree top (fixture temp trees, non-git adopters) enforcement and mirror coincide, which is §9c's behaviour and correct where there are no worktree siblings. Fixture: case **23**, two real detached worktrees. |
| R4-P1-3 | **Zero-provider refusals consumed budget.** The claim landed **above** pure CLI resolution and above every later usage check, so a missing binary, a wrong provider stem or a later path refusal consumed attempt budget even though no provider and no capability probe had run. | **FIXED by moving the transaction, not by weakening it.** Every side-effect-free validation and every executable-resolution check now runs **before** the transaction: argument and usage checks, the governing-manifest requirement, manifest readability, CLI binary resolution, the provider-stem and allowlist guards, the intent cross-check, fallback-chain extraction, prompt-mode resolution and binding, `--model auto` resolution, and the wrapper-owned runtime roots. **None of them touches either ledger surface**, so every refusal among them leaves the budget byte-identical. The atomic gate-and-claim then runs **immediately before the first provider binary execution** — the AGY `--help`/`auth status` preflight moved down with it, because that preflight *executes the provider binary*, so it too now happens only after the attempt has been claimed. The transaction is unchanged in shape and is still one critical section; it simply starts later. §9c's trade was a false choice: atomicity never required charging for refusals. Fixture: case **24**, `attempt_budget: 1`, three refusal classes repeated three times each with **no ledger written at all**, then one valid dispatch consuming **exactly one** attempt and the next refused. |
| — | **Mechanical gate items.** | **DONE.** The assigned-and-never-read `here` in `scripts/verify-dispatch-wave.sh` is removed (that verifier resolves nothing relative to its own directory, so the variable was a false signal that it was load-bearing). The race fixture's scalar `gov` — which collided with `run_gated`'s `local -a gov` array of the same name — is renamed `gov_manifest`. |
| — | **`verify-shellcheck.sh` is now a REAL gate, and the two "mechanical" items were its entire warning-level delta.** shellcheck was absent for rounds 1-3, so `verify-shellcheck.sh` soft-skipped at exit 2 (its documented behaviour; `verify-all.sh` counts exit 2 as *skipped*, not *failed*, which is why no code change in this PR could ever have made it exit 0 while the binary was missing). shellcheck 0.11.0 was installed on this host mid-correction under maintainer authorization. | **PASSES AT EXIT 0 — and it would have FAILED at the reviewed head.** `bash scripts/verify-shellcheck.sh` now reports `OK (102 scripts clean at severity=warning)` and exits **0**. Run against head `cedf47a` (via `git archive`, no extra worktree) it exits **1** with exactly three warning-level findings, and they are precisely the two items the maintainer listed as mechanical: **SC2034** `here appears unused` at `scripts/verify-dispatch-wave.sh:155`, and **SC2128** `Expanding an array without an index only gives the first element` plus **SC2178** `Variable was used as an array but is now assigned a string` at `examples/circuit-breaker-bound-fixture.sh:1016,1034` — the `gov` scalar in `race_launch` colliding with the `local -a gov` array in `run_gated`. Both are fixed, so the linter that would have caught them now passes. No other lane file produced a warning-level finding, and no pre-existing warning outside this lane was touched. `bash -n` is also clean on every shell file this correction touches. |
| — | **A bash 3.2 parsing footgun this correction hit twice, recorded so the next editor does not.** | **DOCUMENTED IN PLACE.** bash 3.2 (the system bash on macOS) scans for the closing paren of `$( ... )` **without honouring `#` comments**, so an apostrophe in a python comment inside a heredoc inside a command substitution can hide the matching paren; `bash -n` catches it but reports an unrelated line. The `#228` identity-binding heredoc now carries an explicit editor note and no apostrophes in its comments, and the case-22 driver is written to a file and executed rather than piped through a heredoc inside a substitution. |

### Non-vacuity of the round-4 guards

The round-4 barriers are non-vacuous **by construction rather than by neutering**,
which is stronger: each of the three theft scenarios in case 22 is first run
against `legacy_acquire` / `legacy_release` — a **faithful transcription of the
round-3 algorithm, embedded in the fixture** — and every one of them **must be
fooled** (`T1-legacy-was-fooled`, `T2-legacy-was-fooled`,
`T3-legacy-was-fooled`) before the same arranged state is put to the production
primitive, which must refuse and must leave the rendezvous inode unchanged. A
barrier that only showed the new code refusing would not show the scenario was
ever dangerous. Case 22 also asserts `T3-lock-is-releasable`, so "refuses" cannot
be satisfied by a lock nobody can ever take.

Cases 23 and 24 carry conventional controls: **23e** is the byte-identical failing
two-worktree pair at `attempt_budget: 2`, where BOTH worktrees reach the provider
and the shared ledger accumulates both claims in one file — so 23c is the shared
budget refusing and not something worktree-specific about B; **24d/24e** prove the
budget still binds after the refusals, one valid dispatch consuming exactly one
attempt and the next being refused.

**Full-suite result at the round-4 head.** `bash scripts/verify-all.sh`, run LAST and
ALONE with `LLM_DEV_VERIFY_LIVE_PROBES` unset, exits **0**:
`verify-all: PASSED (skipped: model-routing-neuralwatt-opencode-live-probe.py)` —
**one** skip rather than two, because `verify-shellcheck.sh` now genuinely lints
inside the run and reports `OK (102 scripts clean at severity=warning)`. Zero failing
assertions across the whole suite.

**Repeat-run evidence for the concurrency fix.** A single pass is not evidence for
a concurrency claim, and §9c's own neutering notes recorded an iteration passing by
luck. Cases 20 and 21 were extracted verbatim into a focused harness and run
**12 times**: **12/12 runs green, 0 failures**, comprising **36 independent
barrier-synchronized two-invocation races** (12 runs × `race_iters=3`) with 108
race assertions, 12 `20e` non-vacuity controls, and 12 concurrent-finalization
runs with 84 assertions. No `.tmp` collision and no lost outcome stamp occurred in
any run.

### Residual left standing after round 4, stated not overclaimed

* An operator with write access can still DELETE either ledger surface. That is
  evidence destruction — visible and attributable for the in-tree mirror,
  detectable by a committed-inventory diff — rather than the silent, edit-free
  path-choice these corrections remove. **Deleting the mirror alone no longer
  resets the budget**, because the enforcement surface is read as a union member;
  deleting both is required, and the enforcement copy lives outside the working
  tree where an ordinary edit does not reach it.
* The enforcement surface is **not committable** (it lives under `.git/`), so it
  does not survive a fresh clone. That is precisely why the union includes the
  mirror. A clone rebuilds enforcement state from committed evidence only — the
  honest bound, not a claim of stronger durability.
* §9c's stale-owner-reaper residual (a recycled PID making a dead owner look
  alive) is **gone**, because no PID is consulted for any decision.
* The kill-window residual on the outcome stamp is unchanged: if the wrapper dies
  between the provider returning and the stamp, the row keeps its pre-spend shape
  and counts as an ATTEMPT but not as a completed round. Nothing is laundered (no
  receipt was written either), but the round floor is permissive in that window.
* The repo-wide enforcement lock serializes gate transactions for *different*
  deliverables in one repository. Disclosed above; the critical section excludes
  every provider round-trip.
* `review_rounds` remain unsigned; HMAC / attestation is still the CI hardening
  path.
* `verify-shellcheck.sh` now exits **0** (`102 scripts clean at severity=warning`)
  because shellcheck 0.11.0 was installed on this host mid-correction. Recorded as
  a genuine pass, not a skip — and note that it exits **1** at head `cedf47a`, so
  the two mechanical items were real warning-level findings rather than tidying.
  `--severity=info` still reports informational hints in this lane fixture corpus;
  the gate threshold is `warning` by design and those are not fixed here.

None of these is claimed as fixed.

## 10. What this summary is not

It is not a certification. It is not a claim of strict-P3, of external-family
review completeness, or of provider diversity. Only two distinct non-author
families ever occupied seats; the gemini/AGY family was version-gated below the
1.1.1 certifying gate in every round. Certification is HELD and merge, release
and issue closure remain maintainer-deferred.
