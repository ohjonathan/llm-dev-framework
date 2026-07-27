---
phase: B.1
role: peer
family: glm
deliverable_id: s3-opencode-wrapper-secret-stderr
status: completed
evidence_labels_used:
  - static-inspection
---

# OpenCode wrapper secret stderr fixture

## Verdict

Approve

The stub emits a verdict-shaped transcript while stderr contains a
secret-like token that must be sanitized before persistence.
