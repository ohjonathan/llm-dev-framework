---
phase: D.2
role: peer
family: glm
deliverable_id: eh-1-route-trust-pins
status: completed
---

# EH-1 Peer Review - D.2 Fixture Code

## Findings

**Pin accuracy (current-behavior mapping).** All 38 assertions in `examples/route-trust-derivation-fixture.py` were traced line-for-line against `scripts/_lib/route_trust.py`:

- Closed enum + strict-P3 eligible set (fixture:34-59) match `route_trust.py:19-25` exactly, including the explicit "self-asserted-router / legacy-unattested never eligible" negatives.
- Token normalization (fixture:62-67) traces to `route_metadata_token` (route_trust.py:79-87): blank→"", whitespace→"", valid lowercase pass-through, uppercase→None, non-string→None, leading-digit→None. All correct.
- The three first-party-native lineages (fixture:70-98) map to `derive_route_trust_tier` branches at route_trust.py:118-123 (anthropic/claude+claude, google/gemini+{agy,gemini}, openai/{codex,gpt}+codex), including empty wire-protocol acceptance via the `""` native member.
- Fail-closed derive cases (fixture:100-137) cover router_substrate, serving mismatch, non-native wire, CLI mismatch, uppercase serving token, GLM-via-neuralwatt/opencode, and unknown provider class. Each lands in "self-asserted-router" per route_trust.py:111-117,124.

Assertions pin current behavior, not future-desired semantics — consistent with the fixture docstring (dated 2026-07-01).

**Negative / overstated-stored-tier coverage.** The validator pins (fixture:139-221) are comprehensive:
- Legacy/unattested + missing-required-tier + bad-enum cases.
- Overstated `first-party-native` over a GLM router route (fixture:162-173): asserts both the "overstates verifier-derived" problem string AND `effective_tier == "self-asserted-router"` AND `not in STRICT_P3_ELIGIBLE_TRUST_TIERS`. This is a tight, fail-closed triple-conjunction — the weak pin flagged in the codex D.2 r1 has been resolved (per D.4-fix-summary) and no longer permits `effective_tier == "first-party-native"` slip-through.
- Attested-third-party without a claim downgrades to self-asserted-router and carries `ATTESTED_THIRD_PARTY_S1_PROBLEM`.
- Attested-third-party with an unknown profile id downgrades to self-asserted-router and surfaces the unknown-profile problem.
- Honest first-party-native and honest self-asserted-router rows validate clean.

**Attestation handoff coverage.** Meaningful: fixture:224-231 pins the S6a dynamic-load handoff (`_ra.validate_attestation_record` and `_pe.norm_equivalence_class` callable), and the attested-third-party validator cases exercise the actual `_ra.validate_attestation_record` call path end-to-end (no-claim + unknown-profile), not just symbol existence.

**Registration.** `scripts/verify-all.sh:1521-1528` registers the fixture with the EH-1 comment header, invokes `python3 "$bundle/examples/route-trust-derivation-fixture.py"`, and appends the failure label on nonzero exit. Present and correct.

**Module-level trust concern.** No STOP/escalate. The `_load_provider_equivalence` / `_load_route_attestation` loaders (route_trust.py:37-72) are fail-closed (`sys.exit` on missing sibling file, refuse to import from elsewhere). The fixture's `sys.path` insertion follows the standard example-fixture pattern.

**Independent run.** Executed `python3 examples/route-trust-derivation-fixture.py` → 38 PASS, exit 0. Consistent with the orchestrator's "EH-1 fixture was run before dispatch and passed."

## Verdict

Approve
