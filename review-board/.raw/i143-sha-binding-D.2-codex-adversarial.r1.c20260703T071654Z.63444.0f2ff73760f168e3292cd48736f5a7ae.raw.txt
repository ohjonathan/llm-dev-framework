---
phase: D.2
role: adversarial
family: codex
deliverable_id: i143-sha-binding
status: completed
---

## Findings

No findings.

Scope checked: tracked diff vs `origin/main` is limited to `scripts/_lib/route_attestation.py` and `examples/route-attestation-profile-fixture.py`; `scripts/_lib/route_trust.py` has no diff.

The binding-loop checks are type-strict before normalization, cover record expected, `live_probe` actual, and sidecar actual with distinct problem strings, and still preserve bare vs `sha256:` equivalence through `_same_hash`.

Fixture helper `rebind_sidecar` writes a real sidecar under the temp adopter root and recomputes `evidence_artifact_sha256`, so the negative cases are not vacuous sidecar-hash failures.

Verified with:

`python3 examples/route-attestation-profile-fixture.py` -> PASS

## Verdict

Approve

The issue-143 fix is narrow and the added pins cover malformed consistent hashes, live/sidecar distinct diagnostics, YAML numeric coercion, trailing newline rejection, and bare/prefixed digest compatibility.
