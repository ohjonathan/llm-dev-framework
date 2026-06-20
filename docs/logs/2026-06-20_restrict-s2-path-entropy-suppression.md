---
id: log_20260620_restrict-s2-path-entropy-suppression
type: log
status: complete
event_type: model-routing-redaction
source: cli
branch: codex/model-routing-redaction
created: 2026-06-20
---

# Restrict S2 path entropy suppression

## Summary

Closed the final PR #84 S2 redaction review gaps before merge. The follow-up
passes restricted row-scalar path entropy suppression to framework-owned path
fields and preserved S2 verifier enforcement across dispatch results and
lifecycle receipt rows.

## Changes Made

- Added S2 row-scalar scanning for additive receipt/result fields, including
  `stderr_tail_200`, `command_argv_redacted`, and future diagnostic/config
  scalars.
- Replaced broad `_hash` and `_path` exemptions with shape-aware handling:
  hash fields skip only safe digest-shaped values, and path high-entropy
  suppression applies only to exact known verifier path fields.
- Added executable fixture regressions for `leaked_hash`,
  `openai_api_key_hash`, `leaked_path`, and high-entropy path-segment
  laundering.
- Preserved S2 contract boundaries: no schema-version bump, no route-trust or
  cardinality changes, no runtime/provider support expansion.

## Testing

- `git diff --check`
- `python3 -m py_compile scripts/_lib/route_redaction.py examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-lifecycle.sh --help >/dev/null`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-redaction-dispatch-intent.yaml --result review-board/model-routing-redaction-dispatch-result.yaml`
- `bash scripts/verify-all.sh`
