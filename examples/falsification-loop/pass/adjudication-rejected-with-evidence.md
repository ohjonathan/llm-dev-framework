---
artifact_kind: falsification-adjudication
stage: post_board
manifest_path: examples/falsification-loop/pass/manifest-v210-clear.yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
status: closed
---

# Post Board Falsification Adjudication

## Boundary

This artifact records local implementation-orchestrator dispositions for advisory falsification findings. It is not review-family evidence, strict-P3 evidence, D.5 verification, D.6 approval, merge authority, or release authority.

## Finding dispositions

| Finding ID | Disposition | Status | Rationale | Evidence | Follow-up |
| --- | --- | --- | --- | --- | --- |
| FAL-1 | rejected-invalid-invariant | rejected | The review attacked an invariant the manifest does not claim; the implementation preserves the documented retry-only contract. | Counter-check: `bash scripts/verify-falsification-loop.sh --manifest examples/falsification-loop/pass/manifest-v210-clear.yaml --stage post_board` exits 0 after correcting the invariant. | docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md |
