---
phase: B.1
role: alignment
family: gemini
deliverable_id: eh-1-route-trust-pins
status: completed
evidence_mode: static-inspection
---

# EH-1 Alignment Review - B.1 Design

## Findings
- **Closed Trust-Tier Enum and Strict-P3 Eligibility**: The fixture [`examples/route-trust-derivation-fixture.py`](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-trust-derivation-fixture.py) properly covers the closed four-value enum `EVIDENCE_TRUST_TIERS` and the membership checks for `STRICT_P3_ELIGIBLE_TRUST_TIERS` to ensure only `first-party-native` and `attested-third-party` are eligible.
- **Token Validation and Fail-Closed Behavior**: The fixture asserts proper behavior for the `route_metadata_token` normalization function across valid tokens, uppercase inputs, non-strings, and leading numbers. It also validates that invalid tokens trigger fail-closed routes to `self-asserted-router`.
- **Native Derivation Paths**: The fixture exercises all native provider/CLI/lineage/protocol configurations (Anthropic/Claude, Google/agy/Gemini, OpenAI/Codex/GPT) to confirm they resolve correctly to `first-party-native`.
- **Promotion Restrictions**: The fixture asserts that stored tiers cannot overstate verifier-derived trust (stored `first-party-native` over a router-derived path generates problems and fails to promote).
- **Handoff and Downgrade**: The fixture validates that the `attested-third-party` tier correctly downgrades to `self-asserted-router` if the S1 attestation record or profile is missing or invalid, exercising the dynamic import handoff to `route_attestation.py` (`_ra`) and `provider_equivalence.py` (`_pe`).
- **No Behavior Changes**: The fixture is completely non-intrusive and additive. The contract and implementation in [`scripts/_lib/route_trust.py`](file:///Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_trust.py) remain unchanged.

## Verdict

Approve
