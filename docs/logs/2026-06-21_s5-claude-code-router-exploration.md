---
id: log_20260621_s5-claude-code-router-exploration
type: log
status: active
event_type: s5-claude-code-router-exploration
source: cli
branch: codex/claude-code-router-exploration
created: 2026-06-21
---

# S5 Claude Code Router Exploration

## Summary

Implemented S5 as exploratory/lower-trust Claude Code Router metadata. The
slice adds `router_substrate: claude-code-router`, keeps CCR out of model
families and strict-P3 cardinality, proves advisory-only behavior with static
fixtures, and records that S6 remains required for any strict-P3 promotion.

## Goal

Implement S5 as an exploratory Claude Code Router contract: represent CCR as
lower-trust `router_substrate` metadata, not as a model family, provider
equivalence, strict-P3 promotion path, executable allowlist expansion, or
top-level CLI capability family.

## Changes Made

- Added optional `router_substrate` lifecycle receipt metadata and route-trust
  handling that clamps any router-mediated route away from
  `first-party-native`.
- Added a narrow `claude-code-router` advisory-route predicate for GLM over the
  Claude executable with Anthropic-compatible wire protocol, endpoint audit
  metadata, and `self-asserted-router` evidence only.
- Rejected `family: claude-code-router` in dispatch and verification.
- Added static CCR fixtures, a clean-skipping CCR live probe, and a
  recommendation-only review brief for pressure-testing laundering and S6
  attestation needs.
- Updated the proposal and tracker to mark S5 complete while preserving S6 as
  the required path for any strict-P3 promotion.

## Key Decisions

- `router_substrate` is optional, non-cardinality receipt metadata like
  `serving_provider` and `wire_protocol`.
- Claude Code Router is not a model family and cannot inherit Anthropic/Claude
  first-party trust from the Claude executable stem.
- Router-mediated receipts must remain `evidence_trust_tier:
  self-asserted-router`; no router-mediated route is strict-P3 eligible in S5.
- Endpoint and redaction metadata are required for the S5 advisory predicate so
  Anthropic-compatible masquerading is visible but not promotional.

## Alternatives Considered

- Treating Claude Code Router as a provider or family was rejected because it
  would launder family cardinality and provider equivalence.
- Adding CCR to executable allowlists or `cli_capability_matrix` was rejected
  because S5 is exploratory and lower-trust.
- Promoting CCR evidence into strict-P3 was deferred to S6, which must define a
  stronger attestation model.

## Impacts

- First-party native Claude receipts remain eligible for `first-party-native`
  when no router substrate is present.
- GLM routed through Claude Code Router can pass only as advisory
  `self-asserted-router` evidence.
- Forged `first-party-native` router receipts, non-advisory CCR routes,
  missing endpoint audit metadata, raw endpoint leaks, and secret/file-surface
  leaks fail verification.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `python3 examples/model-routing-claude-code-router-fixture.py`
- `python3 examples/model-routing-claude-code-router-live-probe.py`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `bash scripts/verify-all.sh` was attempted and reached the new S5 fixture
  successfully, then failed on the pre-existing optional
  `model-routing-neuralwatt-opencode-live-probe.py` because the local
  `opencode` binary is not on `PATH`.
