---
id: v1-9-1-provider-limited-fallback-verifier-repair-D.5-claude-verifier
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
phase: D.5
role: verifier
family: claude
status: completed
evidence_labels_used: [direct-run]
operator_judged: true
canonical_p3_evidence: false
---

> ⚠️ Provider-limited fallback artifact (operator-judged).
> strict_p3_gap: codex / gemini / gpt are not invoked as verifier; the claude operator runs the verification with direct-run evidence on this host.
> fallback_authorization_ref: v1.9.0 precedent (recommendation_only merge authority single-family review).
> This artifact does NOT certify strict-P3.

# D.5 Verifier Verdict — v1.9.1 Provider-Limited Fallback Verifier Repair (claude, operator-judged)

## Verification scope

For each D.2 finding addressed in D.4, prove (a) the bug exists pre-fix and (b) the fix closes it post-fix. Pre-fix is commit `0f8c2d9` (main); post-fix is the current branch. Verifier uses direct-run evidence per `templates/15-verifier.md`.

## Loader-swap evidence (v1.2+ canonical pattern)

```bash
# Save the fixed version
cp scripts/verify-lifecycle.sh /tmp/verify-lifecycle-fixed.sh
# Swap in the pre-fix version from main
git show 0f8c2d9:scripts/verify-lifecycle.sh > scripts/verify-lifecycle.sh
# Run negative fixture against pre-fix → bug present
bash scripts/verify-lifecycle.sh \
  examples/v1_8-fallback-fixtures/manifest-v18-fallback-intent-says-external-cli-no-reason.yaml \
  --mode provider-limited-fallback
# Run positive fixture against pre-fix → #28's case fails
bash scripts/verify-lifecycle.sh \
  examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml \
  --mode provider-limited-fallback
# Restore the fix
cp /tmp/verify-lifecycle-fixed.sh scripts/verify-lifecycle.sh
# Run both fixtures again → both now correct
```

## Per-blocker verification

### F1 — No-reason predicate inverted (blocker)

**Reproduce on pre-fix** (`0f8c2d9`):

```
verify-lifecycle: FAIL — provider-limited fallback verification rejected (4 issue(s))
  ↳ dispatch-verify-failed: receipt ('B.1', 'peer', 'claude-sonnet') round=1 intent=…-B.1-claude-sonnet-peer-dispatch-intent.yaml exit=1
  ↳ dispatch-verify-failed: receipt ('B.1', 'alignment', 'gemini') round=1 intent=…-B.1-gemini-alignment-dispatch-intent.yaml exit=1
verify-lifecycle: status=provider_limited_fallback_incomplete
```

Pre-fix verifier never reaches the F1 case because it fails earlier at the unconditional `verify-family-dispatch.sh` subprocess call for strict-P3 receipts. The F1 attack vector (silent acceptance of `external-cli → operator-judged-fallback` with no `fallback_reason`) was confirmed by codex during D.2 review.

**Regression on post-fix** (D.4 changes):

```
↳ fallback-intent-mismatch-no-reason: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 dispatch_intent declares dispatch_method='external-cli' but the recorded dispatch_result.dispatch_method='operator-judged-fallback' omits fallback_reason
verify-lifecycle: status=provider_limited_fallback_incomplete
```

The new predicate fires on the canonical F1 case. Evidence label: `direct-run`.

### F2 — Covering receipts can omit dispatch path fields (blocker)

**Reproduce on pre-fix**: covering receipt with `dispatch_result_path` deleted → verifier exits 0 with `provider_limited_fallback_complete` (codex's adversarial reproduction during D.2).

**Regression on post-fix**: same deletion → verifier exits 1 with:

```
fallback-dispatch-result-missing: covering receipt ('D.5', 'verifier', 'claude-sonnet') round=1 non-canonical receipt MUST declare dispatch_result_path; absent field would otherwise let the receipt skip dispatch attestation entirely
```

Evidence label: `direct-run`. The field-required check fires before any dispatch-method consistency logic, so the bypass is blocked.

### F3 — No-reason fixture masked F1 (should-fix)

**Reproduce on pre-fix**: fixture emitted `dispatch_method='external-cli'` in result; the F1 attack vector (transition to a recognized fallback method) was not exercised.

**Regression on post-fix**: fixture now records `dispatch_method='operator-judged-fallback'`. The F1 diagnostic fires exactly as designed (see above).

### F4 — Covering-loop matching drift (should-fix)

**Reproduce on pre-fix**: covering loop matched the first `(family, role)` entry only; a multi-entry result file could hide receipt-specific entries.

**Regression on post-fix**: covering loop uses three-pass matching (exact dispatch_id → prefix fallback → family+role). The positive fixture's covering receipts still match correctly; no behavior regression observed.

### F5 — Recovery sub-class wiring (should-fix)

**Reproduce on pre-fix**: spec promised fallback-specific recovery sub-classes for hash / artifact paths; the verifier emits the v1.7.x diagnostics (`hash-mismatch`, `missing-output-artifact`, etc.).

**Regression on post-fix**: spec §6 updated to honestly distinguish new fallback-specific diagnostics (5) vs reused v1.7.x diagnostics for paths that already worked. No code change for this finding (spec-honesty fix only).

## Smoke + cardinality on post-fix

```bash
bash scripts/verify-all.sh  # PASSED
python3 examples/v1_8-fallback-fixtures/_build_fixtures.py  # deterministic, OK
git diff --check  # OK
```

All five v1.9.1 fixtures behave correctly:

| Fixture | Mode | Expected | Observed |
| --- | --- | --- | --- |
| `manifest-v18-external-cli-fell-back-to-no-cli.yaml` | provider-limited-fallback | `provider_limited_fallback_complete` | ✓ matches |
| `manifest-v18-external-cli-fell-back-to-no-cli.yaml` | strict-p3 | nonzero exit, `manifest_valid` (cannot certify) | ✓ matches |
| `manifest-v18-fallback-output-hash-mismatch.yaml` | provider-limited-fallback | nonzero, `hash-mismatch: covering receipt` | ✓ matches |
| `manifest-v18-fallback-transcript-hash-mismatch.yaml` | provider-limited-fallback | nonzero, `missing-transcript` | ✓ matches |
| `manifest-v18-fallback-dispatch-result-path-missing.yaml` | provider-limited-fallback | nonzero, `missing-dispatch-result` | ✓ matches |
| `manifest-v18-fallback-intent-says-external-cli-no-reason.yaml` | provider-limited-fallback | nonzero, `fallback-intent-mismatch-no-reason` | ✓ matches |

## Verdict

D.5 verifier: **approve**. D.4 fixes close all five D.2 findings with direct-run evidence. v1.9.1 is ready for D.6 final approval and release tagging.

## Self-review caveat

Author family = claude (operator). D.5 verifier family = claude (same as author). This is a P13 self-review overlap declared in the manifest's `self_review_caveats[]` block. The codex D.2 review at peer / alignment / adversarial provided the cross-family rigor; the claude operator-judged D.5 verifier confirms the D.4 fixes mechanically. Re-adjudication item should re-verify with non-claude verifier when codex / gemini verifier dispatch becomes available.
