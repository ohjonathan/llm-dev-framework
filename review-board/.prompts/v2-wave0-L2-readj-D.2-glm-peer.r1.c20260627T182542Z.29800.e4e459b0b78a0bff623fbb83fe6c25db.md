# D.2 Schema Correctness Review (peer) — v2-wave0-l2-readj (W0-L2 coverage)

You are the **glm peer** D.2 reviewer. Author family = anthropic (EXCLUDED). Minimal tool use: READ
the files, then emit your verdict to stdout. Do not write files unless needed.

This is a **D.2 line-level correctness audit** of the FROZEN coverage-manifest schema (strict-P3
re-adjudication for CERTIFICATION; merged Wave 0 / PR #106). The frozen file is byte-unchanged vs
origin/main (expected + correct — do NOT propose edits). Check the schema as written for correctness +
completeness.

READ:
- `manifest/coverage-manifest.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (§1.1 path uniqueness, §3/§3.2
  coverage_complete + fail-closed, §6 SHA-ack override + B2, §7.1 canonical injective preimages).

PEER correctness checklist:
1. B1 conditional: `coverage_complete: true` requires diff_quiet_predicate(quiet=true) +
   governed_code_pathspec + path_coverage; forbids sha_ack_override. No bare-true path.
2. B2 conditional: `sha_ack_override` present ⇒ `coverage_complete: const false`. No coexistence.
3. Disposition enum = {re-review, downgrade-from-strict-p3} exactly.
4. Canonical digest preimages injective (§7.1): NUL-delimited tree listings; length-prefixed scope.
5. Hash pattern `^sha256:[0-9a-f]{64}$`; FK to L1 run_id present; `additionalProperties: false`.

Known already-adjudicated residuals (NOT new blockers): digest-injectivity P1 fix landed; empty
path_coverage is a documented MINOR; tree-identity / per-path-uniqueness / docs+review-board exclusion
are VERIFIER-layer (Wave-1) rules by design.

Emit a verdict-shaped artifact to stdout: YAML frontmatter (`phase: D.2`, `role: peer`,
`family: glm`, `deliverable_id: v2-wave0-l2-readj`, `status: completed`), H1 title, a findings table
(id, file:line, severity, authority), then a `## Verdict` heading whose first non-blank line is
exactly `Approve` (or `Concur`) when the schema is correct and only the known residuals remain, or
`Request changes` for a GENUINE new correctness blocker (id + file:line + authority + required action
— a contract re-open).
