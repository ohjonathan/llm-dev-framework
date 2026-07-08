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
  final aggregate failed on pre-existing historical route-redaction findings in
  unchanged review-board dispatch results and a live Neuralwatt/OpenCode local
  CLI/data-dir fault. No review-board files were modified by this work.
