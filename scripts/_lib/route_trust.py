"""S1 route-trust derivation helpers.

This module is the single source of truth for optional route metadata:
``serving_provider``, ``wire_protocol``, ``router_substrate``, and
``evidence_trust_tier``.
Stored trust tiers are display metadata only; verifiers derive effective
trust from family lineage, execution CLI, serving provider, wire protocol,
router substrate, and S6a named attestation profiles before deciding
strict-P3 eligibility.
"""

import importlib.util
import re
import sys
from pathlib import Path


ROUTE_METADATA_TOKEN_RE = re.compile(r"^[a-z][a-z0-9._-]*$")
EVIDENCE_TRUST_TIERS = frozenset({
    "first-party-native",
    "attested-third-party",
    "self-asserted-router",
    "legacy-unattested",
})
STRICT_P3_ELIGIBLE_TRUST_TIERS = frozenset({"first-party-native", "attested-third-party"})
S1_NATIVE_WIRE_PROTOCOLS = {
    "anthropic": frozenset({"", "anthropic", "anthropic-native", "claude-cli"}),
    "google": frozenset({"", "google", "google-native", "gemini-native", "gemini-cli", "agy-google"}),
    "openai": frozenset({"", "openai", "openai-native", "codex-native", "codex-cli", "openai-responses"}),
}
ATTESTED_THIRD_PARTY_S1_PROBLEM = (
    "evidence_trust_tier='attested-third-party' has no S1 attestation "
    "mechanism and is not strict-P3 eligible"
)


def _load_provider_equivalence():
    path = Path(__file__).with_name("provider_equivalence.py")
    if not path.is_file():
        sys.exit(
            "route_trust: framework _lib module missing: "
            f"{path} — refusing to import from elsewhere"
        )
    spec = importlib.util.spec_from_file_location(
        "_llmdev_lib_route_trust_provider_equivalence",
        path,
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_pe = _load_provider_equivalence()


def _load_route_attestation():
    path = Path(__file__).with_name("route_attestation.py")
    if not path.is_file():
        sys.exit(
            "route_trust: framework _lib module missing: "
            f"{path} — refusing to import from elsewhere"
        )
    spec = importlib.util.spec_from_file_location(
        "_llmdev_lib_route_trust_route_attestation",
        path,
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_ra = _load_route_attestation()


def route_metadata_blank(value):
    return value is None or (isinstance(value, str) and value.strip() == "")


def route_metadata_token(value):
    if route_metadata_blank(value):
        return ""
    if not isinstance(value, str):
        return None
    token = value.strip()
    if token != token.lower() or not ROUTE_METADATA_TOKEN_RE.match(token):
        return None
    return token


def derive_route_trust_tier(
    family,
    execution_cli,
    serving_provider,
    wire_protocol,
    router_substrate=None,
):
    """Derive effective S1 route trust from verifier-owned fields.

    Stored evidence_trust_tier is never trusted for promotion. A row
    derives first-party-native only when the family lineage, execution CLI,
    serving-provider boundary, optional wire protocol, and no router substrate
    line up with an already-approved native path. Router/gateway routes remain
    self-asserted in S1.
    """
    family_stem = _pe.norm_provider_stem(family)
    provider_class = _pe.norm_equivalence_class(family)
    cli = str(execution_cli or "").strip().lower()
    serving = route_metadata_token(serving_provider)
    wire = route_metadata_token(wire_protocol)
    router = route_metadata_token(router_substrate)
    if serving is None or wire is None or router is None:
        return "self-asserted-router"
    if router:
        return "self-asserted-router"
    native_wires = S1_NATIVE_WIRE_PROTOCOLS.get(provider_class, frozenset({""}))
    if serving != provider_class or wire not in native_wires:
        return "self-asserted-router"
    if provider_class == "anthropic" and family_stem == "claude" and cli == "claude":
        return "first-party-native"
    if provider_class == "google" and family_stem == "gemini" and cli in {"agy", "gemini"}:
        return "first-party-native"
    if provider_class == "openai" and family_stem in {"codex", "gpt"} and cli == "codex":
        return "first-party-native"
    return "self-asserted-router"


def validate_route_trust_tier(
    family,
    execution_cli,
    serving_provider,
    wire_protocol,
    stored_tier,
    router_substrate=None,
    route_attestation_profile_id=None,
    route_attestation_evidence=None,
    record=None,
):
    problems = []
    route_metadata_present = (
        not route_metadata_blank(serving_provider)
        or not route_metadata_blank(wire_protocol)
        or not route_metadata_blank(router_substrate)
    )
    stored_present = not route_metadata_blank(stored_tier)

    serving = route_metadata_token(serving_provider)
    if serving is None:
        problems.append(
            f"serving_provider {serving_provider!r} must be a lowercase metadata token"
        )
    wire = route_metadata_token(wire_protocol)
    if wire is None:
        problems.append(
            f"wire_protocol {wire_protocol!r} must be a lowercase metadata token"
        )
    router = route_metadata_token(router_substrate)
    if router is None:
        problems.append(
            f"router_substrate {router_substrate!r} must be a lowercase metadata token"
        )

    if not route_metadata_present and not stored_present:
        return {
            "effective_tier": "legacy-unattested",
            "explicit_or_route": False,
            "problems": problems,
        }
    if route_metadata_present and not stored_present:
        problems.append(
            "evidence_trust_tier is required whenever serving_provider or "
            "wire_protocol or router_substrate route metadata is present"
        )

    stored = str(stored_tier or "").strip()
    if stored_present and stored not in EVIDENCE_TRUST_TIERS:
        problems.append(
            f"evidence_trust_tier {stored!r} is not in closed enum "
            f"{sorted(EVIDENCE_TRUST_TIERS)!r}"
        )

    derived = derive_route_trust_tier(
        family=family,
        execution_cli=execution_cli,
        serving_provider=serving_provider,
        wire_protocol=wire_protocol,
        router_substrate=router_substrate,
    )
    effective = derived
    if stored == "first-party-native" and derived != "first-party-native":
        problems.append(
            "evidence_trust_tier='first-party-native' overstates verifier-derived "
            f"route trust ({derived})"
        )
    elif stored in {"self-asserted-router", "legacy-unattested"}:
        effective = stored
    elif stored == "attested-third-party":
        effective = stored
        attestation_record = dict(record or {})
        attestation_record.setdefault("family", family)
        attestation_record.setdefault("execution_cli", execution_cli)
        attestation_record.setdefault("serving_provider", serving_provider)
        attestation_record.setdefault("wire_protocol", wire_protocol)
        attestation_record.setdefault("evidence_trust_tier", stored)
        if router_substrate is not None:
            attestation_record.setdefault("router_substrate", router_substrate)
        if route_attestation_profile_id is not None:
            attestation_record.setdefault(
                "route_attestation_profile_id",
                route_attestation_profile_id,
            )
        if route_attestation_evidence is not None:
            attestation_record.setdefault(
                "route_attestation_evidence",
                route_attestation_evidence,
            )
        has_attestation_claim = bool(
            attestation_record.get("route_attestation_profile_id")
            or attestation_record.get("route_attestation_evidence")
        )
        if has_attestation_claim:
            attested_ok, attestation_problems, _profile = _ra.validate_attestation_record(
                attestation_record
            )
        else:
            attested_ok = False
            attestation_problems = []
        if not attested_ok:
            effective = "self-asserted-router"
            problems.append(ATTESTED_THIRD_PARTY_S1_PROBLEM)
            problems.extend(attestation_problems)

    return {
        "effective_tier": effective,
        "explicit_or_route": stored_present or route_metadata_present,
        "problems": problems,
    }
