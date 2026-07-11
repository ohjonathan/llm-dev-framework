---
id: log_20260705_pr-168-shadow-equivalence-review
type: log
status: active
event_type: chore
source: cli
branch: codex/post-spine-backlog-implementation
created: 2026-07-05
---

# PR 168 shadow-equivalence review

## Summary

Reviewed PR #168 (`v2/w4-c4-shadow-equivalence`) for implementation quality,
C4 shadow-equivalence semantics, fixture coverage, verifier integration, and
strict-P3/D.6 evidence posture. Posted the full review as a GitHub PR comment:
https://github.com/ohjonathan/llm-dev-framework/pull/168#issuecomment-4886343090

## Goal

Provide a thorough implementation/code-quality review for PR #168 and post the
review as a PR comment.

## Key Decisions

- Treated `compare_projections(...)` as an API surface that must enforce the
  same fail-closed recovery-state invariant as `compare_run(...)`.
- Reported a blocking gap: explicit `recovery_states={}` is accepted for
  non-empty projections, allowing terminal-unrecoverable byte-equal stores to
  pass and partial stores to report complete.
- Classified unrelated `verify-all.sh` failures in model-routing/live-probe
  areas as non-C4 validation notes rather than C4 implementation findings.

## Alternatives Considered

- Posting only a high-level comment was rejected because the bug has a small,
  reproducible API-level bypass and deserved exact file/line feedback.
- Treating full `verify-all.sh` failures as PR blockers was not done because
  the failures were outside the changed C4 implementation path and included a
  local OpenCode CLI/data-dir fault.

## Impacts

- PR #168 has one blocking C4 API invariant issue to fix before the
  shadow-equivalence implementation should be considered complete.
- Suggested fix: require recovery-class coverage for every compared run ID,
  permit `{}` only for empty comparisons, and add regressions for empty/missing
  recovery maps over terminal-unrecoverable and partial-store fixtures.

## Changes Made

- Created an isolated detached worktree for PR #168 under `/tmp`.
- Ran targeted C4, metadata, portability, strict-P3/D.6, static compile, and
  full-repo verification commands.
- Posted the PR review comment with finding, repro, fix recommendation, and
  validation matrix.
- Archived this session log.

## Testing

- `git diff --check origin/main...HEAD`: pass.
- `python3 -m py_compile scripts/_lib/shadow_equivalence.py examples/v2-wave4-c4-shadow-equivalence-fixtures.py examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py`: pass.
- `python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py`: pass.
- `bash scripts/verify-c4-shadow-equivalence.sh`: pass.
- `bash scripts/verify-frontmatter.sh`: pass.
- `bash scripts/verify-portability.sh`: pass.
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/v2-c4-shadoweq.yaml review-board/v2-c4-shadoweq-final-approval.md`: pass.
- Reproduction script showed `terminal-unrecoverable: passed=True partial=False blockers=0`
  and `partial-store: passed=True partial=False blockers=0` when direct callers
  pass `recovery_states={}`.
- `bash scripts/verify-all.sh`: failed on `model-routing-neuralwatt-opencode-live-probe.py`
  and `model-routing-strict-p3-attestation-fixture.py`; C4 verifier passed
  within the full run.
