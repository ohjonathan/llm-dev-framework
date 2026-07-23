---
id: i87-lean-tracker
type: tracker
status: in_progress
source: claude
created: 2026-07-22
---

# i87-lean tracker (Move 6, slice 6 of 7)

**Issue:** [#87](https://github.com/ohjonathan/llm-dev-framework/issues/87) — Google-family agentic substrate (AGY) times out on suite-running review prompts; needs a lean-prompt mode for adversarial seats. Handles `V2-I87`. Paired with the roadmap decision-complete target: implement `prompt_mode: auto|full|agentic-lean`; auto selects lean for Gemini/AGY static-inspection seats, allows override, records `prompt_mode_applied`. Board C.
**Review tier:** full verifier **Board C** (roadmap slice-table row: "Board-C prompt-mode slice merged; close"). As of this implementation PR, **NO external transmission is authorized and ZERO external review rounds have run.** Strict-P3 certification is **HELD** / none claimed (no canonical verdict / `strict_p3_review_complete`). The immutable review packet + proposed per-seat routes + route-feasibility record are prepared under `review-board/i87-lean/`; the slice **halts at the external-transmission authority boundary** for explicit maintainer authorization. Hard round ceiling = 3; never a Round 4.
**Author family:** Claude/Anthropic (self-authored); excluded from every countable certifying seat. Candidate non-author families: OpenAI/Codex, Google/Gemini via AGY (certifying seat requires AGY ≥ 1.1.1), NeuralWatt/GLM via OpenCode. The manifest board is the real Board-C composition (also satisfies `verify-p3.sh`).
**Branch:** `claude/i87-lean`. **Worktree:** `../wt-i87-lean`. **Base:** `origin/main` `cc13ee8405ab7670417a494b94ab71ea2954acf5` (PR #249 merge; live `origin/main` tip at branch creation).
**Manifest:** [`manifests/i87-lean.yaml`](../../manifests/i87-lean.yaml). **Spec:** [`docs/specs/i87-lean-spec.md`](../specs/i87-lean-spec.md).

## Status

| Phase | State |
|---|---|
| A (spec) | complete — [`docs/specs/i87-lean-spec.md`](../specs/i87-lean-spec.md) (prompt_mode contract; role-independent auto predicate; renderer + dispatch binding; firewall; honest today's-signals limitation; held posture) |
| C (implementation) | complete — new `scripts/_lib/prompt_render.py` (versioned deterministic renderer: derive + structural full/lean envelope swap + inert stamp); `templates/{03,04,05,15,19}` one inert EXEC-ENVELOPE delimiter pair each (FULL byte-identical to pre-slice); `scripts/dispatch-family-review.sh` intent prompt_mode read + resolved-route derivation + stamp binding guard (fail closed before provider execution) + additive result-row recording; `scripts/verify-family-dispatch.sh` additive B9.1 enum validation (field-presence-gated); `templates/02` intent+result contract docs; fixture + EH-12 registration |
| verification (local) | green — dedicated fixture (module derive/render matrix across all 5 review roles + real dispatch binding + 2 non-vacuous production mutations, 111 assertions); `verify-schema.sh` (manifest); `verify-p3.sh`; `verify-frontmatter.sh` + `verify-tokens.sh` + `verify-portability.sh`; `verify-family-dispatch.sh`; EH-12 runner-order; `verify-capability.sh` green (firewall untouched); syntax/compile; changed-path scope gate; frozen-surface byte-equality (`git diff --quiet` vs base); `git diff --check`; aggregate `verify-all.sh`; Ontos link-check (target 0 branch-introduced) |
| B.1 / D.2 / D.5 (board) | **NOT STARTED — external transmission not authorized; 0 of 3 external rounds consumed.** Proposed per-seat routes + feasibility record prepared in [`review-board/i87-lean/route-readiness.yaml`](../../review-board/i87-lean/route-readiness.yaml). Halted at the transmission authority boundary. |
| D.6 / certification | **HELD — pending maintainer transmission authorization.** No board has run; strict-P3's ≥3 route-ready non-author family quorum is not reached; the canonical lifecycle verifier does not emit `strict_p3_review_complete`. Once authorized: drive B.1 → D.2 → D.5 continuously (ceiling 3, never Round 4); keep certification HELD if quorum is infeasible or findings remain unresolved after Round 3. |
| merge | **NOT MERGED.** Draft PR opened against `main` with `Closes #87`; #87 stays OPEN until GitHub closes it via the merged implementation PR. Do not mark ready, merge, tag, release, or begin the closeout; do not claim #87 or Move 6 complete before merge + a subsequent docs-only closeout. |

## Command

Intent-driven (no new wrapper flag). Set `prompt_mode: auto|full|agentic-lean` on a dispatch-intent entry and render the prompt with `python3 scripts/_lib/prompt_render.py render --template <role-template> --role <role> --prompt-mode <mode> --family <fam> --via-agy <0|1> --evidence-cap <cap> --out <prompt-file>`. `scripts/dispatch-family-review.sh --intent-file <…> …` then derives the applied mode from the resolved route, binds the transmitted prompt to it via the renderer stamp (fail closed before provider execution on a malformed mode, an unrendered prompt, or a stamp/derivation mismatch), and records `prompt_mode` / `prompt_mode_applied` / `prompt_mode_reason` on the dispatch-result row. Intents omitting `prompt_mode` behave exactly as before.

## Changed paths

- `scripts/_lib/prompt_render.py` — NEW versioned deterministic renderer: `derive_prompt_mode` (the role-independent auto predicate + overrides), `render` (structural EXEC-ENVELOPE swap + inert stamp), `read_stamp`, `select_lean_variant`, the built-in role-keyed lean-envelope library; `derive` / `render` / `stamp` / `constants` CLI subcommands.
- `templates/03-review-board-peer.md`, `templates/04-review-board-alignment.md`, `templates/05-review-board-adversarial.md`, `templates/15-verifier.md`, `templates/19-review-board-product.md` — one inert `EXEC-ENVELOPE role=<role>` delimiter pair each around the existing evidence-gathering block. FULL render byte-identical to pre-slice; legacy/non-renderer assembly unchanged.
- `scripts/dispatch-family-review.sh` — read optional intent `prompt_mode`; resolved-route derivation + stamp binding guard (fail closed before provider execution); additive `prompt_mode` / `prompt_mode_applied` / `prompt_mode_reason` on the dispatch-result row (emitted only when the intent declared it).
- `scripts/verify-family-dispatch.sh` — additive B9.1 enum validation of the three result fields, field-presence-gated (legacy rows unchanged).
- `templates/02-phase-dispatch-handoff.md` — `prompt_mode` on the dispatch-intent row + `prompt_mode_applied` / `prompt_mode_reason` on the dispatch-result contract.
- `scripts/verify-all.sh` — registers `i87-lean-fixture.py` once via the EH-12 `python_fixtures=()` array.
- `examples/eh12-runner-order-fixture.sh` — companion mirror row + pass-message update (not a second registration).
- `examples/i87-lean-fixture.py` — deterministic, network-free fixture driving the real production path (renderer module + real dispatch + 2 non-vacuous production mutations).
- `manifests/i87-lean.yaml`, `docs/specs/i87-lean-spec.md`, `docs/trackers/i87-lean.md`, `docs/logs/2026-07-22_i87-lean-implementation.md` — manifest / spec / tracker / log.
- `docs/v2/trackers/implementation.md`, `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — truthful current-state reconciliation.
- `review-board/i87-lean/local-self-review.md`, `review-board/i87-lean/lifecycle-receipts.yaml` (empty), `review-board/i87-lean/route-readiness.yaml` — local self-review, empty certifying receipt inventory, and the proposed per-seat route + feasibility record.

## Frozen / out of scope

Byte-identical vs base `cc13ee8`: the capability / trust / receipt / run-state / route firewall — `manifest/capability-record.schema.yaml`, `manifest/lifecycle-receipt-inventory.schema.yaml`, `manifest/run-state.schema.yaml`, `manifest/route-profile.schema.yaml`, `scripts/verify-capability.sh`, `scripts/verify-p3.sh`, `scripts/verify-lifecycle.sh`, `scripts/verify-schema.sh`. NOT implemented: the v2 `effective_route_capabilities` engine; a run-state / storage-engine / permission redesign; a large anti-pattern library; AGY invocation or `--print-timeout` changes; route selection / health / LCP / FSM / substitution; trust tiers, capability scores, certification predicates, merge authority; the preserved-branch "lean for arbitrary families on short budget / missing capability data" behavior; `i125-eh15c`, tags, releases, or unrelated issue closure. No family/provider/trust/board substitution outside the declared board plan.

## Watch item

Lean-prompt mode shapes only the ASK: never change a seat's evidence cap, trust tier, countability, or certification; never appear on the lifecycle receipt or the evidence-label scan; never touch the capability record, route trust, run-state, or `strict_p3_core`. `auto` is route-derived (the flag only overrides). The lean render is a structural swap between authored variants — never regex prose deletion, truncation, model summarization, or an "ignore the suite" prepend; the applied lean prompt contains no run-the-suite directive and preserves the role lens, output path, frontmatter, verdict contract, and evidence-cap semantics. Intents omitting `prompt_mode` keep exact legacy behavior; historical dispatches are never reinterpreted. `i125-eh15c` remains unstarted (Move 6 slice 7).
