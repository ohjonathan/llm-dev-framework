---
id: issue-190-provider-limited-fallback-receipt-generator-B.3-canonical-verdict
deliverable_id: issue-190-provider-limited-fallback-receipt-generator
phase: B.3
role: meta-consolidator
family: codex
status: completed
evidence_labels_used: [static-inspection, orchestrator-preflight]
---

## Summary

B.1 did not reach strict-P3 because the Gemini alignment and Claude peer seats halted in this environment. The Codex adversarial review produced two evidence-backed blockers. Both blockers are preserved and closed by the Phase A-r2 spec revision.

## Preserved blockers

- **ID:** B1-CODEX-ADV-1
  **Finding:** The spec's original zero-attempt and failed-dispatch receipt semantics conflicted with the current verifier contract. The verifier rejects fallback receipts without a legitimate external/API attempt and accepts only completed/fallback-complete rows for fallback matching.
  **Disposition:** Preserved. Phase A revised the spec to require a generator-owned dispatch bundle with a failed external-cli attempt row plus a provider-limited-fallback-complete row, or an equivalent bundle derived from `--from-failed-dispatch`.

- **ID:** B1-CODEX-ADV-2
  **Finding:** Issue #190 requires a negative fixture proving the generator refuses strict-P3 candidate emission; the original spec and manifest did not name that fixture.
  **Disposition:** Preserved. Phase A revised the spec and manifest to require the `strict-request` negative fixture.

## Should-fix

- Closed in A-r2: the manifest now gates the strict-request negative fixture and names the broader negative fixture script contract.

## Verdict

approve
