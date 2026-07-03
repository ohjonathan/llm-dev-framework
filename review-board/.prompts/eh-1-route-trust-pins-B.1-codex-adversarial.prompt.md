You are the codex adversarial B.1 reviewer for deliverable eh-1-route-trust-pins. Author family is anthropic and excluded.

Review goal: certify whether the merged EH-1 fixture design covers the current route_trust strict-P3 trust-derivation wall. This is a certification re-review, not a request to edit files.

Read:
- docs/engineering-health-proposal.md, EH-1 row
- docs/v2/handoffs/2026-07-02_eh-ratification-kickoff.md
- examples/route-trust-derivation-fixture.py
- scripts/_lib/route_trust.py

Lens:
- Closed trust-tier enum and strict-P3 eligible tier membership.
- Route metadata token validation.
- Native lineage derivation vs router/self-asserted fallback.
- Stored tier never promoting beyond verifier-derived trust.
- Attested-third-party handoff to route_attestation.
- Fail-closed behavior for unknown tiers/profiles.

You may run the EH-1 fixture. Do not edit files. If you find a module-level trust-predicate problem, mark it as STOP/escalate rather than proposing a module change.

Output a markdown verdict beginning with this exact frontmatter:
---
phase: B.1
role: adversarial
family: codex
deliverable_id: eh-1-route-trust-pins
status: completed
---

Include a concise findings table and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
