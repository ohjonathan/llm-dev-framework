---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-c2
status: completed
evidence_mode: direct-run
---

# Peer review — v2 Wave 1 C2 additive `coverage_complete` D.6 gate (#86)

| Dimension | Assessment |
|---|---|
| Additivity / non-relaxation | `coverage_gate` runs only in `--strict-p3` AND when a coverage manifest resolves; returns 3 (N/A) otherwise, preserving byte-identical pre-C2 flow (Falsifier-B path confirmed by design) |
| Closure definition | `strict_p3_core AND coverage_complete`; coverage runs FIRST and a deny short-circuits exit 1 before the untouched strict_p3_core delegation |
| Derive-never-trust | Tree identity enforced via `git cat-file -t` (commit SHAs rejected, §7.2); diff-quiet recomputed over live git; self-asserted `coverage_complete`/recorded `quiet` ignored on success |
| Fail-closed inputs | Absent `coverage_complete`, `path_coverage`, `governed_code_pathspec`, digests, or endpoints ⇒ deny; `sha_ack_override` present ⇒ deny regardless of diff state |
| Forgery / shrink guards | B3 recompute+verify of `reviewed_tree_digest`/`review_scope_digest`; B4 per-path `reviewed:true` verification against governed FILE set (diff semantics, not ls-tree); B5 over-broad-exclude + required-prefix (`docs/`, `review-board/`) scope-shrink guard on both reviewed tree and HEAD |
| Schema boundary | Frozen `manifest/coverage-manifest.schema.yaml` validated with `check-jsonschema` before any field is read; missing tooling/toolchain denies rather than skips |
| Security | No eval of manifest fields; pathspecs are data after `--`; constrained python readers over fixed key=value protocols |
| Message clarity | Each deny path emits a distinct, actionable reason citing the L2 clause (§3/§3.2/§4/§5/§6/§7.1/§7.2) — drift, override, forgery, scope-shrink, and per-path gaps are individually diagnosable |

## Verdict
Approve
