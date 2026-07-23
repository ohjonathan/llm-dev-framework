---
id: log_20260723_i87-lean-v2-i87-87-move-6-slice-6-merged-via-pr-25
type: log
status: complete
event_type: feature
source: claude
branch: main
created: '2026-07-23'
---

# i87-lean (V2-I87 / #87) Move 6 slice 6 merged via PR #250 — Ontos session-log half of the merge archival

## Summary

Move 6 **slice 6 of 7** (`i87-lean`, V2-I87 / issue #87) is **MERGED** to `main` via PR
[#250](https://github.com/ohjonathan/llm-dev-framework/pull/250), squash
`ee0aab139a02e28290e53d535c71f1b2129232d9` (final source head `86969fd`; base
`cc13ee8`). **#87 is CLOSED/COMPLETED** (auto-closed by the merged `Closes #87`). Merged
under **explicit maintainer merge authority with strict-P3 certification HELD** (not
certified — i150 / i122 / i124-fb / i129 precedent).

## Implementation

Substrate-aware lean-prompt mode: `prompt_mode: auto|full|agentic-lean`. `auto` is
route-derived (SC-5) — a Gemini/AGY seat whose effective evidence cap is
`static-inspection` is dispatched a lean prompt, role-independently; else full;
`full`/`agentic-lean` override. New versioned deterministic renderer
`scripts/_lib/prompt_render.py` structurally swaps a delimited execution-envelope region;
the five review-role templates (03/04/05/15/19) gained one inert delimiter pair each (FULL
render byte-identical to pre-slice). `scripts/dispatch-family-review.sh` reads the intent
`prompt_mode`, derives the applied mode from the resolved route, binds the transmitted
prompt to the renderer's stamp (full rendered shape) and fails closed before provider
execution, and records `prompt_mode` / `prompt_mode_applied` / `prompt_mode_reason` on the
dispatch-result row only (firewall: advisory; never receipt/evidence/trust/certification;
legacy intents byte-compatible). Additive `verify-family-dispatch.sh` B9.1.

## Testing

`examples/i87-lean-fixture.py` (registered once via the EH-12 runner + mirror) — 122
assertions, non-vacuous production mutations. Full `scripts/verify-all.sh` PASSED (skips:
shellcheck not installed on the review host; opt-in NeuralWatt probe). Ontos link-check:
0 branch-introduced broken references / duplicates / load-warnings.

## Review

Full verifier **Board C**; author family Claude excluded from countable seats. The
maintainer authorized external transmission; the ADVISORY, provider-limited board ran the
full lifecycle **B.1 → D.2 → D.5 (3 of 3 external rounds; ceiling reached, no Round 4)**.
Only codex completed each round (advisory; arc `Request changes` → `Request changes` →
`Approve`) — glm/NeuralWatt `auth-401-403`, gemini/AGY 1.0.8 (< certifying gate 1.1.1)
throughout — so strict-P3's ≥3 route-ready non-author-family quorum was **never reached**;
the canonical lifecycle verifier emits no `strict_p3_review_complete`; certification HELD.
A subsequent maintainer falsification pass raised P1a (bind the full rendered shape) / P1b
(present-falsey `prompt_mode` → exit 64) / P2 (normalize the cap for variant selection),
all fixed on the branch as local PR-review corrections (the 3-round ceiling stood). Per-round
verbatim captures + feasibility records under `review-board/i87-lean/advisory/`; verdicts in
`docs/reviews/i87-lean-{B.1,D.2,D.5}-advisory-verdict.md`.

## Documentation

Trackers reconciled to the merged/closed state (this closeout): `docs/trackers/i87-lean.md`,
`docs/trackers/post-v2.0.1-sequencing-roadmap.md`, `docs/v2/trackers/implementation.md`.
Prereqs for a future strict-P3 board on this surface: a valid NeuralWatt credential +
AGY ≥ 1.1.1 + codex review-workload recovery, against a fresh immutable target. Move 6
progresses to **6 of 7 slices complete**; `i125-eh15c` (slice 7) is next.
