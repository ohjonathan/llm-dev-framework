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

- `scripts/model-capability-assess.py` — `is_clean_control_result()` / `score_falsifier_output()`: the clear-marker heuristic accepts contradictory, valid-shaped control prose. For `falsifier.invalid_pass_input`, `"result": "no finding; control accepts ../outside.md"` matches `no finding`, misses every false-positive marker, and can therefore remain viable (including 100 points). That asserts the clean control accepts the invalid escape. Require a closed clear-result contract or angle-aware rejection, and add this case to `examples/model-capability-assess-fixture.py`.

## Verdict

Request changes