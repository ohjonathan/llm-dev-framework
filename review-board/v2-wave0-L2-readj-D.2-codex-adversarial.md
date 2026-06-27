---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave0-l2-readj
status: completed
---

# D.2 Schema Correctness Review — v2-wave0-l2-readj

| id | location file:line | severity | authority |
|---|---|---|---|
| None | N/A | N/A | No new correctness blockers found. |

## Verdict

Approve

Loaded: `[ontos_context_map, v2-wave0-l2-coverage-state-contract-spec, v2-wave0-schema-homes-and-fk-reconciliation-spec]`.

B1/B2 hold at [manifest/coverage-manifest.schema.yaml](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/manifest/coverage-manifest.schema.yaml:545): bare `coverage_complete: true` fails, true requires `diff_quiet_predicate.quiet: true`, `governed_code_pathspec`, and `path_coverage`, and override+true fails. The override disposition enum is exactly `re-review` and `downgrade-from-strict-p3` at [manifest/coverage-manifest.schema.yaml](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/manifest/coverage-manifest.schema.yaml:353).

Canonical digest descriptions are injective as written: tree digests use NUL-delimited records, and scope digest uses length-prefixed entries at [manifest/coverage-manifest.schema.yaml](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/manifest/coverage-manifest.schema.yaml:391). Hash/run-id patterns and L1 FK wording match W0-T0 and L1.

Verification run:
`bash scripts/verify-coverage.sh` passed.
Custom Draft7 probes confirmed expected pass/fail cases for B1, B2, disposition, hash patterns, run_id shape, and `evidence_trust_tier` smuggling.
