# Advisory Peer Review — i87-lean (V2-I87 / #87), Phase B.1, family codex

You are the **Peer** reviewer for deliverable `i87-lean` (Move 6 slice 6). Lens: **is
this well-designed, complete, and implementable?** Your job is to find problems; if you
find none, look harder.

**This is an ADVISORY, provider-limited review** (strict-P3 quorum is infeasible this
session because the Gemini certifying seat requires AGY ≥ 1.1.1 and only AGY 1.0.8 is
present). Your verdict is advisory — it certifies nothing — but real findings will be
fixed. Do not weaken your review because it is advisory.

## What changed (reviewed target)

- Base: `cc13ee8405ab7670417a494b94ab71ea2954acf5` · Target: `f1439fa1f4d3218b00c361f8213913b8e8cbca3e`.
- You are running in the repository at the target. Inspect the change directly:
  - `git diff cc13ee8405ab7670417a494b94ab71ea2954acf5..HEAD` (also saved at `review-board/i87-lean/advisory/i87-lean.diff`).
  - Spec: `docs/specs/i87-lean-spec.md`. Tracker: `docs/trackers/i87-lean.md`. Manifest: `manifests/i87-lean.yaml`.
  - Key files: `scripts/_lib/prompt_render.py` (new renderer), `scripts/dispatch-family-review.sh` (prompt-mode read/derive/bind/record block after the evidence-cap gate + result-writer), `scripts/verify-family-dispatch.sh` (B9.1), `templates/{02,03,04,05,15,19}.md`, `examples/i87-lean-fixture.py`.

## The change in one paragraph

`prompt_mode: auto|full|agentic-lean`. `auto` (default) is route-derived: `agentic-lean`
iff `family=gemini ∧ execution_cli=agy ∧ effective evidence_cap=static-inspection`
(role-independent); else `full`. A new versioned deterministic renderer
(`scripts/_lib/prompt_render.py`) resolves a single delimited `EXEC-ENVELOPE` region of a
review-role meta-prompt by a structural swap between the authored FULL body and a
role-/cap-appropriate LEAN envelope + an inert stamp. Dispatch derives the applied mode
from the resolved route, binds the transmitted prompt to it via the stamp (fail closed
before provider execution), and records `prompt_mode`/`_applied`/`_reason` on the
dispatch-result row only. Advisory dispatch provenance — never receipt/evidence/trust/cert.

## What to assess (peer lens)

1. Design quality + completeness of the renderer + dispatch binding + the template delimiter approach.
2. Is the FULL render truly byte-identical to the pre-slice template (only delimiter lines dropped)? Any way it isn't?
3. Is the `auto` predicate correct and does the code match the spec/manifest claims?
4. Determinism, fail-closed behavior, and the stamp binding guard — are they sound and complete?
5. Firewall: does `prompt_mode` stay off the receipt / evidence-label scan / trust / cert? Any leak?
6. Legacy: do intents omitting `prompt_mode` stay byte-compatible?
7. Fixture quality: does `examples/i87-lean-fixture.py` genuinely exercise the production path, and are the 2 mutations non-vacuous?

## Evidence + output contract

Every blocker MUST include a reproduction (a command, exact cited `file:line`, or a short
deterministic check). A hypothesis without a reproduction is should-fix/minor, not a
blocker. You MAY read any file and run cheap static checks / the fixture
(`python3 examples/i87-lean-fixture.py`) — but do not attempt long-running or broad
suite runs.

Write your review with sections: **Blocking**, **Should-fix**, **Minor**, **Positive
observations**, then:

## Verdict

The first non-blank line under `## Verdict` MUST be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur` — no punctuation or commentary on that line.
Explain on following lines.
