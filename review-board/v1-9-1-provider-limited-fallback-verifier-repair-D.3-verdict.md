---
id: v1-9-1-provider-limited-fallback-verifier-repair-D.3-verdict
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
phase: D.3
type: canonical-verdict
status: completed
date: 2026-05-23
---

# D.3 Canonical Verdict — v1.9.1 Provider-Limited Fallback Verifier Repair

## Consolidation mode

External (single-family three-role codex review at D.2). No cross-lens conflicts surfaced — peer, alignment, and adversarial lenses each found subsets of the same five findings. Fast-path consolidation acceptable because all three lenses arrived at the same `reject` verdict with overlapping evidence.

## Preserved blockers

| ID | Severity | Lens | Description | D.4 disposition |
| --- | --- | --- | --- | --- |
| F1 | blocker | peer + adversarial | No-reason predicate inverted: `external-cli → operator-judged-fallback` with no `fallback_reason` passed silently. | Fixed in D.4. New predicate fires whenever intent is `external-cli` and `fallback_reason` is empty, regardless of result `dispatch_method`. |
| F2 | blocker | adversarial | Covering receipts could omit `dispatch_intent_path` / `dispatch_result_path` entirely and skip the new check; discharge still counted them as fallback coverage. | Fixed in D.4. New `fallback-dispatch-intent-missing` / `fallback-dispatch-result-missing` diagnostics fire when the field is absent on a non-canonical receipt. |
| F3 | should-fix | alignment | No-reason fixture emitted `dispatch_method='external-cli'` in result instead of a recognized fallback method, masking F1. | Fixed in D.4. Fixture now records `dispatch_method='operator-judged-fallback'` with `fallback_reason=""`; verifier fires `fallback-intent-mismatch-no-reason` as promised. |
| F4 | should-fix | peer + alignment | Covering-loop matching used `(family, role)` only; expected-loop derives `dispatch_id`. Multi-entry result files could hide receipt-specific entries. | Fixed in D.4. Covering loop now uses the same three-pass matching (dispatch_id exact / prefix fallback / family+role last resort). |
| F5 | should-fix | alignment | Promised fallback-specific recovery sub-classes were not wired for hash / missing-artifact paths; existing diagnostics fire instead. Transcript fixture filename said `hash-mismatch` but the test was path-missing. | Spec updated in D.4. Hash and missing-artifact diagnostics continue to use the v1.7.x names (intentional — they already work correctly); only the genuinely new dispatch_method consistency check gets new fallback-specific names. The transcript fixture's filename is honest re: path-missing vs hash-mismatch in the updated spec table. |

## Adversarial probes — re-tested under D.4

- `external-cli → operator-judged-fallback` with no `fallback_reason`: now fails with `fallback-intent-mismatch-no-reason`. Reproduced by stripping `fallback_reason` from the positive fixture's D.5 result.
- Covering receipt with missing `dispatch_result_path` field: now fails with `fallback-dispatch-result-missing`. Reproduced by deleting the field from a covering receipt.
- Strict-P3 receipts: still routed through `verify-family-dispatch.sh --require-complete` unchanged.
- v1.8 happy fixtures: continue to pass under `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification` (test-only env guard for the synthetic shared intent/result file shape).
- v1.8 negative fixtures: continue to fail with their pre-existing recovery classes.
- Full `verify-all.sh` suite: PASSED.

## Verdict

D.3 canonical verdict: **approve with D.4 fix landed**. All five D.2 findings addressed in D.4 (4 fixes + 1 spec-honesty update). Re-run of the positive fixture exits 0 with `provider_limited_fallback_complete`; all five v1.9.1 negative fixtures exit nonzero with their expected recovery classes.
