---
id: issue-198-agy-health-classification-spec
type: spec
deliverable_id: issue-198-agy-health-classification
phase: A
role: spec-author
family: codex
status: completed
---

# Issue 198 AGY Health Classification Spec

## Overview

Issue #198 fixes AGY health reporting and dispatch behavior. The framework must
not collapse local listener denial, sandbox filesystem denial, flag drift, and
true auth failure into a generic "auth broken" diagnosis. The wrapper must also
use AGY's `--log-file` when available so captures land under framework-owned
`review-board/.raw/` paths.

## Requirements

1. Share AGY help and stream classification between `scripts/cli-probe.sh` and
   `scripts/dispatch-family-review.sh`.
2. Detect `--print`, `--print-timeout`, and `--log-file` as exact long flags.
3. Invoke `agy auth status` only when `agy --help` advertises a stable
   `auth status` command. If absent, record `UNOBSERVABLE_NO_STATUS_COMMAND`
   and do not classify auth as failed.
4. Classify captured AGY streams and AGY log files into:
   `local-listener-blocked`, `sandbox-filesystem-denied`, `auth-unavailable`,
   and `flag-drift`.
5. Recommend `agy auth login` only for auth-shaped output.
6. Preserve retired Gemini behavior: no direct Gemini CLI dispatch, no
   AGY-to-Gemini fallback, and no accepted
   `execution_cli_fallback.allowed: true` dispatch policy.

## Design

Add `scripts/_lib/agy-health.sh` as the shared Bash helper. It provides exact
flag detection, advertised-auth-status detection, `--log-file` detection, and
stream classifiers used by both probe and dispatch code.

`scripts/cli-probe.sh` reports `--log-file` support and, when auth status is
not advertised, emits `UNOBSERVABLE_NO_STATUS_COMMAND` without invoking AGY
auth. When AGY auth status is advertised, probe captures stdout, stderr, and
optional AGY log output under `review-board/.raw/` before classifying.

`scripts/dispatch-family-review.sh` detects `--log-file` during AGY preflight,
passes `<capture-id>.agy.log` during auth preflight and dispatch, and records
AGY log path/hash/support fields in result entries. Startup failures observed
after dispatch become `agy_dispatch_fatal_class` values.

## Acceptance Criteria

- Extended AGY substrate fixture passes.
- No fixture calls `agy auth status` when help omits the stable command.
- `--log-file` appears in AGY dispatch argv when advertised.
- Listener bind denial records `local-listener-blocked`.
- Sandbox log/crash denial records `sandbox-filesystem-denied` and log
  mitigation metadata.
- Auth-shaped output records `auth-unavailable` and is the only class that
  recommends `agy auth login`.
- Direct Gemini override and active AGY fallback policy are refused.
