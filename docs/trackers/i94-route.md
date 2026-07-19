---
id: i94-route-tracker
type: tracker
status: complete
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
| verification (local) | green — dedicated fixture (**45 assertions across [P1]–[P19]**) + scope gate + `git diff --check` + aggregate `verify-all.sh` |
| correction (PR #239) | applied — reproduced blockers fixed: (A) presence-aware intent validation rejects present-but-falsey values pre-provider; (B) verifier enforces complete intent→result→receipt propagation via explicit key presence, and the mutation test is caught by the verifier; (C) store resolution is genuinely read-only — `immutable=1` SELECT (no `RunStateStore`, no writes), creating **no `-wal`/`-shm`/`-journal` sidecar even for a WAL-journal store**; the pre-existing-sidecar guard covers `-wal`/`-shm`/`-journal` beside **both** the lexical and symlink-resolved paths (stale-read bypasses closed), all as unavailable/unchecked. No Board-C round consumed. |
| B.1 / D.2 / D.5 (Board-C) | **HELD — certifying board cannot be assembled.** External transmission was authorized (2026-07-18, all three families); the mandatory pre-board feasibility gate found the **Gemini/AGY certifying seat INFEASIBLE** (`agy 1.0.8` < required `1.1.1+`; direct Gemini retired; no legal substitute), so a 3-family strict-P3 board cannot form. No family/provider/tier/board-composition substituted; no advisory evidence upgraded. Evidence: [`review-board/i94-route/B.1-feasibility-halt.md`](../../review-board/i94-route/B.1-feasibility-halt.md). **Rounds consumed: 0.** |
| D.6 / certification | **held** — recorded only if the canonical verifier emits it (infeasible now; see remediation in the feasibility-halt record) |
| merge | **MERGED** 2026-07-18 — PR #239 squash `662b7566` under explicit maintainer authority (certification held); **#94 CLOSED as completed** |

## Frozen scope

Only the route-state carryover is in scope (tracker overrides the issue body). The
Wave-2 template-only #94 work (PR #146) is **not reopened**. Frozen inputs: both
`manifest/*.schema.yaml`, the W0-L4 hash recipe, `strict_p3_core`, route-trust
derivation, resolver selection/ranking, historical receipts, and Template 02/24.

## Changed paths

- `scripts/dispatch-family-review.sh` — intent intake + shape validation (fail-closed, pre-provider); verbatim propagation into the main result writer, the timeout/failure writer, and the receipt writer (prefix preserved).
- `scripts/verify-family-dispatch.sh` — intent/result/receipt consistency (malformed / mismatch / invention → hard fail); optional read-only W0-L4 resolution warning via `--run-state-store`.
- `scripts/verify-all.sh` — registers the new fixture.
- `examples/i94-route-fixture.sh` — 45 assertions across [P1]–[P19] (incl. a verifier-caught non-vacuous mutation test).
- `manifests/i94-route.yaml` — slice manifest incl. the sibling-object hardening register + Phase-C refinement section (#94 handoff contract).
- docs: this tracker, the spec, the Ontos log, tracker reconciliation.

## Review budget

Hard ceiling 3 rounds. **0 consumed** — the certifying board was infeasible (Gemini/AGY seat unavailable) so no external reviewer was dispatched; this docs-only closeout consumed no round either.

## Outcome (truthful)

Outcome (2): **implementation verified; certification held.** External transmission was
authorized (2026-07-18) and Board-C was attempted, but the mandatory pre-board feasibility
gate found the Gemini/AGY certifying seat infeasible (`agy 1.0.8` < `1.1.1+`), so a 3-family
strict-P3 board cannot be assembled on this host. Certification is held with the evidence
preserved ([`review-board/i94-route/B.1-feasibility-halt.md`](../../review-board/i94-route/B.1-feasibility-halt.md));
0 rounds consumed. Remediation: upgrade AGY ≥1.1.1 and/or wire the OpenCode attested GLM route,
then re-run the board. No silent fallback; no family/provider/tier substituted; no route or
capability score treated as certification evidence. **PR #239 MERGED 2026-07-18** (squash `662b7566`)
under explicit maintainer authority with certification held; **#94 CLOSED as completed**. A future
strict-P3 re-run remains possible once the reviewer routes are feasible (AGY ≥1.1.1).
