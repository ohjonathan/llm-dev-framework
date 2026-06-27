# D.2 Schema Correctness Review (adversarial) — v2-wave0-l2-readj (W0-L2 coverage)

You are the **codex adversarial** D.2 reviewer. Author family = anthropic (EXCLUDED).

This is a **D.2 line-level correctness audit** of the FROZEN coverage-manifest schema (strict-P3
re-adjudication for CERTIFICATION; merged Wave 0 / PR #106 under a codex-only recommendation-only
board). The frozen file is byte-unchanged vs origin/main — EXPECTED and CORRECT; do NOT propose
edits. Attack the schema as written: find a correctness hole the codex-only Wave-0 board missed.

FILE UNDER REVIEW: `manifest/coverage-manifest.schema.yaml` (draft-07)
SPEC: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (§1.1 path uniqueness, §3/§3.2
coverage_complete + fail-closed, §6 SHA-ack override + B2, §7.1 canonical injective preimages).

CORRECTNESS CHECKLIST (try to break each):
1. **B1 conditional** (`coverage_complete == true`): does the `if/then` REQUIRE `diff_quiet_predicate`
   (+ `quiet: true`), `governed_code_pathspec`, and `path_coverage`, and FORBID `sha_ack_override`?
   Find any path that lets a bare `coverage_complete: true` validate.
2. **B2 conditional** (`sha_ack_override` present): does it FORCE `coverage_complete: const false`?
   Can override + true coexist in any valid document?
3. **Disposition enum** has EXACTLY `re-review` + `downgrade-from-strict-p3` (no "preserve strict").
4. **Canonical digest preimages** (§7.1) are injective as described in the schema field descriptions:
   reviewed_tree_digest / base_tree_digest NUL-delimited git-ls-tree records; review_scope_digest
   length-prefixed (`<len> LF <bytes>`). Find any aliasing of two distinct scopes/trees to one hash.
5. **Hash patterns** `^sha256:[0-9a-f]{64}$`; `run_id` pattern matches L1 token shape; FK to L1 is
   present (non-orphan).
6. **`additionalProperties: false`** at top level + every nested object (no `evidence_trust_tier` can
   validate); required home fields present.

KNOWN already-adjudicated residuals (NOT new blockers — do not re-raise): the digest-injectivity P1
fix (length-prefixed scope) already landed (see `examples/v2-wave0-l2-digest-injectivity-fixture.py`);
an empty `path_coverage[]` is a documented MINOR; and tree-identity (`git cat-file -t == tree`),
per-path uniqueness, and the docs/**+review-board/** exclusion are VERIFIER-layer (Wave-1) rules
draft-07 cannot express — by design, not schema holes.

You MAY inspect files / run git. Emit a verdict-shaped artifact: YAML frontmatter (`phase: D.2`,
`role: adversarial`, `family: codex`, `deliverable_id: v2-wave0-l2-readj`, `status: completed`), H1
title, a findings table (id, location file:line, severity, authority), then a `## Verdict` heading
whose first non-blank line is exactly `Approve` (the schema is correct; only known residuals remain)
or `Request changes` (a GENUINE new correctness blocker — a contract re-open; id + file:line +
authority + required action).
