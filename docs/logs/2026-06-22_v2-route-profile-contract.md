---
id: log_20260622_v2-route-profile-contract
type: log
status: active
event_type: feature
source: codex
branch: codex/v2-route-profile-contract
created: 2026-06-22
---

# v2 route profile contract

## Summary

Implemented RPUX-1a: the first v2 route-profile contract slice for
`.llm-dev/routes.yaml`.

## Goal

Make `.llm-dev/routes.yaml` a documented, schema-validated, operator-owned
repo-level route-profile contract without implementing the route resolver,
runtime scheduler, capability assessment harness, run-state snapshotting, or
strict-P3 promotion.

## Implementation

- Added `manifest/route-profile.schema.yaml` for the route-profile structural
  contract.
- Added `scripts/verify-route-profile.sh` and
  `scripts/verify-route-profile.py` for deterministic offline validation.
- Added positive and negative fixtures under `examples/route-profile-fixtures/`
  plus `examples/route-profile-fixture.py`.
- Wired the route-profile fixture runner into `scripts/verify-all.sh`.
- Updated the v2 route-planner proposal, v2 master proposal, and route-planner
  tracker to mark RPUX-1a complete and leave first-run UX / capability /
  resolver work open.

## Key Decisions

- Keep route profiles as operator configuration only; they are not lifecycle
  receipts, dispatch evidence, run state, or strict-P3 promotion inputs.
- Validate route-profile structure with JSON Schema and cross-field invariants
  with a Python semantic checker.
- Reuse the existing S2 route-redaction helpers for raw secret and
  endpoint-origin checks instead of creating an independent secret detector.
- Close current family lineage values to `claude`, `gemini`, `codex`, `gpt`,
  `qwen`, `glm`, and `kimi`; connectors and providers remain route tuple
  fields, not families.
- Require pinned models to carry operator/maintainer ownership metadata and to
  match the route family, preserving P14.

## Alternatives Considered

- Extending `.llm-dev/config.yaml` was rejected because v2 already chose
  `.llm-dev/routes.yaml` for repo-level routing defaults and policy.
- Putting route-profile validation into dispatch/lifecycle verifiers was
  rejected because this slice must not alter dispatcher, receipt, or strict-P3
  behavior.
- Hand-writing route-profile secret regexes was rejected in favor of the
  existing route redaction helper used by S2.

## Impacts

- RPUX-1a closes the route-profile contract/setup shape only.
- RPUX-1b remains open for first-run UX and installer/non-interactive inputs.
- RPUX-2/RPUX-3/RPUX-4 remain open for capability assessment,
  route-resolution FSM, run-state snapshotting, and capability-cache hygiene.
- No dispatcher behavior, strict-P3 cardinality, lifecycle receipt semantics,
  or evidence-trust derivation changed.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-route-profile.sh examples/route-profile-fixtures/valid-minimal-first-party-native.yaml`
- `python3 examples/route-profile-fixture.py`
- `bash scripts/verify-all.sh`

## Documentation

- Updated `docs/v2/route-planner-proposal.md`.
- Updated `docs/v2/v2-proposal.md`.
- Updated `docs/v2/trackers/route-planner.md`.
