# Retro — v1-11-1-docs-truth (Phase E)

- **Deliverable:** `manifest/v1.11.1-docs-truth.yaml`
- **Outcome:** shipped on `feat/v1-11-1-docs-truth` (stacked on R2);
  three adversarial rounds to convergence; D.5 Approve.

## What worked

1. **Docs-only adversarial review is a distinct, valuable lens.**
   Asked to hunt factual-claims-vs-code rather than bugs, the lens
   found that the README named a lifecycle status string no verifier
   emits (invented by the orchestrator in the R1/R2 D.6 gates and
   propagated into live docs), that the new receipt-flags paragraph
   overstated wrapper enforcement, and that "additive optional"
   misdescribed v1.11.1's version-gated REQUIRED fields. Every fix
   made the docs match the code, not the author's intent.
2. **The slice's own acceptance gates bit the author first**: AC4's
   exact-grep failed on a line wrap (D3-1) — mechanical ACs on prose
   need the same care as code gates.
3. **B4 ratification worked as designed**: the alignment lens
   explicitly ratified the normative predicate adoption rather than
   it passing silently.

## Queued / follow-ups

- The R1/R2 D.6 artifacts use `framework_lifecycle_complete` as a
  certification_statement — historical records, left as-is; this
  slice's D.6 and all future gates use honest free-text without
  pretending a verifier emitted it. Candidate template-07 guidance
  for v1.12.0.
- Onboarding doc mass (framework.md + playbook.md ≈ 4,000 lines)
  remains a v1.12+ consolidation candidate.

## Out of scope

- CHANGELOG v1.11.1 entry → release assembly.
