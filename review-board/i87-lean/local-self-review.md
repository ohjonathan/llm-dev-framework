---
id: i87-lean-local-self-review
type: review
status: advisory
source: claude
created: 2026-07-22
---

# i87-lean — local self-review (NOT certification)

This is the author family's (Claude/Anthropic) **local, advisory** self-review. It
is **not** strict-P3 evidence, not a certifying verdict, and does not discharge any
review seat. Claude is excluded from every countable certifying seat. No external
transmission is authorized and zero external rounds have run.

## Posture

Move 6 slice 6 of 7 (V2-I87 / issue #87), full verifier **Board C**. Certification
**HELD**; none claimed. The immutable review packet + proposed per-seat routes +
route-feasibility record are prepared under `review-board/i87-lean/`; the slice
**halts at the external-transmission authority boundary** for explicit maintainer
authorization.

## Scope implemented (frozen #87 target — roadmap decision-complete row)

`prompt_mode: auto|full|agentic-lean`, where `auto` (default) is **route-derived**
(SC-5: not flag-driven): a Gemini/AGY seat whose effective evidence cap is
`static-inspection` is dispatched a **lean** prompt, role-independently; every other
resolved route stays `full`. `full`/`agentic-lean` are explicit overrides.

- `scripts/_lib/prompt_render.py` — new versioned deterministic renderer. Resolves
  the delimited EXECUTION-ENVELOPE region of a review-role meta-prompt: structural
  swap between the authored FULL body and a role- + capability-appropriate LEAN
  envelope, plus an inert `prompt_mode_rendered` stamp. `derive` / `render` /
  `stamp` / `constants` CLI subcommands. No token substitution, no I/O beyond
  read/write, no time/randomness/network.
- `templates/{03,04,05,15,19}` — one inert `EXEC-ENVELOPE` delimiter pair each
  around the existing evidence-gathering block. FULL render is byte-identical to the
  pre-slice template (only the two comment lines drop); legacy/non-renderer assembly
  is unchanged.
- `scripts/dispatch-family-review.sh` — reads the optional dispatch-intent
  `prompt_mode`, derives the applied mode from the **resolved** route, binds the
  transmitted canonical prompt to that decision via the renderer stamp (fail closed
  before provider execution on malformed mode / unrendered prompt / stamp mismatch),
  and records `prompt_mode` / `prompt_mode_applied` / `prompt_mode_reason` on the
  dispatch-**result** row (emitted only when the intent declared prompt_mode).
- `scripts/verify-family-dispatch.sh` — additive B9.1 enum validation of the three
  result fields, field-presence-gated (legacy rows unchanged).
- `templates/02` — intent + result contract documentation for `prompt_mode`.
- `examples/i87-lean-fixture.py` + EH-12 registration.

## Self-checked invariants (interim, non-certifying)

- **Firewall.** `prompt_mode` shapes only the ASK. It is on the dispatch-result row
  only (never the lifecycle receipt), never in the evidence-label scan, and never
  changes evidence cap, trust tier, countability, or certification. The capability /
  trust / receipt / run-state / route schemas + verifiers are byte-unchanged vs base
  (frozen-surface gate G-frozen-1).
- **No forbidden technique.** The lean render is a structural swap between authored
  variants — not regex prose deletion, truncation, model summarization, or an
  "ignore the suite" prepend. The applied lean prompt contains no run-the-suite
  directive (fixture proves the run-directives are removed) and preserves the role
  lens, output path, frontmatter, verdict contract, and evidence-cap semantics.
- **Legacy preserved.** Intents omitting `prompt_mode` produce byte-identical result
  rows; historical dispatches are never reinterpreted.
- **Non-vacuous.** The fixture's two production mutations (derivation neutered to
  always-full; envelope swap neutered to a no-op) flip PASS to FAIL.
- **Determinism.** Identical inputs yield byte-identical renders across runs.

## Residual / out of scope

- The full v2 `effective_route_capabilities` engine is Wave 1+ and unbuilt; `auto`
  uses today's resolved-dispatch signals (family + AGY substrate + effective cap).
  A seat that is `static-inspection` only by framework-default and whose intent
  omits `evidence_cap` resolves to `full` (safe, no regression); the operator sets
  `prompt_mode: agentic-lean` to force lean. The `derive_prompt_mode` predicate is
  the single seam that engine swaps into (`agentic-lean` == the spec's
  `prompt_shape: lean`).
- The AGY substrate invocation, `--print-timeout`, route selection/health/LCP/FSM,
  and the preserved-branch "lean for arbitrary families on short budget" behavior
  are untouched.

## Next maintainer decision

Authorize external Board-C transmission (then drive B.1 → D.2 → D.5, ceiling 3), or
merge under explicit maintainer authority with certification HELD. No transmission
has occurred; the packet is prepared and the slice is halted at the boundary.
