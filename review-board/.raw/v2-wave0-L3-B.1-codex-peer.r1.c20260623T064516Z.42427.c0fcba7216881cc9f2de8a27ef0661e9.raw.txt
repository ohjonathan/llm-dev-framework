---
phase: B.1
role: peer
family: codex
deliverable_id: v2-wave0-L3
status: completed
---

# v2-wave0-L3 Capability-Record Peer Re-Review

## Verdict
Concur

D.4 materially resolves the requested issues. `prompt_shape` is no longer a schema property or required field, reach composition now has an explicit lattice/min rule, omitted source layers and omitted policy caps have distinct semantics, and fingerprint invalidation is documented as a registry-owned external invariant. The wall still holds: the schema has 10 object nodes and all 10 set `additionalProperties: false`; `effective_route_capabilities` contains only `can_run_suite`, `composed_filesystem_access`, and `composed_network_access`; there is no declared `evidence_trust_tier` property or receipt/run-state FK. SC-9 remains structurally supported by the typed `route_key` and opaque `model_id`.

## Findings

No blocker or major findings.

### W0-L3-PEER-001
Severity: minor  
Location: docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:216  
Why it matters: §0 and §6 now say the SC-2/SC-9 wall fixtures ship in this round, and the referenced files exist, but this parenthetical still says the SC-2 negative fixture “is exercised in a later round.” That stale sentence weakens the D.4 status story.  
Concrete fix: Change the parenthetical to say the SC-2 negative fixture is exercised by `examples/v2-wave0-capability-no-promote-fixture.py` / `scripts/verify-capability.sh` in this round.

### W0-L3-PEER-002
Severity: minor  
Location: docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:127  
Why it matters: `can_run_suite` depends on “the effective reach the suite needs,” but the contract does not name where that suite-requirement input comes from. Reach min-composition is clear; this boolean check is the only remaining place a Wave-1 implementer might have to infer an external input.  
Concrete fix: Add one sentence stating whether suite reach requirements are fixed by project policy, probe-suite metadata/fingerprint, or another Wave-1 input outside this record.
