---
id: log_20260620_opencode-advisory-substrate-follow-up
type: log
status: active
event_type: fix
source: codex
branch: codex/opencode-advisory-substrate
created: 2026-06-20
---

# opencode-advisory-substrate-follow-up

## Summary

Addressed the PR #85 S3 OpenCode advisory substrate review findings and added
wrapper-owned review-board evidence. Follow-up commits:

- `4a695be` — hardened OpenCode advisory route validation and fixtures.
- `e9d6b9a` — added S3 follow-up review-board evidence and updated the S3 log.

## Goal

Close the receipt-honesty and governance gaps from the PR review while keeping
OpenCode as advisory execution tooling only: no `family: opencode`, no
strict-P3 eligibility, no provider/cardinality derivation from OpenCode or
serving-provider metadata.

## Root Cause

The first S3 implementation admitted OpenCode advisory routes but did not fully
enforce GLM lineage across every model surface, left `opencode_model_ref`
under-validated, passed live endpoint material through argv to the hash helper,
and relied on an overly broad high-entropy suppression for `recovery_caveat`.
It also lacked a fresh wrapper-owned review-board package for the executable
allowlist/verifier changes.

## Fix Applied

- Dispatcher route validation now requires GLM lineage for `expected_model` and
  the model segment of `opencode_model_ref`.
- Verifier OpenCode blocks reject non-GLM `expected_model`, `model_id`,
  `resolved_model`, `model_used`, `primary_model_requested`,
  `model_candidate_list[]`, and `opencode_model_ref` model segments.
- `opencode_model_ref` must be exactly `provider/model`; provider metadata must
  be a lowercase token and match the provider prefix.
- `command_argv_redacted` is built with `json.dumps`.
- Endpoint hash input is read outside argv and hashes only
  `scheme://hostname[:port]`, with explicit unset/unparseable sentinels.
- `recovery_caveat` is no longer high-entropy-suppressed; wrapper caveats use
  `<expected-artifact>` instead of absolute paths or generated scratch IDs.
- Failed OpenCode rows require exact `artifact_sha256: sha256:missing`; failure
  classes remain a closed enum.
- `examples/model-routing-opencode-fixture.py` now covers the requested
  negatives, redaction leak surfaces, failure-state machine, forged tuple cases,
  and schema acceptance/rejection for nested vs top-level OpenCode capability.

## Key Decisions

- Added a corrective D.5 R2 verifier after committing the code fix so board
  evidence reviewed the committed diff rather than an uncommitted worktree.
- Accepted the Gemini-family AGY dispatch because it completed with a
  verdict-shaped artifact; no substitute was needed.
- Left unrelated dirty log files unstaged, per the PR follow-up plan.

## Review Board

Created and verified
`review-board/model-routing-opencode-advisory-substrate-dispatch-intent.yaml`
and `review-board/model-routing-opencode-advisory-substrate-dispatch-result.yaml`.
All rows completed:

- D.2 Claude peer — Approve.
- D.2 Gemini adversarial via AGY — Approve.
- D.5 Claude verifier — Approve.
- D.5 Claude verifier R2 — Approve; confirms `recovery_caveat` scanning and the
  provider-token / exact `sha256:missing` hardening.

## Alternatives Considered

- Re-adding broad `recovery_caveat` suppression was rejected. The wrapper now
  records a stable placeholder instead.
- Substituting Claude for Gemini was not needed because AGY/Gemini produced a
  valid verdict artifact.
- Marking the PR ready for review was deferred as requested; the branch carries
  evidence but readiness state was not changed.

## Impacts

- OpenCode advisory route receipts are stricter and more honest without
  changing strict-P3 cardinality.
- The S3 review package now cites live wrapper-owned external dispatch evidence.
- Existing S1/S2 gates and AGY behavior remain green under the full suite.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/cli-probe.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/model-routing-opencode-advisory-substrate-dispatch-intent.yaml --result review-board/model-routing-opencode-advisory-substrate-dispatch-result.yaml --adopter-root "$PWD"`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.2-claude-peer.md`
- `bash scripts/llm-dev lint-artifact --family gemini review-board/model-routing-opencode-advisory-substrate-D.2-gemini-adversarial.md`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier.md`
- `bash scripts/llm-dev lint-artifact --family claude review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r2.md`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-all.sh`
