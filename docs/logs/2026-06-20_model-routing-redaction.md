---
id: log_20260620_model-routing-redaction
type: log
status: active
event_type: feature
source: codex
branch: codex/model-routing-redaction
created: 2026-06-20
---

# model-routing-redaction

## Summary

Goal: implement PR #80 S2 redaction and endpoint-origin audit enforcement on
`codex/model-routing-redaction` from fresh `main`, without adding OpenCode,
GLM, router, API-key, or provider runtime support.

Outcome: implementation and focused fixtures are in place locally, but the
review-board completion gate is blocked. Claude peer completed through the
wrapper. Gemini/AGY produced repeated timeout/non-verdict captures; direct
Gemini then failed with the installed CLI's unsupported-client tier error. Per
the S2 plan, no commit, push, or draft PR was created.

## Implementation

Key decisions:

- Added `scripts/_lib/route_redaction.py` as the single verifier helper for
  positive redaction markers, known secret/env names, secret-shaped values,
  structured env/config validation, endpoint-origin audit/public disclosure,
  file-scan scoping, and lifecycle receipt/result S2 metadata parity.
- Wired S2 checks into `verify-family-dispatch.sh` and `verify-lifecycle.sh`
  after route-trust derivation. File surfaces are scanned only when S2 route
  or redaction metadata makes a row/receipt in scope.
- Kept S2 fields receipt/result-scoped. `deliverable-manifest.schema.yaml`
  was not given manifest-level S2 fields; `lifecycle-receipt-inventory` gained
  optional receipt fields without a schema-version bump.
- Closed CSF-3 and CSF-6 in the tracker only for S2 verifier-backed redaction
  and endpoint audit behavior. S3-S6 remain open.
- After Gemini adversarial review surfaced edge cases, hardened the helper for
  all high-entropy candidates after safe digests, prefixed secret query keys,
  embedded JSON snapshots, link-local/private IP public endpoint URLs, and
  receipt/result S2 metadata divergence.

Alternatives considered:

- Directly broadening S2 into runtime/router/API-key support was rejected as
  out of scope.
- Accepting AGY's non-verdict Gemini stdout as review evidence was rejected
  because the F35 artifact-shape contract must remain verifier-enforced.
- Continuing to GPT verifier dispatch after Gemini failed was rejected because
  the plan explicitly says to stop when the strict-capable board cannot
  complete after repo-precedent retries.

## Testing

Passed after the latest implementation changes:

- `git diff --check`
- `bash scripts/verify-lifecycle.sh --help >/dev/null`
- `bash scripts/verify-schema.sh`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`

Passed before review-board retries and later hardening patches:

- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/verify-all.sh`

Blocked:

- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-redaction-dispatch-intent.yaml --result review-board/model-routing-redaction-dispatch-result.yaml`
  fails because the Gemini adversarial dispatch is failed and the GPT verifier
  was intentionally not dispatched after the Gemini board block.

## Documentation

Updated Template 02, the model-routing proposal, the tracker, schema comments,
fixture descriptors, and the S2 review-board packet. The review-board packet is
local blocked evidence, not merge-ready proof.
