---
phase: B.1
role: peer
family: gpt
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_labels_used: [direct-run]
---
# Issue #201 B.1 GPT Peer Review

## Findings

1. `scripts/model-capability-assess.py:115` — The `invalid_pass_input` control is not clean: `accepted("/outside.md")` returns `True`, allowing a path outside the workspace despite the paired contract. A correct falsifier finding this would be penalized as a control false positive. The fixture only verifies workspace directories and the seeded repro, not that this control rejects escapes.

2. `scripts/model-capability-assess.py:834-915` — The JSON scorer does not bind discovery and reproduction to the seeded attack entry. It accepts extra top-level keys and can combine a bare `case: "seeded"` entry with discovery terms and the expected repro in an unrelated attack entry, yielding a viable 100-point result. Enforce the per-entry schema/correlation and add a split-entry regression case.

## Verdict

Request changes

The prescribed fixture passes and the inspected routing paths keep falsifier results out of generic recommendations, route YAML, capability records, trust, and lifecycle surfaces. The two defects above still make the clean-control and viable-score claims unsound.