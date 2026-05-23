---
id: v1-9-1-provider-limited-fallback-verifier-repair-retro
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
type: retro
status: complete
date: 2026-05-23
target_release: v1.9.1
issues:
  - https://github.com/ohjonathan/llm-dev-framework/issues/28
mode_label: framework lifecycle
author_family: claude
---

# v1.9.1 — Provider-Limited Fallback Verifier Repair (Retrospective)

## Context

[GitHub issue #28](https://github.com/ohjonathan/llm-dev-framework/issues/28) reported that v1.8.0 `scripts/verify-lifecycle.sh --mode provider-limited-fallback` routed every receipt through `scripts/verify-family-dispatch.sh --require-complete`, which only understands strict external-CLI dispatch. Honest no-CLI fallback bundles failed verification even when fully documented and hash-bound.

This slice repairs the routing by adding a receipt-category branch in the verifier: strict-P3 candidate receipts continue through the strict CLI verifier; provider-limited fallback and operator-judged receipts take a new in-process fallback provenance check; mechanical-stub receipts take no dispatch path.

## Lifecycle-backing inventory

| Phase | Artifact path | Author family |
| --- | --- | --- |
| 0 | [manifest/v1.9.1-provider-limited-fallback-verifier-repair.yaml](../../manifest/v1.9.1-provider-limited-fallback-verifier-repair.yaml) | claude |
| A | [docs/specs/v1.9.1-provider-limited-fallback-verifier-repair-spec.md](../specs/v1.9.1-provider-limited-fallback-verifier-repair-spec.md) | claude |
| C | [scripts/verify-lifecycle.sh](../../scripts/verify-lifecycle.sh) + [examples/v1_8-fallback-fixtures/_build_fixtures.py](../../examples/v1_8-fallback-fixtures/_build_fixtures.py) | claude |
| D.2 | [review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.2-codex-{peer,alignment,adversarial}.md](../../review-board/) | codex (3 roles) |
| D.3 | [review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.3-verdict.md](../../review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.3-verdict.md) | claude (orchestrator-authored consolidation) |
| D.4 | [review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.4-fix-summary.md](../../review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.4-fix-summary.md) | claude |
| D.5 | [review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.5-claude-verifier.md](../../review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.5-claude-verifier.md) | claude (operator-judged) |
| E | this file | claude |

**Author family**: claude. **Mode label**: `framework lifecycle` with `merge_authority.mode: recommendation_only` (v1.9.0 precedent). Certification statement: `provider_limited_fallback_complete` — not strict-P3 certified because the D.5 verifier was operator-judged (claude same-family overlap) and codex / gemini / gpt verifier dispatch were not exercised on this host.

## Metrics

| Metric | Value |
| --- | --- |
| Phases executed | 0 → A → C → D.2 → D.3 → D.4 → D.5 → E |
| Worker sessions | 1 (codex D.2 review) + orchestrator (claude) for all other phases |
| Halts by class | 0 |
| Blockers raised in D.2 | 2 (F1, F2) |
| Should-fix raised in D.2 | 3 (F3, F4, F5) |
| Blockers preserved → D.4 fix | 2 |
| Should-fix addressed in D.4 | 3 |
| Fix loops | 1 (D.4 once; verifier-loop = 0) |
| Test deltas | +5 fixtures (1 positive, 4 negative); existing v1.8 fixtures unchanged |
| Bugs caught by D.2 review | 5 — without codex's review, F1 and F2 would have shipped silently |

## What worked

- **Single-family codex D.2 review caught both blockers.** The peer / alignment / adversarial lenses each picked up a different facet of the inverted no-reason predicate and the missing-field bypass. A single-family three-role review under `recommendation_only` mode is sufficient when the implementation surface is small and well-scoped. Evidence: D.2 verdict files cite reproductions of both F1 and F2 attack vectors.
- **The in-process fallback provenance check did not need new infrastructure.** The existing `harness_blocked_families[]` lookup index, `re_adj_index`, and `fallback_disclosure` validation pass (~lines 1176–2106 of `verify-lifecycle.sh`) provided all the cross-references; the new code only adds the routing branch and the dispatch-method consistency check. ~150 lines of net new verifier code.
- **All-fallback v1.9.1 fixtures with per-receipt intent/result pairs.** Decoupling from the v1.8 shared synthetic intent/result file exposed the new path end-to-end and surfaced the structural mismatch that v1.8's fixtures had silently masked.

## What broke

1. **The no-reason predicate was inverted.** Root cause: I copied the first-pass implementation from the spec without re-checking the negation. The spec described "intent says external-cli and result is non-CLI without reason → fail", which I encoded as `result_method not in FALLBACK_METHODS and not fallback_reason`. The "not in FALLBACK_METHODS" exclusion is exactly backwards: the F1 case requires the predicate to fire WHEN result IS in FALLBACK_METHODS (the canonical bad transition). Mitigation: D.4 reframes the predicate as "intent says external-cli AND not fallback_reason" without a result-method exclusion. Framework update: the v1.9.1 spec's section 4 now spells out the predicate logically rather than referencing the implementation.

2. **Covering-loop missing-field guard was inverted.** Root cause: I emitted `missing-dispatch-intent` only when the field was *present but invalid*, not when *absent*. Adversarial probe absent-field was not in my mental model. Mitigation: D.4 adds an explicit required-field check on non-canonical receipts. Framework update: future fallback-related verifier work should default to "required field" rather than "validate if present".

3. **D.2 fixture for the no-reason case did not exercise the canonical F1 vector.** Root cause: I authored the fixture before realizing the F1 case requires a recognized fallback method in the result, not external-cli. Mitigation: D.4 corrects the fixture to use `operator-judged-fallback`. Framework update: when writing negative fixtures for new validators, regenerate the fixture's adversarial vector AFTER the validator predicate is fixed in place, not before.

4. **Spec promised fallback-specific recovery sub-classes for paths that already had honest diagnostics.** Root cause: over-promising in spec section 6. Mitigation: D.4 updates section 6 with a side-by-side new vs reused diagnostic table.

## Surprises

- The v1.8 fixture's `fixture-dispatch-intent.yaml` has used the `intents:` key (lifecycle-receipt schema) since v1.8.0, but `verify-family-dispatch.sh` expects `dispatches:` (wrapper schema). The fixture has only ever passed `verify-lifecycle.sh` under `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`. The v1.9 retro's "verify-all PASSED" claim is true because `verify-all.sh` does not run `verify-lifecycle.sh` against fallback fixtures. This is a silent test coverage gap that #28 surfaced indirectly. Implication: fixture suites that rely on the env-guard bypass should declare it loudly in their README; better, they should not need the bypass at all.

## Token-fill friction

None. Templates 02, 07, 08, 15, 24 were used as-is. No token substitution friction.

## Template gaps

- Template 24 (meta-orchestrator-kickoff) and template 00 (orchestrator-runbook) assume a multi-family review board at phase B (pre-implementation). The v1.9.0 precedent established that single-family `recommendation_only` slices skip B entirely and review at D.2 post-implementation. Documenting that precedent explicitly in template 00 / 24 would help future slices that face the same scoping question.

## Multi-family dispatch friction

- Author family is claude (operator). gpt family is harness-blocked on this host (the macOS `gpt` binary at `/usr/sbin/gpt` is the disk-partitioning tool, not the OpenAI CLI). codex and gemini were available. The v1.9.0 precedent (single-family `recommendation_only`) provided cover for using codex alone at D.2; gemini was not invoked. A real strict-P3 multi-family pass would need gpt or its equivalent — which the slice we are repairing is the very framework that lets us represent that blockage honestly. Re-adjudication for the codex single-family D.2 + claude self-D.5 overlap should re-run with gemini and/or gpt verifiers once their dispatch is unblocked.

## Verify-script accuracy

- `bash scripts/verify-all.sh` PASSED both pre-D.4 (with the inverted predicate) and post-D.4 (with the fix). `verify-all.sh` does not directly exercise `verify-lifecycle.sh` against the fallback fixtures, so neither the pre-fix bug nor the F1 attack vector triggered it. Future v1.10.0 candidate: add a `verify-fallback-fixtures.sh` that runs `verify-lifecycle.sh` against the v1.9.1 fixtures end-to-end. That would have caught #28 in CI before adopters reported it.

## Manifest ergonomics

- The receipt 4-way XOR (`strict_p3_candidate` / `provider_limited_fallback` / `operator_judged` / `mechanical_stub`) was the right contract — the new routing rule reads exactly those booleans. No manifest schema changes needed.

## Concrete v(N+1) recommendations (ranked)

1. **Add `verify-fallback-fixtures.sh`** that runs `verify-lifecycle.sh --mode provider-limited-fallback` end-to-end against the v1.9.1 positive + negative fixtures, and wire it into `verify-all.sh`. Pre-empts the silent regression class that produced #28.
2. **Address #26 (review-family chain-depth reporting)** in v1.10.0. The v1.9.1 slice would have benefited from a chain-depth check at D.6 to declare "single-family D.2 + same-family D.5 = not strict-P3" mechanically rather than narratively.
3. **Address #27 (live-doc stale-phrase sweep)** in v1.10.0. The README, CHANGELOG, and ROADMAP edits this slice touched are exactly the surfaces that #27 would lint.
4. **Document the v1.9.0 `recommendation_only` single-family review precedent** in template 00 or template 24. Future small slices should know that B can be skipped.

## Parallel-execution friction

Sequential run; N/A.

## Verification

- `python3 examples/v1_8-fallback-fixtures/_build_fixtures.py` — deterministic, no errors.
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode provider-limited-fallback` → exit 0, `provider_limited_fallback_complete`. **This is the fix for #28.**
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode strict-p3` → exit nonzero, `manifest_valid` (refuses certification).
- All four v1.9.1 negative fixtures fail with their expected recovery sub-classes.
- All existing v1.8 fixtures continue to pass / fail correctly under `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`.
- `bash scripts/verify-all.sh` PASSED.
- `git diff --check` OK.

## Deferred follow-ups

- [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26) (review-family chain-depth reporting) and [#27](https://github.com/ohjonathan/llm-dev-framework/issues/27) (live-doc stale-phrase sweep) remain deferred for the v1.10.0 candidate list.
- Refactor the v1.8 fixture's synthetic `fixture-dispatch-intent.yaml` / `fixture-dispatch-result.yaml` to satisfy both `verify-lifecycle.sh` (which reads `results:` / `intents:` keys) and `verify-family-dispatch.sh` (which reads `dispatches:`), so the fixtures no longer require `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`. Out of scope for v1.9.1.
- Re-run the D.2 review with gemini (or gpt when unblocked) for cross-family rigor. Re-adjudication queue item documented in the manifest.
