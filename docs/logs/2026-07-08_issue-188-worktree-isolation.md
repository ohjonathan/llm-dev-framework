---
id: log_20260708_issue-188-worktree-isolation
type: log
status: active
event_type: fix
source: codex
branch: codex/issue-188-worktree-isolation
created: 2026-07-08
---

# issue-188-worktree-isolation

## Summary

Goal: Address GitHub issue #188 by making dedicated worktrees the documented
and mechanically checked concurrency boundary for parallel slice/session
execution.

## Root Cause

Parallel implementation sessions could share one mutable root checkout. A
branch switch, rebase, push, provider-limited fallback, or long-running board
operation in one session could corrupt another session's branch state,
receipt paths, dispatch outputs, or validation evidence.

## Fix Applied

Key decisions:

- Treat the shared/root checkout as meta/control-plane only whenever parallel
  slice/session execution may be active.
- Require one active slice/session to use one dedicated git worktree.
- Require `git status --short --branch` before long-running board dispatch,
  provider-limited fallback, rebase, push/force-push, or lifecycle
  verification.
- Route missing worktrees to `git worktree add` or a user request rather than
  root-checkout reuse.
- Document lock files as coordination aids only; dedicated worktrees are the
  concurrency boundary.

Impacts:

- `templates/00`, `01`, `02`, `13`, and `24` now carry the isolation rule in
  orchestrator, worker, dispatch, implementation-author, and one-shot handoff
  surfaces.
- `playbook.md` and the v2 execution plan now align the parallel-execution
  protocol with the dedicated-worktree invariant.
- `scripts/check-meta-orchestrator-handoff.sh` now rejects one-shot handoffs
  that omit Worktree Isolation, and the positive/negative fixtures were updated.

Alternatives considered:

- Relying on lock files alone was rejected because locks do not isolate Git
  index, branch, receipt, or artifact paths.
- Leaving the invariant as prose-only was rejected because Template 24 handoffs
  already have a checker; the new required section should fail fast there too.

## Testing

- PASS: `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md`
- PASS: `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md` failed as expected.
- PASS: `python3 examples/v1_10_3-pr160-hardening-fixture.py`
- PASS: `bash scripts/verify-shellcheck.sh`
- PASS: `git diff --check`
- PARTIAL: `bash scripts/verify-all.sh` was rerun with normal write access for
  the dedicated worktree. The new handoff fixture block passed, but the suite's
  final aggregate failed during the formal lifecycle on the preserved failed
  D.2 Gemini/GLM dispatch rows, an early D.4 fix-summary table validation issue,
  and a live Neuralwatt/OpenCode local CLI/data-dir fault. The D.4 fix-summary
  table was corrected afterward and its targeted verifier now passes; the D.2
  provider failures remain preserved audit evidence.

## Formal lifecycle through D.5

Follow-up lifecycle run completed after the initial implementation commit.

- D.2 dispatch intent/result/receipt artifacts were added under
  `review-board/issue-188-worktree-isolation-*`.
- Claude D.2 peer review completed through `scripts/dispatch-family-review.sh`
  and requested D.4 hardening for Worktree Isolation checker false-fail and
  false-pass cases.
- Gemini D.2 alignment dispatch failed in AGY with
  `agy_dispatch_fatal_class: timeout`.
- GLM D.2 adversarial dispatch failed in OpenCode/Neuralwatt with
  `opencode_dispatch_failure_class: local-cli-error`.
- D.3 canonical verdict therefore used the provider-limited fallback path:
  `strict_p3_certified: false`.
- D.4 fixed the accepted findings:
  - Worktree Isolation section matching now anchors on the actual markdown
    heading, so an earlier parallel-context "Dedicated worktree path" bullet
    cannot steal the section.
  - Worktree Isolation now rejects inverted guard wording such as
    "do not forbid", "need not", and "no need" near checkout/status/worktree
    requirements.
  - The checker now requires a named path-like dedicated worktree token and
    expected branch/head confirmation.
- D.5 Claude verifier completed through `scripts/dispatch-family-review.sh`
  and approved the D.4 closure as provider-limited fallback evidence. Round 2
  was rejected as stale-artifact evidence after the D.4 fix-summary correction;
  round 3 superseded it and completed successfully.

Additional verification after D.4/D.5:

- PASS: `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/issue-188-worktree-isolation-D.5-dispatch-intent.yaml --result review-board/issue-188-worktree-isolation-D.5-dispatch-result.yaml --adopter-root /Users/jonathanoh/Developer/workspaces/llm-dev-framework-issue-188-worktree`
- PASS: `bash scripts/verify-fix-summary-regressions.sh review-board/issue-188-worktree-isolation-D.4-fix-summary.md`
- PASS: `python3 examples/v1_10_3-pr160-hardening-fixture.py`
- PASS: `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md`
- PASS: `bash scripts/verify-frontmatter.sh`
- EXPECTED FAIL: `bash scripts/verify-family-dispatch.sh --allow-pending --intent review-board/issue-188-worktree-isolation-D.2-dispatch-intent.yaml --result review-board/issue-188-worktree-isolation-D.2-dispatch-result.yaml --adopter-root /Users/jonathanoh/Developer/workspaces/llm-dev-framework-issue-188-worktree` because the recorded Gemini and GLM D.2 dispatch entries have terminal `failed` status. They were preserved as audit evidence rather than rewritten.
- FINAL STATUS: `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`.
