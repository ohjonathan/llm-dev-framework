# Example: one-shot implementation-orchestrator handoff prompt (GOOD)

This fixture is the **canonical example** of a Meta Orchestrator-emitted one-shot implementation-orchestrator handoff prompt that satisfies Template 24 § 10.5's 10-field checklist. It is wired into `scripts/verify-all.sh` as a PASS expectation; `scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md` must exit 0.

The bad counterpart at `examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md` shows the v1.5.0 incident shape — a prompt that warns "do not fabricate evidence" but omits the provider-limited fallback path, D.6/E continuation policy, and final-status language.

---

You are Claude Code acting as the implementation orchestrator for an example deliverable.

## Deliverable id

`deliverable_id: example-foo-bar`

## User goal

Make the foo-bar surface adopter-installable end-to-end so a downstream repo can clone, install, and verify the framework without hand-editing config. Success looks like: a fresh checkout passes `bash scripts/install-adopter.sh` cleanly, the adopter wrapper resolves the framework path, and `verify-adopter.sh` reports the manifest is conformance-valid.

## Lifecycle ownership and role split

By default, the implementation orchestrator owns the slice lifecycle end-to-end: implementation, deterministic validation, external board dispatch, receipt/artifact collection, finding fixes, redispatch, Phase D.6, and Phase E. Meta Orchestrator authored this handoff as control-plane guidance; it does not run the board unless this slice explicitly delegates that execution role.

Role split: lifecycle dispatcher/operator; implementation author/fix-author; external review/verifier/final-approval seats. Guard: The implementation orchestrator may run external board dispatches as dispatcher, but must not count its own family as a review/verifier seat.

## Worktree Isolation

If any other slice/session may be active, do not use the shared/root checkout for implementation or board execution. The shared/root checkout `/Users/example/Developer/example-repo` is meta/control-plane only. Use the dedicated slice worktree `/Users/example/Developer/example-repo-worktrees/example-foo-bar`.

- Do not run `git checkout` or `git switch` in the shared/root checkout.
- Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and confirm this worktree is on the expected branch/head.
- If the expected worktree does not exist, create or request it via `git worktree add`; do not substitute the shared/root checkout.
- Lock files may help coordinate operators, but dedicated worktrees are the concurrency boundary.

## Exact artifact list through Phase E

- Phase 0: `manifest/example-foo-bar.yaml`, `docs/trackers/example-foo-bar.md`.
- Phase A: `docs/specs/example-foo-bar-spec.md`.
- Phase B.1: `review-board/example-foo-bar-B.1-{claude-sonnet-peer,codex-alignment,gemini-adversarial}.md`.
- Phase B.3: `review-board/example-foo-bar-B.3-verdict.md`.
- Phase C: implementation diff under `scope.allowed_paths`.
- Phase D.2: `review-board/example-foo-bar-D.2-{claude-sonnet-peer,codex-alignment,gemini-adversarial}.md`.
- Phase D.3: `review-board/example-foo-bar-D.3-verdict.md`.
- Phase D.4 (conditional, only if D.3 preserves blockers): `review-board/example-foo-bar-D.4-fix-summary.md`.
- Phase D.5: `review-board/example-foo-bar-D.5-{claude-sonnet,codex,gemini}-verifier.md`.
- Phase D.6: `review-board/example-foo-bar-final-approval.md`.
- Phase E: `docs/retros/example-foo-bar-retro.md` and the Ontos session log via `ontos log -e example-foo-bar`.

## Strict-provider path

When all three non-author family CLIs (`claude`, `codex`, `gemini`) are dispatchable, the implementation orchestrator dispatches real external workers as lifecycle dispatcher/operator via `scripts/dispatch-family-review.sh` for each of B.1, D.2, and D.5. The dispatched external family occupies the review/verifier seat; the implementation author's family does not. Verify with `scripts/verify-family-dispatch.sh --require-complete` and `scripts/verify-lifecycle.sh --mode strict-p3`.

Final response status string (exact): `strict_p3_review_complete`.

## Provider-limited fallback path

If strict cross-provider dispatch is unavailable in the orchestrator's session, the user has authorized `provider-limited-review-exception` (warning-only). Continue through D.6 and E under fallback labeling:

- Every B.1 / B.3 / D.2 / D.3 / D.5 artifact carries `provider_limited_fallback: true`, `strict_p3_gap: "<reason>"`, `canonical_p3_evidence: false`, and `fallback_authorization_ref` in frontmatter.
- Every fallback artifact opens with the canonical banner snippet (see `templates/03-review-board-peer.md § Provider-limited fallback labeling`).
- Phase D.4 fix-author and Phase D.6 final-approval remain **non-fallback** honest work.
- The Phase E retro records the warning-only `p3_exception` block per the convention exercised by `examples/provider-limited-exception-fixture.py`.
- Partial strict dispatch (fewer than 3 dispatchable non-author families) is **fallback by definition** — the implementation orchestrator MUST NOT treat 2-of-3 family dispatch as a strict path.

**D.6 and E continuation is not optional under provider-limited fallback.** "Do not fabricate evidence" is a labeling rule, not a stop condition.

Final response status string (exact): `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.

## Stop-only path

The implementation orchestrator may stop ONLY when a work prerequisite is missing — for example, the referenced spec template does not exist, the manifest is malformed and verify-adopter.sh refuses it, or a referenced helper has been removed without authority. **CLI unavailable is NOT a stop condition** — it routes to the provider-limited fallback path above. The implementation orchestrator surfaces the missing prerequisite to the user and halts; it does not silently truncate the lifecycle.

## Validation commands

Run these exact commands as the session's final mechanical attestation:

```bash
bash scripts/verify-all.sh
git diff --check
bash scripts/verify-frontmatter.sh
bash scripts/verify-adopter.sh manifest/example-foo-bar.yaml
```

If running under the strict-provider path, additionally:

```bash
bash scripts/verify-lifecycle.sh manifest/example-foo-bar.yaml --mode strict-p3
```

## Commit / tag / push / merge / issue-closure policy

Release actions in this handoff are maintainer-deferred. The implementation orchestrator is forbidden from performing the following:

| Action | Performed in session? | Deferred to maintainer? |
|--------|------------------------|--------------------------|
| `git commit` | no | yes (out of scope) |
| `git tag` | no | yes (out of scope) |
| `git push` | no | yes (out of scope) |
| PR creation / merge | no | yes (out of scope) |
| GitHub release | no | yes (out of scope) |
| Issue closure | no | yes (out of scope) |

The session leaves the working tree clean; the maintainer reviews the diff and stages / commits / tags after the lifecycle gate passes.

## Final response status language

At session end, emit ONE of the following two strings verbatim:

- Strict path: `strict_p3_review_complete`.
- Fallback path: `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.

Downstream automation matches these strings exactly; paraphrase is forbidden.

## Concurrent-wave contract (field 11, V2-I246 / #246)

**Launch every eligible sibling seat in this phase as one concurrent wave. Start all seats before awaiting any seat. Do not run the normal wave sequentially.**

(The instruction above is deliberately on ONE line: the checker is line-based, so a contract split
across a newline is not detectable by it. Keep it unwrapped.)

A handoff that says only "dispatch all three" is non-compliant: that wording lets an orchestrator
execute three commands one after another and still produce otherwise-valid receipts, which is
exactly how a sequential board acquires the appearance of a concurrent one.

**Phases that fan OUT concurrently.** `-A.proposal` and `-A.triage` lenses; **B.1** and **B.2**
(all non-author engineering reviewers, plus the separate Product seat when `user_facing: true`);
**D.2**; and **D.5** whenever more than one declared verifier seat exists. Use the canonical
parent command `scripts/dispatch-wave.sh` once available, rather than hand-assembling background
shell commands.

**Boundaries that fan IN, and must NOT be parallelized.** A-phase spec authoring before B review;
**B.3 consolidation** only after the B sibling wave completes; C after the approved spec; **D.3
consolidation** after D.2; D.4 fixes after D.3; D.5 only after the fixed target is frozen;
post-board falsification after terminal D.5; and **D.6 after post-board adjudication**. The shape
is parallel fan-out inside an independent wave, followed by deterministic fan-in before the next
dependent stage.

**Substrate mutex, and its scope.** A bounded mutex may serialize seats that share one constrained
substrate (for example multiple OpenCode/GLM calls). That mutex **must not** prevent unrelated
Codex, AGY/Gemini, Claude or other independently runnable seats from starting. In the usual
one-GLM-per-wave composition it is never contended.

**Sequential execution is not pre-authorized.** Ordinary sequential sibling execution requires
fresh maintainer authorization and is recorded as an authorized sequential exception, which is
truthful but can never satisfy a concurrent-wave requirement. `--allow-sequential` is an honesty
mechanism, not an alternate default. The narrow exception is a one-seat retry after an originally
concurrent wave, which binds to the original wave and does not relabel the round.
