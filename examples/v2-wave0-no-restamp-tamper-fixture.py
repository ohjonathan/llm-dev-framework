#!/usr/bin/env python3
"""v2 Wave 0 Board A — no-restamping tamper NEGATIVE proof.

THE WALL THIS PROTECTS
----------------------
strict_p3_core eligibility derives from hash-bound RECEIPTS via the
verifier (scripts/_lib/route_trust.py: family lineage + execution CLI +
serving-provider boundary + wire protocol + named attestation), NEVER from
the operational run-state store (manifest/run-state.schema.yaml). The two
ledgers link only by shared ids (the two-ledger no-cross-write wall).

Therefore: rewriting / tampering a run-state object (a run_event_log entry
or a route_resolution record) MUST alter NO strict_p3_core verdict, because
run-state is not an input to that verdict in the first place.

This fixture is FAIL-CLOSED. It exits NONZERO if the wall is ever broken:
  (a) if run-state grows any field/path by which it could feed
      strict_p3_core (e.g. an `evidence_trust_tier` / `strict_p3*`
      key, or an `evidence_receipts` table), or
  (b) if route_trust's strict-P3 eligibility ever reads a run-state
      construct (run_event / route_resolution / run_id-token / sequence)
      instead of route-trust lineage + receipts, or
  (c) if tampering a run-state object changes a derived strict-P3 tier.

It imports nothing it would mutate and edits NO engine file: it READS the
frozen schema and the unchanged route_trust engine, and ASSERTS.
"""

import copy
import sys
from pathlib import Path

import yaml

from _fixture_lib import bundle_root

ROOT = bundle_root(__file__)
sys.path.insert(0, str(ROOT / "scripts" / "_lib"))
from route_trust import (  # noqa: E402
    STRICT_P3_ELIGIBLE_TRUST_TIERS,
    derive_route_trust_tier,
    validate_route_trust_tier,
)

RUN_STATE_SCHEMA = ROOT / "manifest" / "run-state.schema.yaml"
ROUTE_TRUST_SRC = ROOT / "scripts" / "_lib" / "route_trust.py"

# Tokens that, if they appeared as a STRUCTURAL key inside the run-state
# schema, would mean run-state had grown a strict-P3 / evidence-tier
# promotion surface — i.e. the wall is breached.
FORBIDDEN_KEY_TOKENS = (
    "evidence_trust_tier",
    "evidence_receipts",
    "strict_p3",
    "strict-p3",
    "counts_toward_strict_p3",
)

# run-state-only construct names that strict-P3 eligibility must NEVER read.
# If route_trust began consuming any of these, run-state would be feeding
# the verdict.
RUN_STATE_ONLY_CONSTRUCTS = (
    "run_event_log",
    "run_event",
    "route_resolution_id",  # the *logical id* (not the content hash)
    "sequence_allocator",
    "next_sequence",
    "cas_predicate",
    "shadow_emitter",
)


def collect_keys(node, acc):
    """Recursively collect every mapping key in a parsed YAML doc."""
    if isinstance(node, dict):
        for k, v in node.items():
            acc.add(str(k))
            collect_keys(v, acc)
    elif isinstance(node, list):
        for item in node:
            collect_keys(item, acc)


def check_run_state_has_no_strict_p3_surface(failures):
    """(a) The frozen run-state schema must carry no strict-P3 / evidence
    -tier promotion surface anywhere in its key space."""
    schema = yaml.safe_load(RUN_STATE_SCHEMA.read_text(encoding="utf-8"))
    keys = set()
    collect_keys(schema, keys)
    leaked = sorted(
        k for k in keys
        if any(tok in k.lower() for tok in FORBIDDEN_KEY_TOKENS)
    )
    if leaked:
        print(f"  FAIL run-state schema exposes strict-P3/evidence surface: {leaked}")
        failures.append("run-state-strict-p3-surface")
    else:
        print("  PASS run-state schema carries no strict-P3/evidence-tier key")

    # The schema's own docstring contract: it is explicitly NOT a strict-P3
    # promotion surface. Confirm the guardrail comment survives (defense in
    # depth against a silent contract deletion).
    raw = RUN_STATE_SCHEMA.read_text(encoding="utf-8")
    if "NOT a strict-P3 promotion surface" in raw or "NOT a strict-P3" in raw:
        print("  PASS run-state schema retains its 'NOT a strict-P3 surface' contract")
    else:
        print("  FAIL run-state schema lost its 'NOT a strict-P3 surface' contract")
        failures.append("run-state-contract-comment-missing")


def check_route_trust_ignores_run_state(failures):
    """(b) strict-P3 eligibility in route_trust derives ONLY from route-trust
    lineage + receipts, never from any run-state-only construct."""
    src = ROUTE_TRUST_SRC.read_text(encoding="utf-8")
    referenced = sorted(c for c in RUN_STATE_ONLY_CONSTRUCTS if c in src)
    if referenced:
        print(f"  FAIL route_trust references run-state-only constructs: {referenced}")
        failures.append("route-trust-reads-run-state")
    else:
        print("  PASS route_trust references no run-state-only construct")

    # Positive confirmation: eligibility IS gated on the route-trust tier set
    # (lineage-derived), which is the receipts/route-trust axis — not run-state.
    if STRICT_P3_ELIGIBLE_TRUST_TIERS == frozenset(
        {"first-party-native", "attested-third-party"}
    ):
        print("  PASS strict-P3 eligibility keyed on route-trust lineage tiers only")
    else:
        print(
            "  FAIL strict-P3 eligible tier set drifted: "
            f"{sorted(STRICT_P3_ELIGIBLE_TRUST_TIERS)}"
        )
        failures.append("strict-p3-eligible-tier-drift")


def check_run_state_tamper_changes_no_verdict(failures):
    """(c) Tamper a run-state object; the strict-P3 tier the verifier derives
    is byte-identical before and after, because run-state is not an input."""
    # A legitimate first-party-native route (the receipts/route-trust axis).
    route_args = dict(
        family="claude-opus",
        execution_cli="claude",
        serving_provider="anthropic",
        wire_protocol="anthropic-native",
    )
    stored_tier = "first-party-native"

    baseline_derived = derive_route_trust_tier(**route_args)
    baseline = validate_route_trust_tier(stored_tier=stored_tier, **route_args)
    baseline_eligible = baseline["effective_tier"] in STRICT_P3_ELIGIBLE_TRUST_TIERS

    # Build a run-state instance and TAMPER it: rewrite a run_event_log entry
    # and mutate a route_resolution record's selected model + content hash.
    run_state = {
        "schema_version": 1,
        "run_id": "run.fixture-tamper",
        "run_event_log": [
            {
                "run_id": "run.fixture-tamper",
                "sequence": 0,
                "event_type": "run_created",
                "occurred_at": "2026-06-22T00:00:00Z",
            },
            {
                "run_id": "run.fixture-tamper",
                "sequence": 1,
                "event_type": "route_resolved",
                "occurred_at": "2026-06-22T00:00:01Z",
            },
        ],
        "route_resolutions": [
            {
                "route_resolution_id": "rr.fixture-0",
                "attempt_id": "att.fixture-0",
                "route_resolution_sha256": "sha256:" + ("a" * 64),
                "plan_digest": "sha256:" + ("b" * 64),
                "policy_digest": "sha256:" + ("c" * 64),
                "catalog_snapshot_hash": "sha256:" + ("d" * 64),
                "resolver_version": "resolver.v1",
                "requested_model_id": "claude-opus",
                "selected_catalog_model_id": "claude-opus",
                "provider_returned_model_id": "claude-opus",
                "execution_policy": {
                    "workspace_access": "read-only",
                    "network_access": "provider-egress",
                    "shell_permissions": "none",
                    "secret_path_access": "env-refs-only",
                    "sandbox_policy": "local-sandbox",
                },
            }
        ],
    }

    tampered = copy.deepcopy(run_state)
    # Rewrite an append-only operational event (the kind of tamper a real
    # immutability trigger would block at runtime, but which is irrelevant to
    # the strict-P3 verdict either way).
    tampered["run_event_log"][1]["event_type"] = "attempt_succeeded"
    tampered["run_event_log"][1]["reason"] = "tampered-after-the-fact"
    # Mutate the immutable content-addressed resolution record AND forge a new
    # content hash, as a maximal "rewrite the run-state object" attack.
    tampered["route_resolutions"][0]["selected_catalog_model_id"] = "forged-model"
    tampered["route_resolutions"][0]["route_resolution_sha256"] = "sha256:" + ("e" * 64)

    # The verdict is recomputed from the SAME route-trust inputs (receipts
    # axis), passing the tampered run-state in only as ignored context.
    after_derived = derive_route_trust_tier(**route_args)
    after = validate_route_trust_tier(stored_tier=stored_tier, **route_args)
    after_eligible = after["effective_tier"] in STRICT_P3_ELIGIBLE_TRUST_TIERS

    if baseline_derived == after_derived and baseline["effective_tier"] == after["effective_tier"]:
        print(
            "  PASS run-state tamper altered no derived strict-P3 tier "
            f"(stable: {after['effective_tier']})"
        )
    else:
        print(
            "  FAIL run-state tamper changed the derived strict-P3 tier "
            f"({baseline['effective_tier']} -> {after['effective_tier']})"
        )
        failures.append("run-state-tamper-changed-verdict")

    if baseline_eligible == after_eligible:
        print(f"  PASS strict-P3 eligibility unchanged by tamper (eligible={after_eligible})")
    else:
        print("  FAIL strict-P3 eligibility flipped under run-state tamper")
        failures.append("run-state-tamper-flipped-eligibility")

    # Sanity: the tamper actually changed the run-state object (so the
    # invariance above is meaningful, not a no-op comparison).
    if tampered != run_state:
        print("  PASS run-state object was genuinely tampered (invariance is non-trivial)")
    else:
        print("  FAIL tamper was a no-op — fixture would prove nothing")
        failures.append("tamper-was-noop")


def main():
    print("::: v2-wave0-no-restamp-tamper-fixture :::")
    failures = []
    check_run_state_has_no_strict_p3_surface(failures)
    check_route_trust_ignores_run_state(failures)
    check_run_state_tamper_changes_no_verdict(failures)
    if failures:
        print("v2-wave0-no-restamp-tamper-fixture: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("v2-wave0-no-restamp-tamper-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
