---
id: log_20260524_address-pr-48-fallback-review-findings
type: log
status: active
event_type: fix
source: codex
branch: codex/v1-10-0-agy-fallback-contract
created: 2026-05-24
---

# address-pr-48-fallback-review-findings

## Summary

Addressed the two draft-blocking PR #48 review findings against the
v1.10.0 AGY Slice 5 fallback/default-flip branch.

## Goal

Close the verifier gap that let policy-authorized AGY fallback receipts skip
the active-restriction snapshot guard, and make the documented
`--expected-cli gemini` operator rollback path work for AGY intents without
misclassifying it as fallback.

## Root Cause

- The verifier treated `result.execution_cli == "agy"` as the only signal that
  AGY active-restriction receipt checks applied. Slice 5 fallback receipts run
  Gemini as the actual CLI, so forged fallback receipts with preferred
  `expected_cli: agy` could omit `intent_model_restrictions`.
- The dispatch wrapper accepted `--expected-cli gemini` up front but later
  cross-checked the intent as though command-line overrides could never differ
  from `intent.expected_cli`.

## Fix Applied

- Added an AGY policy-subject predicate in
  `scripts/verify-family-dispatch.sh` that covers both actual AGY receipts and
  fallback receipts whose `preferred_execution_cli` /
  `fallback_from_execution_cli` is AGY.
- Extended snapshot presence, credential-class, and snapshot recompute checks
  to that AGY policy subject, closing the missing-snapshot fallback bypass.
- Made the wrapper intent cross-check override-aware for explicit
  `--expected-cli` values.
- Added result provenance for explicit AGY-intent rollback:
  `expected_cli_override_applied: true`, `expected_cli: gemini`, and
  `intent_expected_cli: agy`.
- Taught the verifier to accept only that narrow Gemini-direct rollback
  receipt shape, while rejecting any attempt to combine override provenance
  with fallback provenance.
- Added executable regression coverage to
  `examples/v1_10_0-agy-substrate-fixture.py` for both findings and updated
  Slice 5 docs/fixture prose to match the implemented contract.

## Alternatives Considered

- A docs-only rollback clarification was rejected because the Slice 5 spec
  already stated that `--expected-cli` overrides the intent, and the wrapper
  allowlist advertised `--expected-cli gemini`.
- Gating fallback restriction checks only on `fallback_policy_applied: true`
  was rejected because ordinary AGY receipts still need the same guard; the
  policy-subject predicate keeps both paths under one rule.

## Impacts

- Fallback receipts can no longer launder an AGY-preferred restricted context
  by recording `execution_cli: gemini` and dropping the AGY policy snapshot.
- Operators can roll an AGY intent back to Gemini with `--expected-cli gemini`
  and receive verifier-accepted provenance that remains distinct from
  policy-authorized fallback.

## Testing

- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `python3 examples/v1_10_0-agy-substrate-fixture.py`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-frontmatter.sh`
- `git diff --check`
- `bash scripts/verify-all.sh`
