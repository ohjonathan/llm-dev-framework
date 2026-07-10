---
id: log_20260709_issue-198-agy-health-classification
type: log
status: active
event_type: fix
source: codex
branch: codex/issue-198-agy-health-classification
deliverable_id: issue-198-agy-health-classification
created: 2026-07-09
---

# issue-198-agy-health-classification

## Summary

Implemented issue #198 end to end on a clean worktree using PR #199's mandatory post-board advisory falsification loop. The change adds shared AGY health classification for probe and dispatch, captures wrapper-owned AGY logs when `--log-file` is advertised, and keeps retired direct-Gemini and AGY-to-Gemini fallback paths closed.

## Root Cause

AGY startup failures with different causes were being collapsed into auth-shaped diagnoses. The wrapper also had historical fallback contract language and fixtures that still implied direct Gemini execution could be used as a live recovery path.

## Fix Applied

Added `scripts/_lib/agy-health.sh` and wired it into `scripts/cli-probe.sh` and `scripts/dispatch-family-review.sh`. AGY auth status is invoked only when help advertises a stable `auth status` command; otherwise the state is `UNOBSERVABLE_NO_STATUS_COMMAND`. Listener, sandbox filesystem, auth, and flag-drift failures are classified separately, and only auth-shaped failures recommend `agy auth login`.

The issue #198 manifest, spec, tracker, review artifacts, falsification request/adjudication, D.6 gated approval, and retrospective were created. Existing AGY/Gemini docs and legacy fixtures were aligned with retired direct-Gemini behavior.

## Testing

Final verification passed for shell syntax, shellcheck, the extended AGY fixture, advisory falsification, schema, gate categories, changed-path scope, D.6 gated approval, family dispatch pending-mode verification, and `bash scripts/verify-all.sh` (repository live-probe skip preserved).

Lifecycle verification was run in the honest available modes. Strict-P3 remains `review_pending`, and provider-limited fallback remains `provider_limited_fallback_incomplete`, because external non-author family receipts were not available and were not fabricated.

## Key Decisions

- Used a dedicated worktree and branch from merge commit `a2832fb3`.
- Recorded provider/tool gaps without claiming strict-P3 certification.
- Treated the old AGY-to-Gemini fallback contract as historical receipt context only.

## Alternatives Considered

- Running `agy auth status` unconditionally was rejected because absent command support is unobservable, not proof of broken auth.
- Re-enabling Gemini fallback was rejected because Gemini CLI dispatch is retired for this framework path.

## Impacts

Probe and dispatch now report sharper AGY health classes, preserve wrapper-owned logs for investigation, and fail closed instead of recommending auth login for local listener or sandbox filesystem failures.
