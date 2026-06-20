---
phase: D.2
role: adversarial
family: claude
deliverable_id: model-routing-contract-gates
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing Contract Gates D.2 Claude Adversarial

## Verdict

Approve

## Findings

I attacked each named failure mode statically and by exercising
`scripts/_lib/route_trust.py` directly plus the fixture harness
(`examples/model-routing-contract-gates-fixture.py`, 27/27 PASS). All
gates hold.

- **Forged `first-party-native` on non-native evidence — BLOCKED.**
  `validate_route_trust_tier` never trusts the stored tier for promotion;
  it recomputes via `derive_route_trust_tier` from family lineage +
  `execution_cli` + `serving_provider` + `wire_protocol`. A stored
  `first-party-native` that exceeds the derived tier clamps `effective`
  to the derived value AND emits a non-advisory "overstates verifier-
  derived route trust" problem. Confirmed against router serving,
  mismatched-wire (`openai-compatible` on a claude route), `zai`/third-
  party serving, and GLM-forging-anthropic — every case clamped to
  `self-asserted-router` and failed. In `verify-family-dispatch.sh:2632`
  only `ATTESTED_THIRD_PARTY_S1_PROBLEM` is `advisory_ok`; the overstate
  problem is always hard, so forgery sinks even advisory-only entries.

- **`serving_provider`/`execution_cli`/`wire_protocol` as cardinality —
  ISOLATED.** Provider/family diversity counting throughout
  `verify-lifecycle.sh` uses only `same_provider(fam, …)` keyed on the
  `family` field (lines 1728, 3621, 3650, 3757). The new route-metadata
  fields appear *only* in `validate_route_trust_tier` call sites and feed
  no counting path. `route-metadata-non-cardinality` fixture confirms.

- **Trust tiers vs strict-P3 — CLOSED.** `STRICT_P3_ELIGIBLE_TRUST_TIERS
  == {first-party-native}`. `attested-third-party`,
  `self-asserted-router`, and `legacy-unattested` all fail the strict
  gate when `explicit_or_route` is set. `attested-third-party` carries a
  dedicated S1 "no attestation mechanism" problem and is strict-gating
  (advisory only off-strict). Verified in both family-dispatch and
  lifecycle paths.

- **GLM aliases — single lineage, never `zai`.**
  `FAMILY_LINEAGE_ALIASES` collapses all eight GLM spellings to `glm`;
  `equivalence_class("glm")` returns its own class `glm` (not in
  `PROVIDER_EQUIVALENCE`). No GLM→zai mapping exists. GLM has no native
  derivation branch, so any GLM route resolves to `self-asserted-router`
  and is never strict-eligible — consistent with the S1 no-GLM-runtime
  non-goal.

- **Model-restriction keying — family/provider-stem only.**
  `merge_model_restrictions` keys on `family` and `family.split("-")[0]`;
  a `serving_provider` policy key matches no dispatch family and fails
  closed as "family keys with no matching dispatch". Fixture
  `serving-provider-restriction-key` confirms.

- **Legacy receipts — display-only, non-gating, no restamp.** Missing
  all three fields yields `effective=legacy-unattested` with
  `explicit_or_route=False`, so the strict route-trust gate is skipped
  entirely and no problem is raised. Legacy strict-capable fixtures stay
  certifiable. Schema marks all four fields optional and adds a
  `dependencies` rule requiring `evidence_trust_tier` when
  `serving_provider`/`wire_protocol` are present.

- **Scope — no runtime leakage.** Diff touches only verifier scripts,
  schemas, docs, prompts, and fixtures. No endpoint config, API keys,
  router/GLM/OpenCode runtime, or new provider support. `neuralwatt`/
  `zai` appear solely as illustrative free-text metadata tokens in schema
  descriptions; they derive `self-asserted-router` and never gate. The
  only `os.environ` use is a fixture test-env flag.

## Residual Risks

- **Derivation anchor is `execution_cli` + family lineage, not an
  attested route.** `serving_provider`/`wire_protocol` are self-reported
  receipt fields with no independent S1 attestation; `first-party-native`
  ultimately rests on `execution_cli` matching the native CLI (which is
  separately allowlist/expected-checked). This is the explicit S1
  boundary ("router/gateway routes remain self-asserted") — acceptable,
  but a forged `execution_cli` that nonetheless passes the existing
  allowlist/expected-cli checks would be the only remaining promotion
  path. Out of scope for S1; flag for the router-attestation slice.
- **Receipt↔dispatch tier disagreement check is one-sided on presence.**
  `verify-lifecycle.sh:2172` flags a mismatch only when *both* tiers are
  non-blank; a receipt tier with a blank dispatch tier is not
  cross-flagged. No promotion results (each side is independently
  clamped), so this is cosmetic, but a future slice may want symmetric
  presence enforcement.
- **Whitespace leniency.** `route_metadata_token` `.strip()`s tokens, so
  `"anthropic "` resolves to `anthropic`. Harmless (cannot forge a
  non-native class), but worth noting the normalization is silent.
- **Gratuitous `$schema` URI flip** (`https`→`http`) in
  `lifecycle-receipt-inventory.schema.yaml`. Both are valid draft-07
  identifiers; no functional impact.
