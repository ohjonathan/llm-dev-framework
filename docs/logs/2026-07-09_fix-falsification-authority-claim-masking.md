---
id: log_20260709_fix-falsification-authority-claim-masking
type: log
status: active
event_type: address-pr-199-falsification-feedback
source: cli
branch: codex/v2-i127-falsification-loop
created: 2026-07-09
---

# Fix falsification authority claim masking

## Summary

Addressed PR #199 falsification review feedback from GLM/Gemini. Both reviews
found the same verifier bug: a legitimate negated boundary sentence could mask a
nearby positive claim that advisory falsification was "approved" or "certified."

## Changes Made

- Reproduced the authority-claim masking failure as bundled negative fixtures.
- Tightened `verify-falsification-loop.sh` negation handling so only scoped
  sentence/clause-level negation can suppress an authority-claim match.
- Added regression fixtures for the adjacent-boundary and "No blockers.
  Falsification review is approved." bypasses.

## Testing

- `bash scripts/verify-falsification-loop.sh`
- `bash scripts/verify-falsification-loop.sh --path examples/falsification-loop/fail/adjudication-authority-claim-adjacent-boundary.md` fails as expected.
- `bash scripts/verify-falsification-loop.sh --path examples/falsification-loop/fail/adjudication-authority-claim-no-blockers.md` fails as expected.
- `bash scripts/verify-falsification-loop.sh --manifest examples/falsification-loop/pass/manifest-v210-clear.yaml --stage post_board`
- `bash scripts/verify-schema.sh --manifest manifest/v2-i127-advisory-falsification-review-loop.yaml`
- `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh --strict-p3 --skip-dispatch-verification --manifest examples/lifecycle-receipt-fixtures/manifest-v210-strict-happy-falsification.yaml examples/falsification-loop/d6/final-approval-v210-pass.md`

Push to PR #199 remained blocked by local GitHub CLI credential state: the stale
HTTPS token was invalid, SSH was not authorized, and a fresh device login did
not complete before timeout.
