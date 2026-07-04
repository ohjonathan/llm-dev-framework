---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave3-rp3
status: completed
---

# B.1 Design Review — v2-wave3-rp3 Route-Resolution FSM

| Category | Description | Location | Result |
|---|---|---|---|
| Merged-mechanism | No issue surfaced. Resolver, attempt machine, and lifecycle VSM remain separate: no `retrying` state, no attempt re-submission path, and no lifecycle write/import surface found. | `route_resolver.py` mechanism split; fixture `RP-3 one-directionality` | Pass |
| Trust widening (SC-2) | No trust widening surfaced. Resolver reads `route_trust.derive_route_trust_tier(...)`; execution risk and capability/profile data do not raise receipt trust. | `resolve_routes`, `build_execution_policy`, fixture `§11.9 walk` | Pass |
| Identity parsing (SC-9) | No issue surfaced. Route identity is required as typed registry fields; no model-id parsing path found. | `_identity_from_registry` | Pass |
| Certifying-fallback bypass (S2 §4.4) | **Blocker:** trust-boundary halt is not fail-closed when route objects are identity-only. A same-family/same-provider fallback from native Claude (`first-party-native`) to router-mediated Claude (`self-asserted-router`) derives a tier crossing via `route_trust`, but `crosses_certifying_boundary` compares only supplied `evidence_trust_tier` fields. If omitted, both are `None`, so `require_certifying_fallback_halt` does not halt. This violates S2 §4.4’s family/provider/tier boundary halt. Existing fixtures cover `wrong-dispatch-id`, P14, and trust carryover, but not this trust-only missing-derived-tier bypass. | `crosses_certifying_boundary` / `require_certifying_fallback_halt`; scenario `trust-only-native-to-router` | Fail |
| Execution-risk wall (S3 §11.9) + one-directionality | No issue surfaced. `execution_policy` stays five-key/tier-free, Q10 only tightens, and resolver has no persistence write path into `route_resolutions`; verifier rejects lifecycle-shaped smuggling. | `build_execution_policy`, `mint_route_resolution`, fixture `lifecycle write into route_resolution` | Pass |

## Verdict
Request changes

The design needs to derive trust for boundary checks from typed identity via `route_trust`, or fail closed when a certifying-boundary check lacks derived tiers. Add a negative fixture for the `trust-only-native-to-router` case. I also ran `scripts/verify-route-resolver.sh`; it passed, but it does not cover this bypass.
