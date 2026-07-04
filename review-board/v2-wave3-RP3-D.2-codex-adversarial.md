---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave3-rp3
status: completed
---
# V2-RP-3 Route-Resolution FSM Adversarial Review

| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected |
|---|---|---|---|---|---|---|
| 1 | SC-2 — trust widening | No issue surfaced. Smuggled `evidence_trust_tier` was ignored/rejected; resolver derives tier via `derive_route_trust_tier`, and minted route records reject tier/run-state keys. | `route_resolver.py` `resolve_routes`, `_assert_no_forbidden_state`, `mint_route_resolution` | `run-record preimage REJECTS a smuggled evidence_trust_tier`, `WF-1`, `WF-3` | `bash scripts/verify-route-resolver.sh`; custom probe with smuggled first-party tier and nested tier | Observed: verifier OK; custom probe returned `self-asserted-router` and rejected nested tier. Expected: no promotion or receipt evidence. |
| 2 | SC-9 — identity parsing | No issue surfaced. `model_id` remained opaque even when it contained `anthropic/openai/claude`; typed `family` and `serving_provider` controlled identity. | `route_resolver.py` `_identity_from_registry`, `resolve_routes` | `rg` found no operational model-id split/parse path | Custom probe candidate: `model_id='anthropic/openai/claude-first-party-looking-string'`, typed family/provider `qwen/neuralwatt` | Observed: family `qwen`, provider `neuralwatt`, tier `self-asserted-router`. Expected: opaque string does not imply first-party. |
| 3 | Merged-mechanism / one-directionality | No issue surfaced. No `retrying` state, no same-attempt resubmission path, and lifecycle/run-event-log fields are rejected from route-resolution material. | `route_resolver.py` `ATTEMPT_NONTERMINAL_STATES`, `chain_event`, `mint_route_resolution` | `chain-fallback-missing-dispatch-id`, `lifecycle write into route_resolution REJECTED` | `python3 examples/route-resolver-fixture.py`; custom nested `run_event_log` in `execution_policy` | Observed: fixture OK; nested `run_event_log` raised `SpecDefect`. Expected: resolver cannot write lifecycle state. |
| 4 | Certifying-fallback (S2 §4.4) | No issue surfaced. Wrong dispatch, late decision, missing re-issued plan, orchestrator pin, denial text, and carried-over trust all fail closed. | `route_resolver.py` `is_certifying_fallback_approval`, `require_certifying_fallback_halt`, `certifying_fallback_release_ok` | `wrong-dispatch-id`, `plan-not-reissued`, `ai-authored-pin-no-decision`, `trust-carryover`, `denial-not-approval` | `python3 examples/route-resolver-fixture.py`; custom denial/tier-in-decision/wrong-dispatch probes | Observed: all returned `ok=False` with problems; halt fires before certifying cross-boundary replacement. Expected: certification retained only after valid operator approval + re-issued plan + re-derived trust. |
| 5 | Execution-risk wall + copy-step (S3 §11.9 / §4.5) | No issue surfaced. Copy emits exactly five keys, clamps broad config, Q10 ceiling only tightens, preimage is stable, and timeout remains `attempt_failed(reason=timeout)`. | `route_resolver.py` `apply_execution_risk_clamp`, `build_execution_policy`, `attempt_failed_event`, `mint_route_resolution` | `AC-CP-1`, `AC-CP-2`, `AC-CP-4`, `timeout-bespoke-event-regression` | `bash scripts/verify-route-resolver.sh`; custom broad-ceiling and timeout probes | Observed: wide ceiling did not widen policy; timeout event was `attempt_failed` with `reason='timeout'`. Expected: exact five-key applied policy, no bespoke event. |

## Verdict

Approve

Verifier commands passed: `bash scripts/verify-route-resolver.sh` and `python3 examples/route-resolver-fixture.py`. Frozen-file check `git diff --name-only -- scripts/_lib/route_trust.py manifest/route-profile.schema.yaml manifest/run-state.schema.yaml` produced no output.
