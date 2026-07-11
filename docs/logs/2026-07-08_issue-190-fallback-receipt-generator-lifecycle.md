---
id: log_20260708_issue-190-fallback-receipt-generator-lifecycle
type: log
status: active
event_type: fix
source: codex
branch: main
created: 2026-07-08
---

# Issue 190 fallback receipt generator lifecycle

## Goal

Run the full llm-dev-framework lifecycle through D.5 for GitHub issue #190 and merge PR #193 after approval. The deliverable adds a supported provider-limited fallback receipt generator so operators do not hand-author the fallback receipt and dispatch bundle required by `verify-lifecycle --mode provider-limited-fallback`.

## Root Cause

Provider-limited fallback was verifier-supported but not generator-supported. Operators had to compute and transcribe `fallback_disclosure` hashes and dispatch metadata manually, which recreated the same hand-authored receipt failure class the framework avoids for normal strict-P3 dispatch receipts.

## Key Decisions

- Kept the slice inside the issue manifest scope and left `scripts/verify-lifecycle.sh` read-only.
- Implemented `scripts/llm-dev record-fallback-receipt` as fallback-only; it refuses strict-P3 candidate claims.
- Required `--from-failed-dispatch` plus `--dispatch-id` so the generated receipt is derived from a real failed external dispatch row.
- Tightened failed-row validation to require `status: failed`, non-zero `exit_code`, and `dispatch_method: external-cli`.
- Downscoped the evidence claim after GLM review: the generator binds to manifest-declared blockage evidence at generation time, while the existing verifier validates receipt evidence path/sha self-consistency.

## Fix Applied

- Added `record-fallback-receipt` to `scripts/llm-dev`.
- Added issue #190 fixture manifests, failed-dispatch inputs, generated receipt examples, and a runner covering positive and negative cases.
- Wired the generator fixtures into `scripts/verify-all.sh`.
- Added lifecycle artifacts through D.5 under `docs/reviews/`, plus issue spec/tracker/manifest updates.
- Updated README, playbook, CHANGELOG, and v1.8 fallback spec documentation.

## Alternatives Considered

- Editing `scripts/verify-lifecycle.sh` to cross-check receipt evidence equality against the manifest blockage entry was not done because that verifier is a read-only composition target and forbidden path for this issue.
- Continuing to claim verifier-enforced manifest equality was rejected after GLM falsification; docs now describe the actual trust boundary.
- Hand-authoring fallback receipts remained rejected because issue #190 exists to remove that operator path.

## Impacts

- Operators have a supported command for provider-limited fallback receipt creation.
- Strict-P3 remains unchanged: generated fallback receipts use `strict_p3_candidate: false` and never certify strict-P3.
- The PR carries explicit fixture coverage for missing blockage, strict request refusal, tampered manifest evidence, completed dispatch rows, exit-zero failed rows, nonfailed statuses, provider-scoped blockage without `affected_families[]`, inventory mismatch without artifact side effects, and mutated receipt digest mismatch.

## Testing

- `bash -n scripts/llm-dev`
- `bash -n examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh`
- `bash examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh`
- `examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh mutated-generated-receipt`
- `examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh exit-zero-failed-status`
- `examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh nonfailed-status`
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml --mode provider-limited-fallback`
- `bash scripts/verify-adopter.sh manifests/issue-190-provider-limited-fallback-receipt-generator.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-190-provider-limited-fallback-receipt-generator.yaml --base main`
- `scripts/llm-dev --help | grep -c 'record-fallback-receipt'`
- `git diff --check`
- `bash scripts/verify-all.sh` passed the issue #190 generator fixture section but still failed known baseline gates: `verify-family-dispatch.sh`, `model-routing-neuralwatt-opencode-live-probe.py`, and `model-routing-strict-p3-attestation-fixture.py`.

## Merge

PR #193 was approved to merge by the user after GLM re-review. The branch was `codex/issue-190-fallback-receipt-generator`.
