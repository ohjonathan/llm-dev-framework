# Tracker — v1-11-1-docs-truth

Deliverable: `manifest/v1.11.1-docs-truth.yaml`
Spec: `docs/specs/v1.11.1-docs-truth-spec.md`
Branch: `feat/v1-11-1-docs-truth` (stacked on R2 / PR #71)

| phase | owner | status | artifact | evidence | timestamp |
|---|---|---|---|---|---|
| A (spec) | claude | done | docs/specs/v1.11.1-docs-truth-spec.md | committed with implementation | 2026-06-12 |
| C (implementation) | claude | done | README.md, framework.md, playbook.md, tokens.md, manifest/lifecycle-receipt-inventory.schema.yaml | verify-live-docs PASS on restructured README; suite green | 2026-06-12 |
| D.2 (review board) | codex ×3 lenses | pending | review-board/v1-11-1-docs-truth-D.2-codex-{peer,alignment,adversarial}.md | — | — |
| D.3 (consolidation) | codex | pending | review-board/v1-11-1-docs-truth-D.3-verdict.md | — | — |
| D.4 (fixes) | claude | pending | review-board/v1-11-1-docs-truth-D.4-fix-summary.md | — | — |
| D.5 (verification) | gemini | pending | review-board/v1-11-1-docs-truth-D.5-gemini-verifier.md | — | — |
| D.6 (gate) | orchestrator | pending | review-board/v1-11-1-docs-truth-D.6-orchestrator-gate.md | — | — |
| E (retro) | claude | pending | docs/retros/v1-11-1-docs-truth-retro.md | — | — |

## Honest-status notes

- Same posture as R1/R2: claude author excluded; two non-author
  families; framework-lifecycle mode, recommendation_only; verify-p3
  strict cardinality honest-red, recorded not gated.
- B4's fast-path predicate reconciliation adopts the playbook's precise
  wording as normative in framework.md — this is a normative decision
  the D.2 alignment lens is explicitly asked to ratify or reject.
