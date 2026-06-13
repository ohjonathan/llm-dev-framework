# Tracker — v1-11-1-docs-truth

Deliverable: `manifest/v1.11.1-docs-truth.yaml`
Spec: `docs/specs/v1.11.1-docs-truth-spec.md`
Branch: `feat/v1-11-1-docs-truth` (stacked on R2 / PR #71)

| phase | owner | status | artifact | evidence | timestamp |
|---|---|---|---|---|---|
| A (spec) | claude | done | docs/specs/v1.11.1-docs-truth-spec.md | committed with implementation | 2026-06-12 |
| C (implementation) | claude | done | README.md, framework.md, playbook.md, tokens.md, manifest/lifecycle-receipt-inventory.schema.yaml | verify-live-docs PASS on restructured README; suite green | 2026-06-12 |
| D.2 (review board) | codex ×3 lenses | done | review-board/v1-11-1-docs-truth-D.2-codex-{peer,alignment,adversarial}.md (+ r2/r3) | alignment RATIFIED B4; r3 Approve no new findings | 2026-06-12 |
| D.3 (consolidation) | codex | done | review-board/v1-11-1-docs-truth-D.3-verdict.md | 1 blocker + 5 should-fix + 2 nit, all preserved | 2026-06-12 |
| D.4 (fixes) | claude | done | review-board/v1-11-1-docs-truth-D.4-fix-summary.md | 2 rounds; invented status string eliminated from live docs | 2026-06-12 |
| D.5 (verification) | gemini | done | review-board/v1-11-1-docs-truth-D.5-gemini-verifier.md | Approve; all 5 ACs | 2026-06-12 |
| D.6 (gate) | orchestrator | done | review-board/v1-11-1-docs-truth-D.6-orchestrator-gate.md | 9/9 gate rows PASSED; honest free-text certification | 2026-06-12 |
| E (retro) | claude | done | docs/retros/v1-11-1-docs-truth-retro.md | docs-adversarial lens lesson; template-07 candidate | 2026-06-12 |

## Honest-status notes

- Same posture as R1/R2: claude author excluded; two non-author
  families; framework-lifecycle mode, recommendation_only; verify-p3
  strict cardinality honest-red, recorded not gated.
- B4's fast-path predicate reconciliation adopts the playbook's precise
  wording as normative in framework.md — this is a normative decision
  the D.2 alignment lens is explicitly asked to ratify or reject.
