---
id: log_20260708_issue-188-glm-feedback
type: log
status: active
event_type: fix
source: codex
branch: codex/issue-188-worktree-isolation
created: 2026-07-08
---

# issue-188-glm-feedback

## Summary

Reviewed GLM PR feedback on #192 and accepted two actionable findings against
the Worktree Isolation checker:

- A handoff could name the shared/root checkout itself as the dedicated
  worktree and still pass.
- A handoff could include the required guard words and then positively permit
  the forbidden operations.

## Root Cause

The D.4 checker hardening proved that a path-like dedicated worktree token
existed and rejected a small set of double-negative inversions. It did not
compare the shared/root checkout path against the dedicated worktree path, and
its inversion detector did not cover positive-permission phrasing such as
"git checkout is permitted" or "you may skip git status".

## Fix Applied

Key decisions:

- Require the Worktree Isolation section to name a path-like shared/root
  checkout token before the meta/control-plane assertion.
- Extract the shared/root checkout path and dedicated worktree path from the
  section and fail when they normalize to the same token.
- Broaden the Worktree Isolation forbidden-content detector to reject
  positive-permission wording around `git checkout`, `git switch`,
  `git status --short --branch`, and `git worktree add`.
- Update Template 24 to state the distinct-path and no-positive-permission
  contract explicitly.

Alternatives considered:

- Requiring only a worktree-root sigil such as `<WORKTREE_ROOT>` was rejected as
  weaker than comparing the concrete shared/root and dedicated paths when both
  are present.
- Leaving positive-permission detection to the existing double-negative list was
  rejected because GLM supplied a passing contradictory handoff.

Impacts:

- `scripts/check-meta-orchestrator-handoff.sh` now enforces root-vs-dedicated
  path inequality and broader polarity rejection.
- `examples/v1_10_3-pr160-hardening-fixture.py` now covers both GLM repro
  classes.
- `templates/24-meta-orchestrator-kickoff.md` now describes the stricter
  Worktree Isolation checklist.

## Testing

- PASS: GLM repro 1 now fails with `shared/root checkout path equals dedicated worktree path`.
- PASS: GLM repro 2 now fails with `forbidden inversion present`.
- PASS: `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md`
- PASS: `python3 examples/v1_10_3-pr160-hardening-fixture.py`
- PASS: `bash scripts/verify-shellcheck.sh`
- PASS: `bash scripts/verify-frontmatter.sh`
- PASS: `git diff --check`
- EXPECTED FAIL: `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md`
