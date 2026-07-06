---
id: log_20260705_v2-i96-goal-card-implementation
type: log
status: active
event_type: feature
source: codex
branch: v2/v2i96-goalcard
created: 2026-07-05
---

# V2-I96 goal-card implementation

## Summary

Goal: implement V2-I96 as a non-gating goal-card adapter/user-surface slice for human-orchestrator-owned goal-mode launches, with lifecycle/evidence boundaries enforced mechanically for persisted cards.

Key decisions:

- Added `scripts/llm-dev goal-card <kind>` for `orchestrator`, `worker`, `continuation`, and `verify`, dispatched to `scripts/emit-goal-card.py`.
- Kept goal cards outside lifecycle templates and receipt machinery; persisted cards declare `goal_card_version: 1`, `lifecycle_effect: none`, `evidence_effect: none`, and `operator_owned: true`.
- Added `scripts/verify-goal-card.sh` and wired it into `scripts/verify-all.sh` as a boundary guard for persisted cards.
- Recorded one non-author adversarial boundary review from Claude as plain review text, not lifecycle evidence.

Alternatives considered:

- Reusing strict-P3 dispatch/review machinery was rejected because V2-I96 is a light non-gating adapter slice and the review must not create receipts or lifecycle claims.
- A global line-level negation bypass in the verifier was rejected after Claude found it could hide smuggled claims; the verifier now uses clause-scoped protective context and fixture coverage for that attack.

## Implementation

- `scripts/emit-goal-card.py` derives cards from structured manifest/frontmatter/tracker fields and writes oversized cards under `.llm-dev/goal-cards/` or an explicit `--output-dir`.
- PR feedback hardening closed verifier gaps for comma/run-on punctuation, frontmatter smuggling, and asymmetric merge/release/review/evidence claim phrasing without changing lifecycle, receipt, D.6, merge, or release authority.
- `docs/v2/goal-cards.md` documents usage, surfaces, persisted metadata, and hard non-goals.
- `examples/goal-card-fixture.sh` covers all card kinds, all wrapper surfaces, oversized pointer behavior, valid metadata, invalid metadata, and smuggled boundary claims.
- Tracker wording was updated for V2-I96 without inventing a verifier status string.

Impacts:

- Operators can generate bounded launch cards for goal-mode surfaces without changing lifecycle phases, verifier authority, D.6, receipts, merge, or release semantics.
- Persisted cards are mechanically constrained to remain operator-owned and non-evidence.

## Testing

- `python3 -m py_compile scripts/emit-goal-card.py`
- `bash -n scripts/verify-goal-card.sh`
- `bash examples/goal-card-fixture.sh`
- `bash scripts/verify-goal-card.sh`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-shellcheck.sh`
- `XDG_DATA_HOME=<fresh-temp-dir> bash scripts/verify-all.sh`

An initial full-suite run hit the Neuralwatt/OpenCode live probe's local data-dir fault; fresh `XDG_DATA_HOME` reruns cleared it, including the final run on the committed tree.

## Documentation

- Added `docs/v2/goal-cards.md`.
- Linked goal cards from `docs/v2/README.md`.
- Added `examples/goal-cards/orchestrator-example.md`.
- Archived the Claude boundary review in `review-board/v2i96-goalcard-boundary-review.md`.
