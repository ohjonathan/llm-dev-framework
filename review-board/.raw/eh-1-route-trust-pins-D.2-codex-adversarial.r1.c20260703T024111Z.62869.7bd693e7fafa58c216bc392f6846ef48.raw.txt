---
phase: D.2
role: adversarial
family: codex
deliverable_id: eh-1-route-trust-pins
status: completed
---

## Findings

None.

The EH-1 fixture accurately pins current `route_trust.py` behavior: closed tier enum, strict-P3 eligible set, native derivation paths, router/provider/wire/CLI fail-closed cases, stored-tier non-promotion, and attested-third-party downgrade without a valid S6a claim.

I ran:

```sh
python3 examples/route-trust-derivation-fixture.py
```

Result: PASS, all 38 assertions passed.

`verify-all.sh` registration is present at `scripts/verify-all.sh:1521`, invoking `examples/route-trust-derivation-fixture.py` and adding the expected failure label. I found no module-level trust-predicate STOP/escalate issue: lifecycle and dispatch callers validate through `validate_route_trust_tier()` before checking `effective_tier` against `STRICT_P3_ELIGIBLE_TRUST_TIERS`.

## Verdict

Approve
