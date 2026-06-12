# Tracker — v1-11-1-release-integrity

Deliverable: `manifest/v1.11.1-release-integrity.yaml`
Spec: `docs/specs/v1.11.1-release-integrity-spec.md`
Branch: `feat/v1-11-1-release-integrity` (stacked on R1 / PR #70)

| phase | owner | status | artifact | evidence | timestamp |
|---|---|---|---|---|---|
| A (spec) | claude | done | docs/specs/v1.11.1-release-integrity-spec.md | spec committed with implementation | 2026-06-12 |
| C (implementation) | claude | done | scripts/llm-dev, scripts/verify-version-bump.sh, scripts/verify-all.sh, scripts/install-adopter.sh, README.md (banner), examples/{tag-parity,live-docs-version}-fixture.sh | suite green incl. wired live-docs stage; 8/8 fixture assertions; pre-fix catch evidence captured | 2026-06-12 |
| D.2 (review board) | codex ×3 lenses | pending | review-board/v1-11-1-release-integrity-D.2-codex-{peer,alignment,adversarial}.md | — | — |
| D.3 (consolidation) | codex | pending | review-board/v1-11-1-release-integrity-D.3-verdict.md | — | — |
| D.4 (fixes) | claude | pending | review-board/v1-11-1-release-integrity-D.4-fix-summary.md | — | — |
| D.5 (verification) | gemini | pending | review-board/v1-11-1-release-integrity-D.5-gemini-verifier.md | — | — |
| D.6 (gate) | orchestrator | pending | review-board/v1-11-1-release-integrity-D.6-orchestrator-gate.md | — | — |
| E (retro) | claude | pending | docs/retros/v1-11-1-release-integrity-retro.md | — | — |

## Honest-status notes

- Author family claude → excluded from review (P3). Two distinct
  non-author families on this host → strict-P3 not satisfiable;
  framework-lifecycle mode, `merge_authority: recommendation_only`
  (R1/v1.9.x precedent). `verify-p3 --manifest` strict cardinality
  expected-red and recorded here, not gated.
- D.5 dispatches Gemini-direct (`--expected-cli gemini` override) from
  the start per the R1 AGY/F35 narration incident.
- The v1.10.3 tag exists locally (program Slice 0) but is NOT yet on
  origin — `verify-version-bump.sh --remote` intentionally fails until
  the user pushes it.
