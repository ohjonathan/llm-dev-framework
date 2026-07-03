---
phase: D.2
role: adversarial
family: codex
deliverable_id: eh-2-route-attestation-pins-reratification
status: completed
---

## Findings

No blocking findings.

Static review found the same-capture SHA-shape wall applied at all requested binding locations: raw record values, `live_probe` values, and loaded sidecar values are checked with type-strict `_sha_shaped()` before promotion-relevant prompt/artifact binding succeeds in [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh2-reratification/scripts/_lib/route_attestation.py:101) and [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh2-reratification/scripts/_lib/route_attestation.py:294).

The fixture is not tautological: it constructs a valid GLM record, then mutates the record/live-probe/sidecar values for malformed-but-consistent hashes, YAML numeric coercion, trailing newline hashes, and self-consistent sidecar forgery in [route-attestation-profile-fixture.py](/Users/jonathanoh/Developer/workspaces/wt-eh2-reratification/examples/route-attestation-profile-fixture.py:450).

Verification:
- `python3 examples/route-attestation-profile-fixture.py` passed.
- `git diff --name-only origin/main -- scripts/_lib/route_attestation.py scripts/_lib/route_trust.py examples/route-attestation-profile-fixture.py` returned no paths, so I found no branch-scope change to `route_attestation.py` or `route_trust.py`.

No new module-level trust-predicate issue found.

## Verdict

Approve
