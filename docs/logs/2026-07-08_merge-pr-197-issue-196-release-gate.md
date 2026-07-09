---
id: log_20260708_merge-pr-197-issue-196-release-gate
type: log
status: active
event_type: release
source: codex
branch: codex/issue-196-verify-all-release-gate
created: 2026-07-08
---

# Merge PR 197 issue 196 release gate

## Goal

Archive maintainer approval to merge PR #197, then merge the Issue #196
release-gate fix into `main` and clean up the PR branch/worktree.

## Key Decisions

- Treated maintainer approval as authorization to mark the draft PR ready
  for review and merge PR #197.
- Kept the final Ontos archive entry inside PR #197 before merge so the
  release-gate closure record travels with the code change.
- Preserved the default release-gate contract: `verify-all.sh` now passes by
  default with the live Neuralwatt/OpenCode probe skipped unless explicitly
  enabled.
- Accepted Gemini/GLM follow-up feedback as blocking and hardened
  `is_temp_or_mock_exec_path` before merge.

## Changes Made

- Fixed the historical GLM stderr redaction bundle gate failures by pinning
  the legacy exemption set.
- Moved the Neuralwatt/OpenCode live probe behind an explicit opt-in while
  retaining the local fixture gate for the dispatch semantics.
- Added issue-specific regression fixtures for strict-P3 route attestation,
  live-probe gating, audit-only failed attempts, and executable temp/mock
  path detection.
- Hardened executable path detection so parent traversal and symlink targets
  resolving to `/tmp`, `/private/tmp`, or `mock_bin` are rejected while real
  in-repo fixture binaries remain allowed.
- Recorded the verification evidence in the Issue #196 session log.

## Alternatives Considered

- Merging the first green PR revision was rejected after Gemini/GLM review
  found a temp-path bypass.
- Keeping the Neuralwatt/OpenCode probe live by default was rejected because
  it makes the release gate depend on local external-service credentials.
- Skipping the final archive entry was rejected because `AGENTS.md` asks for
  session archival before cleanup.

## Impacts

- PR #197 makes `verify-all.sh` usable as the v2.0.1 release gate again.
- The live Neuralwatt/OpenCode probe remains available for explicit runs but
  no longer blocks default release readiness.
- The executable-path guard now fails closed on temp/mock escapes without
  breaking legitimate fixture binaries in temporary checkouts.
- No v2.0.1 release tag or GitHub release is created by this merge step.

## Testing

- `bash -n scripts/verify-family-dispatch.sh`
- `python3 examples/verify-family-dispatch-exec-path-fixture.py`
- `python3 examples/verify-family-dispatch-audit-failure-fixture.py`
- `python3 examples/model-routing-strict-p3-attestation-fixture.py`
- `bash examples/model-routing-live-probe-gate-fixture.sh`
- `git diff --check`
- `git diff --cached --check`
- `bash scripts/verify-all.sh` passed with only the expected
  `model-routing-neuralwatt-opencode-live-probe.py` skip.
