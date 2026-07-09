---
id: issue-190-provider-limited-fallback-receipt-generator-D.4-fix-summary
phase: D.4
role: fix-author
family: codex
status: completed
---

# D.4 Fix Summary

## Fixes

- Closed `D2-CODEX-P1-1` by making `--from-failed-dispatch` and `--dispatch-id` mandatory. The generator no longer self-creates a failed attempt row.
- Closed `D2-CODEX-P1-2` by requiring the matched dispatch row to be non-completed, exit non-zero, `dispatch_method: external-cli`, and hash-bound to the manifest blockage evidence. The emitted dispatch result preserves the failed row's artifact path/hash.
- Closed `D2-CODEX-P2-1` by adding `--base main`, adding `scripts/verify-all.sh` to scope, and activating `allowed_path_patterns`.
- Closed `D2-CODEX-P2-2` by adding provider-equivalence lookup for provider-scoped blockages without `affected_families[]`.
- Closed `D2-CODEX-P3-1` by deferring generated fallback artifact writes until after lock, inventory deliverable id, receipt-list shape, and duplicate tuple validation.

## Regression Coverage

- Added `examples/v1_8-fallback-fixtures/failed-dispatches/codex-B1-dispatch-result.yaml`.
- Expanded `run-record-fallback-receipt-fixtures.sh` with completed-dispatch, provider-scoped-no-affected, and inventory-mismatch-no-artifacts cases.
- Updated README, playbook, CHANGELOG, v1.8 fallback spec, and the issue #190 spec/manifest to document the mandatory failed dispatch binding.

## Verification

- `bash -n scripts/llm-dev`
- `bash -n examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh`
- `bash examples/v1_8-fallback-fixtures/run-record-fallback-receipt-fixtures.sh`
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml --mode provider-limited-fallback`
- `bash scripts/verify-adopter.sh manifests/issue-190-provider-limited-fallback-receipt-generator.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-190-provider-limited-fallback-receipt-generator.yaml --base main`
- `scripts/llm-dev --help | grep -c 'record-fallback-receipt'`
- `git diff --check`
