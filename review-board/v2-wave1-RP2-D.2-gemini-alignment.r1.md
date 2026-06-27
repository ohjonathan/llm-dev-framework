---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp2
status: completed
---

# Board D (RP-2) Alignment Review — V2-RP-2 W0-L3 conformance adapter

This alignment review evaluates the v2 Wave 1 RP-2/T7′ W0-L3 capability-record conformance adapter against the frozen contract and specifications defined in [v2-wave0-l3-capability-record-contract-spec.md](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md).

## Alignment Analysis and Verification

The evaluation confirms the adapter's structural conformance, verifying the preservation of the hard wall protecting strict-P3 evidence ledgers and the strict implementation of registry-driven route identity.

| Dimension / Requirement | Conformance Status | File & Line Citations | Details & Analysis |
| :--- | :--- | :--- | :--- |
| **Schema Integrity** | **Conforms** | [capability-record.schema.yaml](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/manifest/capability-record.schema.yaml) | Verified byte-unchanged vs origin/main. The schema correctly implements a closed home for L3 records. |
| **Required Schema Fields** | **Conforms** | [capability-record.schema.yaml#L47-52](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/manifest/capability-record.schema.yaml#L47-L52)<br>[model-capability-assess.py#L1119-1126](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1119-L1126) | Emitted records populate `schema_version`, `route_key`, `captured_at`, `expiry`, and `effective_route_capabilities` as required root keys. |
| **Structural Hard Wall (SC-2)** | **Conforms** | [capability-record.schema.yaml#L391-393](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/manifest/capability-record.schema.yaml#L391-L393)<br>[model-capability-assess.py#L1656-1659](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1656-L1659)<br>[v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py#L128-140](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py#L128-L140) | The field `evidence_trust_tier` is absent. `additionalProperties: false` is enforced at all object levels (10 nodes), preventing any smuggled properties from validating. |
| **Registry Identity Lookup (SC-9)** | **Conforms** | [capability-record.schema.yaml#L81-108](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/manifest/capability-record.schema.yaml#L81-L108)<br>[model-capability-assess.py#L1027-1035](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1027-L1035)<br>[v2-wave1-rp2-identity-lookup-fixture.py#L114-126](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/examples/v2-wave1-rp2-identity-lookup-fixture.py#L114-L126) | All identity components (`family`, `serving_provider`, `execution_cli`, `wire_protocol`) are looked up from the candidate registry. `model_id` is treated as opaque; parsing of `model_id` is prohibited. |
| **Lattice Composition & Clamps** | **Conforms** | [model-capability-assess.py#L1065-1067](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1065-L1067)<br>[model-capability-assess.py#L1074-1087](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1074-L1087)<br>[model-capability-assess.py#L1159-1169](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1159-L1169) | `composed_filesystem_access` and `composed_network_access` are composed using `reach_min(lattice, source, cap)` over the frozen total-order reach lattices. Since policy caps are omitted by the harness, composition correctly falls back to source layers (`scoped-write`, `provider-egress`). |
| **Missing-Data Semantics** | **Conforms** | [model-capability-assess.py#L1170-1176](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1170-L1176) | Unprobed source capability fields are omitted (do-not-compose) rather than defaulted. Specifically, `can_run_suite` is correctly omitted since the runner layer is unprobed. |
| **Cache Write Path Boundary** | **Conforms** | [model-capability-assess.py#L1640-1660](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/model-capability-assess.py#L1640-L1660) | The harness restricts writes to raw run directories and reports. No shared runtime capability-cache write-path has been introduced, respecting the Wave 2 boundary. |
| **Harness Conformance Checking** | **Conforms** | [verify-capability.sh#L131-204](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/verify-capability.sh#L131-L204) | Conformance test sweeps validate live harness records against the frozen schema and ensure invalid and smuggled fields are rejected. |

## Deviations

There are no deviations from the frozen W0-L3 contract, JSON Schema, or safety invariants.

## Verdict

Approve
