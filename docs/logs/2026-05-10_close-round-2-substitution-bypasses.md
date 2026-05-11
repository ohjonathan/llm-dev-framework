---
id: log_20260510_close-round-2-substitution-bypasses
type: log
status: active
event_type: address-pr-2-follow-up-cleanups
source: cli
branch: codex/bootstrap-development
created: 2026-05-10
---

# Address PR 2 follow-up cleanups

## Summary

Closed the low-risk follow-ups from the PR #2 round-2 review-board
cleanup pass. This was intentionally a small diagnostic and maintenance
patch after the substantive evidence-layer hardening landed.

## Changes Made

- Added stable `[CFS-NN]` rule-id prefixes to cross-family substitution
  diagnostics so fixtures and review-board harnesses can assert the rule
  id instead of coupling to prose wording.
- Updated the Gemini wrapper maintenance fixture to assert CFS rule ids
  for CFS-specific negative cases.
- Centralized the CFS authority path roots in one verifier tuple. The
  default remains deliberately narrow (`docs/logs`, `docs/decisions`);
  adopter forks with different decision-log layouts can audit that
  single tuple if they need a custom policy.
- Confirmed `has_operator_abort_provider_failure_evidence` no longer has
  the stale nonzero-exit disjunct from the prior implementation.
- Left manifest schema entries for `provider_failure_evidence`,
  `stdout_substantive`, and `operator_abort_record` deferred to release
  stamping per SC-1.4.x-09 instead of expanding the manifest contract in
  this PR.

## Testing

- `bash -n scripts/verify-family-dispatch.sh`
- `python3 -m py_compile examples/gemini-wrapper-maintenance-fixture.py`
- `python3 examples/gemini-wrapper-maintenance-fixture.py`
- `bash scripts/verify-family-dispatch.sh`
- `python3 /tmp/pr-2-adv-r2/harness_r2.py`
- `python3 /tmp/pr-2-adv-r2/harness_r2b.py`
- `bash scripts/verify-all.sh`
- `git diff --check`

## Key Decisions

- Keep CFS rule tokens append-only and prose-independent.
- Do not introduce environment-driven authority roots; that would make CI
  behavior depend on ambient state. A fork that needs different roots
  should change the audited tuple deliberately.
- Do not stamp schema/version fields ahead of the release cycle.

## Impacts

No change to CFS semantics. The verifier still fails closed on the
round-2 bypasses; diagnostics are now easier to assert stably.
