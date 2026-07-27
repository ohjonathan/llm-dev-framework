# D.2 adversarial review — `i246-parent-owned-dispatch-wave` (IMPLEMENTATION)

Family `codex`, lens **adversarial**, `evidence_cap: direct-run`.
Reviewed target **`8415f820ac6af17cf25710bee3aa03828fe70342`** (immutable).
Base `e6f914bb80c3666e9f0211f7498766068fd3ea50`.

You reviewed the **design** at B.1 as the peer seat and returned Request changes with two P1s. This
round reviews the **implementation** that answers them. Your remit now is adversarial: assume the
fixes are incomplete or wrong.

## Reviewed input

`review-board/i246-parent-owned-dispatch-wave/reviewed-input-d2-8415f820ac6af17cf25710bee3aa03828fe70342.diff`
— sha256 `37c154b14316bc599a5ce7ab62ac7b79df380e3d9d65d4d064613d20c9cc6c26`, 17 files,
+4260/-22. Read `docs/specs/i246-parent-owned-dispatch-wave-spec.md` **§ "Revision 2"** first: it
records what changed and, deliberately, what was NOT done.

## Attack these, in priority order

**1. Your own P1-1 fix. Is the barrier actually a proof, or theatre?**
You showed `max(launched_at) < await_started_at` cannot exclude an early await. The answer claims
launch-before-await is now enforced by control flow: children block on a release token, the parent
opens it only after the last fork, so an early-awaiting parent deadlocks. The verifier requires
`launch_barrier.enforced` and `children_blocked_before_release == N`.

Break it. Can a parent produce `children_blocked_before_release == N` **without** having launched
all N before awaiting? Consider: writing the count itself (it is parent-authored); a child that
never blocks; a barrier released and re-created; a child that exits before reaching the barrier; a
parent that forks all N but awaits one *after* release yet before the others finish (is that even a
violation?); `LLM_DEV_WAVE_SKIP_BARRIER` reachable in production. If the count is parent-authored,
say plainly whether that makes it equivalent to the timestamp it replaced — that is the question
this deliverable turns on.

**2. Your own P1-2 fix. Is the pin table actually closed?**
`historical_receipt_gaps` is claimed to have zero gate effect, with suppression moved to
`_F37_LEGACY_UNATTESTED_PINS` inside `scripts/verify-lifecycle.sh`. Verify: can a manifest still
reach that table? Can a *new* deliverable get a pinned tuple? Is `_f37_receipt_identity_hash` bound
to anything a caller controls? Does `f37-legacy-pin-stale` actually fire on re-dispatch, or can a
pinned tuple be revived by editing receipts to restore the old identities? And confirm the
version-policy replacement is right: `_f37_gate_applies` on 1.6.2, 1.7.0, 2.1.0, and malformed
values.

**3. `intent_sha256` over raw bytes (glm-P1-2's fix).**
Now the whole file is hashed. Does that break anything legitimate — a wrapper that rewrites the
intent in place, a trailing-newline normalization, CRLF? And is the PROMPT still bindable given the
wrapper copies prompts into `.prompts/` with a capture-id name?

**4. The state machine, adversarially.**
Seven states. Try to reach `concurrent` from a wave that should be `partial`, `parent-interrupted`
or `authorized-sequential`. Check the finalize precedence chain in `dispatch-wave.sh` (the
`if/elif` ladder) for an ordering bug: which state wins when a parent is interrupted AND a child
failed AND a retry is declared? Is any state unreachable in practice?

**5. The production `dispatch_command` added at part 7.**
It is sealed. Attack that: shell metacharacters, a command that spawns its own children, a command
that rewrites its own intent, a command exceeding the wave deadline, `bash -c` quoting. Does sealing
the command actually prevent substitution, and is `bash -c` with a sealed string a new injection
surface the design did not have before?

**6. Denial of budget and cleanup.**
Kill a child holding the substrate mutex. Kill the parent mid-wave. Does the `fcntl.flock` on the
inherited fd release as claimed? Does the run directory sweep destroy evidence from a still-running
concurrent wave sharing the same seal? Is the wave deadline enforced anywhere, or only declared?

**7. Scope and invariants.**
Confirm the 19-file delta stays inside `scope.allowed_paths` and touches no `forbidden_paths` — in
particular that `scripts/_lib/adopter_root.py` is untouched. Confirm no strict-P3 invariant moved,
and that nothing here promotes trust or adds a countable family.

**8. Non-vacuity of the new corpus.**
`examples/parent-owned-dispatch-wave-fixture.sh` claims 42 assertions. Neuter a guard in
`dispatch-wave.sh` or `verify-dispatch-wave.sh` and confirm the matching assertion FAILS. Name any
assertion that cannot fail. Two of its assertions were vacuous in an earlier draft; look for more.

## Constraints

- You hold `direct-run`. You may run `bash examples/parent-owned-dispatch-wave-fixture.sh` and
  `bash examples/dispatch-wave-fixture.sh`. **Do NOT run `scripts/verify-all.sh`** (slow).
- **Restore the worktree so `git diff 8415f820ac6af17cf25710bee3aa03828fe70342` is empty before your
  verdict is accepted.**
- Severity: P1 = ships a false concurrency claim, breaks containment, weakens strict-P3, or lets a
  degenerate input certify. P2 = real but bounded. P3 = nit. Do not inflate.

## Output

Write the F35 artifact to `review-board/i246-parent-owned-dispatch-wave/D.2-codex-adversarial.md`.
Self-check with `scripts/llm-dev lint-artifact --family codex` until exit 0.
End with a bare `## Verdict` line containing exactly one canonical word.
