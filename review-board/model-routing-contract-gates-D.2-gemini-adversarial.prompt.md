# Gemini Adversarial Review: PR #80 S1 Contract Gates

You are the adversarial cross-provider reviewer for the S1 model-routing contract-gate implementation. Read `review-board/model-routing-contract-gates-review-brief.md`, then inspect the listed files in the working tree.

Attack these failure modes:

- Can a result claim `evidence_trust_tier: first-party-native` while the route is really a router, third-party host, or mismatched wire protocol?
- Can `serving_provider`, `execution_cli`, or `wire_protocol` accidentally count as provider diversity or model-restriction keying?
- Can a receipt with missing new fields be silently upgraded or downgraded?
- Can `attested-third-party`, `self-asserted-router`, or `legacy-unattested` satisfy strict-P3 in family dispatch or lifecycle verification?
- Did the GLM alias handling collapse lineage without mapping GLM to `zai`?
- Did the implementation accidentally add OpenCode, GLM runtime, router, endpoint, key, or provider support outside S1?

Also challenge all six points from the shared review brief. Produce the artifact at `review-board/model-routing-contract-gates-D.2-gemini-adversarial.md`.
