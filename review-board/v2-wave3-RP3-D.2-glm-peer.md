---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave3-rp3
status: completed
---

# V2-RP-3 route-resolution FSM — D.2 peer review (glm)

Both acceptance surfaces run green on this worktree: `bash scripts/verify-route-resolver.sh` exits 0; `python3 examples/route-resolver-fixture.py` exits 0. Frozen artifacts (`route_trust.py`, `route-profile.schema.yaml`, `run-state.schema.yaml`) are byte-unchanged (`git diff --stat` empty).

## Findings

| # | Severity | Area | Summary |
|---|---|---|---|
| 1 | Info | §6.5 separation | Resolver is a stateless pure fn; dispatch machine terminal-per-attempt, no `retrying`; no lifecycle write path |
| 2 | Info | SC-2 / SC-9 | Trust read via derive_route_trust_tier, never widened; identity from registry tuple, never from model-id |
| 3 | Info | S2 §4.4 | Elements 1+2 asserted in release_ok; element 3 correctly delegated to receipt-side route_trust (two-ledger wall) |
| 4 | Minor | S3 §4.5 | copy-step one-directional; clamp hardcodes 3-of-5 scope, pinned by the clamp-scope fixture |
| 5 | Minor | completeness | `chain_event` is spine-only; `release_ok` matches a dict-shaped `model_assignments` (integration deferred) |
| 6 | Info | verifier | Negative + positive surfaces genuinely exercise the contracts; both exit 0 |

## Verdict

Approve

1. **Separation (§6.5) holds.** `resolve_routes` holds no module-level mutable state, takes `now` as a parameter (no clock read), and iterates `route_order` in input order — identical inputs yield identical ordering. The dispatch machine exposes `ATTEMPT_TERMINAL_STATUSES` = {succeeded, failed, cancelled} with no `retrying` state; retry / fallback mints a NEW `attempt_id` with its own immutable record via `mint_route_resolution`. The module imports no lifecycle module and calls no `put_route_resolution`; the `rp3_one_directionality` fixture proves a smuggled `run_event_log` key is rejected at hash time (`ContentAddressMismatch`). The interface is genuinely one-directional.

2. **SC-2 / SC-9 correct.** `resolve_routes` calls `_route_trust` . `derive_route_trust_tier(...)` and stores the result without transformation — it never widens. `_identity_from_registry` reads the six typed fields (`route_id`, `family`, `serving_provider`, `execution_cli`, `wire_protocol`, `model_id`) off the registry row and raises `SpecDefect` if any are missing; it never splits `model_id`. `crosses_certifying_boundary` likewise reads `identity` tuples, not model-ids.

3. **S2 §4.4 three elements.** `require_certifying_fallback_halt` raises `ResolverHalt` for a certifying cross-boundary replacement and returns None for advisory dispatches (HALT-first). In `certifying_fallback_release_ok`: element 1 asserts a governing `operator_decision` on the SAME `dispatch_id` with `sequence` strictly before `replacement_attempt_started_sequence` and rejects a tier in the payload; element 2 asserts the re-issued `model_assignments` names the replacement family, plus a P14 check when authorship is ai/orchestrator with no governing decision. Element 3 (re-derive trust from the new lineage) is NOT re-checked here — correctly: trust derivation is receipt-side (`route_trust`), and re-deriving it in the log-side release function would cross the two-ledger wall. The `certifying-fallback-trust-carryover` fixture pins that derivation at `route_trust` instead. All nine S2 §6 negatives fail closed.

4. **S3 §4.5 copy-step.** `build_execution_policy` returns a fresh dict (no back-reference to config: AC-CP-3), emits exactly the five `EXECUTION_RISK_KEYS` (AC-CP-2), raises `SpecDefect` on a missing or extra key, and tightens with the Q10 ceiling only via `_tighter` (only-ever-tightens, verified by the §11.9 walk). `apply_execution_risk_clamp` reuses the frozen `validate_execution_risk` and mirrors its 3-of-5 scope; the `valid-clamp-scope-3-of-5.yaml` fixture pins that scope so any future widening is a visible spec change, not silent drift (AC-CP-1). `mint_route_resolution` content-addresses via the frozen `compute_route_resolution_sha256`, so AC-CP-4 holds (the positive fixture re-hashes and matches).

5. **Q10 ceiling tightens, stays selectable.** `_q10_recommendation_ceiling` returns the config's own risk on a fresh profile and tightens to `CONSERVATIVE_CEILING` (the tighter of {config, floor} per dimension) on a cache MISS or a lookup exception. The candidate stays in the ordered list — only `_harness_blocked` drops it. Matches S2 §4.5 (stale is not a hard block).

6. **Writer-side spine rule.** `chain_event` raises `SpecDefect` unless `event_type` is `retry_scheduled` / `fallback_selected` and both `dispatch_id` + `attempt_id` are non-empty. The `chain-fallback-missing-dispatch-id` fixture exercises the empty-id negative and fails closed. Correct writer-side tightening; no frozen-schema change, no new event type.

7. **Verifier surface is real.** `verify-route-resolver.sh` checks hard deps (python3, check-jsonschema), runs the fixture corpus, then replays four route-profile fixtures through `verify-route-profile.sh` asserting rc=1 for the three negatives (WF-1, WF-3, semantic-clamp) and rc=0 for the clamp-scope + template positives. It genuinely exercises the negatives, not just the happy path. Clear PASS/FAIL lines; exit 0 on this worktree.

8. **Minor / non-blocking.** (a) `chain_event` returns only the spine fields; any event-specific replacement metadata must be added by the caller — documented as a spine helper, not a full event builder. (b) `certifying_fallback_release_ok` matches `model_assignments` only as a dict with a `family` key; the real board-manifest integration is deferred per the spec table, so the slice-scoped helper is consistent with its fixture but the integration verifier is the real exercise. (c) `attempt_failed_event` documents that `reason` never carries a tier but does not enforce it inline — acceptable since the two-ledger wall (Gate 3) is the real enforcement and the resolver is pure. None of these block; they are documented slice-scoped delegations.

The implementation is well-designed, complete against S2 / S3, and correct: the three mechanisms stay separate, trust is read-only, identity is registry-typed, the copy-step is one-directional and five-key-only, the certifying-fallback flow honors all three elements with element 3 correctly on the receipt side, and the verifier genuinely exercises the negatives. No follow-up required for D.2 sign-off.
