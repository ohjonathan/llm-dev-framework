---
id: v1-9-adopter-retro-backlog-hardening-retro
deliverable_id: v1-9-adopter-retro-backlog-hardening
type: retro
status: complete
date: 2026-05-22
target_release: v1.9.0
issues:
  - https://github.com/ohjonathan/llm-dev-framework/issues/10
  - https://github.com/ohjonathan/llm-dev-framework/issues/11
---

# v1.9.0 — Adopter-Retro Backlog Hardening Retrospective

## Context

v1.9.0 closed the remaining shared adopter-retro backlog from GitHub
issues #10 and #11 after v1.7.1 handled adopter-path / evidence
integrity and v1.8.0 handled provider-limited fallback lifecycle mode.
The release focuses on making risky lifecycle assumptions explicit in
manifests and mechanically checked by verifiers.

## What Shipped

- `cross_repo_dependencies[]` plus
  `scripts/verify-cross-repo-dependencies.sh` for Phase-0 dependency
  readiness, waiver, and sibling-path checks.
- `merge_authority` plus `scripts/verify-merge-authority.sh` and a
  schema mode guard for exact merge-action authority.
- `historical_receipt_gaps[]` plus
  `scripts/verify-historical-receipt-gaps.sh` for honest
  non-certified receipt-gap disposition.
- `required_dispatch_bundles[]`,
  `scripts/emit-strict-p3-commands.sh`, and
  `scripts/llm-dev strict-p3-commands <manifest>` for canonical final
  verification command generation.
- `scripts/verify-grep-gates.sh` for negative grep / rg gates that
  accidentally scan narrative artifact paths.
- `deliverable_type`, `gate_only_invariants[]`, and
  `convergence_metrics[]` plus `scripts/verify-v1-9-metadata.sh`.
- Template 05 fresh attack-surface derivation before prior-finding
  review.

## Review And Fix Pattern

The D.2 and D.2-r2 external review passes found real verifier-edge
cases rather than broad design disagreement. The useful pattern was to
turn every review payload into a fixture case: shell wrapper forms,
dot-segment narrative paths, exact gate-only invariant references,
schema/verifier drift, and falsey merge-authority fields now have
regression coverage in `examples/v1_9_backlog_hardening_fixture.py`.

## Deferred Follow-Ups

Full automated review-family chain-depth reporting and live-doc
stale-phrase sweeps remain valid future hardening ideas. They are not
release blockers for v1.9.0 because the core issue backlog now has
mechanical manifest fields, verifiers, wrapper commands, and fixture
coverage.

## Verification

- `bash scripts/verify-all.sh` passed on merged `main` at PR #23 merge
  commit `ffd20dd`.
- `python3 examples/v1_9_backlog_hardening_fixture.py` passed during
  D.2-r2 remediation.
- `git diff --check` passed during D.2-r2 remediation and release
  finalization.
