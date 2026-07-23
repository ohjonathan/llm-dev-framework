---
id: 2026-07-22-i87-lean-implementation
type: log
event_type: feature
status: complete
source: claude
created: 2026-07-22
branch: claude/i87-lean
deliverable_id: i87-lean
---

# i87-lean implementation log — substrate-aware lean-prompt mode (V2-I87 / #87)

**Date:** 2026-07-22 · **Branch:** `claude/i87-lean` · **Worktree:** `../wt-i87-lean`
· **Base:** `origin/main` `cc13ee8405ab7670417a494b94ab71ea2954acf5` (PR #249 merge).

## Sequencing

Move 6 slice **6 of 7**. Entry gate confirmed against live `origin/main`: the
predecessor `i129-capture` (slice 5) is fully closed out — impl PR #248 merged,
closeout PR #249 merged, #129 CLOSED/COMPLETED, trackers reconciled. #87 was the next
sequential slice (roadmap: "The next sequential slice, `i87-lean`, is UNSTARTED").
Started under strict one-slice-at-a-time Move-6 order.

## What shipped

Implements the roadmap decision-complete target `prompt_mode: auto|full|agentic-lean`:
`auto` is route-derived (SC-5) — a Gemini/AGY seat whose effective evidence cap is
`static-inspection` is dispatched a lean prompt, role-independently; every other route
stays full; `full`/`agentic-lean` override.

- **`scripts/_lib/prompt_render.py` (new, versioned, deterministic).** The single
  derivation seam `derive_prompt_mode` (role-independent auto predicate + closed-enum
  reason + overrides); `render` (structural EXEC-ENVELOPE region swap between the
  authored FULL body and a role-/cap-appropriate built-in LEAN envelope + inert
  `prompt_mode_rendered` stamp); `read_stamp`; `select_lean_variant`;
  `derive`/`render`/`stamp`/`constants` CLI subcommands. No token substitution
  (orthogonal to the orchestrator's job), no I/O beyond read/write, no
  time/randomness/network.
- **`templates/{03,04,05,15,19}`.** One inert `EXEC-ENVELOPE role=<role>` delimiter
  pair each around the existing evidence-gathering block. FULL render is byte-identical
  to the pre-slice template (only the two comment lines drop); legacy/non-renderer
  assembly unchanged. The lean envelope preserves the role lens, output path,
  frontmatter, verdict contract, and evidence-cap semantics, and carries no
  run-the-suite directive.
- **`scripts/dispatch-family-review.sh`.** Reads the optional intent `prompt_mode`
  (intent-file lookup, like `evidence_cap`); after the evidence-cap gate, derives the
  applied mode from the resolved route and binds the transmitted canonical prompt to it
  via the renderer stamp — fail closed (exit 64 malformed mode; exit 1 unrendered
  prompt / stamp mismatch) BEFORE provider execution; records `prompt_mode` /
  `prompt_mode_applied` / `prompt_mode_reason` additively on the dispatch-result row
  (emitted only when the intent declared prompt_mode). The stamp guard uses the
  `if !`-guarded command-substitution pattern so `set -euo pipefail` does not abort on
  the intentional non-zero stamp exit.
- **`scripts/verify-family-dispatch.sh`.** Additive B9.1 enum validation of the three
  result fields, field-presence-gated (legacy rows unchanged).
- **`templates/02-phase-dispatch-handoff.md`.** `prompt_mode` on the dispatch-intent
  row + `prompt_mode_applied` / `prompt_mode_reason` on the dispatch-result contract.
- **`examples/i87-lean-fixture.py`** (+ EH-12 registration in `scripts/verify-all.sh`
  and the mirror row / pass message in `examples/eh12-runner-order-fixture.sh`).

## Firewall

`prompt_mode` is advisory dispatch provenance: dispatch-result row only (never the
lifecycle receipt), never in the evidence-label scan, never changes evidence cap /
trust / countability / certification. The capability / trust / receipt / run-state /
route schemas and verifiers are byte-unchanged vs base (frozen-surface gate). The lean
render is a structural swap between authored variants — never regex prose deletion,
truncation, model summarization, or an "ignore the suite" prepend.

## Verification (local)

Fixture `examples/i87-lean-fixture.py`: **111 assertions PASS, 0 FAIL** — module derive
matrix across all 5 review roles, structural full/lean swap (FULL byte-equal to
template-minus-delimiters; lean strips the run-directives), determinism, fail-closed
cases, the `derive` CLI seam, real-dispatch recording + `prompt_sha256` binding +
malformed-exit-64 + stamp-guard fail-closed, and 2 non-vacuous production mutations
(derivation → always-full; envelope swap → no-op) that flip a PASS to FAIL.
`verify-schema.sh` (manifest) OK; `verify-p3.sh` OK; `verify-frontmatter.sh` +
`verify-tokens.sh` + `verify-portability.sh` OK; EH-12 order fixture PASS. Full
`verify-all.sh`, changed-path scope, frozen-surface, `git diff --check`, and the Ontos
link-check are recorded in the tracker's verification row / the PR.

## Posture

Board C; certification **HELD**. Maintainer authorized external transmission 2026-07-22;
the advisory, provider-limited board ran the full lifecycle **B.1 → D.2 → D.5 (3 of 3
rounds; ceiling reached, no Round 4)**. Only codex completed each round (advisory; on
lean prompts — the full-review workload timed out, the #87 failure mode), arc `Request
changes` → `Request changes` → `Approve`: B.1 raised F1 (case/whitespace) + F2 (mode↔bytes
bind) + F3 (firewall); D.2 raised F1b (`via_agy` strict-truthy) + F2b (the B.1 byte-grep
was buggy — false-positives on prompts quoting the delimiter). Corrections: F1 normalize,
F1b coerce, **F2/F2b: the byte-grep was reverted**, keeping the stamp binding + documenting
the trust boundary (render() fails closed on a surviving delimiter; byte-digest attestation
= future work); F3 confirmed by design + the frozen-surface gate. D.5 verifier **Approve**
(all addressed, no regression). glm/NeuralWatt `auth-401-403`; gemini/AGY 1.0.8 throughout →
≥3-family quorum never reached → HELD. Fixture 114 PASS, non-vacuous. Not merged; draft PR
with `Closes #87`; #87 stays OPEN. Move 6 is not complete — this implementation PR plus a
subsequent docs-only closeout are both required.
