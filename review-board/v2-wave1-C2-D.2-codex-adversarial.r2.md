---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-c2
status: completed
---

# Board B Adversarial Review — C2 `coverage_complete` D.6 Gate

## Verdict
Request changes

## Findings

**BLOCKER: `path_coverage` can explicitly say a governed path was not reviewed and strict D.6 still closes.**

In [scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:503), the parser reduces `path_coverage` to “non-empty list present.” The gate then only checks that presence bit at [scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:575). It never verifies that entries are `reviewed: true`, that paths are governed, or that governed paths are covered.

Concrete repro on current HEAD `9ebb73aa634eeea8786dd0d118354881fefcbf3e`:

```bash
# Manifest used HEAD tree 46ff755856ece40d34e0050d0aa14dc36251ea7d,
# reviewed_tree_digest sha256:8111f117fced51be3110d96352394df29ba05396dd83b7e00302e25dedeab3c5,
# review_scope_digest sha256:8cf556b133a6d41b2f597afffe30101e76b9624fa2021685352e5b58040683ef,
# with path_coverage:
#   - path: scripts/verify-d6-gate.sh
#     reviewed: false
LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh \
  --strict-p3 --skip-dispatch-verification \
  --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml \
  --coverage-manifest /tmp/c2-adv/path_reviewed_false.yaml \
  examples/d6-strict-fixture-passing.md
```

Observed: exit `0`, with `coverage_complete=true`.  
Expected: nonzero; `reviewed:false` is not affirmative proof that the board reviewed governed code.

**BLOCKER: schema-invalid `coverage_complete: true` + `diff_quiet_predicate.quiet: false` can pass the D.6 gate.**

The frozen schema requires `quiet: true` whenever `coverage_complete: true` is asserted: [manifest/coverage-manifest.schema.yaml](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/manifest/coverage-manifest.schema.yaml:575). The gate records `quiet` but only logs it after recomputing the live diff, so an invalid manifest can still certify strict closure.

Concrete repro used the same valid HEAD digests as above, with:

```yaml
diff_quiet_predicate:
  reviewed_treeish: "46ff755856ece40d34e0050d0aa14dc36251ea7d"
  target_treeish: "46ff755856ece40d34e0050d0aa14dc36251ea7d"
  pathspec_version: coverage-pathspec-v1
  quiet: false
coverage_complete: true
```

Command:

```bash
LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh \
  --strict-p3 --skip-dispatch-verification \
  --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml \
  --coverage-manifest /tmp/c2-adv/recorded_quiet_false.yaml \
  examples/d6-strict-fixture-passing.md
```

Observed: exit `0`; `check-jsonschema --schemafile manifest/coverage-manifest.schema.yaml` rejects the same manifest with `quiet: True was expected`.  
Expected: D.6 gate rejects schema-invalid coverage input.

## Verified Passing Areas

Ran and passed:

```bash
bash examples/v2-c2-coverage-gate-fixture.sh
bash examples/v2-c2-falsifier-b-strict-core-fixture.sh
bash examples/v2-c2-coverage-blocker-regressions.sh
```

Additional checks:

- Strict-core parity sweep: 24 D.6 artifacts x 3 flag sets = 72 cases, `v1` vs `v2` flips = `0`.
- Real historical stale tree with valid digest bindings was denied on recomputed non-quiet diff.
- Commit SHA in `target_treeish` was rejected as non-tree.
- Forged `reviewed_tree_digest` was rejected.
- `git diff -- manifest/coverage-manifest.schema.yaml` was empty; frozen contract was byte-unchanged in this worktree.
