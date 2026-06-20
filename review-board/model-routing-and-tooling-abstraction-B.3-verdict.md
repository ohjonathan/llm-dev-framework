---
id: model-routing-and-tooling-abstraction-B.3-verdict
deliverable_id: model-routing-and-tooling-abstraction
phase: B.3
role: meta-consolidator
family: claude
evidence_labels_used: [static-inspection]
status: completed
strict_p3_certified: false
---

# Review Verdict - model-routing-and-tooling-abstraction / B.3 / claude

## 1. Inputs reviewed

- `review-board/model-routing-and-tooling-abstraction-B.1-claude-peer.md` —
  Approve, 0 blocking, 4 should-fix (SF-1..SF-4), 3 minor. Evidence cap:
  static-inspection.
- `review-board/model-routing-and-tooling-abstraction-B.1-claude-alignment.md` —
  Approve, 0 blocking, 3 should-fix (ALIGN-SF-1..3), 2 minor. Evidence cap:
  static-inspection.
- `review-board/model-routing-and-tooling-abstraction-B.1-gemini-adversarial.md` —
  Request changes, 3 blocking (ADV-B.1-1..3), 4 should-fix (ADV-B.1-4..7),
  2 minor. Evidence cap: static-inspection.

Proposal under review: `docs/model-routing-and-tooling-abstraction-proposal.md`
(proposal-only; changes no runtime, verifier, schema, or provider-equivalence
behavior per §1, §11, §13). PR #75 is treated as superseded prior research
(proposal §1, §53-54), not as the active proposal. All three seats are
non-author (author family is Codex). I re-read the proposal and the cited
canonical sources to adjudicate the cross-seat disagreement.

## 2. Consolidated findings

### Blocking
| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|
| — | — | None survive consolidation. | Both Claude seats returned 0 blockers after static cross-check of the canonical sources. All three Gemini blockers are downgraded to should-fix/minor under the static-inspection-only rule — see CSF-1, CSF-6, CSF-7. No statically-provable design-internal trust or cardinality contradiction remains: the proposal keeps cardinality verifier-computed and family-derived (§2 L81-84, §8 L359-364) and routes every cardinality-touching change through a strict-P3-capable board (§12 L458-461). |

### Should-fix
| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|
| CSF-1 | peer SF-1 + align ALIGN-SF-2 + **adv ADV-B.1-1 (downgraded from blocking)** | `evidence_trust_tier` derivation authority is unstated. The "verifier recomputes from `family`, rejects mismatch, never trusts the stored copy" invariant is explicit for the provider-equivalence *class* (§2 L81-84; §8 L359-364) but never generalized to the *trust tier* — the field that actually gates strict-P3 eligibility. | **Preserved as should-fix; unanimous across all three seats.** ADV-B.1-1 downgraded from blocking: the proposal does not certify forged tiers — it establishes verifier-recompute for the sibling class field, states "executable provenance wins" (§4.4 L239-243), forces `self-asserted-router` for foreign-endpoint routes, and defers all gating to a strict-P3 board. The gap is a missing one-sentence generalization, not an active trust contradiction, and no verifier exists to exploit (proposal-only). Strongest convergence finding; recommend it land in the proposal text: "the verifier MUST derive or clamp `evidence_trust_tier` from `(execution_cli, serving_provider, endpoint_origin)` and treat any author-stored tier as advisory display only." |
| CSF-2 | align ALIGN-SF-1 | Proposed `serving_provider` axis is never reconciled with the already-shipped `execution_provider` receipt field (reserved, family-derived, "MUST equal `expected_provider`"). Near-identical names + overlapping value spaces risk a fifth, conflated provenance axis. | **Preserved as should-fix.** Distinct to the alignment lens; the only finding touching an *existing committed contract* rather than a future slice. Statically verified against `templates/02-phase-dispatch-handoff.md` + `verify-family-dispatch.sh`. Recommend a §4.2 reconciliation sentence in the proposal text now. |
| CSF-3 | peer SF-2 + adv ADV-B.1-5 | Redaction contract (§9) is a denylist of literal value-templates a verifier cannot match without possessing the secret; needs detection patterns + a positive redaction-marker contract + structural (parser-based) env redaction. | **Preserved as should-fix for the future redaction slice (§12.2).** Concerns the design of an unbuilt verifier; correctly deferred by the proposal but should be reframed when the slice is written. |
| CSF-4 | peer SF-3 | The new `evidence_trust_tier` gate is not reconciled with the existing lifecycle status strings (`strict_p3_review_complete` / `provider_limited_fallback_complete` / `operator_judged_fallback_complete`). | **Preserved as should-fix.** Target for the contract/gate slice (§12.1); state how an ineligible tier maps onto existing fallback/limited emission. |
| CSF-5 | peer SF-4 + align ALIGN-SF-3 + adv ADV-B.1-6 | Absent `evidence_trust_tier` → `legacy-unattested` is ambiguous between a display-only label and a gating tier value. | **Preserved as should-fix.** Anchored by alignment to the byte-identical-historical-receipt / no-retroactive-stamping precedent (`framework.md`; `v1.9.2-...-spec.md:83`): it MUST be display-only and MUST NOT retroactively (un)gate historical strict-P3 counting. State explicitly. |
| CSF-6 | **adv ADV-B.1-3 (downgraded from blocking)** | Default endpoint-origin redaction/hashing could blind compliance/residency audits. | **Downgraded to should-fix.** Static-inspection only and depends on unbuilt verifier behavior. The proposal already preserves the audit path via `serving_provider` (the designated data-boundary field), a coarse provider label, and an endpoint hash, with an operator opt-out for public non-secret origins (§9 L381-384). The raw-URL-vs-secret-leakage tension is a genuine design tradeoff for the redaction slice, not a contradiction. Resolve in §12.2: define the audit mechanism (serving_provider + coarse label) alongside redaction. |
| CSF-7 | **adv ADV-B.1-2 (downgraded from blocking)** | Self-declared `family` with self-classing could split one lineage into multiple cardinality slots / admit arbitrary family names. | **Downgraded to should-fix.** Misreads self-classing, which prevents collapse-laundering (mapping `glm -> anthropic`); the proposal explicitly forbids `glm -> zai` collapse and anticipates GLM-variant collapse entries (§4.1 L167-173). Any diversity inflation still requires an allowlisted `execution_cli` (`verify-family-dispatch.sh:273`), a strict-P3-eligible trust tier, and a strict-P3 board — none of which exist. Reasonable hardening for the contract slice: constrain `family` to a schema enum / collapse known variants. |

### Minor
| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|
| CMN-1 | peer MN-1 + align ALIGN-MN-2 | `router_substrate` appears only in the §7 example; undefined in §4 contracts and §8 receipt shape (would fail strict-P3 metadata-key discipline if it became real). | Preserved as minor. Give it a one-line §4 contract or annotate as illustrative-only. |
| CMN-2 | peer MN-2 + align ALIGN-MN-1 | §14 Q9 (model restrictions when `family`/`serving_provider` are independent) is left fully open, but `v1.9.2-model-family-restrictions-spec` already fixes the answer (policy keys off `family`/provider-stem, never serving provider). | Preserved as minor. State the default stance: restrictions remain `family`/provider-stem-keyed; `serving_provider` is non-restricting. |
| CMN-3 | peer MN-3 | §4.2 Neuralwatt example embeds a compliance conditional inside a field definition. | Preserved as minor. Move the conditional to §9/§11 or mark as operator-review note. |
| CMN-4 | adv ADV-B.1-4 (downgraded) | Transparent router under a native CLI could emit a `first-party-native`-looking receipt. | Downgraded to minor — substantially already mitigated: §4.4 "executable provenance wins" + §7 pins router-mediated Claude Code to `self-asserted-router` by default and forbids inheriting Anthropic/Claude trust. The concrete detection requirement (verifier inspects `ANTHROPIC_BASE_URL`/`HTTP_PROXY`/DNS) is good future-slice guidance and reinforces CSF-1's derivation rule. |
| CMN-5 | adv ADV-B.1-8, ADV-B.1-9 | Receipt fields read GLM/Neuralwatt-specific; `serving_provider` is a free-form string lacking structured residency sub-fields. | Preserved as minor (abstraction quality). Field names are explicitly proposal-level (§8 L359); structured sub-fields are a reasonable enhancement for the contract slice and §14 Q5. |

ADV-B.1-7 (live probe ≠ compliance attestation) is recorded as **already
addressed, no change needed**: the proposal states this directly — "Live probes
alone are not enough to promote a generic router to strict-P3 eligibility"
(§11 L412-414) and `attested-third-party` is "Eligible only after a named
attestation mechanism exists" (§4.4 L231). The adversarial concern is foreclosed
by the proposal as written.

## 3. Decision summary

Seat verdicts: Approve (peer), Approve (alignment), Request changes
(adversarial). The disagreement reduces entirely to the three Gemini blockers.
Under the board's consolidation rules, each is static-inspection-only and
depends on the behavior of a verifier that does not yet exist; in each case the
proposal text already supplies the load-bearing mitigation (verifier-recompute
discipline, family-derived cardinality routed through a strict-P3 board, and a
`serving_provider`-plus-hash audit path), leaving a should-fix-grade gap rather
than a design-internal contradiction. None meets the bar of a statically-provable
trust/cardinality blocker, so all three are downgraded and merged (CSF-1, CSF-6,
CSF-7). The two Claude seats independently reached Approve after cross-checking
the canonical sources, and the alignment seat confirmed no approved precedent or
shipped contract is violated.

Seven should-fixes survive. They are real and worth tracking, but each tightens a
contract a named future slice (§12) will write, and none changes the proposal's
recommendation. Two are worth folding into the proposal text now because they are
single sentences with outsized leverage: **CSF-1** (generalize the
verifier-derives/clamps-the-tier invariant — the one point all three seats
converge on) and **CSF-2** (reconcile `serving_provider` with the shipped
`execution_provider` field — the only finding touching a committed contract).

This is a proposal-only, advisory-by-construction board (proposal §12 L460-461).
No strict-P3 certification is claimed or implied.

## Verdict
Approve

Approve the proposal as a north-star architecture document, with the seven
should-fixes recorded as required follow-ups and CSF-1 + CSF-2 recommended for
the proposal text before implementation begins.

The four-axis split is sound and answers the assignment affirmatively:
`family` is preserved as the sole strict-P3 lineage/diversity axis;
`serving_provider` is correctly demoted to non-cardinality compliance metadata;
provider-equivalence cardinality stays verifier-computed and family-derived;
`execution_cli` is correctly framed as receipt-producing tooling, not provider
evidence, with allowlist widening gated behind named substrate exceptions plus
fixture matrices (matching the real GPT-via-Codex and Gemini-via-AGY
precedents); `evidence_trust_tier` is a closed eligibility gate that adds no
diversity; OpenCode is correctly the first OpenAI-compatible execution CLI
(never a family) starting as `self-asserted-router`; Claude Code Router and
GLM-through-Claude-Code's Anthropic-compatible endpoint are correctly pinned to
lower trust and barred from inheriting Anthropic/Claude eligibility; and
`wire_protocol` is adequately demoted to metadata. The alignment seat verified
each precedent against the canonical sources and found no violation, and the
proposal changes no runtime behavior, breaks no historical receipt, and routes
every cardinality-touching change through a strict-P3-capable board.

The dissenting Request-changes verdict rests on three blockers that, on
adjudication against the proposal text, are static-inspection design-tightenings
already partially supplied by the document rather than active contradictions;
they are preserved as should-fixes (CSF-1, CSF-6, CSF-7) rather than discarded.
With CSF-1 and CSF-2 ideally added to the proposal text, this is a strong,
well-scoped architecture proposal that gives a future implementer clear
direction without prematurely changing runtime behavior.

## 5. Notes

- Evidence cap: static-inspection only, inherited from all three source seats.
  Claims about `provider_equivalence.py` (self-classing at L47-51; OpenAI
  collapse at L32-37), `verify-family-dispatch.sh` (`ALLOW_RE` at L273),
  `templates/02-phase-dispatch-handoff.md` (reserved `execution_provider`
  field), `framework.md`, and the v1.10.0 AGY / v1.9.2 model-restriction specs
  were taken as verified by the peer and alignment seats at current HEAD. No
  dispatch, provider probe, or live endpoint behavior was exercised, consistent
  with the proposal-only scope.
- Findings whose resolution requires execution, provider probes, or live
  endpoint behavior (ADV-B.1-3 redaction-vs-audit, ADV-B.1-4 transparent-router
  detection, ADV-B.1-7 attestation) were downgraded or marked already-addressed
  per the consolidation rules, since the source evidence is static-inspection
  only and the enforcing verifier does not yet exist.
- PR #75 is treated as superseded prior research, not the active proposal.
- No strict-P3 certification is claimed (`strict_p3_certified: false`); this
  board is advisory by construction.
- Author family is Codex; all three reviewing seats (claude-peer,
  claude-alignment, gemini-adversarial) are non-author, satisfying the
  author-family exclusion for this round.
