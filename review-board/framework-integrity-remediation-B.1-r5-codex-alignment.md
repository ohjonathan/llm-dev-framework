---
id: framework-integrity-remediation-B.1-r5-codex-alignment
deliverable_id: framework-integrity-remediation
phase: B.1
round: r5
role: alignment
family: codex
evidence_labels_used: [direct-run]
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

# Alignment Review — framework-integrity-remediation / B.1 / codex

## 1. Architecture compliance

Two alignment blockers remain in the current spec text.

First, the architecture diagram no longer matches the prose for the read-only Template 19 dependency. The prose names `templates/19-review-board-product.md` as an external consumed reference for Product verdict validation, but the architecture diagram omits that component and then says there are only two external boxes. Template 12 makes diagram/prose parity a hard gate.

Second, the proposed lifecycle verifier does not fully preserve P3/P4 review-board structure. It specifies author-family exclusion and `>=3` distinct non-author families, but it does not require the cited Phase B verdict set to contain the required Peer, Alignment, and Adversarial roles, and its provider check is only "at least one provider-distinct family" rather than "the Adversarial family must not share provider with the author family." That is weaker than the governing P3/P4 doctrine for a framework-lifecycle claim.

## 2. Diagram-architecture cross-reference

Blocking mismatch found. The diagram at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1524`-`1585` does not include Template 19, while the prose at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1603`-`1611` says Template 19 is a read-only external consumed reference. The prose at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1623`-`1626` also says there are exactly two external boxes, excluding Template 19.

Direct-run check: `sed -n '1524,1586p' ...spec-v1.0.md | rg -n "templates/19|review-board-product|Product"` returned no hits.

## 3. Roadmap alignment

The spec remains aligned with the narrow amendment envelope in the kickoff and scope proposal: it is framework-only, excludes johnny-os product recovery, adds the lifecycle-backing verifier, and confines schema work to the additive `manifest_version` enum append plus optional `lifecycle_mode` field.

The release-line recommendation is also aligned with the build plan's patch-shape constraint: `target_release: v1.4.1` is paired with an explicit halt/re-scope condition if Phase B/D evidence shows drift past patch class.

The remaining blockers are not scope expansion issues; they are fidelity defects in the current spec's diagram and P3/P4 lifecycle-verifier contract.

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|
| Template 04 alignment review must treat approved-doc deviations as issues and cite artifact + authority lines. | `templates/04-review-board-alignment.md:28`-`31`, `64`-`66` | Yes | This review cites each blocker to governing docs and spec lines. |
| Spec diagrams must match prose; mismatches are structural blockers. | `templates/12-spec-author.md:64`-`74`; `templates/04-review-board-alignment.md:93`-`95` | No | A-1: Template 19 is prose-listed but absent from the architecture diagram. |
| P3 review boards require three distinct non-author family verdicts per round, with Peer/Alignment/Adversarial roles. | `framework.md:125`-`137`; `framework.md:255`-`258`; `playbook.md:536`-`550` | No | A-2: verifier spec checks family count but not required role-set completeness. |
| P3 v1.2+ adversarial-family invariant requires the adversarial provider to differ from the author provider. | `framework.md:178`-`192` | No | A-2: spec only requires at least one provider-distinct family in the set. |
| P5 evidence-weighted consensus is preserved by requiring canonical verdict and D.6 backing artifacts rather than vote arithmetic. | `framework.md:268`-`279` | Yes | Spec requires Phase B canonical, Phase D.3 canonical, D.5 verifier, and D.6 gate paths at `spec-v1.0.md:183`-`188`, `430`-`448`. |
| P14 forbids hardcoded model-version selection for other provider families. | `framework.md:400`-`407`; `playbook.md:749`-`770` | Yes | Direct-run `rg` found no literal model-version pins, `expected_model`, or `--model` assignments in the spec. Family names are examples, not model-version selections. |
| Patch boundary excludes product recovery, v1.5 extraction, and schema rework beyond `manifest_version` + optional `lifecycle_mode`. | `scope.md:13`-`21`, `108`-`126`; `build-plan.md:19`-`25`, `153`-`172` | Yes | Spec scope and exclusions match at `spec-v1.0.md:58`-`126`, `1397`-`1518`. |
| Cluster boundaries match build plan §6. | `build-plan.md:99`-`139` | Yes | Spec clusters map to doctrine/label cleanup, archive/incident governance, and mechanical enforcement at `spec-v1.0.md:62`-`104`. |
| Kickoff goal requires a mechanical lifecycle-backing check rejecting hollow framework-lifecycle claims. | `kickoff.md:24`-`37` | Partially | The verifier covers hollow/missing fields and D.6, but A-2 leaves a malformed review-board composition path. |
| Template 19 Product verdict shape is `role: product`, `status: completed | halted`, no output `lens` field. | `templates/19-review-board-product.md:118`-`130` | Yes | Spec aligns Product checks to `role: product`, `status: completed`, no `lens` field at `spec-v1.0.md:488`-`491`, `715`-`721`, `1888`-`1890`. |
| SPEC-1 carry-forward: `manifest_version` enum widening closure. | `framework.md:823`-`841` | Verified | Spec appends `"1.4.1"` only and preserves v1.0.0-v1.4.0 compatibility at `spec-v1.0.md:879`-`952`, with tests at `1075`-`1090`. |
| SPEC-2 carry-forward: Product-verdict shape matches Template 19. | `templates/19-review-board-product.md:118`-`130` | Verified | Spec now validates Template 19's real output shape; no Template 19 amendment is proposed. |
| SPEC-3 carry-forward: §11 anchor types are Template-12-approved. | `templates/12-spec-author.md:146`-`153`, `199`-`202` | Verified on anchor-type allowlist | Direct-run awk over §11 found zero anchor types outside `function`, `class`, `method`, `cli-flag`, `exception`, `schema-field`, `test`, `deferred`. |
| SPEC-4 carry-forward: P3 author-family exclusion in verifier. | `framework.md:127`-`137` | Verified for author-family exclusion only | Spec adds `author_family`, cross-checks against spec/manifest, and rejects `author-family-in-review` at `spec-v1.0.md:462`-`528`, `683`-`698`, `785`-`792`, plus fixture at `816`. A-2 covers the remaining role/provider P3 gap. |

## 5. Backward compatibility

No backward-compatibility blocker found. The schema plan is additive: append `"1.4.1"` without reordering/removing existing enum values, add optional `lifecycle_mode`, and keep `required:` unchanged. The spec explicitly requires pre-v1.4.1 manifests stamping `"1.0.0"` through `"1.4.0"` to continue validating.

The verifier is not inserted into the no-argument `checks=( ... )` array, so existing `verify-all.sh` behavior is not broken by a usage-error invocation path.

## 6. Consistency check

The current spec is consistent with the amendment boundary, release-line posture, Template 19 frontmatter shape, Product-lens non-applicability to this framework-only deliverable, and the eight-fixture count after the A-r5 cleanup.

The two inconsistencies are localized:

- the architecture diagram does not include all components named in prose;
- the lifecycle-verifier contract is weaker than P3/P4 for Phase B review-board composition.

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|
| Template 19 consumed-reference prose is absent from the architecture diagram and external-box count. | No override cited | `templates/12-spec-author.md:64`-`74`; `templates/04-review-board-alignment.md:93`-`95` | blocking |
| Lifecycle verifier accepts a weaker Phase B verdict structure than P3/P4 require unless a separate manifest/gate happens to catch it. | No override cited | `framework.md:125`-`137`, `178`-`192`, `255`-`258`; `playbook.md:536`-`550` | blocking |

## 8. Issues found

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| A-1 | Architecture diagram/prose mismatch: Template 19 is listed as a read-only external consumed reference in prose, but the architecture diagram omits it and says only two external boxes exist. | `templates/12-spec-author.md:64`-`74`; `templates/04-review-board-alignment.md:93`-`95` | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1524`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1603`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1623` | direct-run | Add `templates/19-review-board-product.md` to the architecture diagram as a visually distinct read-only external dependency, show the verifier's read/validation flow to it, and update the external-box count/prose. |
| A-2 | P3/P4 lifecycle-verifier gap: `phase_b_family_verdicts` validation requires `>=3` distinct non-author families and only "at least one provider-distinct family," but does not require one Peer, one Alignment, and one Adversarial verdict, and does not enforce that the Adversarial provider differs from the author provider. A malformed board with duplicate/missing roles, or same-provider adversarial plus another provider-distinct non-adversarial reviewer, can satisfy the spec's stated verifier rule. | `framework.md:125`-`137`; `framework.md:178`-`192`; `framework.md:255`-`258`; `playbook.md:536`-`550` | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:679`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:699`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1047`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1815` | direct-run | Specify Phase B verdict role-set validation: parse each cited verdict's `role:` and require the required engineering roles for the executed board/round (`peer`, `alignment`, `adversarial`) with distinct non-author families. Also require the `adversarial` verdict provider to differ from `author_family` for v1.4.1 lifecycle claims, and add/adjust regression coverage for missing-role and same-provider-adversarial cases. |

### Should-fix

None.

### Minor

None.

## 9. Verdict

Needs Fixes

## 10. Notes

No Product-lens review was added or performed. This deliverable is framework-only and not user-facing.

`ontos map` regenerated `Ontos_Context_Map.md` but returned a nonzero exit because of pre-existing document metadata validation errors; the map was still generated with 535 documents. `python3 -m ontos map` was unavailable (`No module named ontos`). This did not block review because the context map and required source documents were readable.
