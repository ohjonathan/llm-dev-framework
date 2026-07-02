---
id: log_20260701_register-engineering-health-workstream
type: log
status: active
event_type: implementation
source: claude
branch: eng-health/registration
created: 2026-07-01
---

# Register the engineering-health workstream

## Goal

Register a named engineering-health workstream (proposal + tracker + doctrine
paragraph + v2 fold-in lines) from the 2026-07-01 code-quality audit, so
test-coverage gaps on certification-critical `_lib` modules and maintainability
work have canonical homes, review tiers, and sequencing that cannot collide
with the v2 spine.

## Key Decisions

- **Audit corrections recorded honestly** (proposal §1): "_lib has zero unit
  tests" and "verify-lifecycle.sh has no fixtures" were both false on
  spot-check; the true gaps are `route_attestation.py` (zero direct-import
  coverage; owns strict-P3 promotion), `route_trust.py` positive derivation
  (only the negative boundary was pinned), `strip_comments.py` (black-box
  only), and the `dispatch-family-review.sh` producer path.
- **No pytest, no bats, no `tests/` dir** — the house `examples/*-fixture.py`
  pattern is board-ratified and dependency-free; unit pins register directly
  in `verify-all.sh`.
- **Forward-only dedup doctrine** added to framework.md beside the
  embedded-python ceiling: NEW scripts must use `_lib/common.sh` +
  `_lib/frontmatter.py` (EH-7) once landed; existing scripts migrate
  opportunistically only; bulk migration forbidden (EH-13).
- **Fold-ins, not new PRs, for work owned by v2 slices:** EH-3 → Wave-2 T2
  (RP-4), EH-4 + run_state_store EH-8 share → Wave-2 T1, EH-1/EH-2 as RP-3
  entry criteria + route_attestation EH-8 share → RP-3, one EH-10 extraction
  per God-file-touching slice (RP-3/C3).
- **Review-tier budget:** only EH-1/EH-2 (and EH-9 if a wrapper hook is
  needed) consume strict-P3-capable board bandwidth.

## Alternatives Considered

- pytest under `tests/`: rejected — violates the minimal-deps posture, needs
  new portability wiring, and a framework dependency would itself be a
  board-tier framework change for zero integrity gain.
- Bulk dedup of the ~30 arg-parse loops: rejected — churns byte-pinned
  fixture suites, puts every touched verifier through a board mid-v2, no
  certification-integrity gain (EH-13: never standalone).
- Standalone God-file refactor PRs: rejected — the embedded-python-ceiling
  mechanism (one extraction per touching slice, fixture suite as equivalence
  proof) already governs this; EH-10 makes it a standing checklist line.
