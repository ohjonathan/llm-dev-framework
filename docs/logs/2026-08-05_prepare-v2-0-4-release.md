---
id: log_20260805_prepare-v2-0-4-release
type: log
status: complete
event_type: release
source: codex
branch: codex/v2-0-4-release-prep
created: '2026-08-05'
---

# prepare-v2-0-4-release

## Goal

Prepare a reviewable `v2.0.4` patch-release candidate from immutable
`origin/main` commit `22381ae7`, without modifying the user's dirty control
checkout or publishing a tag before the release surfaces and gates land on
`main`.

## Key Decisions

- Selected **v2.0.4**, not v2.1.0. The post-v2.0.3 changes are additive
  reliability, control-plane, and preflight corrections; the repository still
  explicitly blocks a v2.1.0 tag on unresolved V2-I127 board debt.
- Kept PyPI out of the ceremony. This repository has no Python packaging
  metadata, and neither `llm-dev-framework` nor `llm-dev` is a PyPI project;
  the distributable is the Git tag consumed by the adopter installer.
- Preserved certification truth. Provider-limited and maintainer-waived Wave 1
  work remains HELD; #126, #214, and #246 remain open.
- Corrected the v2.0.3 historical release surface to record its published tag
  target `66425afb` instead of the stale pre-publication `TBD` posture.
- Used the repository's released-heading PR-window convention. The v2.0.4
  entry states that tag publication remains deferred until this prep change
  merges and the release gates pass on the merge commit.

## Release Scope

- PR #257: issue-closure Wave 0 inventory and handoff foundation.
- PR #258: fence-aware review-stream classification and AGY transcript
  recovery ordering (#198/#217).
- PR #259: transactional circuit-breaker spend ledger and partial concurrency
  evidence (#228/#246).
- PR #262: process-timeout EPERM handling and non-vacuous survivor fixture.
- PRs #260/#264: design-only evidence-location RFC, waiver record, and Wave 1
  control-plane closeout (#214).
- PR #272: presence-only AGY worker-route inventory and retired Gemini note.

## Testing

- PASS: `git diff --check`
- PASS: `bash scripts/verify-schema.sh`
- PASS: `bash scripts/verify-frontmatter.sh`
- PASS: `bash scripts/verify-version-bump.sh --allow-untagged-newest`
- PASS: `bash scripts/verify-version-bump.sh --remote --allow-untagged-newest`
- PASS: `scripts/llm-dev verify-live-docs`
- SKIP: `bash scripts/verify-shellcheck.sh` (`shellcheck` is not installed on
  this host; the verifier's documented soft-skip path was used).
- PASS: `bash scripts/verify-all.sh` (the aggregate gate reported only the
  same ShellCheck skip and the operator-opt-in Neuralwatt/OpenCode live probe
  skip; static and fixture coverage for both release areas passed).
