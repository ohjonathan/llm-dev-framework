---
phase: B.1
role: peer
family: codex
deliverable_id: v2-wave0-L2
status: completed
---

# v2 Wave 0 L2 Coverage-State Peer Re-Review

## Verdict
Concur

## Findings

No blocker or major findings. The D.4 fixes are present and materially resolve the requested coverage-state concerns: absent-state fails closed, `sha_ack_override` cannot coexist with `coverage_complete: true`, digest preimages are canonicalized, tree identity is verifier-bound, per-path uniqueness is specified as a verifier rule, and SHA acknowledgments are delta-bound.

### W0-L2-N1
severity: minor  
file:line: `manifest/coverage-manifest.schema.yaml:547`  
why it matters: `coverage_complete: true` structurally requires `path_coverage`, but the conditional does not reject a listed path with `reviewed: false`. The derive-never-trust Wave-1 rule still prevents strict bypass, so this is not a strictness relaxation, but it weakens the schema’s “affirmative proof” claim.  
concrete fix: In the B1 `then` branch, add a `path_coverage.items.properties.reviewed.const: true` constraint, or explicitly state that explicit `reviewed: false` rows are verifier-rejected rather than schema-rejected.

### W0-L2-N2
severity: minor  
file:line: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:186`  
why it matters: The command example still says `git diff --quiet <reviewed_commit> HEAD`, while the surrounding contract correctly requires resolved tree object endpoints. A Wave-1 implementer can infer the intended tree diff, but the literal command should not carry commit-shaped wording in a tree-binding contract.  
concrete fix: Rewrite the example as `git diff --quiet <reviewed_treeish> <target_treeish> -- <code-only-pathspec>` and state that `target_treeish` is HEAD’s resolved tree object when applicable.

Verification run: `check-jsonschema --check-metaschema manifest/coverage-manifest.schema.yaml`, coverage-drift schema validation, Falsifier-B fixture, and `bash scripts/verify-coverage.sh` all passed.
