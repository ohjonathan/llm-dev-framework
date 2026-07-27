# D.5 verification — `i246-parent-owned-dispatch-wave` (TERMINAL round)

Family `codex`, role **verifier**, `evidence_cap: direct-run`.
Reviewed target: **the commit your worktree is pinned to** — confirm it with
`git rev-parse HEAD` and state that SHA in your artifact. (The target is named this way rather
than hardcoded because a prompt cannot be committed into the commit it names; earlier rounds
carried a stale SHA for exactly that reason.) Base `e6f914bb80c3666e9f0211f7498766068fd3ea50`.

**This is round 3 of a hard 3-round ceiling. There is no Round 4.** Your verdict is terminal.

## What you are verifying

You were the peer seat at B.1 and the adversarial seat at D.2. You raised two P1s at B.1 and one P1
plus three P2s at D.2. **All were accepted.** This round verifies whether the fixes are real, whether
the tree's account of itself is now accurate, and whether the load-bearing acceptance evidence for
#246 actually exists.

## Reviewed input

`review-board/i246-parent-owned-dispatch-wave/reviewed-input-d5-<HEAD>.diff`
— its sha256 is recorded in D.6 and in the dispatch intent.

Read, in order:
1. `docs/specs/i246-parent-owned-dispatch-wave-spec.md` §§ **Revision 2** and **Revision 3**.
2. `review-board/i246-parent-owned-dispatch-wave/D.3-provider-limited-record.yaml`.
3. `review-board/i246-parent-owned-dispatch-wave/D.4-fix-summary.md`.
4. The diff.

## Verify these

**1. Your D.2 P1. Is the corrected claim now accurate — and is it accurate everywhere?**
The verifier no longer prints "CONCURRENT proven (parent-owned)". It prints overlap as
**RECEIPT-BOUND, proven** and launch-all-before-await as **ATTESTED, PARENT-AUTHORED, not
independently witnessed**. Judge whether that is now a truthful characterisation, and whether any
OTHER surface still overclaims — the spec, `framework.md`, `playbook.md`, `templates/02`,
`templates/24`, the ledger schema, the manifest, commit messages, the fixture's own pass strings.
The glm seat found exactly one such contradiction at D.2 (the schema description). **Look for another.**

**2. Your three D.2 P2s.**
   - `wave_deadline_seconds` — is it now genuinely enforced? Does the process-group TERM actually
     reach a descendant? Does a hung child now terminate?
   - failure precedence — construct a failed retry and a failed authorized-sequential wave and
     confirm both finalize as `partial`.
   - the pin table — does hashing full receipt content actually defeat the label-restoration revival
     you described? Try it.

**3. THE LOAD-BEARING EVIDENCE. Does the parent-owned dogfood actually reconcile?**
D.3 and D.4 both state plainly that the **D.2 ledger does NOT reconcile**, because `capture_id` is
wrapper-allocated and the fix landed after that board ran. D.5 is where a clean reconciliation must be
shown. Verify it yourself against **this** round's ledger:

```
bash scripts/verify-dispatch-wave.sh \
  --ledger review-board/i246-parent-owned-dispatch-wave/waves/D.5-wave-ledger.yaml \
  --receipts review-board/i246-parent-owned-dispatch-wave/lifecycle-receipts.yaml
```

**If that does not exit 0 with a receipt-reconciled result, say so plainly. #246's acceptance
evidence would then be absent, and a Concur/Approve verdict would be wrong.**

**4. THE DECLARED SCOPE EXPANSION — you are explicitly asked to judge this.**
At B.1 you wrote: *"Phase C must not solve that by silently widening scope; B.1 needs a revised
mechanism or an explicitly re-reviewed allowlist."* The allowlist WAS widened, to
`examples/lifecycle-receipt-fixtures/**` and `examples/v1_8-fallback-fixtures/**`, and 29 fixture
receipt inventories gained a shared `dispatch_batch_id`. It is declared in the manifest and in D.3.
Judge: (a) is attesting synthetic fixture evidence legitimate, or does it launder the gate's blast
radius? (b) is the declaration adequate? (c) was
`receipts-parallel-batch-missing.yaml` correctly left unattested — verify it still refuses.

**5. Field 11 gated behind a flag — also explicitly for your judgment.**
`--require-concurrent-wave-contract` makes #246's acceptance criterion conditional: the canonical
checker rejects "dispatch all three" only when the flag is passed. This is disclosed as a partial
weakening. Judge whether it is acceptable or whether the field must be unconditional.

**6. Non-vacuity and regression.**
Neuter guards and confirm the matching assertions fail. Confirm PR #259's 34 assertions still pass
unchanged. Name any assertion that cannot fail. Confirm the three scripts are mode 100755.

**7. Scope and invariants.** Confirm the delta stays inside `scope.allowed_paths` (including the
declared expansion), touches no `forbidden_paths`, leaves `scripts/_lib/adopter_root.py` untouched,
and moves no strict-P3 invariant.

**8. Is the posture honest?** strict-P3 is NOT certified; two of three families; certification HELD;
two blocking residuals queued (`ra-i246-barrier-second-writer`,
`ra-i246-toctou-child-attests-seal-deferred`); #246 stays OPEN. Confirm nothing in the tree implies
otherwise.

## Constraints

- `direct-run`. Run both dispatch-wave fixtures and the reconciliation command. **Do NOT run
  `scripts/verify-all.sh`** (slow; the orchestrator runs it separately).
- **Restore the worktree so `git diff HEAD` is empty before your verdict is accepted.**
- Your verdict is TERMINAL. Approve / Concur only if the acceptance evidence genuinely exists.

## Output

Write to `review-board/i246-parent-owned-dispatch-wave/D.5-codex-verifier.md`.
Self-check with `scripts/llm-dev lint-artifact --family codex` until exit 0.
End with a bare `## Verdict` line containing exactly one canonical word.
