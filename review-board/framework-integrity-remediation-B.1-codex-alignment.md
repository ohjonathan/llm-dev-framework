---
id: framework-integrity-remediation-B.1-codex-alignment
deliverable_id: framework-integrity-remediation
phase: B.1
role: alignment
family: codex
evidence_labels_used: [direct-run, static-inspection]
reference_documents_consulted:
  - Ontos_Context_Map.md
  - frameworks/llm-dev-v1/templates/04-review-board-alignment.md
  - frameworks/llm-dev-v1/templates/12-spec-author.md
  - frameworks/llm-dev-v1/templates/19-review-board-product.md
  - frameworks/llm-dev-v1/framework.md
  - frameworks/llm-dev-v1/playbook.md
  - docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
  - docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent.yaml
status: completed
---

# Alignment Review - framework-integrity-remediation / B.1 / codex

## 1. Architecture compliance

The spec is aligned with the high-level amendment boundary: it keeps johnny-os product recovery out of scope, targets the framework bundle, and proposes doctrine, template, verifier, and fixture changes consistent with the kickoff and scope proposal. That said, four architecture/compliance deviations block approval:

- **A-1:** The `v1.4.1` release posture omits the manifest-version enum widening required by framework release discipline.
- **A-2:** The Product-verdict validation contract uses a frontmatter shape that contradicts Template 19.
- **A-3:** The §11 contract enumeration checklist uses non-approved anchor types and therefore does not satisfy Template 12 / Template 04.
- **A-4:** The lifecycle verifier does not actually enforce P3's "non-author family" review-board rule for Phase B family verdicts.

## 2. Diagram-architecture cross-reference

The diagrams are present, text-based, and broadly trace the intended component flow. The architecture diagram also carries the Product-verdict frontmatter mismatch from A-2: it names Template 19 as a read-only consumed reference for role/lens/status validation in `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1299-1303`, but Template 19's output frontmatter does not contain the `lens` field and uses `role: product`, not `role: review-board-product` (`frameworks/llm-dev-v1/templates/19-review-board-product.md:118-130`).

## 3. Roadmap alignment

The spec matches the patch-shaped, framework-only posture in the kickoff and scope proposal (`docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:18-23`, `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:24-31`). It also preserves the exclusion of product reset/recovery work (`docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:113-123`; spec at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:98-117`).

The release posture does not align with framework release discipline. Once the spec declares `target_release: v1.4.1`, the release discipline requires the manifest schema enum to include the new version string (`frameworks/llm-dev-v1/framework.md:823-848`). The spec instead says it does not change the manifest schema enum (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:37-40`) and only adds an optional `lifecycle_mode` property (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1174-1176`).

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|
| Review board is three engineering lenses; no Product lens for non-user-facing deliverables. | `frameworks/llm-dev-v1/framework.md:92-94`; `frameworks/llm-dev-v1/playbook.md:552-558`; dispatch intent `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent.yaml:14-17` | Yes | This review is Alignment only. No Product-lens review was performed. |
| Framework use requires full lifecycle, not selected guardrails. | `docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:27-37`; `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:34-58` | Partially | Spec creates canonical labels and a verifier, but A-4 shows the verifier can miss author-family contamination in Phase B verdicts. |
| Mechanical lifecycle-backing check validates structure, not just presence. | `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:93-111`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md:132-148` | Partially | Structure checks are specified, but A-2 and A-4 make valid framework artifacts fail and invalid P3 artifacts pass. |
| Release bump widens `manifest_version` enum. | `frameworks/llm-dev-v1/framework.md:823-848` | No | A-1. Spec targets `v1.4.1` but says it does not change the manifest schema enum. |
| Product verdict shape follows Template 19. | `frameworks/llm-dev-v1/templates/19-review-board-product.md:118-130` | No | A-2. Spec requires `role: review-board-product` and `lens: product`; Template 19 emits `role: product` and no `lens` frontmatter. |
| Spec §11 has implementation anchors using approved anchor types. | `frameworks/llm-dev-v1/templates/04-review-board-alignment.md:41-48`; `frameworks/llm-dev-v1/templates/12-spec-author.md:131-153` | No | A-3. Spec uses anchor types outside the allowed set. |

## 5. Backward compatibility

The optional `lifecycle_mode` field is additive in shape, but the release compatibility claim is incomplete. Framework release discipline says adopters must be able to declare the new release version through the manifest enum (`frameworks/llm-dev-v1/framework.md:828-835`). A `v1.4.1` bundle that adds `lifecycle_mode` but leaves the enum at prior values creates a release that cannot be stamped as `manifest_version: "1.4.1"`.

The Product-verdict frontmatter mismatch is also a compatibility break for user-facing adopters: a valid Template 19 verdict (`role: product`) would be rejected by the new verifier if implemented from the spec's `role: review-board-product` contract.

## 6. Consistency check

The scope, kickoff, and build plan consistently require a narrow framework-only amendment with product recovery excluded. The spec honors that boundary.

The inconsistencies are within framework-governed surfaces:

- Template 19's published Product-verdict contract conflicts with the spec's verifier contract.
- Template 12's §11 anchor contract conflicts with the spec's §11 anchor table.
- P3's non-author family rule conflicts with the spec's weaker Phase B family-verdict verifier rule.
- Release discipline conflicts with the spec's `v1.4.1` target when the spec omits manifest-version enum widening.

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|
| `v1.4.1` release without planned `manifest_version` enum widening. | No | `frameworks/llm-dev-v1/framework.md:823-848` | blocking |
| Product verdict validation requires `role: review-board-product` and `lens: product`, contrary to Template 19. | No | `frameworks/llm-dev-v1/templates/19-review-board-product.md:118-130` | blocking |
| §11 uses non-approved anchor types such as `doc-section`, `doc-list-item`, `fixture`, `diagnostic`, and `script-line`. | No | `frameworks/llm-dev-v1/templates/12-spec-author.md:146-153` | blocking |
| Verifier checks `>=3 distinct families` but does not reject author-family Phase B verdicts. | No | `frameworks/llm-dev-v1/framework.md:125-137`; `frameworks/llm-dev-v1/playbook.md:536-550` | blocking |

## 8. Issues found

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| A-1 | Release discipline requires every bundle-version bump to widen the manifest schema's `manifest_version` enum to the newly released version. The spec declares `target_release: v1.4.1` and says the release ships under `v1.4.1`, but explicitly says it does not change the manifest schema enum and only adds an optional `lifecycle_mode` field. | `frameworks/llm-dev-v1/framework.md:823-848` | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:9`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:37-40`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:781-800`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1174-1176` | direct-run, static-inspection | Either add `manifest_version: "1.4.1"` enum widening, release-stamp verification, and related tests to the spec, or stop declaring this as a `v1.4.1` bundle release until the release-line work is authorized. |
| A-2 | The spec's Product-verdict verifier contract does not match Template 19. Template 19 outputs `role: product` and no `lens` frontmatter field; the spec requires `role: review-board-product`, `lens: product`, and treats that as Template 19's documented shape. Implementing this would reject valid Product verdicts for user-facing deliverables. | `frameworks/llm-dev-v1/templates/19-review-board-product.md:118-130`; `frameworks/llm-dev-v1/framework.md:742-757` | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:448-450`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:642-650`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:724`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1521-1525` | direct-run, static-inspection | Change the verifier contract and fixtures to accept Template 19's real output: `role: product`, `status: completed | halted`, and no required `lens` frontmatter. If a `lens` field or new role is desired, add Template 19 itself to the spec scope and cite authority for changing the Product artifact contract. |
| A-3 | Template 12 requires §11 anchor types to be one of `function`, `class`, `method`, `cli-flag`, `exception`, `schema-field`, `test`, or `deferred`. Template 04 makes missing or unanchored §11 rows blocker-grade for spec reviews. The spec's §11 table uses non-approved anchor types including `doc-section`, `doc-table-row`, `doc-list-item`, `script-line`, `fixture`, `diagnostic`, and compound values like `function + fixture`. | `frameworks/llm-dev-v1/templates/04-review-board-alignment.md:41-48`; `frameworks/llm-dev-v1/templates/12-spec-author.md:146-153` | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1413-1511`, including examples at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1422-1425`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1437-1440`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1478-1489` | direct-run, static-inspection | Rewrite §11 so every row uses approved anchor types. For documentation-only framework changes, anchor the enforcement through tests or schema fields where applicable, mark true non-implementation follow-ons as `deferred` with §9 links, or first amend Template 12 under a separate authorized framework change to allow doc-section anchors. |
| A-4 | P3 requires Phase B review boards to use at least three distinct non-author families, with the author family excluded. The spec's verifier validates `>=3 distinct families` and a loose provider-distinct condition, but does not require an author-family source or reject author-family Phase B verdict files. That would allow a lifecycle claim to pass structural validation despite violating P3. | `frameworks/llm-dev-v1/framework.md:125-137`; `frameworks/llm-dev-v1/playbook.md:536-550` | Canonical-label requirement at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:174-179`; weaker verifier rule at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:627-635`; weaker fixture/test wording at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:719-724`; §11 anchor at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1473-1474` | direct-run, static-inspection | Require the verifier to know the author family, preferably from the manifest or cited Phase A spec/frontmatter, and fail if any Phase B family verdict has the author family. Consider requiring `--manifest` for `framework lifecycle` validation or delegating P3 assignment validation to `verify-p3.sh` when a manifest is available. |

### Should-fix

None beyond the blockers above.

### Minor

None.

## 9. Verdict

Needs Fixes.

The spec should not advance to Phase C until the four blockers above are corrected and re-reviewed.

## 10. Notes

- This was a review-only pass. I did not edit the spec or implementation files.
- Evidence was collected by direct line-numbered inspection (`nl -ba` / `rg`) and static comparison against the governing framework documents.
- Product lens was not applied because the dispatch intent and user instruction identify this deliverable as framework-only and not user-facing.
