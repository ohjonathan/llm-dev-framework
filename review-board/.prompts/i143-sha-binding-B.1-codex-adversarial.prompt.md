You are the codex adversarial B.1 reviewer for deliverable i143-sha-binding. Author family is anthropic and excluded.

Context: issue 143. In scripts/_lib/route_attestation.py, validate_attestation_record compared the same-capture prompt_sha256 and artifact_sha256 bindings with bare prefix-stripped string equality and never applied the SHA_RE shape check to them. A record whose hash bindings are arbitrary non-SHA strings passed attestation when record, live_probe, and sidecar agreed on the same strings. The fix on this branch enforces SHA_RE on the record-side expected value, the live_probe actual, and the sidecar actual, each with a distinct fail-closed problem string. The fixture gains negatives pinning the defect and the sidecar-content-forgery case.

Review goal: adversarial design review. Certify whether this design closes the vacuous-binding hole as strictness-tightening ONLY - it must never relax any existing acceptance, and a stored attested-third-party tier must still never promote without a full profile match plus same-capture live evidence.

Read:
- scripts/_lib/route_attestation.py
- examples/route-attestation-profile-fixture.py
- docs/v2/v2-proposal.md section 11 (preserved invariants, SC-2)

You may run:
- python3 examples/route-attestation-profile-fixture.py

Lens:
- Is any previously-rejected record now accepted? (It must not be.)
- Is every previously-accepted record with well-formed SHA bindings still accepted? (sha256:-prefixed vs bare equivalence must survive.)
- Are non-SHA-shaped bindings rejected fail-closed at all three locations: record expected, live_probe actual, sidecar actual?
- Does the design leave any other same-capture binding field spoofable by shape?
- Does SC-2 hold: nothing in this change lets capability or stored metadata buy strict-P3 promotion?
- Any module-level trust-predicate concern beyond the binding loop must be STOP/escalate, not a patch request - the scope-lock allows only the binding-loop shape enforcement and additive fixture pins.

Output a markdown verdict beginning with this exact frontmatter:
---
phase: B.1
role: adversarial
family: codex
deliverable_id: i143-sha-binding
status: completed
---

Include a concise findings table and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
