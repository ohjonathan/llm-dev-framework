---
phase: D.4
role: fix-author
family: claude-opus
deliverable_id: eh-1-route-trust-pins
status: completed
---

# EH-1 D.4 Fix Summary

## Trigger

EH-1 D.2 Codex found one fixture-level blocker: the overstated stored-tier assertion allowed `effective_tier == "first-party-native"` whenever a diagnostic problem was present. That was weaker than the label and weaker than the intended fail-closed pin.

## Change

Updated `examples/route-trust-derivation-fixture.py` so the overstated GLM/OpenCode route must resolve exactly to `self-asserted-router` and remain outside `STRICT_P3_ELIGIBLE_TRUST_TIERS`.

## Scope

Fixture-only D.4 fix. No change to `scripts/_lib/route_trust.py` or `scripts/_lib/route_attestation.py`.

## Re-review Plan

Preserve the first D.2 review artifacts as `.r1.md`, reset only the EH-1 D.2 dispatch result and D.2 receipt entries, rerun the EH-1 fixture, and dispatch a fresh D.2 round against the fixed fixture before D.5.
