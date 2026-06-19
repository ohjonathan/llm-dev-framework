---
id: log_20260618_address-pr-75-glm-review-feedback
type: log
status: active
event_type: fix
source: codex
branch: codex/glm-5-2-proposal-review
created: 2026-06-18
---

# Address PR 75 GLM review feedback

## Summary

Reviewed the latest PR #75 review-board comment and addressed the requested
proposal-package fixes for the GLM 5.2 native model option proposal.

## Goal

Make the proposal review package acceptable for LLM review-board execution by
removing author-family self-review, making the non-strict-P3 status structured,
and tightening the external-api provenance/redaction contract before any future
implementation PR.

## Key Decisions

- Kept `authoring_session_family: codex` as disclosure only.
- Moved the B.1 peer and B.3 consolidator seats from Codex to Claude, while
  leaving Gemini as the adversarial family.
- Added `strict_p3_claim: false` and `review_board_classification:` to the
  dispatch intent.
- Updated the B.3 prompt to use `verify-family-dispatch.sh --allow-pending`
  and require completed B.1 rows before consolidation.
- Added proposal guidance for endpoint parsing, request hash canonicalization,
  response hashing, provider response ids, write-time redaction, metadata
  allowlisting, and the self-attested nature of `external-api` provenance.

## Alternatives Considered

- Adding `self_review: true` to Codex seats was rejected because the cleaner
  response was to remove Codex from runnable review seats.
- A B.1-only snapshot intent for the consolidator precheck remains viable, but
  `--allow-pending` was enough for this pending proposal-board package.

## Impacts

The PR remains proposal-only and does not change runtime implementation files.
The review-board package can now be dispatched without guaranteed B8.5
self-review failure once artifacts materialize.

## Testing

- `bash scripts/verify-family-dispatch.sh --allow-pending --intent review-board/glm-5-2-native-model-option-dispatch-intent.yaml --result review-board/glm-5-2-native-model-option-dispatch-result.yaml`
- `git diff --check`
- `git diff --cached --check`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-all.sh`
