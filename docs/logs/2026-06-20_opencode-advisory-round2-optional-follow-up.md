---
id: log_20260620_opencode-advisory-round2-optional-follow-up
type: log
status: active
event_type: fix
source: codex
branch: codex/opencode-advisory-substrate
created: 2026-06-20
---

# opencode-advisory-round2-optional-follow-up

## Summary

Implemented the PR #85 round-2 optional follow-up for the S3 OpenCode
advisory substrate. The reviewer approval was already non-blocking; this pass
closed the remaining low verifier guard gap, clarified governance labeling for
provider-limited review evidence, and refreshed the review-board bundle with a
narrow D.5 R3 verifier artifact.

## Root Cause

The OpenCode verifier path already rejected failure classifications on completed
rows and required classifications on failed rows, but the non-terminal status
branch returned early under `--allow-pending` before checking for a stray
`opencode_dispatch_failure_class`. That left a small receipt-honesty gap where a
pending OpenCode advisory row could carry terminal-failure metadata and still be
treated as informational.

The S3 board also needed clearer merge-governance labeling because OpenCode is
an advisory execution CLI substrate and cannot be strict-P3 cardinality evidence.

## Fix Applied

`scripts/verify-family-dispatch.sh` now checks OpenCode non-terminal rows for
`opencode_dispatch_failure_class` before the pending early-continue path. Any
OpenCode advisory row with status other than `completed` or `failed` is rejected
when it carries the failure-class field, including under `--allow-pending`.

`examples/model-routing-opencode-fixture.py` now covers a pending OpenCode row
with a stray failure class. The board intent declares
`merge_authority: recommendation_only`, and the proposal/tracker guidance now
states that advisory, non-cardinality substrate allowlist widening may use the
available provider-limited board only when it declares
`strict_p3_certified: false` and `merge_authority: recommendation_only`.

Added a corrective Claude D.5 R3 verifier artifact for the specific round-2
scope: non-terminal failure-class guard, governance labeling, and preservation
of the prior S3 OpenCode invariants.

## Testing

- `git diff --check`
- `bash -n scripts/verify-family-dispatch.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-opencode-advisory-substrate-dispatch-intent.yaml --result review-board/model-routing-opencode-advisory-substrate-dispatch-result.yaml --adopter-root "$PWD"`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r3.md`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-all.sh`
