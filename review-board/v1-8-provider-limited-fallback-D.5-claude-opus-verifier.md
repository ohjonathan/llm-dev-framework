---
id: v1-8-provider-limited-fallback-D.5-claude-opus-verifier
deliverable_id: v1-8-provider-limited-fallback
phase: D.5
role: verifier
family: claude-opus
status: completed
evidence_labels_used: [direct-run]
provider_limited_fallback: true
canonical_p3_evidence: false
strict_p3_gap: "codex CLI harness-blocked (FW-DEFICIENCY-001); Gemini not invoked; single-session orchestrator lifecycle"
fallback_authorization_ref: "user-authorized in-session orchestrator prompt at docs/handoffs/2026-05-21-v1.8-provider-limited-fallback-orchestrator-prompt.md"
---

> ⚠️ Provider-limited fallback verifier artifact.
> strict_p3_gap: codex CLI harness-blocked (FW-DEFICIENCY-001); Gemini
> not invoked; single-session orchestrator lifecycle.
> fallback_authorization_ref: docs/handoffs/2026-05-21-v1.8-provider-limited-fallback-orchestrator-prompt.md
> This artifact does NOT certify strict-P3.

# D.5 Verifier — v1.8 Provider-Limited Fallback Lifecycle Mode (self-verifier, claude-opus)

## Verification scope

This is a same-family same-session self-verifier. Cross-provider D.5
dispatch (codex / gemini) was unavailable per the manifest's
`p3_exception` block. The verification below records the mechanical
checks that ran and the artifacts they covered; it does NOT substitute
for a canonical cross-family D.5 verifier.

## Mechanical checks (Test Plan)

All four standard checks pass on `codex/v1.8-provider-limited-fallback`
HEAD:

```
$ bash scripts/verify-shellcheck.sh
verify-shellcheck: OK (38 scripts clean at severity=warning)

$ bash scripts/verify-version-bump.sh
verify-version-bump: OK (CHANGELOG latest '1.5.1' ∈ enum [...]; all 10 historical version(s) preserved)

$ bash scripts/verify-all.sh
... verify-all: PASSED

$ git diff --check
git diff --check: clean
```

## Fixture matrix (16 v1.8.0 + 12 v1.7.x preserved)

`scripts/verify-all.sh` wires the new v1.8.0 fixture loops. Latest
exit codes:

**v1.8.0 fallback fixtures (8 cases):**

| # | Fixture                                                          | Mode                          | Expected | Got |
|---|------------------------------------------------------------------|-------------------------------|----------|-----|
| 1 | manifest-v18-valid-fallback.yaml                                 | provider-limited-fallback     | 0        | 0   |
| 2 | manifest-v18-valid-fallback.yaml                                 | strict-p3                     | 1        | 1   |
| 3 | manifest-v18-missing-blockage-evidence.yaml                      | provider-limited-fallback     | 1        | 1   |
| 4 | manifest-v18-missing-re-adj.yaml                                 | provider-limited-fallback     | 1        | 1   |
| 5 | manifest-v18-operator-judged-clean.yaml                          | provider-limited-fallback     | 0        | 0   |
| 6 | manifest-v18-operator-judged-missing-disclosure.yaml             | provider-limited-fallback     | 1        | 1   |
| 7 | manifest-v18-mechanical-stub-only.yaml                           | provider-limited-fallback     | 1        | 1   |
| 8 | manifest-v18-blocked-family-unknown-ref.yaml                     | provider-limited-fallback     | 1        | 1   |

**Re-adjudication queue fixtures (5 cases):**

| # | Fixture                                                          | Expected | Got |
|---|------------------------------------------------------------------|----------|-----|
| 1 | manifest-re-adj-valid-pending.yaml                               | 0        | 0   |
| 2 | manifest-re-adj-missing-artifact.yaml                            | 1        | 1   |
| 3 | manifest-re-adj-unknown-family.yaml                              | 1        | 1   |
| 4 | manifest-re-adj-closed-without-reason.yaml                       | 1        | 1   |
| 5 | manifest-re-adj-superseded-without-ref.yaml                      | 1        | 1   |

**Backward compatibility (v1.7.x preserved):** All 12 existing
`examples/lifecycle-receipt-fixtures/manifest-*.yaml` fixtures preserve
their declared exit codes byte-for-byte under `verify-all.sh`. All
v1.7.1 fixture loops (`v1_7_1-adopter-root-containment-fixture.py`,
`v1_7_1-gemini-workspace-fixture.py`, `v1_7_1-hygiene-exemption-fixture.py`,
`v1_7_1-required-phase-clarity-fixture.py`, `v1_7_1-verify-staging-fixture.sh`)
pass unchanged.

## Watch-item re-attestation

The watch-item `provider-limited fallback must never be claimed as
strict P3` is preserved at every artifact:

- The verify-lifecycle.sh cross-mode invariant rejects strict-P3 mode
  for any manifest with `fallback_evidence_mode != strict_p3`.
- D.6 template 07 mandates exactly one certification statement;
  strict-P3 + fallback simultaneously fail the gate.
- The receipt 4-way XOR rejects any receipt with two category booleans
  true simultaneously.
- `provider_limited_review_exception.strict_p3_certified` schema-enforced
  to be literal `false`.

## Verdict

approve

The implementation matches the v1.8.0 spec atom. Every mechanical
check passes. Backward compatibility holds for v1.0.0 – v1.7.1
manifests, receipts, and fixtures. The slice does NOT carry strict-P3
certification because the D.5 verifier itself is a same-family same-
session self-verifier under the v1.5.1 warning-only `p3_exception`
form. A future slice can re-adjudicate this judgment via the
re-adjudication queue when codex CLI access is restored.
