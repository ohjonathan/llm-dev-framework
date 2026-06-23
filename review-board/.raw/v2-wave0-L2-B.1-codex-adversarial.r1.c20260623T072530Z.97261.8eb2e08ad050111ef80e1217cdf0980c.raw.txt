---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave0-L2
status: completed
---

# v2 Wave 0 L2 Coverage-State Adversarial Re-Review

## Verdict
Request changes

## Findings

### W0-L2-A1
severity: major  
file:line: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:402`  
why it matters: The canonical digest preimages are not injective because variable pathspec/path bytes are LF-delimited without escaping or length-prefixing. Two different scopes serialize to identical bytes, e.g. `include: ["a", "b"]` and `include: ["a\ninclude\tb"]` both serialize as `include\ta\ninclude\tb\n` after sorting/joining. The schema accepts the newline-bearing pathspec (`manifest/coverage-manifest.schema.yaml:134` only requires `minLength: 1`). The same delimiter ambiguity exists in tree listings at `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:361`, where raw Git paths may contain LF and can spoof additional record fields. This breaks the CAS/scope identity wall D.4 was meant to close.  
concrete fix: Replace line-based tuple serialization with an unambiguous encoding, such as length-prefixed fields (`<len>:<bytes>`) or canonical JSON arrays of byte strings with escaping. Alternatively, for scope pathspecs, schema-forbid `\n`, `\r`, and NUL, but tree listings still need length-prefixing because Git paths can contain LF.

### W0-L2-A2
severity: minor  
file:line: `manifest/coverage-manifest.schema.yaml:540`  
why it matters: `coverage_complete: true` requires `path_coverage` to be present, but a schema-valid instance can use `path_coverage: []`, or list a governed path with `reviewed: false`, and still validate. That undercuts the schema’s “affirmative proof” claim, even though the spec’s derive-never-trust Wave-1 rule should still prevent strict closure if implemented correctly.  
concrete fix: In the B1 `then` branch, require `path_coverage.minItems: 1` and constrain `path_coverage.items.properties.reviewed.const: true`, or explicitly downgrade the schema claim to “proof field is present; semantic coverage is verifier-only.”

### W0-L2-A3
severity: minor  
file:line: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:186`  
why it matters: The predicate example still says `git diff --quiet <reviewed_commit> HEAD`, while the fixed contract otherwise requires resolved tree object endpoints. This is not a schema bypass, but it leaves a stale commit-SHA cue in the Wave-1 implementer-facing text.  
concrete fix: Rewrite the example as `git diff --quiet <reviewed_treeish> <target_treeish> -- <code-only-pathspec>` and state that `target_treeish` is HEAD’s resolved tree object when applicable.

Confirmed fixed: bare `coverage_complete: true` now fails validation; `sha_ack_override` plus `coverage_complete: true` fails validation; override plus absent/false coverage is fail-closed; tree-object identity is specified as a Wave-1 verifier rule; duplicate per-path records are at least called out as verifier-rejected.
