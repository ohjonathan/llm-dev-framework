---
id: i94-route-tracker
type: tracker
status: in_progress
source: claude
created: 2026-07-18
---

# i94-route tracker (Move 6, slice 1 of 7)

**Issue:** #94 (route-state carryover half; template-only half done in PR #146, frozen).
**Board:** C (runtime/verifier). **Author family:** Claude/Anthropic (excluded from certifying seats).
**Branch:** `claude/i94-route`. **Base:** `origin/main` `1186e116d605668bada9887177df79aaa013dae6` (PR #238 merged `7220075a`).

## Status

| Phase | State |
|---|---|
| A (spec) | complete — [`docs/specs/i94-route-spec.md`](../specs/i94-route-spec.md) |
| C (implementation) | complete — production paths + fixture + registration |
| verification (local) | green — dedicated fixture (15/15 acceptance points) + scope gate + `git diff --check` + aggregate `verify-all.sh` |
| B.1 / D.2 / D.5 (Board-C) | **prepared; HELD at the external-transmission boundary** (awaiting combined reviewer-dispatch authorization for Codex/OpenAI, Gemini/Google-via-AGY, GLM/NeuralWatt-via-OpenCode) |
| D.6 / certification | **held** — recorded only if the canonical verifier emits it |
| merge | **held** — draft PR; #94 stays OPEN |

## Frozen scope

Only the route-state carryover is in scope (tracker overrides the issue body). The
Wave-2 template-only #94 work (PR #146) is **not reopened**. Frozen inputs: both
`manifest/*.schema.yaml`, the W0-L4 hash recipe, `strict_p3_core`, route-trust
derivation, resolver selection/ranking, historical receipts, and Template 02/24.

## Changed paths

- `scripts/dispatch-family-review.sh` — intent intake + shape validation (fail-closed, pre-provider); verbatim propagation into the main result writer, the timeout/failure writer, and the receipt writer (prefix preserved).
- `scripts/verify-family-dispatch.sh` — intent/result/receipt consistency (malformed / mismatch / invention → hard fail); optional read-only W0-L4 resolution warning via `--run-state-store`.
- `scripts/verify-all.sh` — registers the new fixture.
- `examples/i94-route-fixture.sh` — 15 acceptance points + non-vacuous mutation test.
- `manifests/i94-route.yaml` — slice manifest incl. the sibling-object hardening register + Phase-C refinement section (#94 handoff contract).
- docs: this tracker, the spec, the Ontos log, tracker reconciliation.

## Review budget

Hard ceiling 3 rounds. 0 consumed (review not yet dispatched — held at transmission boundary).

## Outcome (truthful)

Outcome (2): **implementation verified; certification held.** Draft PR with explicit held
status; awaiting (a) external-transmission authorization for the Board-C dispatch and
(b) explicit maintainer merge authority. No silent fallback; no route/capability score
treated as certification evidence.
