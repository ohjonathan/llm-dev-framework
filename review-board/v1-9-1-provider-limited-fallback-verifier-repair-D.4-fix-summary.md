---
id: v1-9-1-provider-limited-fallback-verifier-repair-D.4-fix-summary
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
phase: D.4
type: fix-summary
status: completed
date: 2026-05-23
---

# D.4 Fix Summary — v1.9.1 Provider-Limited Fallback Verifier Repair

D.2 codex review surfaced five findings (2 blockers, 3 should-fix). All five are addressed here.

## Fix table

| ID | Severity | Fix location | Fix description |
| --- | --- | --- | --- |
| F1 | blocker | [scripts/verify-lifecycle.sh](../scripts/verify-lifecycle.sh) per-receipt loop + covering-receipt loop | Replaced the inverted no-reason predicate. The new check fires whenever `intent_method == 'external-cli'` and `fallback_reason` is empty, regardless of whether `result_method` is a recognized fallback method. Two diagnostic paths: (a) `external-cli → non-CLI result` without reason; (b) `external-cli → external-cli` on a fallback receipt without reason (internally inconsistent). |
| F2 | blocker | [scripts/verify-lifecycle.sh](../scripts/verify-lifecycle.sh) covering-receipt loop | Added required-field check at the top of the dispatch-path block. A non-canonical (fallback / operator-judged) receipt that omits `dispatch_intent_path` or `dispatch_result_path` now fails with `fallback-dispatch-intent-missing` / `fallback-dispatch-result-missing`. Previously such receipts silently bypassed the dispatch attestation path entirely. |
| F3 | should-fix | [examples/v1_8-fallback-fixtures/_build_fixtures.py](../examples/v1_8-fallback-fixtures/_build_fixtures.py) | The no-reason fixture now records `dispatch_method='operator-judged-fallback'` (a recognized fallback method) with empty `fallback_reason`. The original fixture used `dispatch_method='external-cli'` in the result, which is the wrong adversarial vector for the F1 check. |
| F4 | should-fix | [scripts/verify-lifecycle.sh](../scripts/verify-lifecycle.sh) covering-receipt loop | Aligned covering-loop matching with expected-loop matching: now derives `dispatch_id` from `run_id` sans trailing `-<role>` and tries (a) exact `dispatch_id` match, (b) legacy prefix fallback, (c) `(family, role)` only as final fallback. A multi-entry result file no longer hides receipt-specific entries. |
| F5 | should-fix | [docs/specs/v1.9.1-provider-limited-fallback-verifier-repair-spec.md](../docs/specs/v1.9.1-provider-limited-fallback-verifier-repair-spec.md) § 6 | Updated the recovery-class table to honestly reflect which diagnostics are NEW (the five fallback-specific ones for the dispatch_method consistency check) vs which REUSE existing v1.7.x diagnostics (hash-mismatch, missing-output-artifact, missing-transcript, missing-dispatch-result, fallback-disclosure-*). The spec previously implied all paths would emit new fallback-specific names; the reality is that the dispatch-method consistency check is the only genuinely new check that needed new diagnostics. The other paths already emitted honest, informative diagnostics; renaming them would be churn. |

## Adversarial reproductions (direct-run evidence)

### F1 reproduction (pre-fix → post-fix)

Pre-fix (commit `0f8c2d9`): positive fixture's D.5 result strips `fallback_reason` → verifier exits 0 with `provider_limited_fallback_complete`. (Reproduced by codex during D.2 review.)

Post-fix (D.4 commit): same modification → verifier exits 1 with:

```
fallback-intent-mismatch-no-reason: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 dispatch_intent declares dispatch_method='external-cli' but the recorded dispatch_result.dispatch_method='operator-judged-fallback' omits fallback_reason
```

### F2 reproduction (pre-fix → post-fix)

Pre-fix: covering receipt with `dispatch_result_path` field deleted → verifier exits 0 with `provider_limited_fallback_complete`.

Post-fix: same modification → verifier exits 1 with:

```
fallback-dispatch-result-missing: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 non-canonical receipt MUST declare dispatch_result_path; absent field would otherwise let the receipt skip dispatch attestation entirely
```

## Regression checks

- All five v1.9.1 fixtures continue to behave correctly: 1 positive `provider_limited_fallback_complete`, 4 negatives `provider_limited_fallback_incomplete` with their expected recovery sub-classes.
- All v1.8 fixtures continue to pass / fail correctly under `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`.
- `bash scripts/verify-all.sh` PASSED.

## Out-of-scope (recorded for follow-up if surfaced again)

- The v1.8 fixture's synthetic `fixture-dispatch-intent.yaml` / `fixture-dispatch-result.yaml` uses the lifecycle-receipt-inventory schema's `intents:` / `results:` keys, not `verify-family-dispatch.sh`'s `dispatches:` key. This is a pre-existing structural shortcut that requires `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification` to bypass for strict-P3 receipts. Refactoring the fixture to satisfy both verifiers without the env guard is out of scope for v1.9.1.
