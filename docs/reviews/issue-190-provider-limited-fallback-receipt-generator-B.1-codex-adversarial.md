---
id: issue-190-provider-limited-fallback-receipt-generator-B.1-codex-adversarial
deliverable_id: issue-190-provider-limited-fallback-receipt-generator
phase: B.1
role: adversarial
family: codex
status: completed
evidence_labels_used: [static-inspection]
---

## Summary

Reviewed the Phase A spec against the deliverable manifest and GitHub issue #190 acceptance criteria. The goal is aligned, but the current spec is not approvable: it defines receipt-generation paths that conflict with the read-only verifier contract and omits an explicit issue-required strict-P3 refusal fixture.

## Findings

- **blocker**: The spec's zero-attempt and failed-dispatch receipt semantics are not compatible with the current verifier contract. The spec says a no-failed-dispatch receipt may bind to blockage evidence and use a generator marker, with `exit_code: 0` for a "zero-attempt blocked-seat receipt" ([spec](/private/tmp/llm-dev-framework-issue-190/docs/specs/issue-190-provider-limited-fallback-receipt-generator-spec.md:97)). But the manifest makes `scripts/verify-lifecycle.sh` read-only ([manifest](/private/tmp/llm-dev-framework-issue-190/manifests/issue-190-provider-limited-fallback-receipt-generator.yaml:35)), and the verifier now rejects fallback receipts without a legitimate `external-cli`, `agy`, or `external-api` attempt ([verifier](/private/tmp/llm-dev-framework-issue-190/scripts/verify-lifecycle.sh:1496)). It also filters fallback dispatch-result rows to `completed`, `provider-limited-fallback-complete`, or `operator-judged-fallback-complete`, so binding directly to a raw `failed` row as described by `--from-failed-dispatch` is likely to fail ([verifier](/private/tmp/llm-dev-framework-issue-190/scripts/verify-lifecycle.sh:393), [verifier](/private/tmp/llm-dev-framework-issue-190/scripts/verify-lifecycle.sh:2328)). The spec needs to define an exact generated dispatch intent/result shape accepted by the existing verifier, or the manifest must stop claiming the verifier is read-only.

- **blocker**: Issue #190 explicitly requires a negative fixture proving the generator refuses to emit `strict_p3_candidate: true`. The spec only implies this via hard-coding `strict_p3_candidate: false` and a generic error case ([spec](/private/tmp/llm-dev-framework-issue-190/docs/specs/issue-190-provider-limited-fallback-receipt-generator-spec.md:93), [spec](/private/tmp/llm-dev-framework-issue-190/docs/specs/issue-190-provider-limited-fallback-receipt-generator-spec.md:124)); its negative fixture list does not include the strict-P3 refusal case ([spec](/private/tmp/llm-dev-framework-issue-190/docs/specs/issue-190-provider-limited-fallback-receipt-generator-spec.md:138)). The manifest cardinality checks likewise cover help, positive completion, missing blockage, and tampered evidence, but not strict-P3 refusal ([manifest](/private/tmp/llm-dev-framework-issue-190/manifests/issue-190-provider-limited-fallback-receipt-generator.yaml:52)).

- **should-fix**: The manifest does not gate all spec/issue acceptance criteria. The mutated generated receipt rejection and docs-update requirements are in the spec acceptance list ([spec](/private/tmp/llm-dev-framework-issue-190/docs/specs/issue-190-provider-limited-fallback-receipt-generator-spec.md:163)), but the gate prerequisites only cover positive verification, scope, help exposure, verifier artifacts, blocker closure, and branch state ([manifest](/private/tmp/llm-dev-framework-issue-190/manifests/issue-190-provider-limited-fallback-receipt-generator.yaml:162)). Add explicit gate/cardinality coverage or make the smoke script contract name these cases.

## Verdict

needs-fixes
