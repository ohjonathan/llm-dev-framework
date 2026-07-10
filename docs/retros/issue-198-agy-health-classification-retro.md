---
phase: E
role: retrospective
family: codex
deliverable_id: issue-198-agy-health-classification
status: completed
---

# Issue 198 Retrospective

## Goal

Stop misclassifying AGY startup failures as auth failures and use `--log-file` when available.

## Key decisions

- Shared AGY health logic in `scripts/_lib/agy-health.sh`.
- `agy auth status` is advertised-gated.
- `--log-file` is wrapper-owned and captured under `review-board/.raw/`.
- Direct Gemini CLI and active AGY fallback policy are refused.

## Testing

The extended AGY fixture now covers no auth-status command, log-file support, listener denial, sandbox filesystem denial, true auth failure, and retired fallback/direct-Gemini paths.

The final gate sweep passed shell syntax, shellcheck, manifest schema, changed-path scope, advisory falsification, D.6 gated approval, family dispatch pending-mode verification, and `bash scripts/verify-all.sh`.

## Residual risk

Strict-P3 certification is not claimed for this run because external family CLIs were unavailable in the environment.
