---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave1-c2
status: completed
evidence_mode: static-inspection
---

# B.1 Design Review (peer) — v2-wave1-c2

Assesses whether the additive `coverage_complete` D.6 gate (#86) in
`scripts/verify-d6-gate.sh` faithfully realizes the **frozen** W0-L2 coverage
contract (`docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` +
`manifest/coverage-manifest.schema.yaml`) without relaxing `strict_p3_core`.

## Contract → design trace

| Contract clause | Gate realization | Sound? |
|---|---|---|
| §3 additive closure `strict_p3_core AND coverage_complete` | `coverage_gate()` runs only under `--strict-p3` + resolvable coverage manifest; runs FIRST, rc=1⇒exit-1 deny, rc=3 (no manifest)⇒fall through to unchanged delegation; route_trust.py byte-touched ⇒ empty diff | ✅ |
| §13 Falsifier-B (strict_p3_core byte-identical v1↔v2) | no-manifest path returns 3; corpus carries no `coverage_manifest_path`⇒conjunct inert; `v2-c2-falsifier-b-strict-core-fixture.sh` asserts v1-vs-v2 verdict-set equality | ✅ |
| §3 derive-never-trust | `coverage_complete` recomputed from live git; self-asserted bit ignored, surfaced for audit only | ✅ |
| §3.2 absent-state fail-closed matrix | absent `coverage_complete`/`governed_code_pathspec`/`path_coverage`/diff endpoints ⇒ deny each | ✅ |
| §3 item4 / B1 structural proof | `check-jsonschema` validates manifest against **frozen** schema BEFORE any field is read/trusted; fail-closed (deny, not skip) on missing tool/schema/invalid manifest | ✅ |
| §4 diff-quiet predicate | recomputed `git diff --quiet <reviewed_treeish> HEAD -- <pathspec>` (LHS = verified tree, RHS = live HEAD) | ✅ |
| §5 code-only scope (docs/ + review-board/ MUST exclude) | required-prefix MUST + over-broad-exclude scope-shrink rejection, checked on BOTH reviewed tree and HEAD | ✅ |
| §6 sha_ack_override forces `coverage_complete:false` | triple-locked: schema B2 conditional + gate presence-check deny; override-endpoint cross-field equality moot since any override denies | ✅ |
| §7.2 tree-identity (not commit) | BOTH `reviewed_treeish` AND `target_treeish` type-checked `git cat-file -t == tree`; commit-SHA rejected (B2) | ✅ |
| §7.1 anti-forgery (B3) | `reviewed_tree_digest` + `review_scope_digest` recomputed from live git + declared pathspec, compared to claimed; NUL-delimited listing + length-prefixed scope (P1 injective); empty governed scope rejected | ✅ |
| §1.1 unique-by-`path` + per-path reviewed:true (B4) | duplicate `path` ⇒ deny; every governed code FILE must carry `reviewed:true` (enumerated via git-diff-over-pathspec, consistent with §4); empty governed set denied | ✅ |
| §8 scope boundary (no Wave-2 surface) | no run-state/L1/L3 edit, no `evidence_trust_tier`, plain mode unaffected, receipt inventory untouched | ✅ |

## Freeze integrity (verified)

- `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` + `manifest/coverage-manifest.schema.yaml` last touched at Wave-0 (`b0d3ba2b`), **never** by any Wave-1 C2 commit — contract frozen as claimed.
- `scripts/_lib/route_trust.py` diff over the C2 commit range is empty — `strict_p3_core` engine untouched.

## Minor design notes (non-blocking — all outside the §3.2 closure-input matrix or mooted by deny-on-presence)

1. `base_tree_digest` (frozen spine field) is not recomputed/verified by the gate. Acceptable: §3 derive-never-trust enumerates the diff-quiet predicate + per-path coverage, **not** the base tree; the coverage verdict (`reviewed==HEAD`, per-path reviewed, honest scope) does not depend on it. Documentary lineage anchor only.
2. `governed_code_pathspec.pathspec_version` ⇔ top-level `pathspec_version` cross-field equality is not explicitly checked. Acceptable: the verdict derives from the actual include/exclude **contents** + live git, never the token, so a token mismatch cannot change the digest/diff verdict; both remain schema-token-shaped.
3. The §7.1 listing-digest post-filters git exclude magic in Python (`ls-tree` cannot honor `:(exclude)`), while §4/B4 use `git diff --name-only`'s native exclude. A necessary accommodation that preserves intent; the python glob translation mirrors git pathspec semantics for the canonical `docs/**`/`review-board/**` excludes. Exotic pathspec magic is an edge case on the listing-digest face only — the drift-detection face uses git-native semantics.

None of these touch the `strict_p3_core` accept/reject set, the additive guarantee, or any closure-determining input.

## Verdict

Approve

The design soundly realizes the frozen W0-L2 contract: additive-only closure
(`coverage_complete` can only add strictness, never relax `strict_p3_core`,
proven by the Falsifier-B invariant), derive-never-trust on every closure input,
fail-closed on absence/forgery/commit-SHA/scope-shrink, schema-validated
manifest before trust, tree-identity on both endpoints, and per-path
`reviewed:true` verification. Scope is correct (no Wave-2 surface). The only
residuals are the minor documentary notes above, none material to closure
soundness — matching the known should-fix ("none material; gate is purely
additive").
