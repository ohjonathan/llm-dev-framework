---
id: framework-integrity-remediation-B.1-r9-codex-alignment
deliverable_id: framework-integrity-remediation
phase: B.1
round: r9
role: alignment
family: codex
evidence_labels_used: [direct-run, static-inspection]
reference_documents_consulted:
  - frameworks/llm-dev-v1/templates/04-review-board-alignment.md
  - frameworks/llm-dev-v1/templates/12-spec-author.md
  - frameworks/llm-dev-v1/templates/19-review-board-product.md
  - frameworks/llm-dev-v1/framework.md
  - frameworks/llm-dev-v1/playbook.md
  - docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
  - docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
status: completed
---

# Alignment Review - framework-integrity-remediation / B.1 r9 / codex

## 1. Architecture compliance

Closure verified for the r9 SPEC-6 regression. The current spec normalizes the engineering role-set diagnostic contract across the retro template prose, the retro halt condition, verifier pseudocode, fixtures, tests, risk surface, state machine, and contract enumeration. A cited Phase B engineering role set missing any of `peer`, `alignment`, or `adversarial` now emits `missing-role`, including `{peer, peer, alignment}` with adversarial absent; `duplicate-role` is reserved for sets where all three required roles are already present and one or more roles are duplicated (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:531-541`, `626-637`, `815-838`, `1036-1037`, `1296-1305`, `1355-1366`, `1438-1449`, `1685-1708`, `2181-2191`, `2372-2373`). This aligns with P3's strict non-author review-board composition and adversarial-provider invariant plus P4's Peer/Alignment/Adversarial board definition (`frameworks/llm-dev-v1/framework.md:125-137`, `178-192`, `255-258`; `frameworks/llm-dev-v1/playbook.md:536-558`).

SPEC-8 remains closed. The Product branch rejects Product verdicts whose `family:` equals `author_family` while preserving Template 19's allowance that Product may overlap a non-author engineering reviewer family in a separate session (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:269-303`, `607-615`, `891-909`, `966-981`, `1375-1381`, `1460-1472`, `1744-1774`, `2235-2248`, `2366-2368`, `2408`). This matches P3 author-family exclusion and the user-facing extension (`frameworks/llm-dev-v1/framework.md:127-129`, `167-176`) and Template 19's Product-review contract (`frameworks/llm-dev-v1/templates/19-review-board-product.md:18-23`, `118-130`).

The amendment remains patch-shaped and framework-only: it adds P18, canonical labels, a single verifier, ten fixtures, one additive `manifest_version` enum append, and optional `lifecycle_mode`, while keeping product recovery, v1.5 extraction, role-definition changes, and phase-machine changes out of scope (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:27-45`, `108-128`, `1103-1177`, `1474-1537`, `1894-1924`, `3406-3418`). This matches the scope and build-plan constraints (`docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:24-30`, `113-143`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md:25-30`, `167-172`).

## 2. Diagram-architecture cross-reference

SPEC-7 remains closed. The section 10.1 architecture diagram and its component/prose alignment list still include `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml` as first-class internal modified peripheral surfaces (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1983-2000`, `2038-2049`, `2067-2074`, `2087-2100`, `2110-2117`). Direct-run grep confirmed the internal-box count evidence is still present at thirteen.

SPEC-5 remains closed. Template 19 is visually distinct as the third external, read-only dependency in the architecture diagram, and the prose still counts three external boxes (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:2002-2023`, `2050-2066`, `2076-2086`, `2102-2109`). This satisfies Template 12's diagram gate requiring external dependencies to be visually distinct and diagram/prose alignment to be complete (`frameworks/llm-dev-v1/templates/12-spec-author.md:64-74`).

## 3. Roadmap alignment

The spec continues to match the kickoff and build-plan goal: a full lifecycle framework amendment that closes ambiguous framework-use wording, hollow closure artifacts, weak incident-input durability, and missing lifecycle-backing verification without bundling product recovery (`docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:18-38`, `68-89`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md:17-30`, `79-96`).

The eight named template/doctrine targets, the new `scripts/verify-lifecycle-claim.sh`, and ten regression fixtures still match the build-plan implementation clusters (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md:97-149`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:60-106`, `1796-1876`).

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|
| SPEC-6 r9 diagnostic normalization | `framework.md:125-137`, `178-192`, `255-258`; spec `531-541`, `626-637`, `815-838` | Yes | direct-run: old phrase `duplicate role with no other role of (a|the) missing type` returned zero hits; `adversarial absent` returned hits at spec `537`, `633`, `828`, `1297`, and closure text. |
| SPEC-6 original role-set and adversarial-provider closure | `framework.md:127-137`, `178-192`; spec `807-864`, `990-1006`, `1036-1037`, `1355-1374`, `2372-2374` | Yes | Static inspection confirms `role:` and `family:` parsing from cited verdict frontmatter, distinct non-author families, and `same-provider-adversarial` remain intact. |
| SPEC-8 Product author-family exclusion | `framework.md:127-129`, `167-176`; `templates/19-review-board-product.md:18-23`, `118-130`; spec `891-909`, `966-981`, `1744-1774`, `2366-2368` | Yes | direct-run grep for `author-family-in-product-review` returned the expected cross-surface hits; legacy Product-author-family allowance search found only a `MUST NOT` statement and historical closure text. |
| SPEC-7 diagram/prose closure | `templates/12-spec-author.md:64-74`; spec `1983-2000`, `2038-2049`, `2102-2117` | Yes | direct-run grep for `thirteen|13 internal` and for `Three external boxes|three external boxes` returned the expected section 10.1/A.5/closure hits. |
| SPEC-5 Template 19 external dependency | `templates/12-spec-author.md:64-74`; spec `2017-2021`, `2053-2066`, `2102-2109`, `2445` | Yes | Template 19 remains a read-only external dependency with distinct border/prose count alignment. |
| SPEC-1 release discipline and backward compatibility | `framework.md:823-841`; spec `1103-1177`, `1312-1327`, `1478-1484`, `1530-1537`, `2301`, `2404-2405` | Yes | `"1.4.1"` is specified as one additive enum append; pre-v1.4.1 manifests remain valid and `lifecycle_mode` stays optional. |
| SPEC-2 Template 19 frontmatter shape | `templates/19-review-board-product.md:118-130`; spec `574-581`, `876-887`, `2445` | Yes | The verifier checks `role: product`, `status: completed`, and does not require a Product verdict `lens` field. Old `role: review-board-product, lens: product` mentions are historical defect/closure text only. |
| SPEC-3 Template 12 contract-enumeration anchors | `templates/12-spec-author.md:131-153`, `189-202`; spec `2284-2431` | Yes | direct-run awk over section 11 anchor-type column returned no non-Template-12 anchor types. |
| SPEC-4 author-family-bypass fixture wiring | `framework.md:127-129`; spec `807-814`, `1035`, `1292-1295`, `1428-1437`, `2356-2357`, `2383`, `2397` | Yes | Author-family resolution/exclusion and `lifecycle-claim-author-family-bypass.md` remain wired. |
| DB-1 verify-all integration | spec `1063-1072`, `1331-1336`, `1913-1917`, `2387` | Yes | direct-run grep for `checks=` confirmed the spec still says the verifier is not inserted into the generic `checks=( ... )` array. |
| DB-2 Product cardinality narrowing | `framework.md:167-176`; `playbook.md:552-558`; spec `562-590`, `865-875`, `1615-1648`, `2675-2681` | Yes | Per-executed-board cross-check remains conditional on `--manifest`; the unconditional gate remains the >=1 Phase B Product verdict floor plus D.2 Product verdict when `user_facing: true`. |
| P5 evidence-weighted consensus support | `framework.md:268-278`; spec `51-56`, `1401-1472`, `1783-1790` | Yes | Risk/test surfaces preserve evidence-backed attack paths rather than vote-count approval. |
| P14 model-selection/orchestrator-family rule | `framework.md:400-447`; `playbook.md:752-779` | Yes | direct-run `rg` found no hardcoded model selection, `expected_model`, `--model`, or orchestrator-family dispatch literals in the spec. |

## 5. Backward compatibility

No backward-compatibility blocker found. The spec preserves v1.0.0-v1.4.0 manifest validity by keeping existing `manifest_version` entries unchanged, appending only `"1.4.1"`, adding `lifecycle_mode` as an optional top-level field, and avoiding schema-level cross-field invariants (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1113-1177`, `1478-1484`, `1530-1537`). That aligns with release-discipline enum widening (`frameworks/llm-dev-v1/framework.md:823-841`).

## 6. Consistency check

No prior-round closure regression found. A-r4 SPEC-1 through SPEC-4, A-r5 DB-2/fixture-count cleanup, A-r6 SPEC-5/SPEC-6, A-r7 SPEC-7, A-r8 SPEC-8, and A-r9 SPEC-6 diagnostic normalization are mutually consistent in the current text. Section 11 still covers the new diagnostics and fixtures with Template-12-approved anchors (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:2297-2417`).

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|
| None found. | n/a | n/a | n/a |

## 8. Issues found

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| None | No alignment blockers found. | n/a | n/a | direct-run, static-inspection | n/a |

### Should-fix

None.

### Minor

None.

## 9. Verdict

Approve.

## 10. Notes

Review was limited to framework alignment; no Product-lens review was performed because this deliverable is framework-only and not user-facing. I did not edit the spec or implementation files. The r9 closure is verified as a prose-only diagnostic-semantics normalization: no new principle, phase-machine change, fixture, diagnostic, verifier rule, schema field, or contract-enumeration row is introduced by A-r9.
