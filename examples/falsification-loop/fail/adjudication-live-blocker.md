---
artifact_kind: falsification-adjudication
stage: post_board
manifest_path: examples/falsification-loop/pass/manifest-v210-clear.yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
status: open
---

# Post Board Falsification Adjudication

## Boundary

This artifact records local implementation-orchestrator dispositions for advisory falsification findings.

## Finding dispositions

| Finding ID | Disposition | Status | Rationale | Evidence | Follow-up |
| --- | --- | --- | --- | --- | --- |
| FAL-1 | accepted-blocker | open | The repro still breaks the D.6 invariant. | `bash repro.sh` exits nonzero. | D.4 fix required |
