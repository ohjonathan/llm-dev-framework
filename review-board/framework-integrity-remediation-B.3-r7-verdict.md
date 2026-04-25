---
id: framework-integrity-remediation-B.3-r7-verdict
deliverable_id: framework-integrity-remediation
phase: B.3
round: r7
role: meta-consolidator
family: codex
families_consulted: [claude-sonnet, codex, gemini]
verdicts_consulted:
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-claude-sonnet-peer.md
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-codex-alignment.md
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-gemini-adversarial.md
preserved_blocker_ids: [SPEC-8]
evidence_labels_used: [direct-run, static-inspection]
evidence_cap: direct-run
status: completed
verify_family_dispatch_verified_by:
  family: codex
  session_id: 019dc56a-ace1-73e3-8b3f-58f8c83150f7
  at: 2026-04-25T16:14:14Z
  command_output_sha256: 241c9a0b6f7035b638e276fd55777e8e6fd8f090b5119e561e1da7f4ce108b23
  intent_file_used: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r7-snapshot.yaml
  agent_tool_peer_verified:
    artifact_path: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-claude-sonnet-peer.md
    artifact_sha256: f5b4e769a39e9ba8b4c0f065c00b15770025256d53af19dee03cf62b17755158
    frontmatter_family: claude-sonnet
    frontmatter_role: peer
    frontmatter_status: completed
---

# Canonical Verdict - framework-integrity-remediation / B.3 r7

## Context header

- **Phase:** B.3 (Spec Consolidation)
- **Date:** 2026-04-25
- **Spec under review:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md`
- **Reviewers:**

| Family | Posture | Lens |
|--------|---------|------|
| claude-sonnet | parallel | Peer |
| codex | parallel | Alignment |
| gemini | parallel | Adversarial |

- **User-facing:** false
- **Overall Status:** Needs Fixes

## Family verdict table

| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| claude-sonnet | Peer | Approve | 0 |
| codex | Alignment | Needs Fixes | 1 |
| gemini | Adversarial | Needs Fixes | 3 claimed |

## Round history

| Round | Preserved blocker IDs | Consolidator disposition |
|-------|-----------------------|--------------------------|
| B.3 r6 | [SPEC-7] | Prior round preserved the §10.1 diagram/prose omission of `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml`. |
| B.3 r7 | [SPEC-8] | SPEC-7 is closed in the current on-disk spec; the new preserved blocker is the Product author-family exception. |

No r7 preserved blocker overlaps the prior B.3 r6 preserved set. The circuit-breaker stagnation signal on identical IDs therefore does not fire. SPEC-1 through SPEC-6 did not re-emerge in the r7 direct-run lenses; SPEC-7 is verified closed by the peer and alignment verdicts and by direct inspection of §10.1.

## Preserved blockers (merge-blocking)

### SPEC-8 - Product verdicts may be authored by the deliverable author family

- **Raised by:** codex / alignment (`A-1`)
- **Description:** The verifier contract exempts Product verdicts from P3 author-family exclusion and explicitly permits the Product family to be the author family. Template 19 permits Product overlap with one of the three engineering reviewer families, but P3 still excludes the author family from reviewing its own artifact.
- **Location:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:901`
- **Evidence:** direct-run - inspected the current spec and governing framework/template text.
- **Reproduction:** Read spec lines 901-907: the spec says author-family exclusion is off for Product verdicts and "the Product family MAY be the author family." Compare `frameworks/llm-dev-v1/framework.md:127` and `frameworks/llm-dev-v1/framework.md:167`, `frameworks/llm-dev-v1/templates/19-review-board-product.md:18`, and `frameworks/llm-dev-v1/playbook.md:552`: Product may overlap an engineering reviewer family, while review boards remain non-author. Then read spec lines 827-851: `§validate-FL-product` checks presence and Template-19 frontmatter, but does not reject `family == author_family`.
- **Required action:** Remove the Product author-family permission. Keep provider-distinctness off for Product, but make `§validate-FL-product` parse Product verdict `family:` and reject `family == author_family`. Add a regression fixture or negative self-test for an author-family Product verdict on a user-facing `framework lifecycle` claim.

## Downgraded blockers (now should-fix)

- **Gemini X-1 - Hollow verdict body bypass.**
  - **Downgrade reason:** static-inspection only; no same-finding direct-run citation from another lens; reproduction asks the orchestrator to confirm later.
  - **Disposition:** should-fix. Direct inspection shows tension worth fixing: §8 Risk #2 claims the verifier rejects verdict files lacking canonical body fields at spec lines 1476-1480, but §4.9's verifier path at lines 765-851 only names path, frontmatter, hollow-value, family/role/provider, Product, and D.6 checks.
- **Gemini X-2 - Tier B postmortem durability is not checked by the verifier branch.**
  - **Downgrade reason:** static-inspection only; no same-finding direct-run citation from another lens; reproduction asks the orchestrator to confirm later.
  - **Disposition:** should-fix. Direct inspection shows §4.7 describes Tier B durability and non-promotion at lines 651-655, while §4.9 `--postmortem` mode at lines 870-877 checks provider-distinct attestation and `docs/drafts/` status only. §11 also marks Tier B durability enforcement deferred at lines 2267-2269, so the spec should reconcile the claim.
- **Gemini X-3 - §10.1 diagram/data-flow wording overstates verifier consumption.**
  - **Downgrade reason:** static-inspection only; no same-finding direct-run citation from another lens; parts of the finding are wording/judgment rather than an independently reproduced blocker.
  - **Disposition:** should-fix. Direct inspection confirms the three SPEC-7 files are present in the diagram and alignment list, but the text at lines 1855-1856, 1905-1909, and 1955-1964 should be tightened so schema-vs-manifest-instance consumption and README/example non-runtime status cannot be misread.

## Should-fix findings

| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|
| SF-1 | claude-sonnet P-1 | `§validate-PRR` has no fixture in the ten-fixture set. | Carry forward as should-fix. |
| SF-2 | claude-sonnet P-2 | `--postmortem` has no fixture and no `verify-all.sh` coverage. | Carry forward as should-fix. |
| SF-3 | claude-sonnet P-3 | WARN-vs-FAIL adopter/bundle detection is underspecified. | Carry forward as should-fix. |
| SF-4 | gemini X-4 | Family/provider comparisons do not specify case-folding before comparing provider segments. | Should-fix; static-inspection only. |
| SF-5 | gemini X-5 | The schema-to-example `demonstrates` arrow direction is easy to misread. | Should-fix; wording/diagram-clarity issue. |

## Minor findings

| ID | Source | Finding |
|----|--------|---------|
| MIN-1 | claude-sonnet P-4 | OFW mode has only a happy-path fixture. |
| MIN-2 | claude-sonnet P-5 | §6 cites §11 for allowlist contexts that are actually described in §5.3. |
| MIN-3 | claude-sonnet P-6 | The mode router lacks an explicit unknown-`mode_label` else branch. |
| MIN-4 | claude-sonnet P-7 | The A-r7 closure-attestation marker can be confused with the dispatch-round framing. |
| MIN-5 | gemini X-6 | Hollow-value spelling uses both `n/a` and `n.a.`. |

## Contradictions

No unresolved factual contradiction blocks consolidation.

- **SPEC-7 status:** Claude and Codex directly verify closure. Gemini attacks several §10.1 diagram labels, but does not refute the factual closure condition that the three Phase C modified files appear as first-class diagram components and alignment-list entries. Direct inspection confirms the files appear at lines 1845-1864 and 1902-1913.
- **Diagram wording:** Gemini's wording objections are treated as should-fix, not blocker preservation, because the r7 instructions auto-downgrade Gemini blockers unless another lens supplies a same-finding direct-run citation.

## Agreement analysis

- **Issues raised by >=2 families (high-confidence):** SPEC-7 closure is agreed by Claude and Codex; it is not a blocker. No blocker finding was raised by two families.
- **Issues raised by 1 family with reproduction (evidence-preserved):** SPEC-8, raised by Codex Alignment with direct-run citations and reproduced by this consolidator.
- **Issues raised by 1 family without direct-run corroboration (downgraded):** Gemini X-1, X-2, X-3. Gemini X-4 and X-5 remain should-fix; Gemini X-6 remains minor.

## Metrics

| Counter | Value |
|---------|-------|
| Blockers claimed (all families) | 4 |
| Blockers preserved | 1 |
| Blockers downgraded to should-fix | 3 |
| Should-fix findings (total) | 8 |
| Minor findings (total) | 5 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| claude-sonnet | 0 | 0 | 0 | direct-run |
| codex | 1 | 1 | 0 | direct-run |
| gemini | 3 | 0 | 3 | static-inspection |

## Required actions for author

1. Close **SPEC-8** by restoring P3 author-family exclusion for Product verdicts: update §4.1 / §4.6 / §4.9 / §10.2 / §11 as needed so Product verdicts may overlap an engineering reviewer family but may not be produced by the deliverable's author family. Add a fixture or negative self-test proving an author-family Product verdict fails.

## Smoke-check re-baseline implications

| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| SPEC-8 | yes | No manifest `smoke_checks` were supplied to this consolidator. | If the fix adds a new fixture, diagnostic, or §11 row, update any later smoke regex that asserts fixture counts, diagnostics, or surface enumeration. |

## Decision summary

The spec needs fixes. The prior SPEC-7 blocker is closed and no SPEC-1 through SPEC-6 regression is preserved, so the r7 preserved set does not overlap the r6 circuit-breaker set. However, the current spec introduces a directly evidenced P3 violation by allowing Product verdicts from the author family. That finding is preserved as SPEC-8. Gemini's blocker-grade claims are downgraded under the r7 evidence-cap rule because they are static-inspection-only and lack same-finding direct-run corroboration from another lens, though several remain actionable should-fix items.
