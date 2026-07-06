---
id: log_20260706_v2-i96-goal-card-structured-boundary-validator-clo
type: log
status: active
event_type: feature
source: codex
branch: v2/v2i96-goalcard
created: 2026-07-06
---

# V2-I96 goal-card structured boundary validator closeout

## Summary

Closed out V2-I96 goal-card follow-up work for PR #177. The final implementation
replaced the earlier natural-language boundary scan with a structured persisted
card validator that enforces exact metadata, exact body field order, and a pinned
hard-boundaries paragraph while preserving the handoff's advisory warning posture
for operator prose.

## Implementation

## Goal

Implement the structured goal-card boundary validator requested in the close-out
handoff without changing lifecycle, evidence, D.6, receipt, merge, release, or
worker/orchestrator authority semantics.

## Key Decisions

- Enforced raw frontmatter as exactly four canonical metadata lines:
  `goal_card_version: 1`, `lifecycle_effect: none`,
  `evidence_effect: none`, and `operator_owned: true`.
- Parsed persisted card bodies as an ordered colon-label contract:
  `Objective`, `Context`, `Read first`, `Hard boundaries`, `Done when`, and
  `Halt/surface`.
- Required `Hard boundaries` to byte-match the framework template emitted by
  `scripts/emit-goal-card.py`, after trimming only section-edge whitespace.
- Followed the explicit close-out handoff by treating normalized target/status
  co-occurrences as advisory warnings that exit 0, not as structural failures.
- Added proactive fixture coverage for raw frontmatter drift, extra/unknown
  labels, lowercase label smuggling, stray text, heading injection, boundary
  drift, path smuggling, and normalized advisory warning cases.

## Alternatives Considered

- Keeping heuristic prose rejection as the main boundary control was rejected
  because it had produced repeated false positives and reviewer churn.
- Hard-failing all smuggled lifecycle/evidence language was considered, but the
  final handoff explicitly required advisory warnings for the normalized
  co-occurrence scan.

## Impacts

- Persisted goal cards now fail closed on structural drift.
- Operator prose remains human-owned and non-evidence-bearing; advisory warnings
  surface suspicious language without turning the goal-card verifier into a
  lifecycle or certification authority.
- No changes were made to templates 00-24, worker-session contracts, receipt
  schemas/inventories, `verify-lifecycle.sh`, `verify-d6-gate.sh`, or D.6
  semantics.

## Testing

- `python3 -m py_compile scripts/emit-goal-card.py`
- `bash -n scripts/verify-goal-card.sh`
- `bash -n examples/goal-card-fixture.sh`
- `bash examples/goal-card-fixture.sh`
- `bash scripts/verify-goal-card.sh`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh` with Neuralwatt live environment variables unset;
  static fixtures passed and the optional live probe skipped as expected.

## Documentation

Updated `docs/v2/goal-cards.md` to describe the structured persisted-card
boundary and advisory warning behavior without inventing verifier status or
lifecycle certification semantics.
