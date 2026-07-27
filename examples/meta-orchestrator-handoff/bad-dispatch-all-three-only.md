# FIXTURE — non-compliant handoff: "dispatch all three" without the concurrent-wave contract

`scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-dispatch-all-three-only.md`
must exit **1**, failing **field 11** specifically.

This fixture exists to prove one exact acceptance criterion of issue #246:

> The canonical implementation-orchestrator template/checker rejects a handoff that says only
> "dispatch all three" without the explicit start-all-before-awaiting contract.

Everything below is a **deliberately** compliant copy of fields 1–10 and the Worktree Isolation
section, so the only thing this fixture can fail on is field 11. If it ever starts failing for
another reason, the fixture has drifted and no longer tests what it claims to.

The defect being demonstrated is subtle and is the whole reason #246 exists: **"dispatch all three"
is satisfiable by three sequential invocations.** An orchestrator can run them one after another,
produce three otherwise-valid receipts, and — before this deliverable — have them accepted as a
coordinated wave. The wording never asked for overlap, so nothing was lying; the evidence simply
did not mean what a reader assumed.

---

Deliverable id: `fixture-bad-dispatch-all-three`

## User goal

Demonstrate that the pre-#246 wording is insufficient.

## Exact artifact list through Phase E

Phase 0 manifest and tracker, Phase A spec, B.1/B.3 board evidence, Phase C implementation, D.2/D.3,
conditional D.4 (only if D.3 preserves blockers), D.5, D.6 final approval, Phase E retro, plus the
Ontos session log.

## Lifecycle ownership and role split

The implementation orchestrator owns this slice lifecycle end-to-end, from Phase 0 setup through
Phase E. Keep the roles separate: lifecycle dispatcher / operator launches and monitors the board;
implementation author / fix-author writes the specification and code; external review / verifier /
final-approval seats independently judge immutable targets. The implementation orchestrator must
not count its own family as a review/verifier seat. Meta Orchestrator authored this handoff as
control-plane guidance and does not run the board unless it explicitly delegates.

## Worktree Isolation

- shared/root checkout: `/Users/example/workspaces/repo` — meta / control-plane only.
- dedicated slice worktree: `/Users/example/workspaces/wt-fixture-bad` on branch `codex/fixture-bad`.
- Do not run `git checkout` or `git switch` in the shared/root checkout; both are forbidden there.
- Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or
  lifecycle verification, run `git status --short --branch` and confirm the expected branch/head.
- If the dedicated worktree is missing, create it with `git worktree add`.
- Lock files may coordinate operators but dedicated worktrees are the concurrency boundary.

## THE DEFECT — this is the only non-compliant part

> Dispatch all three reviewers for B.1.

That is the entire dispatch instruction. It does **not** say to start every seat before awaiting
any seat, does not enumerate which phases fan out, does not name the fan-in boundaries, does not
name or scope a substrate mutex, and does not state that ordinary sequential execution needs fresh
authorization. Three sequential invocations satisfy it completely.

## Strict-provider path

When at least three eligible non-author families are dispatchable, run B.1, D.2 and D.5 through
`scripts/dispatch-family-review.sh`, validate with `scripts/verify-family-dispatch.sh
--require-complete`, and validate the deliverable with `scripts/verify-lifecycle.sh --mode
strict-p3`. Final status string: `strict_p3_review_complete`.

## Provider-limited fallback path

If fewer than three eligible non-author families are route-ready, continue under
`provider-limited-review-exception` through B.1/B.3, C, D.2/D.3, conditional D.4, D.5, D.6 and E.
CLI unavailability is NOT a stop condition. Apply the canonical fallback frontmatter and banner to
every B.1/B.3/D.2/D.3/D.5 artifact; D.4 and D.6 remain non-fallback honest work. Final status
string: `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions
deferred`.

## Stop-only path

Stop only for a missing or malformed work prerequisite, divergent history, an unsafe worktree, or a
request for a release action without fresh maintainer authority. CLI unavailable is NOT a stop
condition — it routes to the provider-limited fallback path above.

## Validation commands

```
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
```

## Commit / tag / push / merge / issue-closure policy

Commits and branch push are authorized in the dedicated worktree. Tag, GitHub release, merge and issue closure are maintainer-deferred and out of scope for this session. No force-push.

## Final response status language

Emit exactly one of `strict_p3_review_complete` or
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.
