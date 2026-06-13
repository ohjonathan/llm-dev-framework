# Tracker — v1-12-0-lib-consolidation

Deliverable: `manifest/v1.12.0-lib-consolidation.yaml`
Spec: `docs/specs/v1.12.0-lib-consolidation-spec.md`
Branch: `feat/v1-12-0-lib-consolidation` (stacked on R3 / PR #72)

| phase | owner | status | artifact | evidence | timestamp |
|---|---|---|---|---|---|
| A (spec) | claude | done | docs/specs/v1.12.0-lib-consolidation-spec.md | committed with implementation | 2026-06-12 |
| C (implementation) | claude | done | scripts/_lib/{provider_equivalence,semver,visible_text}.py + 5 wired consumers + examples/{_fixture_lib,lib-primitives-fixture}.py + policy docs | 18/18 unit pins; 10/10 + 31/31 consumer fixtures; suite green 1:17; production strict-P3 fixture unchanged | 2026-06-12 |
| D.2 (review board) | codex ×3 lenses | pending | — | — | — |
| D.3 (consolidation) | codex | pending | — | — | — |
| D.4 (fixes) | claude | pending | — | — | — |
| D.5 (verification) | gemini | pending | — | — | — |
| D.6 (gate) | orchestrator | pending | — | — | — |
| E (retro) | claude | pending | — | — | — |

## Honest-status notes

Same posture as the v1.11.1 slices: claude author excluded; two
non-author families; recommendation_only; verify-p3 strict cardinality
honest-red, recorded not gated.
