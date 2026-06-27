---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-c2
status: completed
---

# Board B Adversarial Review — V2-C2 coverage_complete D.6 Gate

## Verdict

Request changes

## Blockers

1. **Missing closure inputs can still certify strict D.6.**  
   [scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:528) only fail-closes on `governed_code_pathspec` and `diff_quiet_predicate`; it never checks `path_coverage`, and it treats absent `coverage_complete` as acceptable once the live diff is quiet. That violates §3.2 and the schema B1 rule requiring proof fields for `coverage_complete:true`.

   Repro I ran: temp manifest with `coverage_complete: true`, quiet `HEAD^{tree}`, valid `governed_code_pathspec`, and **no `path_coverage`**.

   Command:
   ```bash
   LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh --strict-p3 \
     --skip-dispatch-verification \
     --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml \
     --coverage-manifest /tmp/missing-path-coverage.yaml \
     examples/d6-strict-fixture-passing.md
   ```

   Observed: exit `0`, including `coverage_complete=true` and `strict_p3_review_complete`.  
   Expected: exit `1`.

   A second temp manifest with `path_coverage` present but **no `coverage_complete`** also exited `0`; §3.2 says absent `coverage_complete` is false and must deny closure.

2. **`target_treeish` accepts a commit SHA.**  
   The spec says both `reviewed_treeish` and `target_treeish` are tree object names and commit-shaped IDs must be rejected. The gate validates only `reviewed_treeish` with `git cat-file -t` at [scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:541); `target_treeish` is parsed but never type-checked.

   Repro I ran: temp manifest with `reviewed_treeish=$(git rev-parse HEAD^{tree})` and `target_treeish=$(git rev-parse HEAD)`.

   Observed: exit `0`.  
   Expected: exit `1` because `target_treeish` is a `commit`, not a `tree`.

3. **Tree/scope digest binding is forgeable.**  
   A manifest with obviously forged `reviewed_tree_digest`, `review_scope_digest`, and `base_tree_digest` still passed strict closure. The parser only surfaces `reviewed_tree_digest` for diagnostics at [scripts/verify-d6-gate.sh](/Users/jonathanoh/Developer/workspaces/wt-c2-coverage/scripts/verify-d6-gate.sh:454), and does not verify `review_scope_digest` at all. I also got the empty tree to pass by narrowing `governed_code_pathspec.include` to a nonexistent path.

   Observed: exit `0`.  
   Expected: exit `1` if the gate is responsible for enforcing the frozen tree/scope binding rather than trusting arbitrary manifest scope/digest fields.

## Passing Checks

- `bash examples/v2-c2-coverage-gate-fixture.sh` passed all supplied cases.
- `bash examples/v2-c2-falsifier-b-strict-core-fixture.sh` passed; strict_p3_core verdicts were byte-identical on its corpus.
- `sha_ack_override` correctly forced denial even when paired with `coverage_complete: true`.
- `manifest/coverage-manifest.schema.yaml` is byte-clean in this worktree (`git diff --exit-code` returned `0`).
