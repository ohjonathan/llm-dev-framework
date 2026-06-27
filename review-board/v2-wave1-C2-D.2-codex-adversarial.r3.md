---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-c2
status: completed
---

# Board B Adversarial Review — V2-C2 coverage_complete D.6 gate

## Verdict
Request changes

Blocker: a stale reviewed tree can pass by shrinking the manifest-controlled governed scope with over-broad excludes.

The gate uses the manifest’s include/exclude arrays verbatim for digest recompute, path coverage, and final `git diff --quiet` ([scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:647), [scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:865), [scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:929)). I do not see enforcement of the spec’s verifier rule that over-broad excludes removing governed code are scope errors ([docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:231)).

Concrete repro I ran:

```bash
# Canonical governed scope shows drift from reviewed tree to HEAD.
old_tree=b130c3b01a79500d1983ad0cc65d8738f0c3e617
git diff --name-status "$old_tree" HEAD -- 'scripts/**' ':(exclude)docs/**' ':(exclude)review-board/**'
git diff --quiet "$old_tree" HEAD -- 'scripts/**' ':(exclude)docs/**' ':(exclude)review-board/**'; echo $?
```

Observed canonical drift: the diff listed four modified script files, and `git diff --quiet` exited `1`.

Then I generated a schema-valid coverage manifest at `/var/folders/6v/tzqrvzr90gv6f6wl3y4w3k440000gn/T/c2-scope-shrink-get5m6ne.yaml` with `include: ["scripts/**"]`, but additional excludes for those four changed script files. It had complete `path_coverage` for the remaining 64 files and matching recomputed digests.

```bash
LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh \
  --strict-p3 --skip-dispatch-verification \
  --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml \
  --coverage-manifest /var/folders/6v/tzqrvzr90gv6f6wl3y4w3k440000gn/T/c2-scope-shrink-get5m6ne.yaml \
  examples/d6-strict-fixture-passing.md
echo $?
```

Observed: exit `0`, with `coverage_complete=true`. Expected: exit nonzero, because the reviewed tree is stale over the governed `scripts/**` code scope and the manifest excluded governed code changes to hide drift.

Controls passed:
- `bash examples/v2-c2-coverage-gate-fixture.sh`
- `bash examples/v2-c2-falsifier-b-strict-core-fixture.sh`
- `bash examples/v2-c2-coverage-blocker-regressions.sh`
- `coverage_complete: true` with missing `diff_quiet_predicate` exited `1`
- `coverage_complete: true` with `sha_ack_override` present exited `1`

Falsifier B held on the supplied corpus: I did not find a strict_p3_core accept/reject flip. The blocker is isolated to the additive coverage face’s scope validation.
