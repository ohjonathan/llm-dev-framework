---
id: model-routing-and-tooling-abstraction-B.1-claude-peer
deliverable_id: model-routing-and-tooling-abstraction
phase: B.1
role: peer
family: claude
evidence_labels_used: [static-inspection]
status: completed
---

# Peer Review - model-routing-and-tooling-abstraction / B.1 / claude

Lens: quality, completeness, clarity, implementability. Proposal-only PR; no
implementation files reviewed for change. I statically cross-checked the
proposal's load-bearing claims against the canonical sources it cites
(`scripts/_lib/provider_equivalence.py`, `scripts/verify-family-dispatch.sh`).

## 1. Completeness check

The proposal is substantive and self-consistent. All sixteen sections are
present, each of the four north-star fields gets a §4 contract, and the
non-goals (§13) and verdict criteria (§15) foreclose the laundering paths the
document is trying to prevent. Two completeness gaps stand out, both in the
core eligibility contract rather than the prose:

- The "verifier recomputes, never trusts the stored copy" invariant is stated
  explicitly and correctly for the **provider-equivalence class** (§2 lines
  81-85; §8 lines 359-364) but the symmetric rule is **not** stated for
  `evidence_trust_tier`, which is the actually security-load-bearing field. See
  SF-1.
- The proposal introduces a new eligibility gate but never maps it onto the
  existing lifecycle status surface (`strict_p3_review_complete` /
  `provider_limited_fallback_complete` / `operator_judged_fallback_complete`).
  A future implementer cannot tell whether the tier feeds, replaces, or sits
  orthogonal to those emissions. See SF-3.

## 2. Layer-boundary assessment

The four-axis split is clear and, at the north-star level, implementable:

- `family` = lineage / sole diversity axis (§2, §4.1). **Verified:**
  `equivalence_class()` returns the stem itself for unrecognized stems
  (`provider_equivalence.py:47-51`), so the §4.1 claim that a single `glm`
  string self-classes with no `PROVIDER_EQUIVALENCE` entry is accurate, and the
  instruction to never map `glm -> zai` is correctly the right call.
- `serving_provider` = compliance/data-boundary metadata, explicitly
  non-cardinality (§2, §4.2). Boundary is clean; "three hosts → three
  boundaries, one lineage slot" (lines 189-192) is the correct framing.
- `execution_cli` = receipt-producing tool, not provider evidence (§4.3). The
  requirement that any allowlist widening "cite a named substrate-exception
  schema and a fixture matrix" (lines 216-218) matches the real precedent:
  adding `opencode` means editing `ALLOW_RE` at
  `verify-family-dispatch.sh:273`, which today admits only
  `codex|gemini|claude|gpt|agy`, guarded by the named `agy` substrate exception
  (lines 274-294, 2474-2486). The analogy to GPT-via-Codex / Gemini-via-AGY is
  sound.
- `evidence_trust_tier` = eligibility gate layered after lineage (§4.4). The
  boundary is right in principle; the gap is derivation authority (SF-1).

OpenCode is correctly framed as the first OpenAI-compatible **execution CLI**,
never a family or provider (§6, §13), and Claude Code Router (including
GLM-through-Claude-Code) is correctly pinned to `self-asserted-router` by
default with the "must not inherit Anthropic/Claude trust" invariant (§7 lines
326-329). `wire_protocol` is adequately demoted: it is named metadata-only in
§2 (lines 108-110) and a hard non-goal as a provenance axis in §13 (line 474).

## 3. Quality assessment

The strongest design move is "executable provenance wins when the CLI and
serving route disagree" (§4.4 lines 240-243), with the worked GLM-via-Claude
example forcing `self-asserted-router` even though Z.ai owns the weights. That
is the correct security posture and it is exactly the rule that should be
generalized for the trust tier (SF-1). The "recompute provider class from
`family`, reject mismatch, never trust stored" rule mirrors the existing
single-source-of-truth discipline in `provider_equivalence.py` ("Adopters MUST
NOT fork this module") and is the right shape.

The open questions in §14 are, with one exception, genuine review-board
decisions (field names, trust vocabulary, which v1 serving providers,
attestation mechanism) rather than disguised implementation gaps. §14 Q9
(model restrictions when `family` and `serving_provider` are independent) leans
toward a design gap given `v1.9.2-model-family-restrictions-spec` is a
`depends_on`; see MN-2.

Redaction (§9) and endpoint-origin (§9 lines 381-384) requirements are
directionally correct and specific about *what* to forbid, but not yet
specific enough about *how a verifier detects* a violation (SF-2).

## 4. Issues found

### Blocking
| ID | Description | Location | Evidence | Suggested action |
|----|-------------|----------|----------|------------------|
| — | None. The north-star is clear and implementable; remaining gaps are deferrable to the named implementation slices. | — | — | — |

### Should-fix
| ID | Description | Location | Evidence | Suggested action |
|----|-------------|----------|----------|------------------|
| SF-1 | `evidence_trust_tier` derivation authority is unstated. The proposal makes the "verifier recomputes, never trusts the stored value" rule explicit for the provider-equivalence *class* but not for the *trust tier* — the field that actually gates strict-P3 eligibility. As written, a future implementer could build a verifier that trusts an author-stored `first-party-native` tier on a router route. The "executable provenance wins" example (§4.4) implies the right rule but never states it generally. | §4.4 lines 220-254; §2 lines 60-73; §8 lines 359-364 | §2/§8 state the recompute-and-clamp rule for provider class only; no equivalent sentence governs the tier. | Add one general invariant: the verifier must **derive or clamp** `evidence_trust_tier` from `(execution_cli, serving_provider, endpoint_origin)` and treat any author-stored tier as advisory display only, rejecting/downgrading on mismatch — symmetric to the provider-class rule. |
| SF-2 | Redaction contract is specified as a denylist of literal strings the verifier cannot actually know (e.g. `OPENAI_API_KEY=<actual value>`, `Authorization: Bearer <actual token>`). A verifier cannot match "the actual value" without possessing the secret. As written §9 reads enforceable but is not. | §9 lines 366-384 | "Minimum forbidden strings and sources" lists value-templates, not detectable patterns. | Reframe the future redaction slice around (a) detection patterns — key-format regexes, known env-var names paired with a non-`<redacted>` value, high-entropy token heuristics — and (b) a positive redaction-marker contract (named fields MUST equal `<redacted>` / a hash). State that the literal list is illustrative of intent, not the matcher. |
| SF-3 | The new `evidence_trust_tier` gate is never reconciled with the existing lifecycle status strings (`strict_p3_review_complete` / `provider_limited_fallback_complete` / `operator_judged_fallback_complete`). A future implementer cannot tell how tier eligibility composes with current strict-P3 emission. | §4.4 lines 220-233; §12 lines 436-461 | Proposal references strict-P3 cardinality and the strict-P3 board but not the verifier's emitted status vocabulary. | In §12 (or §4.4), add a sentence stating how an ineligible tier maps onto existing fallback/limited status emission, so the contract slice (§12.1) has a target. |
| SF-4 | Backward-compat mapping for a *missing* `evidence_trust_tier` is ambiguous: §10 says historical receipts "remain valid only through their existing gates," but also that a display layer "should treat those fields as `legacy-unattested`" — itself a §4.4 tier value. Is absent → `legacy-unattested` a display-only label, or a tier that participates in gating? | §10 lines 388-407; §4.4 line 233 | Two readings of the same absent-field case. | State explicitly that absent→`legacy-unattested` is display-only and MUST NOT retroactively gate or un-gate historical strict-P3 counting. |

### Minor
| ID | Description | Location | Evidence | Suggested action |
|----|-------------|----------|----------|------------------|
| MN-1 | `router_substrate` appears only in the §7 Claude Code Router example; it is absent from the §4 field contracts and the §8 north-star receipt shape. If it is a real proposed field it deserves a one-line contract; if illustrative, say so. | §7 lines 320-324; §8 lines 336-357 | Field introduced once, undefined elsewhere. | Add a one-line contract in §4 or annotate it as illustrative-only. |
| MN-2 | §14 Q9 (model restrictions when `family`/`serving_provider` are independent) is framed as an open question but touches a declared dependency (`v1.9.2-model-family-restrictions-spec`). A one-sentence default stance would strengthen implementability. | §14 lines 493-494 | Listed as open question, not sketched. | Add a default position (e.g. restrictions key off `family` only, `serving_provider` is non-restricting) and keep the rest open. |
| MN-3 | The §4.2 Neuralwatt example embeds a compliance conditional ("if direct verification confirms prompt/completion data does not route to Z.ai") inside what is otherwise a field definition, slightly muddying the contract. | §4.2 lines 185-187 | Conditional reads as a finding, not a definition. | Keep the caution but move the conditional to §9/§11 compliance scope or mark it as an operator-review note. |

## 5. Positive observations

- Correctly verified design choice: GLM stays one lineage slot across Z.ai /
  Neuralwatt / self-hosted / OpenAI-compatible hosts, and the "no
  `glm -> zai`" rule is consistent with the actual self-classing behavior in
  `provider_equivalence.py:47-51`.
- "Executable provenance wins" (§4.4) is the right invariant and is the seed
  the trust-tier derivation rule (SF-1) should grow from.
- Substrate-exception discipline (named schema + fixture matrix, not a bare
  allowlist edit) accurately mirrors the real `agy` precedent in
  `verify-family-dispatch.sh`, lending the OpenCode/CCR plan credibility.
- Non-goals (§13) and verdict criteria (§15) are unusually thorough and close
  the laundering vectors the proposal exists to prevent.
- The proposal stays honestly proposal-only: it changes no runtime behavior,
  defers fixtures and live probes to future PRs (§11 lines 433-434), and
  routes any cardinality-touching change through a strict-P3-capable board
  (§12 lines 458-461).

## Verdict
Approve

The north-star split between `family`, `serving_provider`, `execution_cli`, and
`evidence_trust_tier` is clear and implementable; family/lineage is preserved
as the sole strict-P3 diversity axis with `serving_provider` correctly demoted
to non-cardinality compliance metadata; provider-equivalence cardinality is
correctly verifier-computed from `family`; OpenCode and Claude Code Router are
framed correctly as, respectively, an execution CLI and a lower-trust router;
and `wire_protocol` is adequately demoted. These answer the assignment's
primary questions affirmatively. The four should-fixes are real but
deferrable: each tightens a contract a future implementation slice will write,
and none changes the proposal's recommendation. I would most want SF-1
addressed even in the proposal text — a single sentence generalizing the
"verifier derives/clamps the tier, never trusts the stored value" rule would
make the eligibility gate as tamper-resistant in prose as the provider-class
rule already is. With that, the document is a strong, well-scoped architecture
proposal that gives a future implementer clear direction without prematurely
changing runtime behavior.

## 7. Notes

- Evidence cap: static inspection only. Claims about
  `provider_equivalence.py` and `verify-family-dispatch.sh` were verified by
  reading the cited files at current HEAD; I ran no dispatch or live probe,
  consistent with the proposal-only scope.
- Author family is Codex; this Claude peer review satisfies the non-author
  review constraint for this seat.
