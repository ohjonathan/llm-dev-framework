---
id: eh9-eh12-D.2-codex-adversarial
deliverable_id: eh9-eh12
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# D.2 Codex Adversarial Review (implementation)

## Attack Surface

- Exercised the delivered EH-9 fixture directly, including producer dispatch, receipt shape and binding checks, lifecycle acceptance, receipt-removal and hash-corruption controls, and the fixture-only environment guard.
- Exercised the delivered EH-12 regression directly and inspected its diff against `d0119453c30a8a395d7ea26e89d8e6581c2f2165`, focusing on the real `python_fixtures=()` array and loop, declaration order, headings, sequential execution, and exit-code routing.
- Checked changed-path scope with the deliverable manifest and inspected the three implementation surfaces for strict-P3 overclaiming.

## Findings (with repro, or "unconfirmed")

No reproducible implementation defect was found.

- Direct run: `python3 examples/eh9-first-party-round-trip-fixture.py` exited 0. The producer dispatch was required to exit 0; exactly one receipt was required; receipt shape, first-party metadata absence, and artifact/result/receipt bindings were asserted. Lifecycle acceptance required exit 0 and `provider_limited_fallback_complete`. Removing the receipt required exit 1, corrupting its artifact hash required exit 1 plus `hash-mismatch`, and removing `LLM_DEV_TEST_FIXTURE=1` required exit 64 plus the guard diagnostic. These controls are load-bearing in the delivered fixture; their failures are accumulated into a final nonzero fixture result, while a producer failure returns 1 immediately.
- Direct run: `bash examples/eh12-runner-order-fixture.sh` exited 0. The regression checked the exact six-row array order and labels, extracted the delivered loop body from `scripts/verify-all.sh`, executed that body over synthetic 0/2/5 fixtures, observed headings in declared order, and verified pass/skip/fail ledger routing. The inspected production loop is top-level, contains no backgrounding or batching, and invokes each entry synchronously before proceeding.
- Diff inspection: the migrated EH-1, EH-2, EH-5, EH-6, and EH-7 headings remain unchanged and ordered; EH-9 is appended after them. No fixture in the migrated block is silently dropped. The new EH-12 shell regression is separately invoked and recorded as failed if it exits nonzero.
- Direct run: changed-path scope verification exited 0 with `verify-changed-path-scope: OK (58 changed path(s) within scope)`. No reproducible frozen-surface or out-of-scope edit was identified by the prescribed check or the targeted diff.
- Unconfirmed: EH-9's positive lifecycle invocation deliberately uses the guarded `--skip-dispatch-verification` test path. It therefore does not establish strict-P3 or an unbypassed production dispatch-verification path. The implementation states this limitation repeatedly, marks the generated receipt `strict_p3_candidate: false` and `provider_limited_fallback: true`, requires the fallback completion status, and separately checks the artifact/result/receipt bindings. I found no reproduced path by which this scoped fallback fixture falsely passes after a dispatch error or a broken negative control.

## Verdict

Approve

The delivered implementation passes all prescribed direct checks. Its EH-9 positive and negative paths are non-vacuous for the stated provider-limited-fallback scope, the environment guard is exercised, the EH-12 regression executes the real delivered loop body, and the implementation does not market fallback evidence as strict-P3.
