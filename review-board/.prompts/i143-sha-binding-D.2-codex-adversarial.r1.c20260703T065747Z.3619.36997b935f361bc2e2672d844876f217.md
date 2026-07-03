You are the codex adversarial D.2 reviewer for deliverable i143-sha-binding. Author family is anthropic and excluded.

Review goal: adversarial code review of the issue-143 fix on this branch. The binding loop in validate_attestation_record now enforces SHA_RE on the same-capture prompt_sha256 and artifact_sha256 bindings (record-side expected, live_probe actual, sidecar actual - three distinct fail-closed problem strings), and the fixture gains additive pins. Certify the code, not the intent. Do not edit files.

Read:
- scripts/_lib/route_attestation.py
- examples/route-attestation-profile-fixture.py

You may run:
- python3 examples/route-attestation-profile-fixture.py
- git diff origin/main -- scripts/_lib/route_attestation.py examples/route-attestation-profile-fixture.py

Look for:
- Any way a non-SHA-shaped binding still passes (empty strings, unusual prefixes, case, whitespace, YAML type coercion of sidecar values).
- Any previously-valid record the new checks would wrongly reject (bare vs sha256:-prefixed digests must stay equivalent).
- Fixture pins that are tautological or would pass after a semantic regression.
- The new rebind_sidecar fixture helper writing evidence the module would not actually validate (vacuous negatives).
- The diff straying beyond the binding loop and additive fixture pins - anything wider is a scope violation and must be STOP/escalate, not a patch request.
- route_trust.py must be untouched on this branch.

Output a markdown verdict beginning with:
---
phase: D.2
role: adversarial
family: codex
deliverable_id: i143-sha-binding
status: completed
---

Include findings and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
