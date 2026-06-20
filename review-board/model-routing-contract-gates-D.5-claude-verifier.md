---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-contract-gates
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing Contract Gates D.5 Claude Verifier

## Verdict

Approve

## Findings

- **Validation commands sufficient for S1 (static-inspection).** The brief's set
  (`git diff --check`, `verify-frontmatter.sh`, `verify-portability.sh`,
  `verify-family-dispatch.sh --allow-pending`, `verify-lifecycle.sh --help`,
  `model-routing-contract-gates-fixture.py`, `verify-all.sh`) covers this static
  slice: `verify-all.sh` re-runs the executable fixture (line 828-833) and the
  S1 fixture-provenance loop (line 778-825). Adequate for a contract-gate slice
  with no runtime/provider surface.

- **Fixture wired and covers all four axes.**
  `examples/model-routing-contract-gates-fixture.py` is invoked unconditionally
  in `verify-all.sh:828-833`. It exercises **trust** (legacy/native/missing-tier/
  forged-first-party/self-asserted/attested cases), **cardinality** (GLM alias
  collapse via `run_glm_alias_checks`, asserting `glm5.2→glm` and no `glm→zai`
  mapping), **lifecycle** (`run_lifecycle_cases`: strict-capable legacy, self-
  asserted + attested strict rejection, non-strict route metadata non-sinking,
  provider-limited and operator-judged status preservation), and **model-keying**
  (`family-model-restriction` pass + `serving-provider-restriction-key` reject).

- **Tracker rows closed with concrete references.** CSF-4 (line 94), CSF-5
  (95), CSF-7 (97), CMN-2 (99), CMN-3 (100) each cite specific files/fixtures
  (`route_trust.py`, `verify-lifecycle.sh`, `provider_equivalence.py`, the
  schema, the proposal doc, and named fixtures). References resolve.

- **Route-trust logic centralized; both verifiers import it.**
  `scripts/_lib/route_trust.py` is the single source of truth.
  `verify-family-dispatch.sh:226-229` and `verify-lifecycle.sh:313-317` both
  load it by absolute path and call `validate_route_trust_tier` /
  `ATTESTED_THIRD_PARTY_S1_PROBLEM`. No forked copy.

- **attested-third-party advisory/non-strict handled consistently.**
  family-dispatch downgrades only the attested S1 problem to advisory when
  `advisory_only` (`:2632-2635`), gating otherwise; lifecycle skips the same
  problem only when the receipt is not a strict candidate
  (`:1799-1800`, `:2154-2155`). On strict paths both hard-fail with
  `is not strict-P3 eligible` (`:2638-2644`, `:1804-1813`, `:2160-2169`). The
  two paths agree.

- **Schema dependency for `evidence_trust_tier` active.**
  `lifecycle-receipt-inventory.schema.yaml:156-162` declares
  `serving_provider → evidence_trust_tier` and `wire_protocol →
  evidence_trust_tier` dependencies; `route_trust.validate_route_trust_tier`
  enforces the same at runtime (`:122-126`). Schema and code agree.

- **Stored tier cannot promote; strict-P3 stays false unless earned.**
  `validate_route_trust_tier` sets `effective = derived`
  (`route_trust.py:135-141`); a stored `first-party-native` exceeding the
  derived value is flagged and not honored, `self-asserted-router` /
  `legacy-unattested` clamp down, `attested-third-party` is held + flagged.
  `STRICT_P3_ELIGIBLE_TRUST_TIERS = {first-party-native}` only, and derivation
  grants it solely on matched native family/cli/serving/wire tuples. No path
  raises effective trust from stored metadata.

- **Model restrictions keyed by family/provider-stem only.**
  `verify-family-dispatch.sh:752-766` matches top-level `model_restrictions`
  keys against dispatch `family` values (`fam == key or fam.startswith(key+"-")`);
  a `serving_provider` key (e.g. `anthropic` against a `claude` dispatch) has no
  match and fails as an unknown policy key. Fixture confirms (exit 1).

- **Runtime non-goals respected.** No OpenCode / GLM-runtime / router / endpoint
  / API-key surface introduced; route metadata is display/eligibility-only and
  `execution_provider` stays wrapper-owned (derivation reads only family,
  execution_cli, serving_provider, wire_protocol).

Concur with the D.2 Claude peer and adversarial seats, both of which approved.

## Residual Risks

- **No live route-probe in S1 (by design).** `attested-third-party` has no
  attestation mechanism and is held non-eligible; a genuinely third-party-served
  route can still ride as `legacy-unattested` or `self-asserted-router` without
  gating — acceptable for S1 since neither promotes to strict, but a future
  slice must supply the probe before any attested tier becomes strict-eligible.
- **Provenance loop is presence/format-only.** `verify-all.sh:778-825` checks
  the six S1 fields + a 64-hex sha shape but does not recompute
  `runner_output_sha256` against a referenced artifact; a stale-but-well-formed
  fixture descriptor would pass that loop (the executable fixture remains the
  real behavioral gate).
- This is a static-inspection verdict only; I did not execute the suites. No
  strict-P3 certification is claimed for this review.
