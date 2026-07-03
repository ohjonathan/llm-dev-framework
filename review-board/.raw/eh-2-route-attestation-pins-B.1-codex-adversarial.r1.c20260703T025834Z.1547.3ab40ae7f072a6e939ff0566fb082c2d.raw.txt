---
phase: B.1
role: adversarial
family: codex
deliverable_id: eh-2-route-attestation-pins
status: completed
---

| ID | Severity | Finding | Evidence |
|---|---:|---|---|
| EH2-B1-STOP-001 | STOP/escalate | Module-level trust predicate issue: `validate_attestation_record()` accepts malformed `prompt_sha256` / `artifact_sha256` values when record, live_probe, and sidecar agree on the same non-SHA strings. That makes same-capture binding equality pass without SHA-shaped bindings. I am not proposing a module change under this review. | `_same_hash()` only compares normalized strings at [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_attestation.py:93); live_probe/sidecar bindings use it at [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_attestation.py:281). Local probe returned `True` for `prompt_sha256: not-a-sha` and `artifact_sha256: also-not-a-sha`. |
| EH2-B1-001 | High | Fixture coverage also does not isolate sidecar YAML content binding from live_probe binding. Existing sidecar negatives cover sidecar hash mismatch and record/live_probe capture mismatch, but not “sidecar content mismatches while `evidence_artifact_sha256` is recomputed valid.” | Validator checks sidecar fields at [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_attestation.py:288); fixture sidecar negatives are hash mismatch and shared capture mismatch at [route-attestation-profile-fixture.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-attestation-profile-fixture.py:368). |

## Verdict
Reject

STOP/escalate. The fixture passes locally (`python3 examples/route-attestation-profile-fixture.py`), and it now covers the prior full-tuple/parser/provider-config gaps, but I cannot certify EH-2 while the reviewed library predicate accepts malformed same-capture hash bindings. No files were edited.
