You are the codex adversarial B.1 reviewer for deliverable eh-2-route-attestation-pins-reratification. Author family is anthropic and excluded.

Task: certify the EH-2 fixture pins against the fixed merged route_attestation module after PR #148. Do not edit files.

Read:
- scripts/_lib/route_attestation.py
- examples/route-attestation-profile-fixture.py
- review-board/eh-2-route-attestation-pins-B.1-codex-adversarial.md

You may run:
- python3 examples/route-attestation-profile-fixture.py

Checks:
- Fixture covers profile tuple strictness, fail-closed profile parsing, stored-tier-never-promotes, same-capture live evidence, sidecar binding, redaction markers, and issue-143 hash-shape hardening.
- Fixture has a non-vacuous fully-valid positive case.
- No pin misstates current fixed module behavior.
- Any NEW module-level trust-predicate defect is STOP/escalate, not a patch request.

Output exactly this shape:
---
phase: B.1
role: adversarial
family: codex
deliverable_id: eh-2-route-attestation-pins-reratification
status: completed
---

# EH-2 Re-ratification Adversarial Review - B.1 Design

## Findings

| ID | Severity | Finding | Evidence |
|---|---:|---|---|

## Verdict

The first nonblank line here must be exactly Approve, Concur, Request changes, or Reject.
