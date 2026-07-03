---
phase: D.2
role: peer
family: glm
deliverable_id: i143-sha-binding
status: completed
---

# i143 Peer Review - D.2 Code

## Findings

The module adds `SHA_RE` shape guards at exactly the three named locations in the binding loop: the record-expected value, the live-probe actual, and the sidecar actual — each emitting a distinct, fail-closed problem string. The guards accumulate (never short-circuit), so prior acceptance/rejection paths are untouched.

Confirming the malformed-but-consistent regression: with record, live-probe, and sidecar all carrying `"not-a-sha"`, `_same_hash` returns True (prefix-stripped equality of identical strings), so pre-fix this case produced zero problems. The new `SHA_RE` rejections are the only thing that flips it to fail. The EH2-B1-001 forgery recomputes the sidecar file hash so the file-binding passes, leaving only the field-binding mismatch to trip — the test correctly asserts both the present failure and the absent file-mismatch, exercising the module rather than fixture scaffolding.

The prefix-vs-bare equivalence positive holds: bare 64-hex and `sha256:`-prefixed 64-hex both match `SHA_RE` and `_same_hash` strips the prefix, so capture-binding remains consistent. No shape pre-existing checks elsewhere covered `prompt_sha256`/`artifact_sha256` (only `endpoint_origin_hash` and `evidence_artifact_sha256` were shaped), so no prior rejection is weakened and no new acceptance is silently introduced.

Scope is confined to the binding loop and the fixture; `route_trust.py` is external to this diff per the coordinator's facts.

## Verdict

Approve
