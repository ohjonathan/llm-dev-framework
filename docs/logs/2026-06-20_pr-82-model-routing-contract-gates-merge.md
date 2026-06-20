---
id: log_20260620_pr-82-model-routing-contract-gates-merge
type: log
status: complete
event_type: release
source: codex
branch: codex/model-routing-contract-gates
created: 2026-06-20
---

# PR 82 model routing contract gates merge

## Summary

Archived PR #82 S1 model-routing contract gate work before merge. The branch
adds optional route metadata vocabulary, centralizes route-trust derivation and
clamping, preserves strict-P3 cardinality semantics, adds S1 fixtures, and
records a non-certifying review board boundary.

## Goal

Implement PR #80 S1 contract/gate behavior for `serving_provider`,
`wire_protocol`, and `evidence_trust_tier` without enabling new router/provider
runtime paths, then validate and merge PR #82.

## Key Decisions

- Keep `execution_provider` as wrapper-owned dispatch provenance and treat
  `serving_provider`/`wire_protocol` as optional route metadata only.
- Centralize route-trust helpers in `scripts/_lib/route_trust.py` so lifecycle
  and dispatch verifiers do not drift.
- Preserve family/provider-stem cardinality; route metadata fields do not count
  toward strict-P3 family diversity.
- Keep `attested-third-party` ineligible in S1 because no attestation mechanism
  exists.
- Record the completed review board as Claude-only static-inspection evidence;
  it does not close the tracker requirement for a strict-P3-capable,
  multi-family board.

## Alternatives Considered

- Restamping old receipts with new route metadata was rejected; missing fields
  remain legacy display state only.
- Trusting stored `evidence_trust_tier` was rejected; verifiers derive and clamp
  effective trust from receipt facts.
- Treating the failed Gemini/AGY review attempt as a Route-gamma substitution
  was rejected because no failed dispatch entry, required substitution fields,
  or committed probe log exist.

## Changes Made

- Added additive schema/template vocabulary for route metadata and trust tiers.
- Added route-trust validation in lifecycle and family dispatch gates.
- Added GLM-style lineage alias collapse without mapping GLM to Z.ai.
- Added executable and structural fixtures for legacy missing fields, forged
  first-party-native evidence, self-asserted router rejection, non-cardinality
  route metadata, model restriction keying, GLM aliases, and lifecycle status
  interactions.
- Updated tracker/documentation rows and review-board narrative to avoid
  claiming strict-P3 certification.

## Impacts

- New route metadata can be displayed and validated without changing historical
  receipt semantics.
- Strict-P3 eligibility remains tied to established first-party/native paths and
  existing receipt booleans.
- The PR remains mechanically validated but procedurally non-certified for the
  strict-P3-capable board requirement until a genuinely multi-family board is
  recorded.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-contract-gates-dispatch-intent.yaml --result review-board/model-routing-contract-gates-dispatch-result.yaml --adopter-root "$PWD"`
- `bash scripts/verify-lifecycle.sh --help >/dev/null`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `bash scripts/verify-all.sh`
