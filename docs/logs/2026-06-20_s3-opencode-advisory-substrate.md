---
id: log_20260620_s3-opencode-advisory-substrate
type: log
status: active
event_type: feature
source: codex
branch: codex/opencode-advisory-substrate
created: 2026-06-20
---

# S3 OpenCode advisory substrate

## Summary

Implemented S3 OpenCode advisory substrate on
`codex/opencode-advisory-substrate`. OpenCode is represented only as
`execution_cli: opencode` under the real model family `glm`; `family:
opencode` remains rejected and OpenCode receipts remain advisory
`self-asserted-router` evidence.

## Goal

Add a narrow OpenCode route substrate that can invoke an OpenAI-compatible
provider through `opencode run`, record honest route metadata, redact
secret-bearing config/env/endpoint data, classify provider/tool failures, and
preserve strict-P3 cardinality as family-derived.

## Key Decisions

- Implemented S3 directly against dispatch intents, not route profiles.
- Allowed `--family glm` only for `expected_cli: opencode`,
  `advisory_only: true`, and `advisory_mode: route`.
- Rejected `--family opencode` and verifier result rows with
  `family: opencode`.
- Required route metadata: `serving_provider`, `wire_protocol:
  openai-compatible`, `evidence_trust_tier: self-asserted-router`, logical
  `model_id`, `opencode_model_ref`, endpoint hash/label audit metadata, and
  `execution_cli: opencode`.
- Kept provider/cardinality derivation on `family`; no OpenCode entry was added
  to provider equivalence.
- Used wrapper-owned `opencode run --model <provider/model> --dir <repo-root>
  <prompt>` argv and isolated inline `OPENCODE_CONFIG_CONTENT` with env-var
  references rather than raw secrets.
- Added closed failure classification for `missing-auth`, `auth-401-403`,
  `not-found-404`, `rate-limit-429`, `server-5xx`, `timeout`, and
  `malformed-output`.

## Alternatives Considered

- Route-profile consumption was deferred to the v2.0 route planner.
- GLM dogfood with a live provider was left to S4.
- Claude Code Router remained S5 exploration.
- Strict-P3 promotion remained S6 pending independent attestation and a
  strict-P3-capable board.

## Implementation

- Extended `scripts/dispatch-family-review.sh` with S3 OpenCode advisory route
  validation, config isolation, invocation, verdict-shape promotion, redacted
  route metadata, and failure classification.
- Extended `scripts/verify-family-dispatch.sh` with the named
  `opencode_advisory_route` predicate, route trust checks, executable-stem
  exception, OpenCode failure-class validation, and route-mode advisory output.
- Updated `scripts/cli-probe.sh`, `manifest/deliverable-manifest.schema.yaml`,
  `templates/02-phase-dispatch-handoff.md`, proposal docs, and tracker docs for
  OpenCode-as-tooling guidance.
- Added `examples/model-routing-opencode-fixture.py` and
  `examples/model-routing-opencode-fixtures/S3-opencode-advisory-route.yaml`,
  and wired the fixture into `scripts/verify-all.sh`.
- Narrowed route redaction false positives for wrapper-generated capture and
  supersession IDs while preserving explicit secret-pattern scanning; recovery
  caveats use stable placeholders and remain scanned like ordinary metadata.

## PR #85 Follow-Up

- Commit `4a695be` addressed the PR review findings around receipt honesty and
  robustness: GLM lineage is enforced on OpenCode intent/result model surfaces,
  `opencode_model_ref` is exactly `provider/model`, provider tokens are lowercase
  metadata tokens, command argv redaction is JSON-built, endpoint hashing reads
  the live URL outside argv and hashes only `scheme://hostname[:port]`, and the
  malformed-output classifier falls through through one final branch.
- Removed `recovery_caveat` from high-entropy suppression. Wrapper recovery
  caveats now use `<expected-artifact>` instead of absolute paths or generated
  scratch IDs.
- Tightened failed OpenCode advisory rows to require the exact
  `artifact_sha256: sha256:missing` sentinel and expanded the fixture matrix for
  malformed refs, non-GLM logical/model-ref values, result-only/intent-only
  forgeries, missing trust/endpoint audit, failure-class state, and schema
  top-level/nested OpenCode capability behavior.

## Review Board

Created a PR #85 follow-up board under
`review-board/model-routing-opencode-advisory-substrate-*`:

- D.2 Claude peer:
  `review-board/model-routing-opencode-advisory-substrate-D.2-claude-peer.md`
  — Approve.
- D.2 Gemini adversarial via AGY:
  `review-board/model-routing-opencode-advisory-substrate-D.2-gemini-adversarial.md`
  — Approve.
- D.5 Claude verifier/consolidator:
  `review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier.md`
  — Approve.
- D.5 Claude verifier R2:
  `review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r2.md`
  — Approve; verifies committed follow-up diff `4a695be`, confirms
  `recovery_caveat` is not high-entropy-suppressed, and confirms the provider
  token / exact `sha256:missing` hardening.

Board verification passed:

- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-opencode-advisory-substrate-dispatch-intent.yaml --result review-board/model-routing-opencode-advisory-substrate-dispatch-result.yaml --adopter-root "$PWD"`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.2-claude-peer.md`
- `bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-opencode-advisory-substrate-D.2-gemini-adversarial.md`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier.md`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r2.md`

## Impacts

- S3 OpenCode routes can produce non-gating advisory receipts for GLM through an
  OpenAI-compatible provider path.
- OpenCode cannot increase strict-P3 provider cardinality and cannot assert
  `first-party-native` trust.
- Top-level `cli_capability_matrix.opencode` is rejected; substrate capability
  overrides must live under a real family such as
  `cli_capability_matrix.glm.execution_clis.opencode`.
- Existing first-party dispatch and AGY behavior remain covered by the full
  conformance suite.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/cli-probe.sh`
- `bash -n scripts/verify-all.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-all.sh`

## Documentation

Updated the model-routing proposal, model-routing tracker, and phase-dispatch
handoff template to state that S3 is implemented, OpenCode is tooling rather
than intelligence, GLM dogfood remains S4, Claude Code Router remains S5, and
strict-P3 promotion remains S6.
