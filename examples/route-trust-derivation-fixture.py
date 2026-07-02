"""Unit fixture for scripts/_lib/route_trust.py (engineering-health EH-1).

Pins the POSITIVE strict-P3 eligibility derivation — the highest
certification-integrity surface in _lib. Until now only the negative
boundary (run-state isolation) was pinned; a silent regression in
derive_route_trust_tier / validate_route_trust_tier could grant
strict-P3 eligibility to a self-asserted route with nothing firing.

Pins codify CURRENT behavior read from source (2026-07-01); they are
regression pins, not aspirational semantics. Board review with
author-family exclusion ratifies them (docs/trackers/engineering-health.md).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts" / "_lib"))

import route_trust as rt  # noqa: E402

failures = []


def check(label, cond):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


# --- closed enums (any widening is a strict-P3 semantics change) ---
check(
    "EVIDENCE_TRUST_TIERS is the closed four-value enum",
    rt.EVIDENCE_TRUST_TIERS
    == frozenset(
        {
            "first-party-native",
            "attested-third-party",
            "self-asserted-router",
            "legacy-unattested",
        }
    ),
)
check(
    "STRICT_P3_ELIGIBLE_TRUST_TIERS is exactly {first-party-native, attested-third-party}",
    rt.STRICT_P3_ELIGIBLE_TRUST_TIERS
    == frozenset({"first-party-native", "attested-third-party"}),
)
check(
    "self-asserted-router is NEVER strict-P3 eligible",
    "self-asserted-router" not in rt.STRICT_P3_ELIGIBLE_TRUST_TIERS,
)
check(
    "legacy-unattested is NEVER strict-P3 eligible",
    "legacy-unattested" not in rt.STRICT_P3_ELIGIBLE_TRUST_TIERS,
)

# --- route metadata token discipline ---
check("token: blank normalizes to empty string", rt.route_metadata_token(None) == "")
check("token: whitespace-only normalizes to empty", rt.route_metadata_token("  ") == "")
check("token: valid lowercase passes through", rt.route_metadata_token("neuralwatt") == "neuralwatt")
check("token: uppercase is rejected (None)", rt.route_metadata_token("NeuralWatt") is None)
check("token: non-string is rejected (None)", rt.route_metadata_token(7) is None)
check("token: leading digit is rejected", rt.route_metadata_token("1router") is None)

# --- derive_route_trust_tier: the three first-party-native lineages ---
check(
    "anthropic native: claude family + claude CLI derives first-party-native",
    rt.derive_route_trust_tier("claude-opus", "claude", "anthropic", "anthropic-native")
    == "first-party-native",
)
check(
    "google native: gemini family + agy CLI derives first-party-native (agy=google slot)",
    rt.derive_route_trust_tier("gemini-pro", "agy", "google", "gemini-cli")
    == "first-party-native",
)
check(
    "google native: gemini CLI also derives first-party-native",
    rt.derive_route_trust_tier("gemini-pro", "gemini", "google", "google-native")
    == "first-party-native",
)
check(
    "openai native: codex family + codex CLI derives first-party-native",
    rt.derive_route_trust_tier("codex-cli", "codex", "openai", "openai-responses")
    == "first-party-native",
)
check(
    "openai native: gpt family stem also qualifies via codex CLI",
    rt.derive_route_trust_tier("gpt-5", "codex", "openai", "") == "first-party-native",
)
check(
    "empty wire_protocol is native for a native lineage",
    rt.derive_route_trust_tier("claude-opus", "claude", "anthropic", "")
    == "first-party-native",
)

# --- derive_route_trust_tier: fail-closed to self-asserted-router ---
check(
    "router_substrate present forces self-asserted-router",
    rt.derive_route_trust_tier(
        "claude-opus", "claude", "anthropic", "anthropic-native", router_substrate="ccr"
    )
    == "self-asserted-router",
)
check(
    "serving-provider mismatch forces self-asserted-router",
    rt.derive_route_trust_tier("claude-opus", "claude", "neuralwatt", "anthropic-native")
    == "self-asserted-router",
)
check(
    "non-native wire protocol forces self-asserted-router",
    rt.derive_route_trust_tier("claude-opus", "claude", "anthropic", "openai-compatible")
    == "self-asserted-router",
)
check(
    "CLI mismatch forces self-asserted-router (claude family via opencode)",
    rt.derive_route_trust_tier("claude-opus", "opencode", "anthropic", "anthropic-native")
    == "self-asserted-router",
)
check(
    "invalid (uppercase) serving token fails closed to self-asserted-router",
    rt.derive_route_trust_tier("claude-opus", "claude", "Anthropic", "anthropic-native")
    == "self-asserted-router",
)
check(
    "GLM via neuralwatt/opencode derives self-asserted-router (attestation is separate)",
    rt.derive_route_trust_tier("glm", "opencode", "neuralwatt", "openai-compatible")
    == "self-asserted-router",
)
check(
    "unknown provider class never derives first-party-native",
    rt.derive_route_trust_tier("mistral-large", "mistral", "mistral", "")
    == "self-asserted-router",
)

# --- validate_route_trust_tier: legacy + required-tier rules ---
legacy = rt.validate_route_trust_tier("claude-opus", "claude", None, None, None)
check("no metadata + no stored tier -> legacy-unattested", legacy["effective_tier"] == "legacy-unattested")
check("legacy path reports explicit_or_route=False", legacy["explicit_or_route"] is False)
check("legacy path reports no problems", legacy["problems"] == [])

missing_tier = rt.validate_route_trust_tier(
    "claude-opus", "claude", "anthropic", "anthropic-native", None
)
check(
    "route metadata without stored tier is a problem",
    any("evidence_trust_tier is required" in p for p in missing_tier["problems"]),
)

bad_enum = rt.validate_route_trust_tier(
    "claude-opus", "claude", "anthropic", "anthropic-native", "super-trusted"
)
check(
    "stored tier outside the closed enum is a problem",
    any("not in closed enum" in p for p in bad_enum["problems"]),
)

# --- validate_route_trust_tier: stored tier can never promote ---
overstated = rt.validate_route_trust_tier(
    "glm", "opencode", "neuralwatt", "openai-compatible", "first-party-native"
)
check(
    "stored first-party-native over a router route is flagged as overstating",
    any("overstates verifier-derived" in p for p in overstated["problems"]),
)
check(
    "overstated first-party-native does not become effective",
    overstated["effective_tier"] != "first-party-native"
    or overstated["problems"],  # problems present means verifiers reject the row
)

attested_no_claim = rt.validate_route_trust_tier(
    "glm", "opencode", "neuralwatt", "openai-compatible", "attested-third-party"
)
check(
    "attested-third-party WITHOUT an attestation claim downgrades to self-asserted-router",
    attested_no_claim["effective_tier"] == "self-asserted-router",
)
check(
    "the downgrade carries the S1 no-attestation problem string",
    rt.ATTESTED_THIRD_PARTY_S1_PROBLEM in attested_no_claim["problems"],
)

attested_bad_claim = rt.validate_route_trust_tier(
    "glm",
    "opencode",
    "neuralwatt",
    "openai-compatible",
    "attested-third-party",
    route_attestation_profile_id="no-such-profile",
)
check(
    "attested-third-party with an UNKNOWN profile downgrades to self-asserted-router",
    attested_bad_claim["effective_tier"] == "self-asserted-router",
)
check(
    "the unknown-profile problem is surfaced",
    any("unknown profile" in p for p in attested_bad_claim["problems"]),
)

honest_native = rt.validate_route_trust_tier(
    "claude-opus", "claude", "anthropic", "anthropic-native", "first-party-native"
)
check(
    "honest first-party-native row validates clean",
    honest_native["effective_tier"] == "first-party-native"
    and honest_native["problems"] == [],
)

honest_self = rt.validate_route_trust_tier(
    "glm", "opencode", "neuralwatt", "openai-compatible", "self-asserted-router"
)
check(
    "honest self-asserted-router row validates clean and stays ineligible",
    honest_self["effective_tier"] == "self-asserted-router"
    and honest_self["problems"] == []
    and honest_self["effective_tier"] not in rt.STRICT_P3_ELIGIBLE_TRUST_TIERS,
)

# --- the S6a dynamic-load handoff (route_trust -> route_attestation) ---
check(
    "route_trust loads route_attestation from the sibling file (S6a handoff)",
    callable(getattr(rt._ra, "validate_attestation_record", None)),
)
check(
    "route_trust loads provider_equivalence from the sibling file",
    callable(getattr(rt._pe, "norm_equivalence_class", None)),
)

if failures:
    print(f"route-trust-derivation-fixture: FAIL ({len(failures)} assertion(s) failed)")
    sys.exit(1)
print("route-trust-derivation-fixture: PASS")
