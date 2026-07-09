---
id: issue-191-attested-route-deliverable-id-redaction-D.2-codex-adversarial
deliverable_id: issue-191-attested-route-deliverable-id-redaction
phase: D.2
role: adversarial
family: codex
status: completed
---

# Phase D.2 Adversarial Review

## Verdict

approve-with-comments

No blocking issues found. The implementation suppresses only exact manifest-derived high-entropy candidate tokens, threads that allowance through the lifecycle and dispatch verifier scan surfaces, and preserves fail-closed behavior when `verify-family-dispatch.sh` has no readable manifest identity.

## Findings

- **blocker**: None.
- **comment**: The issue #191 scope gate command fails in this worktree, but the reported paths are unrelated pre-existing untracked files outside the issue #191 implementation plus no issue #191 code escape. I did not treat this as an implementation blocker. Reproduction: `bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-191-attested-route-deliverable-id-redaction.yaml --base main` exits 1 and lists unrelated `docs/logs/...`, `docs/reports/model-capability/test-inventory.*`, and `review-board/.prompts/mr-local-cli-class-fix...` paths.

## Adversarial Checks

- The scanner normalizes explicit allowed values only as non-empty strings and does not add `deliverable_id` or `id` to global field suppressions (`scripts/_lib/route_redaction.py:542`, `scripts/_lib/route_redaction.py:1488`).
- The high-entropy allowance is applied at candidate-token comparison time, before the entropy finding is emitted, and only for exact equality (`scripts/_lib/route_redaction.py:1117`).
- Secret-shape scans still run before high-entropy suppression for env assignments, URLs, bearer, `sk-`, GitHub, GitLab, Slack, OAuth, AWS, and JWT shapes (`scripts/_lib/route_redaction.py:1089`, `scripts/_lib/route_redaction.py:1096`, `scripts/_lib/route_redaction.py:1103`).
- Lifecycle verification derives the allowance from `manifest.id` and threads it into receipt records, output artifacts, transcripts, stderr, dispatch result records, and the child dispatch verifier invocation via `--manifest` (`scripts/verify-lifecycle.sh:814`, `scripts/verify-lifecycle.sh:831`, `scripts/verify-lifecycle.sh:1842`, `scripts/verify-lifecycle.sh:1982`, `scripts/verify-lifecycle.sh:2030`, `scripts/verify-lifecycle.sh:2065`, `scripts/verify-lifecycle.sh:2243`, `scripts/verify-lifecycle.sh:2303`).
- Dispatch verification keeps explicit unreadable `--manifest` hard-failing in shell preflight and otherwise derives the allowance only from the loaded manifest document (`scripts/verify-family-dispatch.sh:130`, `scripts/verify-family-dispatch.sh:193`, `scripts/verify-family-dispatch.sh:209`).
- Dispatch verification passes the allowance to dispatch result records, committed artifacts, and committed prompt/stdin/raw-output/stderr sidecars (`scripts/verify-family-dispatch.sh:2987`, `scripts/verify-family-dispatch.sh:3826`, `scripts/verify-family-dispatch.sh:4216`).
- Fixtures cover the required text, record, adjacent-secret, unknown-token, absent-manifest, and strict-P3 lifecycle paths (`examples/model-routing-redaction-fixture.py:760`, `examples/model-routing-redaction-fixture.py:778`, `examples/model-routing-redaction-fixture.py:790`, `examples/model-routing-redaction-fixture.py:800`, `examples/model-routing-redaction-fixture.py:1312`, `examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml:1`).

## Verification

- `ontos activate` completed with `usable_with_warnings`; loaded IDs included `v2-implementation-tracker`, `v2-master-proposal`, `v2-execution-plan`, `v1.10.0-antigravity-cli-migration-proposal`, and `v2-addendum-1-post-wave-1`.
- Read the issue #191 manifest, spec, tracker, B.1 reviews, and B.3 canonical verdict.
- `python3 examples/model-routing-redaction-fixture.py` passed and emitted all required issue #191 cases, including `known-deliverable-id-text-pass`, `known-deliverable-id-record-pass`, `known-deliverable-id-still-catches-secret`, `unknown-deliverable-id-still-fails`, and `dispatch-verifier-without-manifest-still-fails`.
- `scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml` passed with `verify-lifecycle: status=strict_p3_review_complete`. It also printed the local config warning `missing required config key 'framework_path'`, but exited 0.
- Targeted scanner probes confirmed the exact allowed token is clean, suffix and adjacent high-entropy tokens fail, an unknown deliverable-like token fails in record scanning, and allowed-looking `sk-`, GitHub, JWT, URL, and secret-key cases still produce secret-redaction diagnostics.
- `bash scripts/verify-family-dispatch.sh --allow-pending --intent examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-intent.yaml --result examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-result.yaml --manifest /tmp/no-such-manifest-issue-191.yaml` exited 1 with `--manifest <path> must be readable`, preserving explicit unreadable-manifest fail-closed behavior.

## Residual Risk

The only residual risk I see is operational: the global changed-path scope gate cannot pass until unrelated untracked files are removed, ignored, or excluded by the owner of those changes. The implementation under review does not introduce a redaction bypass in the required scanner or verifier paths.
