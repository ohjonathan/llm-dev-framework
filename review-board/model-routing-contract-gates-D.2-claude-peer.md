---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-contract-gates
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing Contract Gates D.2 Claude Peer

## Verdict

Approve

## Findings

- **Schema/template/verifier semantics agree (static-inspection).** The
  `serving_provider` / `wire_protocol` / `evidence_trust_tier` field docs in
  `lifecycle-receipt-inventory.schema.yaml:259-295` and template prose
  (`templates/02-phase-dispatch-handoff.md:750-758`) match the runtime contract
  in `scripts/_lib/route_trust.py` and the consumption sites in
  `verify-lifecycle.sh:1791-1813,2146-2181`. All three describe the fields as
  eligibility/compliance metadata, never cardinality or provenance.
- **Stored tier cannot promote.** `validate_route_trust_tier` initializes
  `effective = derived` and only ever lets a stored value *equal or downgrade*:
  `first-party-native` that overstates the derived tier is flagged
  (`route_trust.py:142-146`); `self-asserted-router`/`legacy-unattested` clamp
  downward; `attested-third-party` is held and flagged as S1-ineligible. There
  is no path by which a stored tier raises effective trust.
- **Legacy missing fields remain display-only.** With no route metadata and no
  stored tier, `validate_route_trust_tier` returns
  `effective_tier=legacy-unattested, explicit_or_route=False`
  (`route_trust.py:116-121`). The strict-P3 eligibility gate is guarded by
  `receipt_trust["explicit_or_route"]` (`verify-lifecycle.sh:1804-1808`,
  `2160-2164`), so legacy receipts neither gate nor get restamped — matches the
  schema's "do not gate, ungate, or restamp" wording.
- **`execution_provider` stays wrapper-owned.** Route-trust derivation reads
  `family`, `execution_cli`, `serving_provider`, `wire_protocol` only; it never
  reads or rewrites `execution_provider`, which remains enforced by
  `verify-family-dispatch.sh` (provider match + verdict-frontmatter rejection).
  No conflation of `execution_provider` into `serving_provider`.
- **Non-cardinality confirmed.** `serving_provider`, `execution_cli`, and
  `wire_protocol` appear nowhere in the cardinality / cross-provider-adversarial
  logic, which keys exclusively on `family` via `equivalence_class` /
  `same_provider`. The non-cardinality fixture
  (`route-metadata-non-cardinality.yaml`) exercises this.
- **Ineligible tiers fail strict-P3; fallback stays boolean-driven.** The
  eligibility failure is gated on `sc is True` (strict_p3_candidate), and the
  `attested-third-party` problem is suppressed for non-strict receipts
  (`verify-lifecycle.sh:1799-1800,2154-2155`). Provider-limited / operator-judged
  status remains driven by the receipt category booleans + fallback_disclosure,
  untouched by route trust.
- **Model restrictions stay lineage-keyed.** `merge_model_restrictions`
  (`verify-family-dispatch.sh:693-776`) reads only `family_key` and its
  provider-stem (`split("-",1)[0]`); any non-dispatch key (a `serving_provider`
  value such as `neuralwatt`/`zai`) is rejected as a family key "with no matching
  dispatch." `serving_provider` is never consulted as a policy key.
- **No runtime/provider expansion.** Grep across the changed implementation
  surfaces shows no OpenCode, GLM/router runtime, endpoint config, base_url, or
  API-key handling. `FAMILY_LINEAGE_ALIASES` collapses GLM names to the `glm`
  lineage stem only and is explicitly *not* a vendor/serving mapping
  (`provider_equivalence.py:26-28,43-59`). The `neuralwatt`/`zai` mentions are
  example free-text `serving_provider` tokens that derive
  `self-asserted-router` (serving ≠ provider_class) and are strict-P3
  ineligible — documentation, not provider enablement.
- **Fixture coverage maps to the challenge set.** The seven fixtures
  (forged-first-party-native, glm-lineage-aliases, legacy-missing-fields,
  lifecycle-status-interactions, model-restrictions-family-keyed,
  route-metadata-non-cardinality, self-asserted-router-strict-rejection)
  directly exercise each challenged invariant.

## Residual Risks

- **Static-only review.** Verdict rests on static inspection; I did not execute
  the fixture or `verify-all.sh`. Pre-board validation listed in the brief is
  taken at face value.
- **Trust gate only bites when metadata is present.** A *new* strict_p3
  receipt that omits all route metadata and stored tier remains
  `legacy-unattested` and bypasses the route-trust eligibility check by design
  (backward-compat boundary). Existing family-dispatch, cardinality, and
  author-exclusion gates still apply, so this is not a bypass of S1 proof — but
  route-trust attestation is opt-in until a future slice makes the fields
  mandatory for new receipts.
- **`serving_provider` token enum is open.** The schema pattern accepts any
  lowercase token; trust derivation safely collapses unknown tokens to
  `self-asserted-router`, but the schema docs enumerate `neuralwatt`/`zai` as
  examples. Harmless in S1, but worth pruning if reviewers want zero forward
  references to out-of-scope providers in shipped schema prose.
