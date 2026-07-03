---
id: eh-1-route-trust-pins-retro
deliverable_id: eh-1-route-trust-pins
role: retro
family: claude-opus
status: completed
date: 2026-07-03
---

# Retro - eh-1-route-trust-pins

## Goal

Ratify the EH-1 `route_trust` derivation pins with a strict-P3-capable board while preserving the protected route modules unchanged.

## Key Decisions

- Used three reviewer families across B.1, D.2, and D.5: codex, gemini via AGY, and attested GLM via OpenCode/NeuralWatt.
- Treated the first D.2 codex finding as a fixture-pin defect, not a module defect, and closed it through the documented D.4 loop.
- Kept `scripts/_lib/route_trust.py` and `scripts/_lib/route_attestation.py` untouched.

## Alternatives Considered

- Ratifying the original weak overstated-tier pin was rejected after codex D.2 found that it could pass while allowing an effective `first-party-native` tier.
- Reopening route trust semantics was not needed; no reviewer produced a module-level trust-predicate finding for EH-1.

## Impacts

EH-1 is board-ratified with `strict_p3_review_complete`. The fixture now pins that an overstated stored `first-party-native` tier resolves to `self-asserted-router` and remains outside strict-P3 eligibility.

## Testing

- `python3 examples/route-trust-derivation-fixture.py`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-1-route-trust-pins-B.1-dispatch-intent.yaml --result review-board/eh-1-route-trust-pins-B.1-dispatch-result.yaml --manifest manifest/eh-1-route-trust-pins.yaml`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-1-route-trust-pins-D.2-dispatch-intent.yaml --result review-board/eh-1-route-trust-pins-D.2-dispatch-result.yaml --manifest manifest/eh-1-route-trust-pins.yaml`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh-1-route-trust-pins-D.5-dispatch-intent.yaml --result review-board/eh-1-route-trust-pins-D.5-dispatch-result.yaml --manifest manifest/eh-1-route-trust-pins.yaml`
- `bash scripts/verify-lifecycle.sh manifest/eh-1-route-trust-pins.yaml --mode strict-p3`
