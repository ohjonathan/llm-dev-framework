You are the codex adversarial B.1 reviewer for deliverable eh-2-route-attestation-pins. Author family is anthropic and excluded.

Review goal: certify whether the merged EH-2 fixture design covers the current route_attestation strict-P3 promotion wall. This is a certification re-review, not a request to edit files.

Read:
- docs/engineering-health-proposal.md, EH-2 row
- docs/v2/handoffs/2026-07-02_eh-ratification-kickoff.md
- examples/route-attestation-profile-fixture.py
- scripts/_lib/route_attestation.py
- manifest/route-attestation-profiles.yaml

Lens:
- Fail-closed profile parsing.
- Full tuple profile matching.
- Stored tier never promotes without valid attestation.
- SHA_RE and redaction marker constraints.
- Same-capture live evidence sidecar binding.
- Path traversal and absolute-path rejection.

You may run the EH-2 fixture. Do not edit files. If you find a module-level trust-predicate problem, mark it as STOP/escalate rather than proposing a module change.

Output a markdown verdict beginning with:
---
phase: B.1
role: adversarial
family: codex
deliverable_id: eh-2-route-attestation-pins
status: completed
---

Include a concise findings table and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
