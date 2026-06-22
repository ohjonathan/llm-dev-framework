---
id: log_20260621_implement-s5-claude-code-router-exploration
type: log
status: active
event_type: pr-100-claude-feedback-closure
source: cli
branch: codex/claude-code-router-exploration
created: 2026-06-21
---

# PR #100 Claude Feedback Closure

## Summary

## Goal

Close Claude's PR #100 review feedback without replying on GitHub: add the
required recommendation-only S5 review board, harden CCR verifier coverage, and
keep the S5/CMN-1 closure backed by board evidence.

## Changes Made

- Ran the S5 provider-limited board through the dispatch wrapper: D.2 Claude
  peer, D.2 Gemini adversarial, and D.5 Claude verifier.
- Added the S5 D.6 recommendation-only gate with `strict_p3_certified: false`
  and `merge_authority: recommendation_only`.
- Hardened CCR fixtures for non-GLM model laundering through `resolved_model`,
  `model_candidate_list`, and nested `provider_config_redacted` model fields.
- Added verifier checks for nested CCR provider-config model identifiers,
  normalized the CCR P14 family predicate, and pinned S5 CCR serving provider
  metadata to `zai`.
- Cleaned stale S5 docs/log/comment wording and normalized the
  `dispatch-family-review.sh` family-case indentation.

## Key Decisions

- Kept S5 marked closed because the follow-up adds the required board bundle in
  this PR instead of downgrading to board-pending.
- Accepted board-identified residuals as S6 inputs only: command argv/custom
  config-key lineage, `expected_model: auto` asymmetry, generic nested endpoint
  keys, and endpoint attestation.
- Kept S5 non-promotional: CCR remains metadata only, not a family or
  strict-P3 route.

## Alternatives Considered

- Downgrading the tracker to board-pending was unnecessary because local
  `claude` and `agy` were available and all board seats completed through the
  wrapper.
- Expanding CCR beyond `serving_provider: zai` was deferred to a later named
  slice.

## Impacts

- Claude's governance blocker is closed with hash-bound recommendation-only
  board evidence.
- The CCR verifier now rejects more laundering and tuple-drift cases while
  preserving the existing advisory-only contract.
- Existing S1/S2/S3/S4 fixtures continue to pass under the targeted suite.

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
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-claude-code-router-exploration-dispatch-intent.yaml --result review-board/model-routing-claude-code-router-exploration-dispatch-result.yaml --adopter-root "$PWD"`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-claude-code-router-exploration-D.2-claude-peer.md`
- `bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-claude-code-router-exploration-D.2-gemini-adversarial.md`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-claude-code-router-exploration-D.5-claude-verifier.md`
- `bash scripts/verify-all.sh` was attempted and reached the S5 board bundle
  and CCR fixture successfully, then failed only on the pre-existing optional
  `model-routing-neuralwatt-opencode-live-probe.py` because `opencode` is not
  on `PATH`.
