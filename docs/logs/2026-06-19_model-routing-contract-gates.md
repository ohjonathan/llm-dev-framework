---
id: log_20260619_model-routing-contract-gates
type: log
status: active
event_type: feature
source: codex
branch: codex/model-routing-contract-gates
created: 2026-06-19
---

# model-routing-contract-gates

## Summary

Implemented PR #80 S1 contract/gate support for optional
`serving_provider`, `wire_protocol`, and `evidence_trust_tier` metadata while
preserving existing strict-P3 receipt behavior and cardinality rules.

## Goal

Add additive route metadata semantics and verifier gates without enabling
OpenCode, GLM/runtime/router support, endpoint configuration, API keys, or new
provider dispatch paths.

## Implementation

- Added optional lifecycle receipt schema fields for execution CLI, serving
  provider, wire protocol, and evidence trust tier.
- Added route-trust derivation and clamping in `verify-family-dispatch.sh` and
  `verify-lifecycle.sh`.
- Kept strict-P3 cardinality and model restrictions family/provider-stem keyed.
- Added GLM-style alias collapse only to GLM lineage in provider equivalence.
- Added executable and structural S1 fixtures and wired them into
  `verify-all.sh`.
- Updated proposal, tracker, deliverable schema comments, and Template 02.
- Prepared a strict-P3-capable review-board intent and prompts; live provider
  dispatch attempts did not produce completed artifacts, so the board summary
  records `strict_p3_certified: false`.

## Key Decisions

- Missing route metadata remains display-only `legacy-unattested`; it does not
  restamp, gate, or ungate historical receipts.
- Route metadata without `evidence_trust_tier` fails closed for new evidence.
- Stored trust tiers never promote evidence; verifiers derive effective trust.
- `attested-third-party` is an enum value but remains S1-ineligible because no
  attestation mechanism exists yet.

## Alternatives Considered

- Reinterpreting `execution_provider` as `serving_provider` was rejected to
  preserve wrapper-owned dispatch provenance.
- Mapping GLM lineage to `zai` was rejected because serving provider is not a
  lineage/cardinality axis.
- Adding runtime support for OpenCode, GLM, routers, or endpoints was kept out
  of scope for later slices.

## Impacts

- Existing receipts and review-board results continue to verify.
- New route metadata can be represented and rejected when it overstates trust.
- Provider-limited and operator-judged lifecycle statuses continue through
  existing receipt booleans.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-lifecycle.sh --help >/dev/null`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `bash scripts/verify-all.sh`

## Documentation

Updated the model-routing proposal, tracker, manifest schema comments,
lifecycle receipt schema, Template 02, fixture descriptors, and review-board
summary.
