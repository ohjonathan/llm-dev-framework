---
id: log_20260704_docs-v2-add-s5-shadow-equivalence-protocol-spec
type: log
status: complete
event_type: review-pr-165
source: gemini-3.5-flash
branch: codex/s5-shadow-equivalence-spec
created: 2026-07-04
---

# Review PR 165

## Goal

Review PR #165 (`codex/s5-shadow-equivalence-spec`) for correctness as a docs-only Phase-A deliverable for S5 (SC-4 shadow-equivalence protocol spec).

## Key Decisions

- **Choose field-equal over canonical projection:** Confirmed that field-equal over canonical projection is the optimal reading (OQ-1) and specifies the correct compared field subset (`run_id`, `sequence`, `event_type`, `emitted_at`, plus optional `dispatch_id`, `attempt_id`, `route_resolution_id`) from the frozen `shadow_emitter_event` schema.
- **Enforce V2-I125 vacuity guard:** Confirmed that the spec explicitly requires negative fixtures to prove the comparator fails on a known-divergent pair, rejecting no-op/same-source controls.
- **Maintain read-only harness boundary:** Confirmed that the harness is strictly read-only and its outputs cannot be receipt evidence, cannot raise the trust tier, and cannot pre-bless the C5 scheduling-authority flip.

## Alternatives Considered

- None needed as the PR was fully aligned with the Move-5/Wave-4 spec kickoff prompt instructions and constraints.

## Impacts

- Low risk, docs-only PR that establishes a falsifiable equivalence gate protocol for Board E / C4 without violating strict-P3 or evidence walls.

## Testing

- Verified that all mechanical validation checks pass locally:
  - `git diff --check` (No issues found)
  - `bash scripts/verify-frontmatter.sh` (OK)
  - `bash scripts/verify-portability.sh` (OK)
  - `python3 scripts/verify-authoring-constraints.py ac-impl-detail` (OK)
- Ran the full test suite via `bash scripts/verify-all.sh`. The suite failed only on the expected baseline-local live-probe `model-routing-neuralwatt-opencode-live-probe.py` check (due to missing NeuralWatt credentials on the local host), mirroring the exact status of `origin/main`.