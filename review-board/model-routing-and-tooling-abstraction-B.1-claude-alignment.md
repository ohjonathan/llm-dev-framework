---
id: model-routing-and-tooling-abstraction-B.1-claude-alignment
deliverable_id: model-routing-and-tooling-abstraction
phase: B.1
role: alignment
family: claude
evidence_labels_used: [static-inspection]
reference_documents_consulted:
  - framework.md
  - README.md
  - templates/02-phase-dispatch-handoff.md
  - manifest/deliverable-manifest.schema.yaml
  - scripts/_lib/provider_equivalence.py
  - scripts/dispatch-family-review.sh
  - scripts/verify-family-dispatch.sh
  - docs/specs/v1.10.0-agy-google-dispatch-spec.md
  - docs/specs/v1.9.2-model-family-restrictions-spec.md
  - docs/runtime-overlay-architecture.md
  - review-board/model-routing-and-tooling-abstraction-B.1-claude-peer.md
status: completed
---

# Alignment Review - model-routing-and-tooling-abstraction / B.1 / claude

Lens: compliance with approved framework precedents and existing contracts. This
is a proposal-only PR; I changed no runtime behavior and reviewed no
implementation diff. I statically cross-checked every load-bearing precedent
claim in the proposal against the canonical sources it cites
(`provider_equivalence.py`, `verify-family-dispatch.sh`, `framework.md`,
`templates/02-phase-dispatch-handoff.md`, and the v1.10.0 AGY / v1.9.2
model-restriction specs).

## 1. Architecture compliance

The four-axis split (`family` / `serving_provider` / `execution_cli` /
`evidence_trust_tier`) is compatible with the framework's existing provenance
architecture, with one reconciliation gap (ALIGN-SF-1).

- **Lineage = sole diversity axis** is preserved exactly as the framework
  defines it. `equivalence_class()` (`provider_equivalence.py:47-51`) returns
  unknown stems as their own class, so the §4.1 claim that a single `glm` family
  string self-classes with no new `PROVIDER_EQUIVALENCE` entry is accurate, and
  the "never map `glm -> zai`" instruction is the correct application of the
  vendor-equivalence doctrine (`framework.md:303-312`).
- **Verifier-computed, never author-submitted** provider class (§2 lines 81-85;
  §8 lines 359-364) mirrors the single-source-of-truth contract in
  `provider_equivalence.py` ("Adopters MUST NOT fork this module") and the
  recompute-on-read posture the verifier already takes. Compliant.
- **Allowlist-widening discipline** (§4.3 lines 216-218; §6; §7) matches the real
  precedent: adding `opencode`/`claude-code-router` means editing `ALLOW_RE`
  (`verify-family-dispatch.sh:273`, today `codex|gemini|claude|gpt|agy`), which
  the AGY spec gates behind a named substrate exception + fixture matrix
  (G-scope-1.5; `docs/specs/v1.10.0-agy-google-dispatch-spec.md:246-266`). The
  proposal correctly refuses a bare executable-allowlist edit.

The one architecture gap is that §4.2 introduces `serving_provider` without
reconciling it against the **already-shipped** `execution_provider` receipt field
(see ALIGN-SF-1).

## 2. Precedent compatibility

| Precedent | Status | Evidence |
|-----------|--------|----------|
| GPT-via-Codex collapses to OpenAI class; `family: gpt` distinct from `codex` but same vendor | Preserved | §3 lines 134-137; `provider_equivalence.py:32-37`; `framework.md:295-312` |
| Gemini-via-AGY records `family: gemini, execution_cli: agy`, never `family: agy`, counts as Google/Gemini lineage slot | Preserved | §3 lines 134-138; AGY spec §8 lines 246-266; verifier `ALLOW_RE` + comment lines 273-294 |
| OpenCode / CCR / Neuralwatt / Z.ai are NOT families | Preserved | §4.1 lines 164-165; §13 lines 467-468 |
| Strict-P3 cardinality is family-derived, never serving-provider-derived | Preserved | §2 lines 75-79; §4.2 lines 189-192; §13 line 466 |
| Substrate exceptions cite a named schema + fixture matrix, not an allowlist edit | Preserved | §4.3 lines 216-218; matches AGY G-scope-1.5 |
| Model restrictions key off `family`/provider-stem (v1.9.2), never serving provider | Compatible but unstated | §14 Q9 left open; v1.9.2 spec lines 58-70 (see ALIGN-MN-1) |

No precedent is violated. The proposal supersedes PR #75's GLM-specific shape
without disturbing any approved contract, and it explicitly routes any
cardinality-touching implementation through a strict-P3-capable board (§12 lines
458-461), consistent with the framework's strict-P3 boundary doctrine
(`framework.md:1750-1757`).

## 3. Backward compatibility

§10 correctly forbids restamping or silently upgrading historical receipts and
correctly states that families without the new fields "remain valid only through
their existing gates." This aligns with the framework's hard invariant that every
shipped receipt validates byte-identically (`framework.md:309-312`) and the
v1.9.2 non-goal "No historical manifest is retroactively stamped"
(`v1.9.2-model-family-restrictions-spec.md:83`).

The compliance risk is that §10 simultaneously says a display layer "should treat
those fields as `legacy-unattested`" — and `legacy-unattested` is itself a §4.4
*gating* tier value. As written this is ambiguous about whether an absent
`evidence_trust_tier` is a display-only label or a tier that participates in
strict-P3 gating. Under the byte-identical-historical-receipt precedent it MUST be
display-only; the proposal should say so explicitly (ALIGN-SF-3, concurs with peer
SF-4 but anchored to the no-retroactive-stamping precedent).

## 4. Constraint verification
| Constraint | Source | Verified? | Evidence |
|------------|--------|-----------|----------|
| Preserves GPT-via-Codex + Gemini-via-AGY substrate precedents | §3 | Yes | `provider_equivalence.py:32-37`; `framework.md:295-312`; AGY spec §8 |
| OpenCode / CCR / Neuralwatt / Z.ai not treated as families | §4.1, §13 | Yes | §4.1 lines 164-165; §13 line 467 |
| Strict-P3 cardinality derived from `family`, not `serving_provider` | §2, §4.2 | Yes | §2 lines 75-79; §4.2 lines 189-192; `provider_equivalence.py` |
| Verifier recomputes provider-equivalence from `family`, rejects stored mismatch | §2, §8 | Yes (provider class) | §2 lines 81-85; §8 lines 359-364 |
| Symmetric recompute/clamp rule for the gating field (`evidence_trust_tier`) | §4.4 | No | rule stated for provider class only; tier derivation authority unstated (ALIGN-SF-2) |
| `evidence_trust_tier` is an eligibility gate, not a diversity count | §4.4 | Yes | §4.4 lines 220-225 ("does not add diversity") |
| Backward-compat avoids silently upgrading historical receipts | §10 | Partial | §10 lines 388-407; absent→`legacy-unattested` ambiguity (ALIGN-SF-3) |
| Live probes required before advisory/dogfood; router strict-P3 needs independent attestation | §11 | Yes | §11 lines 409-431 |
| GLM via Claude Code's Anthropic-compatible endpoint kept out of `first-party-native` | §4.4 | Yes | §4.4 lines 240-254 (forced `self-asserted-router`) |
| Allowlist-widening behind named substrate exceptions + fixture matrices | §4.3, §6, §7 | Yes | §4.3 lines 216-218; matches AGY G-scope-1.5 |
| `serving_provider` reconciled with existing `execution_provider` receipt field | §4.2 | No | new axis never mapped onto reserved field (ALIGN-SF-1) |
| Proposal-only; no runtime behavior implied | §1, §11, §12, §13 | Yes | §1 lines 56-57; §11 lines 433-434; §13 line 465 |

## 5. Issues found

### Blocking
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| — | None. No approved precedent or shipped contract is violated; the proposal changes no runtime behavior and defers all cardinality-touching work to a strict-P3-capable board. | — | — | — | — |

### Should-fix
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| ALIGN-SF-1 | The proposed `serving_provider` axis is never reconciled with the **already-shipped** `execution_provider` receipt-frontmatter field, which is a reserved, family-derived field carrying an "MUST equal `expected_provider`" contract. The two fields have near-identical names and partially overlapping value spaces (existing `execution_provider: gemini/claude/gpt` is lineage-level; proposed `serving_provider: anthropic/google/openai/zai` is vendor/data-boundary-level). A future implementer could duplicate, conflate, or collide the new field with the reserved one. | `templates/02-phase-dispatch-handoff.md` reserved-field contract; `verify-family-dispatch.sh` `execution_provider` check | §2 lines 60-73; §4.2 lines 176-192; template 02 lines 496, 758-761; verifier lines 2505-2506 | The proposal lists four axes but the receipts already carry `family`, `execution_provider`, and `execution_cli`; `serving_provider` is a fifth provenance field introduced with no mapping to `execution_provider`. | Add a §4.2 sentence stating how `serving_provider` (vendor/data-boundary) relates to the existing `execution_provider` (family-level, MUST-equal-`expected_provider`): they are distinct axes, `serving_provider` does NOT replace or relax the `execution_provider == expected_provider` contract, and for first-party-native rows `serving_provider` is the vendor expansion of `execution_provider` (e.g. `claude → anthropic`). |
| ALIGN-SF-2 | The "verifier recomputes from `family`, rejects any stored mismatch, never trusts the stored copy" invariant is stated for the provider-equivalence **class** but not for `evidence_trust_tier` — the field that actually gates strict-P3 eligibility. The §4.4 "executable provenance wins" example implies the rule but never generalizes it, leaving room for a verifier that trusts an author-stored `first-party-native` tier on a router route. | `provider_equivalence.py` single-source-of-truth / recompute doctrine | §4.4 lines 220-254; §2 lines 81-85; §8 lines 359-364 | Recompute-and-clamp is stated for provider class (§2/§8) with no symmetric sentence for the gating tier. Concurs with peer SF-1. | Add one general invariant: the verifier MUST derive or clamp `evidence_trust_tier` from `(execution_cli, serving_provider, endpoint_origin)` and treat any author-stored tier as advisory display only — symmetric to the provider-class rule already required in §2/§8. |
| ALIGN-SF-3 | §10's absent→`legacy-unattested` mapping is ambiguous between a display-only label and a gating tier value. Under the no-retroactive-stamping / byte-identical-historical-receipt precedent it MUST be display-only; left ambiguous, an implementer could retroactively re-gate historical strict-P3 counting. | `framework.md` byte-identical historical-receipt invariant; v1.9.2 "no retroactive stamping" non-goal | §10 lines 388-407; §4.4 line 233; `framework.md:309-312`; `v1.9.2-...-spec.md:83` | Two readings of the same absent-field case. Concurs with peer SF-4, anchored here to the historical-receipt precedent. | State explicitly that absent `evidence_trust_tier` maps to a display-only `legacy-unattested` label that MUST NOT retroactively gate or un-gate any historical strict-P3 count; historical receipts continue to pass solely through their existing gates. |

### Minor
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| ALIGN-MN-1 | §14 Q9 leaves "how model restrictions apply when `family` and `serving_provider` are independent" fully open, but the declared dependency `v1.9.2-model-family-restrictions-spec` already fixes the answer: restriction policy keys off `family` or its provider stem, never a serving provider. Leaving it open invites an implementer to wire restrictions to `serving_provider`, which would contradict the spec. | `v1.9.2-model-family-restrictions-spec.md` policy-key contract | §14 lines 493-494; v1.9.2 spec lines 58-70 | Spec keys policy by `family`/provider-stem (e.g. `claude` for `claude-sonnet`); no serving-provider keying exists. | State a default stance: model restrictions remain `family`/provider-stem-keyed and `serving_provider` is non-restricting, keeping the rest of Q9 open. |
| ALIGN-MN-2 | `router_substrate` appears only in the §7 example and is absent from §4 field contracts and the §8 receipt shape. As an undefined receipt key it could not pass `verify-family-dispatch.sh` metadata checks if it ever became real. | `verify-family-dispatch.sh` strict-P3 metadata key discipline | §7 lines 320-324; §8 lines 336-357 | Field introduced once, undefined elsewhere. Concurs with peer MN-1. | Give `router_substrate` a one-line §4 contract or annotate it as illustrative-only. |

## Verdict
Approve

The proposal preserves every approved framework precedent its assignment names.
Family/lineage remains the sole strict-P3 diversity axis; `serving_provider` is
correctly demoted to non-cardinality compliance metadata; provider-equivalence
class stays verifier-computed from `family` with a stated reject-on-mismatch rule;
the GPT-via-Codex and Gemini-via-AGY substrate precedents are carried forward
faithfully; OpenCode, Claude Code Router, Neuralwatt, and Z.ai are kept out of the
family namespace; GLM through Claude Code's Anthropic-compatible endpoint is
correctly pinned to `self-asserted-router`; allowlist-widening stays behind named
substrate exceptions plus fixture matrices; live probes gate advisory/dogfood use
while strict-P3 promotion of routers requires independent attestation; and the PR
implies no runtime change. I verified each of these against the canonical sources
rather than the prose. The three should-fixes are real but non-blocking: ALIGN-SF-1
(reconcile `serving_provider` with the shipped `execution_provider` field) is the
one I most want addressed in the proposal text, because it is the only finding
that touches an existing committed contract rather than a future implementation
slice — a single reconciliation sentence prevents a fifth, overlapping provenance
axis from being built. ALIGN-SF-2 and ALIGN-SF-3 tighten the eligibility gate and
the historical-receipt boundary to the same standard the provider-class rule
already meets. None of them changes the recommendation, and all are appropriately
deferrable to the named contract/redaction slices in §12.

## 7. Notes

- Evidence cap: static-inspection only. All claims about
  `provider_equivalence.py`, `verify-family-dispatch.sh`,
  `dispatch-family-review.sh`, `framework.md`, `templates/02-phase-dispatch-handoff.md`,
  and the v1.10.0/v1.9.2 specs were verified by reading those files at current
  HEAD. I ran no dispatch and no live probe, consistent with the proposal-only
  scope.
- Proposal author family is Codex; this Claude alignment review satisfies the
  non-author review constraint for this seat. The Claude peer seat
  (`...-B.1-claude-peer.md`) independently returned Approve; ALIGN-SF-2 and
  ALIGN-SF-3 concur with its SF-1/SF-4 from the precedent-compliance angle, while
  ALIGN-SF-1 (the `execution_provider`/`serving_provider` reconciliation) is
  distinct to this alignment lens.
