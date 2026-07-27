# D.2 Adversarial Code Review — wave-1-dispatch-controls (#228, #246)

You are the **codex** family in the **adversarial** role for phase **D.2** of an advisory review board.

`evidence_cap: direct-run` — you may read files and execute fixtures. You have your own private worktree, so mutate TRACKED source files freely to test non-vacuity; restore those before finishing. Your review artifact under `review-board/` must be LEFT IN PLACE.

**Review target commit:** `45acba36d68af1267bcca22f98dd38b2707d9484` (cumulative: corrected Lane B `b1aa367` merged onto post-board Lane A `55d6cf5`)
**Your B.1 target:** `31a5417` — **Lane B delta to review:** `git diff 55d6cf5 45acba3`
**Lane B correction delta specifically:** `git diff 63b3ea3 b1aa367` — 22 files, +1678/-53
**Wave base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

Lane C is deliberately excluded (held until Lane B integrates).

## Round history

B.1 returned `Request changes` from **BOTH** non-author seats, converging on two structural findings: the
#228 budget was not on the provider dispatch path at all, and the #246 parent-owned wave was not delivered.
This is round 2 of a hard 3-round ceiling; there is NEVER a Round 4.

## What the author changed — verify each claim, do not rubber-stamp

### 1. #228 pre-spend gate: claimed INTEGRATED (was the headline P1)
`scripts/dispatch-family-review.sh` now runs `verify-circuit-breaker.sh --gate-*` before
`invoke_cli_attempt` and exits 3 with `CB-GATE=blocked` when the gated scope is exhausted; claimed to fail
closed on unreadable/schema-invalid manifests. Governing manifest is `--circuit-breaker-manifest`, else
`--manifest`. I verified independently that the wrapper now contains 13 breaker-integration references
where your B.1 `rg` found **zero**, and that the gate precedes `invoke_cli_attempt` (defined at `:3670`,
gate at `:3881-3923`).

**Two disclosures the author volunteered — assess whether they are acceptable or are P-level findings:**
- The gate sits **after** the wrapper's local `--version`/`--help` capability probe of the CLI binary. No
  prompt and no provider round-trip, so no spend — but the binary IS executed locally before the gate.
  The author calls moving it above the probe a clean follow-up and did not do it.
- A dispatch declaring **neither** manifest flag is **not gated**; the wrapper prints
  `CB-GATE=not-enforced`. Is a visible-but-ungated default acceptable, or does it leave the bound
  optional in practice?

### 2. Phase-rotation evasion: claimed to HALT
A deliverable-wide treadmill bound counts consecutive unresolved review cycles over `(phase, round)`
groups with sibling seats collapsed; phase/role/family are **not** in the key; a converged cycle resets it.
Reported output on your exact five-phase evasion:
`CB-STATE=exhausted scope=treadmill reason=treadmill-budget unresolved_cycles=5 treadmill_budget=3 distinct_tuples=5 phases_in_streak=['B.1','B.2','D.2','D.5','E.1'] gated=yes action=escalate-do-not-redispatch exit=3`
Note the author kept a **discrimination control** (`treadmill-multi-phase-converging.yaml`): the same five
phases, converging, still exits 0 — so a legitimate phase boundary is not false-flagged.
**Reproduce both.** Then try to defeat the new bound: can a streak be broken by a fake convergence, a
sibling-collapse edge case, a re-numbered round, or a role/family rotation at a fixed round
(`treadmill-seat-rotation.yaml` claims to close that)?

### 3. #246 parent-owned wave: explicitly RE-SCOPED, not delivered
The author accepts both seats' judgment. Shipped: collision-proof nonce, the verifier as a
parent-callable primitive, cross-wave batch-id uniqueness. **Not** shipped: parent-owned dispatcher,
cross-worktree transport, any pre-flight before the first provider call. The author states plainly that
**the #246 parent-owned-wave requirement remains OPEN and #246 must not be closed on this lane**, and
specifies the mechanism that would satisfy it under per-seat isolation (per-seat normalized intent digests
-> a parent outside all seat roots binds them into one hash-bound ledger -> pre-flight before release) as
steps i–iv marked unimplemented in the verifier header.
**Judge:** is the re-scoping honest and complete? Is the residual requirement stated clearly enough that
#246 cannot be mistakenly closed? Is the specified future mechanism actually sound?

### 4. Override / receipts / clock / nonce hardening
`applies_to` now required (no N × grant); grant capped at `review_cycle_budget`; window pinned via
`authorized_at_completed_cycles` so the verifier retires it from recorded history. `concurrent` now
REQUIRES `--receipts`, requires every child to carry a `capture_id`, and requires each to be
receipt-backed under the batch id. Parent window re-checked against receipt-derived child timestamps;
concurrent waves with no usable receipt timestamps refused. Zero-duration and byte-identical child windows
refused (`wave-nonadvancing-clock`). `LLM_DEV_WAVE_NONCE_OVERRIDE` honored only under `--test-mode`,
otherwise hard refusal (exit 64) with no receipt written.

### 5. Rebuttals — adjudicate on merit
- The author reports **glm's P2-1 was overstated as an exploit**: "every verifier run re-grants" did not
  reproduce — under the old code an override with `consumed: false` against 4 recorded cycles exhausted at
  4/4 on both runs, so the grant never accumulated. The genuine defect was the missing pin to history,
  which is what was fixed (`override-window-spent.yaml`: old exit 0, corrected SPENT exit 3).
- The author reports **codex's framing that any per-tuple reset is illegitimate is too strong**, because
  glm's converged-phase-boundary case is legitimate; the fix discriminates rather than banning rotation.
- Conceded and documented, NOT fixed: no signed/anchored time source; `review_rounds` has no
  tamper-evidence; attribution is unsigned free-form. **Are these acceptable residuals for a control that
  governs later certification waves, or blockers?**

### 6. Non-vacuity claim to reproduce
Every new must-fire fixture is claimed to return 0 under the pre-correction verifier and nonzero under the
corrected one, and each guard was neutered in place and its fixture confirmed to FAIL. 13 new fixtures,
2 updated; 31 assertions in the #228 driver, 22 in the #246 driver. One reported subtlety worth checking:
the receipt-binding requirement is **three cooperating branches** — neutering any single one is masked by
another, so proving it requires neutering all three, at which point the label-only exit 0 returns.
**Verify that masking claim**; a guard whose failure is masked is exactly the hazard #228/#246 govern.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families (codex and glm);
gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the >=3-family quorum is structurally infeasible. `strict_p3_claim: false`;
certification HELD. These two issues govern every later certification wave, so a weak guard here weakens
all subsequent boards. Author family is **claude**, excluded from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-dispatch-controls/D.2-codex-adversarial.md`

```
---
phase: D.2
role: adversarial
family: codex
deliverable_id: wave-1-dispatch-controls
status: completed
---

# D.2 Adversarial Code Review — wave-1-dispatch-controls (#228, #246)

<your adjudication of items 1-6; then any remaining P1/P2 with file:line and a reproduction>

## Verdict
Approve
```

All six requirements are mandatory: (1) leading YAML frontmatter fenced by `---`; (2) keys `phase`,
`role`, `family`, `deliverable_id`, `status`, non-empty exactly as above; (3) `status: completed`
regardless of verdict; (4) at least one ATX `#` heading outside frontmatter; (5) a `## Verdict` heading;
(6) first non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation, no
backticks, not fenced — exactly one of `Approve` | `Request changes` | `Reject` | `Concur`.
"Approve with nits", "VERDICT: Approve" and "Verified" are `shape_invalid` and do NOT count.

**Self-check (direct-run seat — actually run it):**

```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-dispatch-controls/D.2-codex-adversarial.md
```

Exit 0 = `verdict_shaped`; fix and re-run until 0. Also print the FULL review text to stdout as a
fallback capture path.

## CRITICAL — do NOT delete your review artifact

Your review artifact is the deliverable. **Leave it in place on disk.** It lives under
`review-board/`, which is untracked, so it will never appear in `git diff` and does not need cleaning up.

The mutation-restore requirement applies **only to TRACKED source files you modified while testing**
(e.g. a guard you neutered to prove non-vacuity). Restore those so
`git diff <target> -- ':!review-board'` is empty. Do **NOT** remove, move, or revert your review artifact,
its prompt, or anything else under `review-board/` — deleting the artifact makes the dispatch fail as
"expected artifact not produced" and wastes the entire review.

Do NOT run the full `scripts/verify-all.sh`.
