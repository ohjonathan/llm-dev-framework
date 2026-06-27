# B.1 Design Review (adversarial) — v2-wave0-l2-readj (W0-L2 coverage)

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (EXCLUDED).

This is a **B.1 spec/design review** (NOT a line audit — that is D.2) for **CERTIFICATION** of the
W0-L2 coverage-manifest contract, FROZEN + merged in Wave 0 (PR #106) under a codex-only
recommendation-only board. The frozen file is byte-unchanged vs origin/main — EXPECTED and CORRECT;
do NOT propose edits. Independently confirm (or refute) that the DESIGN is sound.

CONTRACT UNDER REVIEW (FROZEN): `manifest/coverage-manifest.schema.yaml`
SPEC: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (§1/§1.1 coverage object + path
uniqueness, §2 FK to L1, §3/§3.2 coverage_complete + fail-closed absent-state matrix, §4 diff-quiet
predicate, §5 code-only pathspec, §6 SHA-ack override + B2 invariant, §7/§7.1 tree-binding + canonical
injective preimages, §7.2 tree-identity verifier rule).

DESIGN-LEVEL QUESTIONS (adversarial — try to find a DESIGN flaw):
1. Does `coverage_complete` ONLY ever ADD strictness — can it relax or substitute for
   `strict_p3_core` under any document shape? (§3)
2. Is closure **fail-closed**: absent `coverage_complete` / `diff_quiet_predicate` /
   `governed_code_pathspec` / `path_coverage` ⇒ NOT complete (§3.2)?
3. Is `coverage_complete: true` impossible without affirmative proof (the B1 conditional requiring
   diff_quiet_predicate.quiet=true + governed_code_pathspec + path_coverage, forbidding
   sha_ack_override)?
4. Can `sha_ack_override` ever coexist with `coverage_complete: true`? (B2 conditional + disposition
   enum has only `re-review` / `downgrade-from-strict-p3`, no "preserve strict")
5. Is the binding to the git **tree** (code identity), not a commit SHA (§7)? Are the four canonical
   digest preimages **injective** (NUL-delimited tree listings; length-prefixed scope) so two
   implementations can't alias distinct scopes to one hash (§7.1)?
6. Is the FK to L1 `run_id` non-orphan and never a re-definition of L1 fields (§2)?

KNOWN already-adjudicated residuals (NOT new blockers — do not re-raise): the digest-injectivity P1
fix (length-prefixed scope) already landed; an empty `path_coverage[]` is a documented MINOR; and
tree-identity (`git cat-file -t == tree`), per-path uniqueness, and the docs/**+review-board/**
exclusion are VERIFIER-layer (Wave-1) rules that draft-07 can't express — by design, not schema
holes.

You MAY inspect files / run git. Emit a verdict-shaped artifact: YAML frontmatter (`phase: B.1`,
`role: adversarial`, `family: codex`, `deliverable_id: v2-wave0-l2-readj`, `status: completed`), H1
title, a findings table, then a `## Verdict` heading whose first non-blank line is exactly `Approve`
(design soundly realizes the frozen contract; only known residuals remain) or `Request changes` (a
GENUINE new design soundness hole — a contract re-open; give id + doc:section authority + required
action).
