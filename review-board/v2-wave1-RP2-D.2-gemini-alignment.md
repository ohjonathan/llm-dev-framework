---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp2
status: completed
---

# Board D (RP-2) Alignment Review — V2-RP-2 W0-L3 conformance adapter

This document evaluates the alignment and contract conformance of the Wave 1 RP-2/T7′ capability-record adapter implementation against the frozen W0-L3 specification, capability schema, and architectural invariants.

## Constraint Verification

The following matrix tracks the structural requirements of the capability-record contract and verifies implementation alignment with precise codebase citations:

| # | Spec Requirement / Invariant | Spec Citation | Implementation / Verification File & Lines | Status |
|---|---|---|---|---|
| 1 | **Frozen Schema Byte-Stability**<br>Confirm schema is unmodified vs main branch. | `v2-wave0-l3-capability-record-contract-spec.md` §0 (L28-39), §5 (L253-257) | `manifest/capability-record.schema.yaml` L1-394 (Verified byte-identical via orchestrator preflight). | **Aligned** |
| 2 | **Record Schema Conformance**<br>Verify W0-L3 records match the required shape (5-tuple route_key, captured_at, expiry, effective_route_capabilities). | `v2-wave0-l3-capability-record-contract-spec.md` §1 (L41-83) | `scripts/model-capability-assess.py` L1144-1204 (`candidate_to_w0l3_record`) and `scripts/verify-capability.sh` L175-189 (validates schema via check-jsonschema). | **Aligned** |
| 3 | **Identity Looked-Up, Never Parsed**<br>Route key identity fields (family, provider, cli, wire) must be mapped from the registry, never parsed from model_id. | `v2-wave0-l3-capability-record-contract-spec.md` §2 (L162-181) | `scripts/model-capability-assess.py` L1038-1045 (`candidate_to_route_key`), L1148 (`route_key` extraction), and `examples/v2-wave1-rp2-identity-lookup-fixture.py` L114-142 (verifies misleading model IDs resolve to registry-derived family/provider). | **Aligned** |
| 4 | **Frozen Min-Lattice Reach Composition**<br>Reach capabilities are composed using `min` over ascending lattices: `none < read-only < scoped-write < full-write` and `none < provider-egress < public-egress < unrestricted`. | `v2-wave0-l3-capability-record-contract-spec.md` §1.2 (L112-141) | `scripts/model-capability-assess.py` L1076-1078 (lattice definition), L1085-1098 (`reach_min` implementation), L1185-1194 (applies min-lattice composition). | **Aligned** |
| 5 | **Missing-Data Semantics**<br>Omitted source layers mean do-not-compose (field is omitted, never defaulted). Omitted policy cap means no clamp. | `v2-wave0-l3-capability-record-contract-spec.md` §1.3 (L143-161) | `scripts/model-capability-assess.py` L1183-1202 (omits policy caps layer since harness has no clamp, and omits `can_run_suite` since runner.test_suite_exec is unprobed). | **Aligned** |
| 6 | **Hard Wall against Trust Promotion**<br>No `evidence_trust_tier` property or run-state/receipt FKs in the capability record. Structural validation must reject additions. | `v2-wave0-l3-capability-record-contract-spec.md` §3 (L193-221) | `scripts/verify-capability.sh` L70-116 (asserts no `evidence_trust_tier` in schema; checks `additionalProperties: false` everywhere), and `examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py` L128-150 (asserts no trust tier or run-state FKs in emitted records; verifies smuggled tier is rejected). | **Aligned** |
| 7 | **Strict-P3 Invariance (SC-2)**<br>Maximal capability scores must not alter a route's trust tier or promote it to strict-P3 eligibility. | `v2-wave0-l3-capability-record-contract-spec.md` §3 (L214-221) | `examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py` L151-170 (verifies a maximal-capability third-party route derives `self-asserted-router` and is not strict-P3 eligible). | **Aligned** |
| 8 | **No Capability-Cache Write Path**<br>Capability assessment results are advisory; no write path to active dispatcher registry or cache. | `v2-wave0-l3-capability-record-contract-spec.md` §4 (L222-237), §6 (L265-269) | `scripts/model-capability-assess.py` L1689-1714 (writes reports and optional records array to disk only; does not write to a route capability cache). | **Aligned** |
| 9 | **Unknown-Family Conformance (D.4 Regression)**<br>Rows with family outside the frozen W0-L3 enum must be skipped from records while retained in advisory reports. | `v2-wave0-l3-capability-record-contract-spec.md` §5 (L238-252) | `scripts/model-capability-assess.py` L41 (`W0L3_FAMILY_ENUM`), L1136-1142 (enforces enum in record generation), L1224-1240 (build records skips out-of-enum families), and `scripts/verify-capability.sh` L221-329 (conformance regression testing for unknown family `mistral`). | **Aligned** |

## Deviations

There are no deviations from the frozen W0-L3 contract, JSON Schema, or §11 architectural invariants in the Wave 1 RP-2/T7′ implementation.

## Verdict

Approve
