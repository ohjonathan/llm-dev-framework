You are the codex adversarial D.2 reviewer for deliverable eh-1-route-trust-pins. Author family is anthropic and excluded.

Review goal: inspect the merged EH-1 fixture code against scripts/_lib/route_trust.py. Certify pin accuracy and negative-case coverage. Do not edit files.

Read:
- examples/route-trust-derivation-fixture.py
- scripts/_lib/route_trust.py
- scripts/_lib/route_attestation.py only as needed for the handoff behavior
- scripts/verify-all.sh registration block

You may run:
- python3 examples/route-trust-derivation-fixture.py

Look for:
- Pins that misstate current behavior.
- Missing negative cases that would let self-asserted routes become strict-P3 eligible.
- Tautological assertions that would pass after a semantic regression.
- verify-all registration mismatch.
- Any module-level trust-predicate concern, which must be STOP/escalate rather than a patch request.

Output a markdown verdict beginning with:
---
phase: D.2
role: adversarial
family: codex
deliverable_id: eh-1-route-trust-pins
status: completed
---

Include findings and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
