# Advisory Adversarial Review — i87-lean (V2-I87 / #87), Phase B.1, family glm

You are the **Adversarial** reviewer for deliverable `i87-lean` (Move 6 slice 6). Lens:
**how does this fail?** Falsify, do not confirm. Assume the author and a prior board
approved this and still missed something. Re-derive the invariants from the spec + diff,
then try to break them. **No repro means no blocker.**

**This is an ADVISORY, provider-limited review** (strict-P3 quorum is infeasible this
session — the Gemini certifying seat requires AGY ≥ 1.1.1 and only AGY 1.0.8 is present).
Your verdict certifies nothing, but real findings will be fixed.

## What changed (reviewed target)

- Base: `cc13ee8405ab7670417a494b94ab71ea2954acf5` · Target: `f1439fa1f4d3218b00c361f8213913b8e8cbca3e`.
- Inspect directly in-repo: `git diff cc13ee8405ab7670417a494b94ab71ea2954acf5..HEAD` (also at `review-board/i87-lean/advisory/i87-lean.diff`). Spec: `docs/specs/i87-lean-spec.md`.
- Key files: `scripts/_lib/prompt_render.py`, `scripts/dispatch-family-review.sh` (the `# ---- Issue #87 ... prompt-mode resolution + binding ----` block + the result-writer additive fields), `scripts/verify-family-dispatch.sh` (B9.1), `templates/{02,03,04,05,15,19}.md`, `examples/i87-lean-fixture.py`.

## Attack surfaces to derive and break

Derive these yourself from the diff/spec; do not treat this list as exhaustive:

1. **Derivation predicate.** Can `auto` ever select `agentic-lean` for a NON-gemini or NON-AGY seat, or for a capable seat? Can it select `full` where it must be lean? Edge inputs: empty/None cap, unknown family, casing, whitespace.
2. **Structural swap / lean bytes.** Can a run-the-suite directive SURVIVE into a lean render (fenced region missed, a directive outside the fenced region, the superseding clause defeated)? Can the FULL render diverge from the pre-slice template in any non-inert way?
3. **Fail-closed + binding guard.** Can dispatch transmit a prompt whose stamp disagrees with the derived mode? Can a `prompt_mode`-declared intent reach provider execution with an unrendered / mis-stamped prompt? Does `set -euo pipefail` interact badly with the guard's command substitutions?
4. **Firewall.** Any path by which `prompt_mode` reaches the lifecycle receipt, the evidence-label scan, `evidence_cap`, trust tier, countability, or certification? Is B9.1 bypassable / vacuous?
5. **Legacy.** Any intent that omits `prompt_mode` but whose result row now differs from pre-slice bytes? Any historical dispatch reinterpreted?
6. **Fixture vacuity.** Are the 2 production mutations genuinely non-vacuous (would a broken production actually be caught)? Any assertion that passes even if the guard is removed?
7. **Determinism.** Any nondeterminism (dict ordering, env, locale) in the renderer output or stamp?

## Evidence + output contract

Every blocker MUST include a reproduction (command, cited `file:line`, or a short
deterministic check). You MAY read any file and run cheap static checks / the fixture
(`python3 examples/i87-lean-fixture.py`); do not attempt long-running or broad suite runs.

Sections: **Blocking**, **Should-fix**, **Minor**, then:

## Verdict

The first non-blank line under `## Verdict` MUST be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur` — no punctuation/commentary on that line.
