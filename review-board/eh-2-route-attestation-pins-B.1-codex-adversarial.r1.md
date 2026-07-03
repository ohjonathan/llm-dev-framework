---
phase: B.1
role: adversarial
family: codex
deliverable_id: eh-2-route-attestation-pins
status: completed
---

## Findings

| ID | Severity | Finding | Evidence |
|---|---:|---|---|
| EH2-B1-001 | High | Full-tuple profile matching is not completely pinned. The validator exact-matches ten tuple fields, but the fixture only mutates a subset; regressions in `serving_provider`, `execution_cli`, `wire_protocol`, `evidence_trust_tier`, `endpoint_origin_label`, `opencode_provider_id`, `opencode_base_url_env`, or `opencode_api_key_env` would not be caught. | Validator tuple: [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_attestation.py:192). Fixture positive tuple: [fixture](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-attestation-profile-fixture.py:125); negative examples cover only selected fields starting at [fixture](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-attestation-profile-fixture.py:185). |
| EH2-B1-002 | Medium | Fail-closed profile parsing is only partially covered. The fixture covers bad/missing/unknown record profile ids, but does not exercise manifest parser fail-closed cases such as `profiles` not being a list, profile entries not mappings, or missing `profile_id`. | Parser exits are in [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_attestation.py:39). Fixture record-level checks begin at [fixture](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-attestation-profile-fixture.py:75). |
| EH2-B1-003 | Medium | Redaction/profile-config constraints are only partially pinned. Command env marker equality is covered, but `required_provider_config_redacted` exact option mismatches are not directly tested. | Provider config enforcement: [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/scripts/_lib/route_attestation.py:240). Fixture only deletes `options`: [fixture](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-attestation-profile-fixture.py:258). |

## Verdict

Request changes

The fixture runs green: `python3 examples/route-attestation-profile-fixture.py` passed all 32 assertions.

I do not see a STOP/escalate module-level trust-predicate problem. The issue is pin coverage: the merged fixture demonstrates the main strict-P3 wall, stored-tier-not-enough behavior, SHA/redaction basics, same-capture sidecar binding, and path traversal/absolute-path rejection, but it does not fully cover the current validator contract claimed by EH-2. Full-tuple exact-match and profile parser fail-closed coverage need additional fixture pins before I can certify B.1.
