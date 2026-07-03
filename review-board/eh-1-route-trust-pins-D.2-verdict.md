---
phase: D.3
role: consolidator
family: claude-opus
deliverable_id: eh-1-route-trust-pins
status: completed
consolidation_mode: fast-path
---

# D.3 Canonical Verdict - eh-1-route-trust-pins

Strict-P3 ratification board for EH-1, certifying the PR #132 `route_trust` derivation pins against current `scripts/_lib/route_trust.py` semantics. Reviewer author family `anthropic` is excluded; the board uses codex, gemini via AGY, and attested GLM via OpenCode/NeuralWatt.

## Board outcome

| Phase | codex | gemini | glm |
|---|---|---|---|
| B.1 | Approve | Approve | Approve |
| D.2 | Approve | Approve | Approve |
| D.5 | Approve | Approve | Approve |

## D.4 closure

The first D.2 codex adversarial pass found one fixture-level blocker in `examples/route-trust-derivation-fixture.py`: the overstated `first-party-native` assertion was too weak because it could pass when the overstated tier became effective if any diagnostic problem was present. That artifact is preserved as `review-board/eh-1-route-trust-pins-D.2-codex-adversarial.r1.md`.

The D.4 fix is fixture-only and is captured in `review-board/eh-1-route-trust-pins-D.4-fix-summary.md`. The corrected pin now requires the overstated route to resolve exactly to `self-asserted-router` and remain outside `STRICT_P3_ELIGIBLE_TRUST_TIERS`. After the fixture fix, all D.2 reviewers approved.

## Scope

No changes were made to `scripts/_lib/route_trust.py` or `scripts/_lib/route_attestation.py`. The board certifies the current module behavior by fixture evidence only.

## Preserved blockers

None.

## Verdict

Approve
