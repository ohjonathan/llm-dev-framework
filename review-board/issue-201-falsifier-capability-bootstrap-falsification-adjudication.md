---
artifact_kind: falsification-adjudication
stage: bootstrap
manifest_path: manifest/issue-201-falsifier-capability.yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
status: closed
---
# Bootstrap Falsification Adjudication

## Boundary

This artifact records implementation-orchestrator dispositions for advisory falsification findings. It is not review-family evidence, strict-P3 evidence, D.5 verification, D.6 approval, merge authority, or release authority.

## Finding dispositions

Use `No reproduced blockers found.` when the pass produced no finding requiring disposition. Otherwise fill the table below.

| Finding ID | Disposition | Status | Rationale | Evidence | Follow-up |
| --- | --- | --- | --- | --- | --- |
| FAL-BOOT-001 | accepted-blocker | closed | The first manifest draft omitted the attested GLM live-probe sidecar directory, so a real GLM dispatch would have violated the scope gate. | `manifest/issue-201-falsifier-capability.yaml` now permits `review-board/.route-attestation/issue-201-falsifier-capability*`; this was checked before any dispatch. | Run `verify-changed-path-scope.sh` after the GLM sidecar is written. |
