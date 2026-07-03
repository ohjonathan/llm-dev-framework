You are the gemini alignment D.2 reviewer for deliverable eh-2-route-attestation-pins. Author family is anthropic and excluded.

CRITICAL OUTPUT RULES:
- Your reply's first character must be - as the start of YAML frontmatter.
- Do not run shell commands.
- Do not create, save, or modify any file.
- Use file reading only.

Review goal: inspect the merged EH-2 fixture code against current route_attestation.py behavior. This is a certification re-review of pin accuracy, not a rewrite.

Read:
- examples/route-attestation-profile-fixture.py
- scripts/_lib/route_attestation.py
- manifest/route-attestation-profiles.yaml
- scripts/verify-all.sh registration block
- docs/engineering-health-proposal.md EH-2 row

Alignment checks:
- Every fixture assertion corresponds to current module behavior.
- The fixture has meaningful negative cases for profile mismatch, model laundering, redaction, sidecar, timestamp, and path validation.
- Assertions are not tautological.
- verify-all registration exists.
- No module edits are required to certify the pins.

Output only:
---
phase: D.2
role: alignment
family: gemini
deliverable_id: eh-2-route-attestation-pins
status: completed
evidence_mode: static-inspection
---

# EH-2 Alignment Review - D.2 Fixture Code

## Findings

## Verdict

The first nonblank line under Verdict must be exactly Approve, Concur, Request changes, or Reject.
