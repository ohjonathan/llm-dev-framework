---
phase: B.1
role: peer
family: glm
deliverable_id: eh-1-route-trust-pins
status: completed
---

# EH-1 Peer Review - B.1 Design

## Findings

Against `scripts/_lib/route_trust.py` (source) and `examples/route-trust-derivation-fixture.py` (38 pins), measured to the EH-1 row scope and the six peer checks:

- **Closed enum + eligible set (covered).** Pins 1–4 assert the exact four-value `EVIDENCE_TRUST_TIERS` and the two-value `STRICT_P3_ELIGIBLE_TRUST_TIERS`, plus explicit "never eligible" guards for `self-asserted-router` and `legacy-unattested`. Any widening of either frozenset fires.
- **Token validation + fail-closed unknown (covered).** Pins 5–10 exercise `route_metadata_token`: blank/whitespace → `""`, uppercase → `None`, non-string → `None`, leading-digit → `None`. Pin 28 fail-closes a stored tier (`"super-trusted"`) outside the closed enum. Composite tokens (`-`/`.`/`_`) are implicitly exercised via wire_protocol/serving_provider values in the derivation pins.
- **Native lineage across family/CLI/provider/protocol (covered).** Pins 11–16 pin all three first-party-native derivations: anthropic (claude+claude), google (gemini+agy and gemini+gemini), openai (codex+codex and gpt+codex), including the empty-wire-protocol native case. All four input axes are exercised.
- **Router + mismatch → self-asserted (covered).** Pins 17–23 cover every downgrade path: router_substrate set, serving/provider mismatch, non-native wire protocol, CLI mismatch, uppercase serving token, GLM-needs-attestation, and unknown provider class fallthrough.
- **Stored tier never promotes (covered).** Pins 29–36 pin the overstatement-guard (`first-party-native` over a router route is flagged and does not become effective), attested-without-claim → self-asserted + S1 problem, attested-with-unknown-profile → self-asserted + surfaced, and two honest rows validating clean. Effective tier is verifier-derived; stored value cannot raise it.
- **Attested-third-party handoff (covered).** Pin 37 asserts `_ra.validate_attestation_record` is callable (structural S6a handoff); pin 38 asserts `_pe.norm_equivalence_class` is callable. The unknown-profile pin (33–34) functionally exercises the `_ra` call returning problems.

**Cross-checks:** Pin count (38) matches the kickoff manifest claim. Fixture imports the live module, so pins are tautologically current-behavior pins (regression, not aspirational). No pin mis-states source. No module-level/trust-predicate finding — the pinned semantics (stored-never-promotes, fail-closed-everywhere) are correct.

**Minor (non-blocking) note:** a dedicated positive composite-token pin (`"neu-ral.watt_x"` → passthrough) would make the regex's middle-char class explicit, but the class is already reached indirectly through derivation inputs.

## Verdict

Approve
