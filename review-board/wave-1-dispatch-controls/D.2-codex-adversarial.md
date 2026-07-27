---
phase: D.2
role: adversarial
family: codex
deliverable_id: wave-1-dispatch-controls
status: completed
---

# D.2 Adversarial Code Review — wave-1-dispatch-controls (#228, #246)

The correction materially closes the two structural defects reported in B.1, but #228 is still optional at the production enforcement point. Because an ordinary wrapper invocation may omit both manifest flags and proceed to the provider, I cannot approve the lane yet.

## 1. #228 pre-spend gate

The integration itself is real. `scripts/dispatch-family-review.sh:3894-3945` selects `--circuit-breaker-manifest`, falls back to `--manifest`, invokes the real verifier in gate mode, maps every nonzero verifier result to wrapper exit 3, and does so before the primary `invoke_cli_attempt` call. `bash examples/circuit-breaker-bound-fixture.sh` exited 0 and directly demonstrated:

- exhausted history: wrapper exit 3, `CB-GATE=blocked`, no provider marker;
- within-budget history: `CB-GATE=passed`, provider marker present;
- schema-invalid history: fail closed, no provider marker.

Executing the CLI locally for `--version`/`--help` before this gate is acceptable for the stated pre-*spend* property: no prompt is supplied and no provider round-trip occurs. It would be cleaner to gate before any untrusted binary execution, but that is a separate local-side-effect hardening item, not a defect in the provider-budget claim.

The no-manifest behavior is not acceptable. At `scripts/dispatch-family-review.sh:3943-3945`, omission of both flags prints `CB-GATE=not-enforced` and continues into the provider attempt. The #246 wrapper fixture itself reproduces the bypass: its normal `run_auto_dispatch` supplies neither manifest flag, `bash examples/dispatch-wave-fixture.sh` records successful provider-backed receipts, and the wrapper exits 0. Visibility is not enforcement; any caller can omit the optional flag, deliberately or through stale orchestration, so #228 remains opt-in in practice.

### P1 — Require a governing breaker manifest on review dispatches

`scripts/dispatch-family-review.sh:3906-3912,3943-3945`

Reproduction:

```text
bash examples/dispatch-wave-fixture.sh
...
PASS auto batch id keeps the deliverable/phase/round prefix (...)
PASS separate sequential invocations do NOT share an auto batch id (...)
dispatch-wave-fixture: OK
```

Those successful real-wrapper invocations include `--phase B.1 --round 1` but no `--manifest` or `--circuit-breaker-manifest`; their fake provider executes and receipts are written. Expected: a review-cycle dispatch must fail closed before provider invocation unless it has a readable governing breaker manifest. If a genuinely non-review dispatch mode must remain manifestless, encode and validate that exception explicitly rather than making the budget caller-optional.

## 2. Phase-rotation and treadmill evasion

Both required controls reproduced:

- `treadmill-phase-rotation.yaml` exited 3 with `CB-STATE=exhausted scope=treadmill reason=treadmill-budget`, five unresolved cycles, and phases `B.1`, `B.2`, `D.2`, `D.5`, `E.1`.
- `treadmill-multi-phase-converging.yaml` exited 0 with `treadmill clear`.

The grouping at `scripts/verify-circuit-breaker.sh:537-565` collapses sibling seats by `(phase, round)` while counting all seat attempts. Consequently role/family rotation at a fixed round is bounded by `treadmill_attempt_budget`; `treadmill-seat-rotation.yaml` exited 3, while the realistic sibling fan-out control exited 0. Re-numbering rounds does not reset the trailing unresolved streak, and rotating phase, role, or family does not enter the treadmill key.

A record declaring a fully converged cycle breaks the streak at lines 547-552. That is correct discrimination for honest history and corrects my overly broad B.1 framing: not every tuple/phase reset is illegitimate. A fabricated empty `preserved_blocker_ids` cycle can also reset the bound, but the verifier cannot distinguish that from genuine convergence because `review_rounds` is unsigned and mutable. This is a disclosed trust-boundary residual, not a second algorithmic bypass.

## 3. #246 parent-owned wave

The re-scope is honest and unusually explicit. `scripts/verify-dispatch-wave.sh:78-120` states what shipped, enumerates the absent parent dispatcher, cross-worktree transport, and pre-first-call flight check, says the parent-owned-wave requirement remains OPEN, says #246 must not close on this lane, and marks steps i-iv unimplemented. A reasonable closeout review should not mistake this lane for #246 completion.

The proposed isolated-worktree mechanism is directionally sound: seat-local normalized intents, a parent outside every seat root, one canonical hash-bound ledger, pre-flight, release, and post-wave receipt reconciliation. The follow-up must resolve one sequencing ambiguity: step i includes a “declared batch id,” while step iii says the parent assigns the shared batch id. Use a two-phase binding—seat intent without the final batch id, followed by a parent assignment that each child acknowledges and binds into its receipt—or have the parent allocate the batch id before collecting final seat digests. It should also bind target commit/worktree identity and freshness, not only the fields currently listed. These are requirements for the explicitly open implementation, not defects in the delivered post-facto primitive.

## 4. Override, receipts, clock, and nonce hardening

Direct runs verified all claimed corrections:

- `applies_to` is mandatory and single-tuple; broadcast override is blocked.
- grants above `review_cycle_budget` are rejected.
- `authorized_at_completed_cycles` closes the recorded grant window; `override-window-spent.yaml` exits 3 with `human_override SPENT`.
- concurrent waves require `--receipts`, non-empty child `capture_id`, and backing under the same batch.
- parent bounds are rechecked against receipt-derived timestamps.
- zero-duration and byte-identical child windows are refused as `wave-nonadvancing-clock`.
- `LLM_DEV_WAVE_NONCE_OVERRIDE` without `--test-mode` exits 64 and writes no receipt.

`bash examples/dispatch-wave-fixture.sh` exited 0 with all 22 assertions passing.

## 5. Rebuttals and residual trust

The rebuttals are persuasive. The old override did not accumulate a fresh grant on every verifier invocation; the genuine defect was that consumption was not pinned to recorded history, and the corrected window-spent fixture covers it. Likewise, banning all phase/tuple resets would false-flag legitimate converged phase boundaries; the deliverable-wide trailing-streak discriminator is the better rule.

Unsigned/free-form override attribution, an unanchored clock, and mutable `review_rounds` remain meaningful limitations. They are acceptable only under the repository's trusted-writer, advisory posture and must be stated as such; they are not evidence suitable for an adversarial or independently certifying boundary. Certification is already held and #246 remains open, so I do not classify these disclosed limitations as additional blockers in this lane. They must not be represented downstream as tamper-evident proof.

## 6. Non-vacuity and masking

Both new drivers passed: 31 #228 assertions and 22 #246 assertions. The must-fire cases return nonzero on the corrected verifier, and the supplied pre-correction comparison is consistent with the changed enforcement branches.

I also mutated temporary copies of `verify-dispatch-wave.sh`:

- disabling only the `--receipts` requirement still exited 3 because all children were unbacked;
- disabling only receipt backing still exited 3 through receipt reconciliation and unusable receipt timing;
- disabling the three primary receipt-binding branches together made the label-only concurrent ledger exit 0 with `CONCURRENT proven`.

This confirms the reported masking hazard and the need to test the cooperating branches as a unit. A tailored missing-`capture_id` mutation also showed that its dedicated fixture is independently load-bearing: with that branch disabled, empty capture IDs are ignored by generic reconciliation and the wave exits 0. The current corpus catches that mutation.

No additional P1/P2 was reproduced beyond the optional pre-spend gate above.

## Verdict
Request changes
