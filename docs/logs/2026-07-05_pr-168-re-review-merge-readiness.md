---
id: log_20260705_pr-168-re-review-merge-readiness
type: log
status: active
event_type: chore
source: cli
branch: codex/post-spine-backlog-implementation
created: 2026-07-05
---

# PR 168 re-review merge readiness

## Summary

Re-reviewed PR #168 after the D.4 fix/re-certification commits
`70849326` and `2a10172d`. Confirmed the previously reported
`recovery_states={}` fail-closed bypass is fixed, targeted C4/lifecycle gates
pass, and the PR is mergeable from the C4 implementation perspective. Noted a
remaining full-suite failure in `model-routing-strict-p3-attestation-fixture.py`
that reproduces on `origin/main` and is not introduced by PR #168.

## Goal

Determine whether PR #168 is now good to merge after the review finding was
addressed.

## Key Decisions

- Treat the P1 recovery coverage bypass as resolved because direct repros now
  raise `ShadowEquivalenceError` for terminal-unrecoverable and partial-store
  fixtures when `recovery_states={}` is supplied.
- Treat PR #168 as C4 merge-ready because targeted gates and strict-P3/D.6
  gates pass and the only full-suite failure reproduces on `origin/main`.
- Preserve a caveat: branch policy that requires a fully green
  `verify-all.sh` still has a pre-existing baseline failure to triage.

## Alternatives Considered

- Blocking PR #168 on the full-suite nonzero exit was considered, but the
  failing S6a fixture is outside the PR diff and reproduces on `origin/main`.
- Re-posting a PR comment was not done because the user asked for a merge
  readiness answer, not a new public PR comment.

## Impacts

- PR #168 can merge from the reviewed C4 implementation/code-quality surface.
- The repository still has a separate baseline issue in
  `model-routing-strict-p3-attestation-fixture.py` if the operational merge
  rule is "full verify-all must be green."

## Changes Made

- Created isolated worktrees for the current PR head and `origin/main`.
- Inspected the D.4 fix, updated recovery-coverage enforcement, fixture
  regressions, and re-certification notes.
- Ran targeted and full verification commands.
- Archived this session log.

## Testing

- `gh pr view 168`: head `2a10172df3eb3548624067b8c36b013f7489958a`,
  state `OPEN`, mergeable `MERGEABLE`, no status checks configured.
- Reproduced previous bypass against current PR head: both
  `terminal-unrecoverable` and `partial-store` now raise
  `ShadowEquivalenceError` with `recovery_states={}`.
- `git diff --check origin/main...HEAD`: pass.
- `python3 -m py_compile scripts/_lib/shadow_equivalence.py examples/v2-wave4-c4-shadow-equivalence-fixtures.py examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py`: pass.
- `python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py`: pass.
- `bash scripts/verify-c4-shadow-equivalence.sh`: pass.
- `bash scripts/verify-lifecycle.sh manifest/v2-c4-shadoweq.yaml --mode strict-p3`: `strict_p3_review_complete`.
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/v2-c4-shadoweq.yaml review-board/v2-c4-shadoweq-final-approval.md`: pass.
- `XDG_DATA_HOME=$(mktemp -d) bash scripts/verify-all.sh`: fails only on
  `model-routing-strict-p3-attestation-fixture.py`.
- `XDG_DATA_HOME=$(mktemp -d) python3 examples/model-routing-strict-p3-attestation-fixture.py`
  on `origin/main`: same failure, proving the full-suite failure is not a PR
  #168 regression.
