---
phase: B.1
role: adversarial
family: codex
deliverable_id: eh-1-route-trust-pins
status: completed
---

## Findings

| Area | Result | Evidence |
|---|---|---|
| Closed trust-tier enum and strict-P3 membership | Covered | Fixture pins the four-value enum and exact eligible set in [route-trust-derivation-fixture.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-trust-derivation-fixture.py:34), matching [route_trust.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_trust.py:18). |
| Route metadata token validation | Covered | Blank normalization plus uppercase, non-string, and leading-digit rejection are pinned against `route_metadata_token`. |
| Native lineage vs router/self-asserted fallback | Covered | Fixture exercises first-party Anthropic, Google, OpenAI paths and negative router substrate, provider mismatch, wire mismatch, CLI mismatch, invalid token, GLM/router, and unknown provider cases. |
| Stored tier cannot promote trust | Covered | Overstated `first-party-native` on a GLM/OpenCode route is flagged, and verifier consumers treat route-trust problems as blocking in strict flows. |
| Attested third-party handoff | Covered for EH-1 boundary | Fixture pins no-claim and unknown-profile downgrade, plus dynamic sibling load of `route_attestation`; full profile semantics remain correctly scoped to EH-2. |
| Registration and execution | Covered | EH-1 is registered in [verify-all.sh](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/verify-all.sh:1521). Direct run passed: `python3 examples/route-trust-derivation-fixture.py`. |

## Verdict

Approve

No STOP/escalate module-level trust-predicate finding. The merged EH-1 fixture design covers the current `route_trust` strict-P3 trust-derivation wall at the intended B.1 design level.
