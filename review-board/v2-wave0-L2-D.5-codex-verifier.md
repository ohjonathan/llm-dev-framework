---
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave0-L2
status: completed
---

# v2 Wave 0 L2 Coverage-State D.5 Verifier Review

## Verdict

Request changes

## Findings

### W0-L2-D5-1

severity: major  
file:line: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:402`  
why it matters: The canonical digest preimages are still not injective. The scope serialization uses LF-delimited variable strings, while the schema accepts newline-bearing pathspec entries (`manifest/coverage-manifest.schema.yaml:134`). Direct-run reproduced two distinct scopes, `include: ["a", "b"]` and `include: ["a\ninclude\tb"]`, serializing to identical bytes and the same sha256. The same delimiter ambiguity exists in the governed-tree listing (`docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:361`), because raw Git paths can contain LF and can spoof additional serialized fields. This weakens the tree/scope identity wall D.4 was meant to close.  
concrete fix: Replace line-delimited tuple serialization with an unambiguous encoding, e.g. length-prefixed byte fields or canonical JSON arrays with escaped byte strings. At minimum, schema-forbid LF/CR/TAB/NUL in pathspec entries, but the tree listing still needs length-prefixing or another unambiguous byte encoding because Git paths may contain LF.

### W0-L2-D5-2

severity: minor  
file:line: `manifest/coverage-manifest.schema.yaml:540`  
why it matters: `coverage_complete: true` now requires `path_coverage`, but direct-run showed both `path_coverage: []` and a row with `reviewed: false` still validate with `coverage_complete: true`. The derive-never-trust Wave-1 rule should prevent a strict bypass, so this is not a relaxation of `strict_p3_core`; it does undercut the schema text’s “affirmative proof” framing.  
concrete fix: In the B1 `then` branch, require `path_coverage.items.properties.reviewed.const: true`; also specify that empty `path_coverage` is verifier-accepted only when the recomputed governed path set is empty, otherwise rejected.

### W0-L2-D5-3

severity: minor  
file:line: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md:186`  
why it matters: The predicate example still says `git diff --quiet <reviewed_commit> HEAD`, while the fixed contract otherwise requires resolved tree object endpoints. This is not a schema bypass, but it leaves a stale commit-SHA cue in a tree-binding contract.  
concrete fix: Rewrite the example as `git diff --quiet <reviewed_treeish> <target_treeish> -- <code-only-pathspec>` and state that `target_treeish` is HEAD’s resolved tree object when applicable. Mirror the wording in the schema description at `manifest/coverage-manifest.schema.yaml:218`.

## Direct-Run Evidence

Read the current schema and spec directly. `check-jsonschema --check-metaschema manifest/coverage-manifest.schema.yaml`, `bash scripts/verify-coverage.sh`, `python3 examples/v2-wave0-falsifier-b-coverage-fixture.py`, `check-jsonschema --schemafile manifest/coverage-manifest.schema.yaml examples/coverage-drift-manifest.yaml`, `sqlite3 :memory: '.read manifest/run-state.ddl.sql'`, and `bash scripts/verify-run-state.sh` all passed.

Custom schema probes confirmed the D.4 structural fixes: bare `coverage_complete: true` rejects; `coverage_complete: true` with quiet proof accepts; true plus non-quiet rejects; `sha_ack_override` plus `coverage_complete: true` rejects; override plus false accepts; override missing the required delta endpoint rejects. Per-path uniqueness is contractually assigned to the Wave-1 verifier; direct-run confirmed draft-07 still accepts same-path conflicting rows while rejecting exact duplicate objects.
