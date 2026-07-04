---
phase: B.1
deliverable_id: v2-wave3-rp3
consolidated_by: claude
consolidator_role: board-c-runner
status: completed
---

# B.1 Consolidated Verdict — v2-wave3-rp3 Route-Resolution FSM (design-vs-spec)

Board: 3 families (author family `anthropic` excluded). Phase B.1 = design review of the
RP-3 route-resolution FSM (deterministic resolver + dispatch-attempt machine +
execution_risk copy-step as three separate mechanisms) against the frozen S2 + S3 contracts
and the seven Board-C invariants.

## Family verdict table

| Family | Role | Verdict | Key finding (1-line) |
|---|---|---|---|
| codex | adversarial | **Request changes** | Blocker: certifying-fallback trust-boundary halt is not fail-closed when route objects are identity-only (both `evidence_trust_tier` fields `None` ⇒ no halt) — the `trust-only-native-to-router` bypass. |
| gemini | alignment | Approve | Aligned on all seven Board-C dimensions vs frozen S2 + S3; no frozen contract altered (static-inspection). |
| glm | peer | Approve | Design soundly realizes both frozen specs and all seven invariants; 3 non-blocking findings (Falsifier-B is tautological; Q10-ceiling ∘ Layer-2-clamp composition should be ratified in AC-CP-1 prose; inline tightening vs frozen detection seam). |

## Enumerated findings by family

### codex (adversarial) — Request changes
1. **Merged-mechanism** — Pass. Resolver, attempt machine, and lifecycle VSM remain separate; no `retrying` state, no attempt re-submission path, no lifecycle write/import surface.
2. **Trust widening (SC-2)** — Pass. Resolver reads `route_trust.derive_route_trust_tier(...)`; execution-risk/capability data never raises receipt trust.
3. **Identity parsing (SC-9)** — Pass. Identity required as typed registry fields; no model-id parsing path.
4. **Certifying-fallback bypass (S2 §4.4)** — **Fail / Blocker.** `crosses_certifying_boundary` compares only the supplied `evidence_trust_tier` fields; when a same-family/same-provider fallback (native Claude `first-party-native` → router-mediated Claude `self-asserted-router`) omits those fields, both are `None`, so `require_certifying_fallback_halt` does not halt — violating S2 §4.4's family/provider/tier boundary halt. Existing fixtures cover `wrong-dispatch-id`, P14, and trust carryover, but not this trust-only missing-derived-tier bypass.
5. **Execution-risk wall (S3 §11.9) + one-directionality** — Pass. `execution_policy` stays five-key/tier-free, Q10 only tightens, resolver has no persistence write path; verifier rejects lifecycle-shaped smuggling. Ran `scripts/verify-route-resolver.sh` — passed, but does not cover the §4.4 bypass above.

### gemini (alignment) — Approve
All seven aspects assessed "aligned" by static-inspection: three mechanisms separate (§6.5); resolver reads trust, never widens (SC-2); identity looked-up not parsed (SC-9); resolver→lifecycle one-directional; certifying-fallback S2 §4.4 three-element flow preserved; execution-risk ⟂ evidence-trust (S3 §11.9); scope correct (frozen contracts unaltered). (Artifact carries a stray trailing `--print-timeout` token — cosmetic, not a finding.)

### glm (peer) — Approve
All seven Board-C dimensions Approve. Non-blocking findings:
1. Falsifier-B fixture is tautological — computes `core_predicate(run, author)` twice on identical inputs and asserts equality; proves determinism, not that RP-3 leaves `strict_p3_core` accept/reject meaning unchanged. Fixture-strength gap, not a design defect (resolver forwards trust opaquely, no widening edge).
2. Copy-step applies the Q10 recommendation ceiling to `execution_policy` in addition to the Layer-2 clamp; AC-CP-1's verbatim wording names only the Layer-2 clamp. Interpretation is defensible (both only tighten) but the "applied policy = {Layer-2 clamp ∘ Q10 ceiling}" composition should be ratified explicitly in the spec / AC prose so a future reviewer does not read it as an AC-CP-1 deviation.
3. `apply_execution_risk_clamp` reuses frozen `validate_execution_risk` for DETECTION but applies inline `if` tightening on the same three fields (defense-in-depth, honest docstring). Maintainability seam only: a future OQ-4 widening of the Layer-2 clamp to all five fields would not auto-update the inline tightening.

## Contradictions
None. Gemini (static-inspection) and GLM (direct-run of the verifier) both Approve; codex is the only family that surfaced the §4.4 bypass. No family contradicts codex's factual claim — gemini's SC-2/§4.4 "aligned" is a static-inspection judgment that did not exercise the identity-only fallback path, and GLM's §4.4 Approve explicitly notes element-3 trust re-derivation is delegated to the caller (the same seam codex flags as unguarded when tiers are absent). Not a fact-level disagreement; codex's finding is the higher-evidence claim (names the exact predicate + a reproduction scenario).

## Agreement analysis
- Issues raised by ≥2 families (high-confidence): none.
- Issues raised by 1 family with reproduction (evidence-preserved): codex `trust-only-native-to-router` certifying-fallback bypass (names `crosses_certifying_boundary` / `require_certifying_fallback_halt`, gives the native→router scenario, notes the missing negative fixture).
- Issues raised by 1 family without reproduction (advisory): GLM's 3 non-blocking findings (Falsifier-B tautology, Q10∘Layer-2 composition ratification, detection/tightening seam).

## Preserved blockers

- **ID:** B1-BLK-01
- **Raised by:** codex / adversarial
- **Description:** Certifying-fallback trust-boundary halt is not fail-closed for identity-only route objects. `crosses_certifying_boundary` compares only the supplied `evidence_trust_tier` fields; a same-family/same-provider fallback from native Claude (`first-party-native`) to router-mediated Claude (`self-asserted-router`) that omits those fields yields `None == None`, so `require_certifying_fallback_halt` does not halt — violating S2 §4.4's family/provider/tier boundary halt.
- **Location:** `scripts/_lib/route_resolver.py` — `crosses_certifying_boundary` / `require_certifying_fallback_halt`
- **Evidence:** direct-run — `scripts/verify-route-resolver.sh` passes but does not cover this path; scenario `trust-only-native-to-router`.
- **Reproduction:** Construct a certifying-dispatch fallback where `failed_route` and `replacement_route` are same-family/same-provider Claude with the native→router identity shift but WITHOUT explicit `evidence_trust_tier` on either route object; observe `require_certifying_fallback_halt` does not halt.
- **Required action:** (For orchestrator D.4 decision — NOT actioned by the runner.) Either derive the boundary tiers from typed identity via `route_trust` inside the boundary check, or fail closed when a certifying-boundary check lacks derived tiers; add a negative fixture for the `trust-only-native-to-router` case.
