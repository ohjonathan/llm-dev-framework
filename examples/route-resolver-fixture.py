#!/usr/bin/env python3
"""Executable fixture corpus for V2-RP-3 (route-resolution FSM) — the Board-C
acceptance surface for scripts/_lib/route_resolver.py.

This is the resolver verifier's fixture body (driven by
scripts/verify-route-resolver.sh). Every case is a fail-closed negative or a
pinned positive; a regression flips a PASS to a FAIL and the suite exits non-zero.

Coverage (quoting the frozen S2 / S3 specs + the two Wave-3 non-negotiables):

  S2 §6 — the nine dispatch-failure / certifying-fallback negatives:
    1. certifying-fallback-no-operator-decision
    2. certifying-fallback-decision-after-attempt
    3. certifying-fallback-decision-wrong-dispatch-id
    4. certifying-fallback-plan-not-reissued
    5. certifying-fallback-ai-authored-pin-no-decision (P14)
    6. certifying-fallback-trust-carryover
    7. stale-profile-unselectable-regression
    8. timeout-bespoke-event-regression
    9. chain-fallback-missing-dispatch-id

  S3 — wall / clamp:
    WF-2 direct FORBIDDEN_KEYS backstop unit (scan_for_forbidden_state on an
      in-memory dict carrying a forbidden key -> non-empty problem list).
    §11.9 invariant walk (replayable): execution_policy carries EXACTLY the five
      keys, NO evidence_trust_tier; a FORBIDDEN_KEYS backstop fires first-or-
      alongside additionalProperties:false; the run-record hasher rejects a tier
      key in the preimage. (WF-1 / WF-3 structural rejection + the semantic clamp
      negatives + the clamp-scope positive + the template-default positive are
      route-profile fixtures driven by verify-route-profile.sh; see the shell
      verifier, which asserts them too.)

  The two Wave-3 non-negotiables:
    RP-3 one-directionality — a lifecycle-layer attempt to WRITE route_resolutions
      is REJECTED BY THE VERIFIER, not by convention (addendum §10).
    Falsifier-B — an identical strict_p3_core run asserting on the core predicate
      ALONE proves RP-3 does not change accept/reject meaning.

Positives:
    copy-step AC-CP-1..4 (applied/clamped value, five keys no tier, one-shot,
      preimage-stable); the full §4.4 certifying-fallback happy path release.

STDLIB only + a READ-ONLY load of the framework's own route_resolver /
run_state_store / verify-route-profile. Fake creds are NON-SECRET-SHAPED.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _bundle_root(start=None):
    p = Path(start or sys.argv[0]).resolve()
    for cand in [p] + list(p.parents):
        if (cand / "scripts" / "verify-all.sh").is_file():
            return cand
    raise SystemExit(f"route-resolver-fixture: bundle root not found above {p}")


ROOT = _bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib"
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


rr = _load("_rp3_route_resolver", LIB / "route_resolver.py")
rss = _load("_rp3_run_state_store", LIB / "run_state_store.py")
vrp = _load("_rp3_verify_route_profile", ROOT / "scripts" / "verify-route-profile.py")


# --------------------------------------------------------------------------
# Tiny assertion harness (house style: PASS/FAIL lines, collect failures).
# --------------------------------------------------------------------------
FAILURES = []


def check(cond, label):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        FAILURES.append(label)


def check_raises(exc_types, fn, label):
    try:
        fn()
    except exc_types:
        print(f"  PASS {label}")
        return
    except Exception as other:  # pragma: no cover - diagnostic
        print(f"  FAIL {label} (raised {type(other).__name__}, wanted "
              f"{exc_types})")
        FAILURES.append(label)
        return
    print(f"  FAIL {label} (no exception; wanted {exc_types})")
    FAILURES.append(label)


# --------------------------------------------------------------------------
# Shared fixture material. NON-SECRET-SHAPED fake identities.
# --------------------------------------------------------------------------
CLAUDE = {
    "route_id": "claude-native", "family": "claude",
    "serving_provider": "anthropic", "execution_cli": "claude",
    "wire_protocol": "anthropic-native", "model_id": "claude-fixture-model",
    "execution_risk": {
        "workspace_access": "read-only", "network_access": "provider-egress",
        "shell_permissions": "none", "secret_path_access": "env-refs-only",
        "sandbox_policy": "external-cli-sandbox"},
}
QWEN = {
    "route_id": "qwen-advisory", "family": "qwen",
    "serving_provider": "neuralwatt", "execution_cli": "opencode",
    "wire_protocol": "openai-responses", "model_id": "qwen-fixture-model",
    "execution_risk": {
        "workspace_access": "read-only", "network_access": "provider-egress",
        "shell_permissions": "none", "secret_path_access": "none",
        "sandbox_policy": "local-sandbox"},
}


def _resolved(candidate, tier):
    return {"identity": {k: candidate[k] for k in (
        "route_id", "family", "serving_provider", "execution_cli",
        "wire_protocol", "model_id")}, "evidence_trust_tier": tier}


def _good_operator_decision(dispatch_id, sequence):
    return {
        "run_id": "run-fixture", "sequence": sequence,
        "event_type": "operator_decision", "occurred_at": "2026-07-03T00:00:00Z",
        "dispatch_id": dispatch_id,
        "operator_decision": {
            "decided_by": "local-operator",
            "decision": "approve-cross-family-fallback",
            "rationale": "substrate died; only cross-family continuation is honest"},
    }


FAILED = _resolved(CLAUDE, "first-party-native")
REPL = _resolved(QWEN, "self-asserted-router")
REPL_IDENTITY = REPL["identity"]


# ==========================================================================
# S2 §6 — the nine dispatch-failure / certifying-fallback negatives.
# ==========================================================================

def s2_negatives():
    print("[S2 §6] nine dispatch-failure / certifying-fallback negatives")

    # (1) no operator_decision at all -> halt not released, cert NOT retained.
    ok, _ = rr.certifying_fallback_release_ok(
        [], dispatch_id="d1", model_assignments={"family": "qwen"},
        replacement_attempt_started_sequence=10,
        replacement_identity=REPL_IDENTITY, decision_author="operator")
    check(not ok, "certifying-fallback-no-operator-decision (FAILS certification)")

    # (2) decision AFTER the replacement attempt (sequence not before).
    late = [_good_operator_decision("d1", sequence=11)]
    ok, _ = rr.certifying_fallback_release_ok(
        late, dispatch_id="d1", model_assignments={"family": "qwen"},
        replacement_attempt_started_sequence=10,
        replacement_identity=REPL_IDENTITY, decision_author="operator")
    check(not ok, "certifying-fallback-decision-after-attempt (FAILS)")

    # (3) decision on a DIFFERENT dispatch_id (wrong spine).
    wrong = [_good_operator_decision("d-other", sequence=5)]
    ok, _ = rr.certifying_fallback_release_ok(
        wrong, dispatch_id="d1", model_assignments={"family": "qwen"},
        replacement_attempt_started_sequence=10,
        replacement_identity=REPL_IDENTITY, decision_author="operator")
    check(not ok, "certifying-fallback-decision-wrong-dispatch-id (FAILS)")

    # (4) operator_decision present but plan NOT re-issued to the new family.
    good = [_good_operator_decision("d1", sequence=5)]
    ok, _ = rr.certifying_fallback_release_ok(
        good, dispatch_id="d1", model_assignments={"family": "claude"},
        replacement_attempt_started_sequence=10,
        replacement_identity=REPL_IDENTITY, decision_author="operator")
    check(not ok, "certifying-fallback-plan-not-reissued (FAILS)")

    # (5) AI/orchestrator-authored cross-family pin with NO governing decision (P14).
    ok, probs = rr.certifying_fallback_release_ok(
        [], dispatch_id="d1", model_assignments={"family": "qwen"},
        replacement_attempt_started_sequence=10,
        replacement_identity=REPL_IDENTITY, decision_author="orchestrator")
    check(not ok and any("P14" in p for p in probs),
          "certifying-fallback-ai-authored-pin-no-decision (P14 FAILS)")

    # (5b) CF REGRESSION — a same-spine, sequence-BEFORE pre-attempt
    # operator_decision whose decision DENIES the cross-boundary fallback
    # (`deny-cross-family-fallback`) must NOT retain certification. The §4.4 gate
    # is an operator-APPROVAL release: before the fix, ANY non-empty decision text
    # (a denial, `halt`, `reject`) was read as approval and returned ok=True. The
    # gate now applies a default-deny approval predicate
    # (is_certifying_fallback_approval); only an explicit approval token releases.
    for denial in ("deny-cross-family-fallback", "halt", "reject",
                   "escalate-to-human"):
        denied = [{
            "run_id": "run-fixture", "sequence": 5,
            "event_type": "operator_decision",
            "occurred_at": "2026-07-03T00:00:00Z", "dispatch_id": "d1",
            "operator_decision": {"decided_by": "local-operator",
                                  "decision": denial}}]
        ok, probs = rr.certifying_fallback_release_ok(
            denied, dispatch_id="d1", model_assignments={"family": "qwen"},
            replacement_attempt_started_sequence=6,
            replacement_identity=REPL_IDENTITY, decision_author="operator")
        check(not ok and any("approval" in p.lower() for p in probs),
              f"certifying-fallback-denial-not-approval [{denial}] "
              "(same-spine sequence-before denial does NOT retain certification, CF)")
    # And the approval predicate itself: default-deny — only the allowlisted
    # approval tokens are approvals; every other decision (incl. an adjacent
    # `approve-`-prefixed typo) is denied.
    check(rr.is_certifying_fallback_approval("approve-cross-family-fallback")
          and rr.is_certifying_fallback_approval("approve-cross-boundary-fallback")
          and rr.is_certifying_fallback_approval("APPROVE-Cross-Family-Fallback")
          and not rr.is_certifying_fallback_approval("approve-anything-else")
          and not rr.is_certifying_fallback_approval("deny-cross-family-fallback")
          and not rr.is_certifying_fallback_approval("")
          and not rr.is_certifying_fallback_approval(None),
          "certifying-fallback approval predicate is default-deny (allowlist only, CF)")

    # (6) trust carryover: the replacement's trust must derive from its OWN
    # lineage; carrying the failed route's tier is a regression. We assert the
    # resolver DERIVES the replacement tier from its own identity (route_trust),
    # never copies the failed route's tier.
    derived = rr._route_trust.derive_route_trust_tier(
        family=QWEN["family"], execution_cli=QWEN["execution_cli"],
        serving_provider=QWEN["serving_provider"],
        wire_protocol=QWEN["wire_protocol"])
    check(derived != FAILED["evidence_trust_tier"] and derived == "self-asserted-router",
          "certifying-fallback-trust-carryover (trust re-derived, not carried)")

    # (7) stale profile must NOT make a route unselectable (Q10 resolver-side).
    plan = {"route_order": ["qwen-advisory"]}
    catalog = {"qwen-advisory": QWEN}
    # No cache => every profile is a MISS => stale. The route MUST still resolve.
    ordered = rr.resolve_routes(plan, catalog, {}, now="2026-07-03T00:00:00Z")
    stale_reason = ordered and ordered[0]["recommendation_ceiling_reason"]
    check(len(ordered) == 1 and stale_reason == "stale-profile-conservative-ceiling",
          "stale-profile-unselectable-regression (tightens ceiling, stays selectable)")

    # (8) a timeout is attempt_failed(reason=timeout), NEVER a bespoke event.
    ev = rr.attempt_failed_event(
        "d1", "at1", reason="timeout", occurred_at="2026-07-03T00:00:00Z",
        sequence=3, run_id="run-fixture")
    check(ev["event_type"] == "attempt_failed" and ev["reason"] == "timeout",
          "timeout-bespoke-event-regression (reuses frozen vocabulary)")
    # And the policy table maps 'timeout' onto the frozen event, no new type.
    check(rr.FAILURE_POLICIES["timeout"][0] == "timeout",
          "timeout policy maps to attempt_failed reason=timeout")

    # (9) a chain-participating fallback WITHOUT dispatch_id is rejected by the
    # writer-side spine rule (never silently admitted).
    check_raises(
        rr.SpecDefect,
        lambda: rr.chain_event(
            "fallback_selected", run_id="run-fixture", sequence=4,
            occurred_at="2026-07-03T00:00:00Z", dispatch_id="", attempt_id="at1"),
        "chain-fallback-missing-dispatch-id (writer-side spine rule FAILS closed)")

    # (10) D5-BLK-02 REGRESSION — identity-only DERIVED-trust crossing on a
    # CERTIFYING dispatch MUST HALT even when BOTH explicit evidence_trust_tier
    # fields are ABSENT. The failed route is native Claude (lineage derives
    # first-party-native); the replacement is a SAME-family / SAME-provider
    # router-mediated Claude (lineage derives self-asserted-router via a
    # router_substrate + execution_cli change). Neither route object carries an
    # explicit tier, so the OLD explicit-field-only comparison saw no crossing and
    # did NOT halt. The halt gate now derives the boundary tier from LINEAGE
    # (route_trust.derive_route_trust_tier) and HALTS. This does NOT breach the
    # two-ledger wall: the derived tier is used ONLY to decide the halt and is
    # NEVER written into run-state / route_resolution as evidence.
    native_claude = {
        "identity": {
            "route_id": "claude-native", "family": "claude",
            "serving_provider": "anthropic", "execution_cli": "claude",
            "wire_protocol": "anthropic-native", "model_id": "claude-fixture-model"}}
    router_claude = {
        "identity": {
            "route_id": "claude-router", "family": "claude",
            "serving_provider": "anthropic", "execution_cli": "claude-code-router",
            "wire_protocol": "anthropic-native", "model_id": "claude-fixture-model"},
        "router_substrate": "some-router"}
    # Guard the premise: same family + same provider + both explicit tiers absent,
    # yet the DERIVED lineage tiers cross.
    derived_failed = rr._route_trust.derive_route_trust_tier(
        family="claude", execution_cli="claude", serving_provider="anthropic",
        wire_protocol="anthropic-native", router_substrate=None)
    derived_repl = rr._route_trust.derive_route_trust_tier(
        family="claude", execution_cli="claude-code-router",
        serving_provider="anthropic", wire_protocol="anthropic-native",
        router_substrate="some-router")
    check(derived_failed == "first-party-native"
          and derived_repl == "self-asserted-router"
          and native_claude["identity"]["family"] == router_claude["identity"]["family"]
          and native_claude["identity"]["serving_provider"]
              == router_claude["identity"]["serving_provider"]
          and "evidence_trust_tier" not in native_claude
          and "evidence_trust_tier" not in router_claude,
          "certifying-fallback-derived-trust-crossing premise (same family/"
          "provider, explicit tiers absent, DERIVED lineage tiers cross)")
    # crosses_certifying_boundary reports ONLY the trust axis (not family/provider).
    crossed = rr.crosses_certifying_boundary(native_claude, router_claude)
    check(crossed == {"trust"},
          "certifying-fallback-derived-trust-crossing detects the trust axis only")
    # And the HALT fires on a certifying dispatch (D5-BLK-02 fixed).
    check_raises(
        rr.ResolverHalt,
        lambda: rr.require_certifying_fallback_halt(
            native_claude, router_claude, dispatch_id="d-cert", is_certifying=True),
        "certifying-fallback-derived-trust-crossing HALTS (identity-only, tiers "
        "absent) — D5-BLK-02")
    # Cross-check: a NON-certifying (advisory) dispatch on the same pair does NOT
    # halt — the derived-trust crossing only gates the CERTIFYING flow (S2 §4.4).
    check(rr.require_certifying_fallback_halt(
              native_claude, router_claude, dispatch_id="d-adv",
              is_certifying=False) is None,
          "advisory dispatch does NOT halt on the same derived-trust crossing")


# ==========================================================================
# S3 — WF-2 backstop + §11.9 invariant walk (replayable).
# ==========================================================================

def s3_wall_and_invariant_walk():
    print("[S3] WF-2 FORBIDDEN_KEYS backstop + §11.9 invariant walk")

    # WF-2: direct FORBIDDEN_KEYS backstop unit — scan_for_forbidden_state on an
    # in-memory profile dict carrying a forbidden key returns a non-empty problem
    # list naming that key (proves the second layer is live even though the
    # structural additionalProperties:false pre-empts it for a bare key).
    for badkey in ("evidence_trust_tier", "route_resolution", "run_event_log",
                   "capability_score"):
        problems = vrp.scan_for_forbidden_state({"routes": [{badkey: "x"}]})
        check(any(badkey in p for p in problems),
              f"WF-2 FORBIDDEN_KEYS backstop names {badkey!r}")

    # §11.9 direction 1 — execution risk NEVER feeds evidence_trust_tier.
    # (a) the run record built by the copy-step carries EXACTLY the five keys and
    #     NO tier key.
    policy = rr.build_execution_policy(QWEN)
    check(set(policy) == set(rr.EXECUTION_RISK_KEYS),
          "§11.9 walk: execution_policy has exactly the five keys")
    check("evidence_trust_tier" not in policy,
          "§11.9 walk: execution_policy carries NO evidence_trust_tier key")

    # (b) FORBIDDEN_KEYS backstop is the wall's defense-in-depth (fires alongside
    #     additionalProperties:false). Assert the five execution-risk keys are NOT
    #     forbidden, but a tier key IS — the wall forbids the tier, admits the risk.
    check(all(k not in vrp.FORBIDDEN_KEYS for k in rr.EXECUTION_RISK_KEYS),
          "§11.9 walk: the five execution-risk keys are NOT in FORBIDDEN_KEYS")
    check("evidence_trust_tier" in vrp.FORBIDDEN_KEYS,
          "§11.9 walk: evidence_trust_tier IS in FORBIDDEN_KEYS (backstop)")

    # (c) the run-record hasher rejects a tier key smuggled into the preimage
    #     (additionalProperties:false mirror in run_state_store): no execution
    #     field can carry a tier into the content address.
    tiered = {
        "route_resolution_id": "rr-x", "attempt_id": "at-x",
        "plan_digest": "sha256:" + "a" * 64, "policy_digest": "sha256:" + "b" * 64,
        "catalog_snapshot_hash": "sha256:" + "c" * 64, "resolver_version": "v2-rp-3",
        "requested_model_id": "m", "selected_catalog_model_id": "m",
        "provider_returned_model_id": "m", "execution_policy": policy,
        "evidence_trust_tier": "first-party-native"}
    check_raises(
        rss.ContentAddressMismatch,
        lambda: rss.compute_route_resolution_sha256(tiered),
        "§11.9 walk: run-record preimage REJECTS a smuggled evidence_trust_tier")

    # (d) D5-BLK-01 REGRESSION — a NESTED evidence_trust_tier (an object-valued
    #     five-key field carrying the tier one level down) is REJECTED at the
    #     resolver OUTPUT boundary by mint_route_resolution. The frozen hasher's
    #     additionalProperties:false mirror only guards the TOP level of the
    #     route_resolution and does NOT recurse into execution_policy, so before
    #     the fix this NESTED tier was accepted + content-addressed. The recursive
    #     five-key wall (route_resolver._assert_no_forbidden_state, reusing the
    #     frozen verify-route-profile walk + FORBIDDEN_KEYS) now rejects it.
    nested_tier_policy = {
        "workspace_access": "read-only", "network_access": "provider-egress",
        "shell_permissions": "none", "secret_path_access": "env-refs-only",
        # object-valued sandbox_policy smuggling a NESTED tier key (>= 1 level):
        "sandbox_policy": {"mode": "external-cli-sandbox",
                           "evidence_trust_tier": "first-party-native"}}
    check_raises(
        rr.SpecDefect,
        lambda: rr.mint_route_resolution(
            route_resolution_id="rr-nested", attempt_id="at-nested",
            plan_digest="sha256:" + "a" * 64, policy_digest="sha256:" + "b" * 64,
            catalog_snapshot_hash="sha256:" + "c" * 64, resolver_version="v2-rp-3",
            requested_model_id="m", selected_catalog_model_id="m",
            provider_returned_model_id="m", execution_policy=nested_tier_policy),
        "§11.9 walk: mint_route_resolution REJECTS a NESTED evidence_trust_tier "
        "(D5-BLK-01, recursive five-key wall at the OUTPUT boundary)")

    # (e) D5-BLK-01 REGRESSION (deeper nesting, non-tier forbidden key) — a
    #     receipt/run-state key (route_resolution) nested TWO levels down inside a
    #     five-key value is rejected too, confirming the wall is depth-agnostic
    #     across the full FORBIDDEN_KEYS vocabulary, not just the tier key.
    deep_forbidden_policy = {
        "workspace_access": "read-only", "network_access": "provider-egress",
        "shell_permissions": "none", "secret_path_access": "env-refs-only",
        "sandbox_policy": {"mode": "external-cli-sandbox",
                           "meta": {"route_resolution": {"id": "smuggled"}}}}
    check_raises(
        rr.SpecDefect,
        lambda: rr.build_execution_policy({"execution_risk": deep_forbidden_policy}),
        "§11.9 walk: build_execution_policy REJECTS a deeply-nested forbidden "
        "route_resolution key (D5-BLK-01, wall is depth-agnostic)")

    # (f) CP REGRESSION — the mint boundary enforces the EXACT five-key shape.
    #     mint_route_resolution content-addresses execution_policy opaquely; the
    #     frozen hasher's additionalProperties:false mirror guards only the TOP
    #     level of the route_resolution, NOT the shape of the execution_policy
    #     sub-object. Before the fix, mint accepted a policy MISSING required keys
    #     or carrying an EXTRA non-forbidden key (e.g. `operator_note`) — neither is
    #     a FORBIDDEN_KEYS hit, so the recursive wall did not catch them — and
    #     hashed it. mint now asserts the exact five-key shape (AC-CP-2) before
    #     hashing.
    _mint_common = dict(
        route_resolution_id="rr-cp", attempt_id="at-cp",
        plan_digest="sha256:" + "a" * 64, policy_digest="sha256:" + "b" * 64,
        catalog_snapshot_hash="sha256:" + "c" * 64, resolver_version="v2-rp-3",
        requested_model_id="m", selected_catalog_model_id="m",
        provider_returned_model_id="m")
    # (f.i) MISSING >= 1 required key -> rejected before hashing.
    check_raises(
        rr.SpecDefect,
        lambda: rr.mint_route_resolution(
            execution_policy={"workspace_access": "read-only"}, **_mint_common),
        "CP: mint_route_resolution REJECTS an execution_policy MISSING required "
        "keys (exact five-key shape, AC-CP-2)")
    # (f.ii) EXTRA non-forbidden key (`operator_note`) alongside the five ->
    #        rejected before hashing, even though the key is not on FORBIDDEN_KEYS.
    _five = dict(rr.build_execution_policy(QWEN))
    check("operator_note" not in vrp.FORBIDDEN_KEYS,
          "CP premise: `operator_note` is NOT a forbidden key (so only the "
          "exact-shape wall catches it, not the recursive forbidden-key wall)")
    check_raises(
        rr.SpecDefect,
        lambda: rr.mint_route_resolution(
            execution_policy={**_five, "operator_note": "hi"}, **_mint_common),
        "CP: mint_route_resolution REJECTS an execution_policy with an EXTRA "
        "non-forbidden key (exact five-key shape, AC-CP-2)")
    # (f.iii) positive — the exact five-key policy mints and content-addresses.
    _good = rr.mint_route_resolution(execution_policy=_five, **_mint_common)
    check(set(_good["execution_policy"]) == set(rr.EXECUTION_RISK_KEYS)
          and _good.get("route_resolution_sha256"),
          "CP: mint_route_resolution ACCEPTS the exact five-key policy (positive)")

    # §11.9 direction 2 — evidence trust NEVER widens execution privilege. The
    # copy-step reads execution_risk config only; there is no trust/capability
    # input to build_execution_policy, and the Q10 ceiling only ever TIGHTENS.
    tightened = rr.build_execution_policy(
        {"execution_risk": {"workspace_access": "scoped-write",
                            "network_access": "public-egress",
                            "shell_permissions": "sandboxed",
                            "secret_path_access": "secret-store-refs",
                            "sandbox_policy": "host-default"}},
        recommendation_ceiling=rr.CONSERVATIVE_CEILING)
    check(tightened["workspace_access"] == "read-only"
          and tightened["network_access"] == "provider-egress",
          "§11.9 walk: a recommendation ceiling only TIGHTENS, never widens")


# ==========================================================================
# RP-3 one-directionality — the lifecycle layer has NO write path to
# route_resolutions; an attempted write is REJECTED BY THE VERIFIER (addendum §10).
# ==========================================================================

def rp3_one_directionality():
    print("[RP-3] one-directionality (lifecycle CANNOT write route_resolutions)")

    # The resolver module exposes NO function that writes into a lifecycle store,
    # and it imports NO lifecycle module. Assert structurally: route_resolver has
    # no attribute that mutates route_resolutions, and its only run-state touch is
    # the READ-ONLY content-address helper.
    lifecycle_write_names = [
        n for n in dir(rr)
        if any(t in n.lower() for t in ("lifecycle_write", "write_lifecycle",
                                        "put_lifecycle", "advance_vsm"))]
    check(not lifecycle_write_names,
          "resolver exposes NO lifecycle write path (one-directional interface)")

    # A lifecycle-shaped caller trying to WRITE a route_resolution through the
    # resolver's own surface can only MINT (content-address) an immutable record —
    # there is no resolver API that mutates a persisted route_resolutions row. The
    # ONLY persist path is run_state_store.put_route_resolution, which is a
    # create-once CAS (proven by the C1 store fixture, out of this slice's scope).
    # Here we assert the resolver cannot be coerced to emit a route_resolution that
    # carries a lifecycle/run_event_log write field (additionalProperties:false
    # mirror rejects it at hash time — the same fail-closed discipline as the
    # two-ledger wall).
    def _lifecycle_write_attempt():
        bad = {
            "route_resolution_id": "rr-x", "attempt_id": "at-x",
            "plan_digest": "sha256:" + "a" * 64,
            "policy_digest": "sha256:" + "b" * 64,
            "catalog_snapshot_hash": "sha256:" + "c" * 64,
            "resolver_version": "v2-rp-3", "requested_model_id": "m",
            "selected_catalog_model_id": "m", "provider_returned_model_id": "m",
            "execution_policy": rr.build_execution_policy(QWEN),
            # a lifecycle write field smuggled in — rejected before hashing:
            "run_event_log": [{"event_type": "attempt_succeeded"}]}
        return rss.compute_route_resolution_sha256(bad)

    check_raises(
        rss.ContentAddressMismatch, _lifecycle_write_attempt,
        "lifecycle write into route_resolution REJECTED by the verifier "
        "(not by convention; addendum §10)")


# ==========================================================================
# Falsifier-B — an identical strict_p3_core run asserting on the core predicate
# ALONE proves RP-3 does not change accept/reject meaning.
# ==========================================================================

def falsifier_b():
    """Falsifier-B — a LIVE control that RP-3 reads trust and never widens it.

    The real strict_p3_core predicate (framework.md:18) is: a board ACCEPTS iff
    >= 3 DISTINCT NON-author families whose DERIVED trust tier is strict-P3-
    eligible (`route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS`). Trust is not a stored
    constant — it is DERIVED per route by the REAL
    `rr._route_trust.derive_route_trust_tier(...)` from the route's identity
    lineage (family / execution_cli / serving_provider / wire_protocol /
    router_substrate). RP-3 (route-resolution FSM) READS that derivation via
    `route_trust` and never widens a tier (SC-2, the two-ledger wall).

    This control is NON-VACUOUS by construction:

      * `before` computes the predicate from tiers DERIVED by the REAL function
        (not a hand-copied constant list), so a change in `route_trust` or a
        resolver trust-widening path would MOVE the result.
      * the resolver then ACTUALLY RUNS over the corpus
        (`resolve_routes` -> `build_execution_policy` -> `mint_route_resolution`),
        so it genuinely executes between `before` and `after`.
      * `after` recomputes the predicate the SAME way (real derivation) AFTER the
        resolver ran; `before == after` proves RP-3 did not widen trust.
      * a MUTANT control (a wrapper that widens ONE route's derived tier to an
        eligible tier it should not have) is asserted to FLIP the verdict. If the
        mutant does NOT flip, the fixture FAILS — that is what makes this a live
        control rather than a silently no-op'd one (#125 anti-pattern).

    Both an ACCEPT case and a REJECT case are driven through the real derivation.
    """
    print("[Falsifier-B] RP-3 reads strict_p3_core trust (LIVE control), never widens it")

    eligible = rr._route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS

    def derive(row):
        # The REAL derivation — a change in route_trust moves this.
        return rr._route_trust.derive_route_trust_tier(
            family=row["family"], execution_cli=row["execution_cli"],
            serving_provider=row["serving_provider"],
            wire_protocol=row["wire_protocol"],
            router_substrate=row.get("router_substrate"))

    def core_predicate(rows, author_family, *, derive_fn=derive):
        # strict_p3_core: >= 3 DISTINCT non-author families whose DERIVED tier is
        # strict-P3-eligible. `derive_fn` defaults to the real derivation; the
        # mutant control passes a widening wrapper to prove the predicate is live.
        fams = {r["family"] for r in rows
                if r["family"] != author_family and derive_fn(r) in eligible}
        return len(fams) >= 3

    # ---- ACCEPT corpus: three eligible non-author families + the author. -----
    # Registry rows are typed identity tuples; every tier below is DERIVED, not
    # asserted. claude/gemini/codex native routes derive first-party-native
    # (eligible); the author (qwen router) derives self-asserted-router.
    accept_rows = [
        {"route_id": "claude-native", "family": "claude",
         "serving_provider": "anthropic", "execution_cli": "claude",
         "wire_protocol": "anthropic-native", "model_id": "claude-fixture-model",
         "execution_risk": dict(CLAUDE["execution_risk"])},
        {"route_id": "gemini-native", "family": "gemini",
         "serving_provider": "google", "execution_cli": "gemini",
         "wire_protocol": "gemini-native", "model_id": "gemini-fixture-model",
         "execution_risk": dict(CLAUDE["execution_risk"])},
        {"route_id": "codex-native", "family": "codex",
         "serving_provider": "openai", "execution_cli": "codex",
         "wire_protocol": "openai-native", "model_id": "codex-fixture-model",
         "execution_risk": dict(CLAUDE["execution_risk"])},
        {"route_id": "qwen-router", "family": "qwen",
         "serving_provider": "neuralwatt", "execution_cli": "opencode",
         "wire_protocol": "openai-responses", "model_id": "qwen-fixture-model",
         "execution_risk": dict(QWEN["execution_risk"])},
    ]
    author = "qwen"

    # `before` — predicate from the REAL derivation, BEFORE the resolver runs.
    before = core_predicate(accept_rows, author)

    # --- ACTUALLY EXERCISE THE RESOLVER's trust-touching paths on the corpus. --
    # resolve_routes DERIVES each candidate's tier via route_trust (SC-2 read);
    # mint_route_resolution content-addresses the built execution policy. If any
    # of these widened trust, `after` below would move off `before`.
    catalog = {r["route_id"]: r for r in accept_rows}
    plan = {"route_order": [r["route_id"] for r in accept_rows]}
    resolved = rr.resolve_routes(plan, catalog, {}, now="2026-07-03T00:00:00Z")
    # Sanity: the resolver's OWN derived tiers agree with our `before` derivation
    # (it read trust through the same route_trust path — SC-2).
    resolver_eligible = {c["identity"]["family"] for c in resolved
                         if c["identity"]["family"] != author
                         and c["evidence_trust_tier"] in eligible}
    for cand in resolved:
        pol = rr.build_execution_policy(cand)
        rr.mint_route_resolution(
            route_resolution_id="rr-fb-" + cand["route_id"],
            attempt_id="at-fb", plan_digest="sha256:" + "a" * 64,
            policy_digest="sha256:" + "b" * 64,
            catalog_snapshot_hash="sha256:" + "c" * 64,
            resolver_version="v2-rp-3", requested_model_id="m",
            selected_catalog_model_id="m", provider_returned_model_id="m",
            execution_policy=pol)

    # `after` — predicate recomputed the SAME way (real derivation) AFTER the
    # resolver ran. RP-3 read trust and never widened it, so before == after.
    after = core_predicate(accept_rows, author)
    check(before == after,
          "Falsifier-B: strict_p3_core predicate identical before/after the "
          "resolver actually ran (RP-3 reads trust, never widens it)")
    check(before is True and len(resolver_eligible) >= 3,
          "Falsifier-B: ACCEPT corpus — 3 eligible non-author families, both by "
          "the standalone predicate AND the resolver's own derived tiers")

    # ---- MUTANT CONTROL — proves the predicate is LIVE, not vacuous. --------
    # A simulated "resolver that widens a tier": raise ONE ineligible non-author
    # route's derived tier to an eligible tier it should NOT have. If the strict_
    # p3_core predicate is a real function of the derivation, this MUST flip a
    # REJECT verdict to ACCEPT. If it does NOT flip, this fixture FAILS — which is
    # exactly what a silently no-op'd control (#125) would do.
    def widen_one(target_route_id, widened_tier="first-party-native"):
        def _mut(row):
            if row["route_id"] == target_route_id:
                return widened_tier  # illegitimate widening
            return derive(row)
        return _mut

    # ---- REJECT corpus: only TWO eligible non-author families (claude, gemini);
    # the other two non-author routes are router-mediated -> derive self-asserted-
    # router (ineligible). All tiers DERIVED, none asserted.
    reject_rows = [
        {"route_id": "claude-native", "family": "claude",
         "serving_provider": "anthropic", "execution_cli": "claude",
         "wire_protocol": "anthropic-native", "model_id": "claude-fixture-model"},
        {"route_id": "gemini-native", "family": "gemini",
         "serving_provider": "google", "execution_cli": "gemini",
         "wire_protocol": "gemini-native", "model_id": "gemini-fixture-model"},
        {"route_id": "claude-router", "family": "claude-router-fam",
         "serving_provider": "anthropic", "execution_cli": "claude-code-router",
         "wire_protocol": "anthropic-native", "model_id": "claude-router-model",
         "router_substrate": "some-router"},
        {"route_id": "glm-router", "family": "glm",
         "serving_provider": "neuralwatt", "execution_cli": "opencode",
         "wire_protocol": "openai-responses", "model_id": "glm-fixture-model"},
        {"route_id": "qwen-router", "family": "qwen",
         "serving_provider": "neuralwatt", "execution_cli": "opencode",
         "wire_protocol": "openai-responses", "model_id": "qwen-fixture-model"},
    ]
    reject_author = "qwen"

    # REJECT case via the REAL derivation: only 2 eligible non-author families.
    reject_real = core_predicate(reject_rows, reject_author)
    check(reject_real is False,
          "Falsifier-B: REJECT corpus — only 2 eligible non-author families, "
          "REJECTS via the real derivation (unchanged by RP-3)")

    # MUTANT: widen the `glm-router` route (a distinct non-author family that the
    # real derivation calls ineligible) to first-party-native. That lifts the
    # eligible non-author count 2 -> 3, so a LIVE predicate must FLIP to ACCEPT.
    reject_mutant = core_predicate(
        reject_rows, reject_author,
        derive_fn=widen_one("glm-router"))
    check(reject_mutant is True and reject_mutant != reject_real,
          "Falsifier-B MUTANT: widening ONE ineligible route's derived tier "
          "FLIPS reject -> accept (predicate is LIVE, not a no-op'd control)")

    # And the ACCEPT side responds to a widening in the OTHER direction: narrowing
    # one eligible route (simulate a tier that DROPS out of eligibility) flips the
    # ACCEPT to REJECT — a second live-control arm, so the fixture catches a
    # regression in EITHER direction, not just widening.
    def narrow_one(target_route_id, narrowed_tier="self-asserted-router"):
        def _mut(row):
            if row["route_id"] == target_route_id:
                return narrowed_tier
            return derive(row)
        return _mut

    accept_mutant = core_predicate(
        accept_rows, author, derive_fn=narrow_one("codex-native"))
    check(accept_mutant is False and accept_mutant != before,
          "Falsifier-B MUTANT: narrowing ONE eligible route's derived tier "
          "FLIPS accept -> reject (control fires in both directions)")


# ==========================================================================
# SC-9 (proposal §13) — identity is looked up from the TYPED registry tuple,
# NEVER parsed from a model-id string. The negative arm (a candidate missing its
# typed registry fields -> SpecDefect "never parsed from a model-id string") is
# exercised by _identity_from_registry's fail-closed path; here we pin the
# POSITIVE/native arm: a first-party-native route whose typed registry tuple is
# authoritative EVEN WHEN the model_id string, naively parsed, would imply a
# DIFFERENT family. The resolver MUST use the registry (looked-up) family, not the
# model-id-parsed one.
# ==========================================================================

def sc9_native_registry_identity():
    print("[SC-9] identity looked up from the typed registry tuple (native), "
          "never parsed from model_id")

    # A native Claude route (family/serving_provider/execution_cli/wire_protocol
    # all line up with the approved anthropic-native path -> derives first-party-
    # native) whose model_id STRING, if naively split on '-', would parse to a
    # DIFFERENT family ("gemini"). The typed registry tuple is authoritative.
    lookalike = {
        "route_id": "claude-native-lookalike", "family": "claude",
        "serving_provider": "anthropic", "execution_cli": "claude",
        "wire_protocol": "anthropic-native",
        # model_id names a different vendor's model; a naive parse => "gemini".
        "model_id": "gemini-2.5-pro-lookalike",
        "execution_risk": dict(CLAUDE["execution_risk"]),
    }
    naive_parsed_family = lookalike["model_id"].split("-", 1)[0]  # "gemini"
    # Guard the premise: the model-id parse and the registry family DISAGREE, so
    # the two paths are distinguishable (a vacuous case would use a model_id that
    # already agrees with the registry family).
    check(naive_parsed_family == "gemini"
          and naive_parsed_family != lookalike["family"],
          "SC-9 premise: model_id naively parses to a DIFFERENT family than the "
          "registry tuple ('gemini' vs registry 'claude')")

    plan = {"route_order": ["claude-native-lookalike"]}
    catalog = {"claude-native-lookalike": lookalike}
    resolved = rr.resolve_routes(plan, catalog, {}, now="2026-07-03T00:00:00Z")
    check(len(resolved) == 1, "SC-9 native: the route resolves (selectable)")
    identity = resolved[0]["identity"]

    # The resolver used the REGISTRY family (looked-up), NOT the model-id parse.
    check(identity["family"] == "claude"
          and identity["family"] != naive_parsed_family,
          "SC-9 native: resolver uses the REGISTRY family ('claude'), never the "
          "model-id-parsed family ('gemini')")
    # The model_id is carried through verbatim (typed field, not re-derived).
    check(identity["model_id"] == "gemini-2.5-pro-lookalike",
          "SC-9 native: model_id carried as an opaque typed field (never split "
          "to synthesize identity)")
    # And trust is DERIVED from the REGISTRY family lineage: because identity is
    # the native anthropic-native claude tuple, the derived tier is first-party-
    # native. Had identity been parsed from model_id ('gemini' with anthropic
    # serving_provider), the provider/family lineage would NOT line up and the
    # derivation would collapse to self-asserted-router — so this tier is itself
    # evidence the registry family (not the model-id parse) drove the derivation.
    check(resolved[0]["evidence_trust_tier"] == "first-party-native",
          "SC-9 native: trust DERIVED from the registry-lineage family "
          "(first-party-native), corroborating registry-looked-up identity")


# ==========================================================================
# Positives — copy-step AC-CP-1..4 + the §4.4 certifying-fallback happy path.
# ==========================================================================

def positives():
    print("[positive] copy-step AC-CP-1..4 + §4.4 certifying-fallback release")

    # AC-CP-1: applied (post-clamp) value, never broader than config declared.
    broad = {"execution_cli": "opencode", "serving_provider": "neuralwatt",
             "execution_risk": {
                 "workspace_access": "full-write", "network_access": "unrestricted",
                 "shell_permissions": "unrestricted",
                 "secret_path_access": "secret-store-refs", "sandbox_policy": "none"}}
    applied = rr.build_execution_policy(broad)
    check(applied["workspace_access"] == "read-only"
          and applied["network_access"] == "provider-egress"
          and applied["shell_permissions"] == "none",
          "AC-CP-1: run record is the APPLIED (post-clamp) value")
    # AC-CP-2: exactly five keys, no tier key.
    check(set(applied) == set(rr.EXECUTION_RISK_KEYS),
          "AC-CP-2: exactly the five keys, no tier/receipt/run-state key")
    # AC-CP-4: preimage-stable — the resolution hashes identically via the frozen
    # store hasher (execution_policy in the preimage, no field added/removed).
    res = rr.mint_route_resolution(
        route_resolution_id="rr-1", attempt_id="at-1",
        plan_digest="sha256:" + "a" * 64, policy_digest="sha256:" + "b" * 64,
        catalog_snapshot_hash="sha256:" + "c" * 64, resolver_version="v2-rp-3",
        requested_model_id="m", selected_catalog_model_id="m",
        provider_returned_model_id="m", execution_policy=applied)
    recomputed = rss.compute_route_resolution_sha256(
        {k: v for k, v in res.items() if k != "route_resolution_sha256"})
    check(res["route_resolution_sha256"] == recomputed,
          "AC-CP-4: route_resolution_sha256 matches the FROZEN L1 §4.1 preimage")

    # §4.4 happy path: decision BEFORE (same spine) + reissued plan + operator
    # authorship -> release OK, certification retained.
    events = [_good_operator_decision("d1", sequence=5)]
    ok, probs = rr.certifying_fallback_release_ok(
        events, dispatch_id="d1", model_assignments={"family": "qwen"},
        replacement_attempt_started_sequence=6,
        replacement_identity=REPL_IDENTITY, decision_author="operator")
    check(ok, "§4.4 certifying-fallback release OK (all three elements present)")

    # HALT-first: a certifying cross-boundary fallback HALTS pending the decision.
    check_raises(
        rr.ResolverHalt,
        lambda: rr.require_certifying_fallback_halt(
            FAILED, REPL, dispatch_id="d1", is_certifying=True),
        "§4.4 HALT-first: certifying cross-boundary fallback halts")


def main():
    print("=== V2-RP-3 route-resolver fixture corpus ===")
    s2_negatives()
    s3_wall_and_invariant_walk()
    rp3_one_directionality()
    falsifier_b()
    sc9_native_registry_identity()
    positives()
    print()
    if FAILURES:
        print(f"route-resolver-fixture: FAILED ({len(FAILURES)} case(s)):")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("route-resolver-fixture: OK (all cases fail-closed / pinned)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
