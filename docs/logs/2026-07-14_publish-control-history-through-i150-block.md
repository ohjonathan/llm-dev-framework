---
id: log_20260714_publish-control-history-through-i150-block
type: log
status: complete
event_type: chore
source: cli
branch: codex/control-history-i150-block
created: '2026-07-14'
concepts:
  - control-history
  - sequencing
  - i150-token
---

# Publish control history through the i150-token block

## Summary

Prepared an isolated publication branch for the canonical control history
between merged PR #222 and the `i150-token` author-readiness block. Reconciled
the top-level roadmap with the authoritative sequencing tracker without
changing any slice disposition or opening new execution.

## Goal

Publish the existing, ordered control record through commit `8507ca44` in a
dedicated PR so later amendments can be based on truthful current state rather
than a synthetic or stale tracker snapshot.

## Changes Made

- Preserved the 18 canonical control commits after
  `origin/main@5bdace4d`, including the `i198-remediation`, `grandfather`, and
  `i150-token` handoffs and terminal records.
- Updated `ROADMAP.md` to match the sequencing tracker: `i198-remediation` and
  `grandfather` are `maintainer_deferred`, and sequential control is blocked
  at `i150-token` before Phase 0/A.
- Kept unrelated benchmark work from the dirty root checkout outside the
  branch by using an isolated worktree at exact pre-amendment tip `8507ca44`.

## Key Decisions

- Publish the control history separately from the Move-5 amendment so the
  amendment PR does not absorb 18 unrelated predecessor commits.
- Preserve exact ancestry rather than synthesizing a squashed tracker state;
  the intermediate commits carry the provenance for every disposition.
- Do not merge, close issues, resume `i150-token`, or authorize any fallback,
  implementation, board, tag, or release action.

## Alternatives Considered

- Rebase PR #224 onto local `main`: rejected because it would make the full
  control history an undeclared part of that amendment PR.
- Copy the current tracker onto remote `main` without its commits: rejected
  because it would publish claims whose stepwise provenance is absent.
- Force-rewrite PR #224 in place: rejected because it would discard reviewable
  branch history while leaving the publication-order problem unresolved.

## Impacts

- The control-history PR becomes the required base for the concise replacement
  Move-5 amendment PR.
- GitHub `main` remains unchanged until a separate maintainer merge decision.
- The blocked `i150-token` execution order and all maintainer-deferred states
  remain unchanged.

## Testing

- `git diff --check origin/main..HEAD` and worktree `git diff --check` — pass.
- `bash scripts/verify-frontmatter.sh` — pass.
- `bash scripts/verify-portability.sh` — pass.
- `bash scripts/verify-tokens.sh` — pass with the existing unused
  `<AUTHOR_RISK_LEVEL>` warning.
- `bash scripts/verify-all.sh` — pass; the opt-in
  `model-routing-neuralwatt-opencode-live-probe.py` remained skipped.
- A direct no-subcommand invocation of
  `scripts/verify-authoring-constraints.py` returned its expected usage error;
  its registered subcommand fixtures passed in `verify-all`.
