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

A static inspection of the fixture code, routing trust logic, build/conformance scripts, and engineering health proposal was conducted:
1. **Fixture Accuracy**: All assertions in [route-trust-derivation-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-trust-derivation-fixture.py) map correctly to the current behavior of [route_trust.py](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_trust.py). The closed enum members, metadata normalization, lineage-specific trust checks, and validator branches were matched line-for-line.
2. **Negative Cases**: The fixture contains appropriate negative cases covering:
   - Router substrates (e.g. `ccr` substrate input).
   - Mismatches in CLI commands, serving provider, or wire protocols.
   - Unknown evidence trust tiers (e.g., `'super-trusted'`).
   - Missing or invalid S1 attestation profiles (e.g., `'no-such-profile'`).
3. **Non-Tautological Assertions**: Assertions verify logical output state against independent hardcoded expectations instead of verifying tautologies.
4. **Registration Validation**: The registration block for `route-trust-derivation-fixture.py` exists in [verify-all.sh](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/verify-all.sh) under lines 1521–1529 and executes correctly.
5. **No Code Edits**: The fixture functions correctly against the codebase. No module edits are required to certify these pins.

## Verdict

Approve
