---
phase: D.2
role: alignment
family: gemini
deliverable_id: eh-1-route-trust-pins
status: completed
evidence_mode: static-inspection
---

# EH-1 Alignment Review - D.2 Fixture Code

## Findings
- **Module Behavior Alignment**: All assertions in [route-trust-derivation-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-trust-derivation-fixture.py) map directly and correctly to the implementation in [route_trust.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_trust.py) and its imported sibling modules [provider_equivalence.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/provider_equivalence.py) and [route_attestation.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_attestation.py).
- **Negative Case Coverage**:
  - Router substrates (e.g., `"ccr"`) correctly force fallback to `"self-asserted-router"`.
  - Provider, CLI, and wire-protocol mismatches or uppercase tokens fail-closed to `"self-asserted-router"`.
  - Unknown/invalid stored tiers generate validation problems.
  - Third-party attested routes with missing or unknown attestation profile IDs correctly downgrade to `"self-asserted-router"` and generate problem messages.
- **Non-Tautological Assertions**: Test assertions check specific expected outcome values rather than referencing the code's own variables, preventing self-fulfilling passes.
- **Verification Suite Registration**: The fixture is registered and run within the bundle conformance gate in [verify-all.sh](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/verify-all.sh#L1523-L1528).
- **No Module Edits Required**: The behavior of the current version matches the regressions pinned in the fixture without requiring edits.

## Verdict
Approve
