---
id: external-review-provenance-hardening-spec-v1.0
deliverable_id: llm-dev-external-review-provenance-hardening
phase: A
role: spec-author
family: claude-opus
status: completed
---

# External Review Provenance Hardening Spec v1.0

## Goal

Harden `llm-dev` framework provenance so external review claims can be distinguished from local prose, incomplete wrapper runs, advisory-only evidence, same-provider model variants, and provider-limited exception closure.

## Doctrine

Strict P3 remains the only full framework-certification path. A complete strict-P3 lifecycle claim must cite completed Phase B engineering verdicts for `peer`, `alignment`, and `adversarial` roles from three distinct non-author families. The adversarial role must come from a provider whose provider segment differs from the Phase A author provider segment.

`provider-limited-review-exception` is the only named transition exception. It is warning-only. It may record a user-authorized provider-limited closure, but it does not certify strict P3 and must preserve the strict-P3 gap in the retro/final report.

## Terminology

- Provider: the external service or product line owner, derived from the first family segment when no richer provider metadata is present. Examples: `claude`, `gemini`, `codex`.
- Family: the review family label used by lifecycle artifacts and P3 cardinality. Examples: `claude-opus`, `claude-sonnet`, `gemini`, `codex`.
- Model variant: a provider-local model name or tier. Same-provider variants may be useful evidence, but they do not establish provider diversity and may not be represented as distinct provider proof.
- Real provider evidence: a completed dispatch/result/artifact bundle produced by `dispatch-family-review.sh`, verified with `verify-family-dispatch.sh --require-complete`, with prompt, raw output, artifact path, provider/CLI/model metadata, and artifact hashes matching the bundle.

## Evidence Rules

Completed wrapper entries count only when `verify-family-dispatch.sh --require-complete` passes.

Pending entries do not count.

Failed entries do not count unless they are explicitly advisory and have a completed superseder that passes bundle verification.

Advisory-only entries do not count toward P3 cardinality.

Wrapper frontmatter, intent files, and local consolidation prose do not count as lifecycle role proof. Role proof comes from completed lifecycle verdict artifacts with frontmatter matching the expected role, phase, family, and status.

Gemini or other stdout-oriented wrappers must preserve substantive raw output. Rate-limit text, empty stdout, prompt echoes, or non-substantive wrapper messages are not completed review evidence.

## Final Gate

`verify-family-dispatch.sh --require-complete` must pass for Phase B, D.2, and D.5 bundles before consolidation or final proof.

Manifests that set `require_lifecycle_dispatch_bundles: true` require strict lifecycle retros to cite `required_dispatch_bundles[]` for B.1, D.2, and D.5. `verify-lifecycle-claim.sh --manifest` must verify every cited intent/result pair with `verify-family-dispatch.sh --require-complete` and fail if any of those required phase bundles is absent; this is the strict happy-path counterpart to the warning-only exception bundle list.

`verify-lifecycle-claim.sh` must fail non-exception warnings even when `--allow-warn` is supplied. With `--allow-warn`, it may pass only when all of the following are true:

- The lifecycle block contains `p3_exception.name: provider-limited-review-exception`.
- `p3_exception.certification` is `warning-only`.
- `p3_exception.authorization_ref` is explicit and non-hollow.
- `p3_exception.strict_p3_gap` preserves the exact strict-P3 gap.
- `p3_exception.caveat_text` states that strict P3 is not certified and the exception is warning-only.
- `p3_exception.required_dispatch_bundles[]` cites real completed wrapper intent/result pairs, and every pair passes `verify-family-dispatch.sh --require-complete`.
- Every verifier diagnostic being downgraded is a strict-P3 proof gap. Missing D.6 gates, missing Phase A/B/D artifacts, forbidden mode phrases, product verdict gaps, invalid modes, manifest/spec author disagreement, and other non-P3 defects remain failures.

## Required Implementation

1. Add manifest schema support for a top-level `p3_exception` object with the named exception, warning-only certification, explicit authorization, strict-P3 gap, caveat text, and required dispatch bundle references.
2. Add retrospective template guidance for the same block.
3. Update doctrine and playbook language to distinguish provider, family, and model variant.
4. Update `verify-lifecycle-claim.sh --allow-warn` to accept only the named exception and to call `verify-family-dispatch.sh --require-complete` for every cited exception bundle.
5. Add regression coverage showing that `--allow-warn` fails without the exception, fails for non-P3 defects, and passes only for a complete provider-limited exception.
6. Preserve existing strict happy-path behavior.

## Non-Goals

- Reopen Johnny-OS Phase 4 product implementation.
- Modify `src/`, `tests/`, generated Ontos files, prompt files, or `/Users/jonathanoh/fsm`.
- Treat this exception as merge, push, PR, or release authority.
