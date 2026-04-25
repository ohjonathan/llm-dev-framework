---
id: framework-integrity-remediation-B.1-r8-codex-alignment
deliverable_id: framework-integrity-remediation
phase: B.1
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

# Alignment Review — framework-integrity-remediation / B.1 r8 / codex

## 1. Architecture compliance

SPEC-8 closure is verified. The current spec applies P3 author-family exclusion to Product verdicts in the P18 user-facing paragraph, including the `author-family-in-product-review` diagnostic (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:269-303`). That matches P3's universal non-author rule (`frameworks/llm-dev-v1/framework.md:125-128`) and the user-facing Product extension (`frameworks/llm-dev-v1/framework.md:167-176`; `frameworks/llm-dev-v1/playbook.md:536-557`; `frameworks/llm-dev-v1/templates/19-review-board-product.md:18-23`).

The amendment boundary remains patch-shaped: the spec is framework-only, keeps product recovery out of scope, appends only `"1.4.1"` plus optional `lifecycle_mode`, and avoids role/phase-machine changes (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:27-45`, `123-128`, `1458-1468`, `1780-1858`).

## 2. Diagram-architecture cross-reference

SPEC-7 closure is preserved. The §10.1 diagram and prose both include `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml` as first-class internal components (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1963-1982`, `2020-2031`, `2049-2056`, `2084-2099`).

SPEC-5 closure is also preserved: Template 19 remains a visually distinct read-only external dependency, and the prose still counts three external boxes (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1984-2005`, `2035-2048`, `2084-2090`).

## 3. Roadmap alignment

The spec matches the kickoff and scope/build-plan boundary: full lifecycle amendment, framework-only, no product recovery, no v1.5 extraction, and a mechanical lifecycle-backing verifier (`docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:18-38`, `68-89`; `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:24-30`, `93-111`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md:17-30`, `132-146`).

The eight named doctrine/template targets, the new `scripts/verify-lifecycle-claim.sh`, and the ten regression fixtures match the build-plan cluster boundaries (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md:99-146`; `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1796-1858`).

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|
| P3 non-author review + user-facing Product extension applies to Product verdicts | `framework.md:125-128`, `framework.md:167-176`, `playbook.md:536-557`, `templates/19-review-board-product.md:18-23` | Yes | Spec requires Product `family:` parsing across Phase B + D.2 Product verdicts and rejects `family == author_family` with `author-family-in-product-review` (`spec:873-890`, `948-963`). |
| SPEC-8 retro halt condition exists | P3 sources above | Yes | Template 08 retro halt list rejects any cited Product verdict carrying `family: <author_family>` (`spec:591-610`). |
| SPEC-8 tests and risk coverage exist | Template 12 test strategy expectations (`templates/12-spec-author.md:47-48`, `131-153`) | Yes | Seventh negative self-test and Risk #10 are present (`spec:1357-1363`, `1726-1763`); Risk #7 no longer permits Product author-family overlap (`spec:1659-1665`). |
| SPEC-8 §11 contract coverage includes the new diagnostic | Template 12 §11 (`templates/12-spec-author.md:131-153`) | Yes | §11 includes `Product author-family exclusion (P3)`, `author-family-in-product-review`, and the seventh self-test row (`spec:2348-2350`, `2390`, `2398`). |
| SPEC-6 role-set + adversarial-provider invariant exists | P3/P4 (`framework.md:125-137`, `framework.md:178-192`, `framework.md:255-258`) | Partially | Core checks exist (`spec:805-829`, `972-988`) and fixtures are enumerated (`spec:1018-1019`), but A-1 below blocks diagnostic alignment between pseudocode and fixture/test expectations. |
| SPEC-1 release enum widening remains additive | Release discipline (`framework.md:823-835`) | Yes | `"1.4.1"` append and pre-v1.4.1 compatibility are explicit (`spec:1085-1159`, `1458-1468`, `1512-1521`). |
| SPEC-2 Template 19 shape remains aligned | Template 19 (`templates/19-review-board-product.md:18-23`) | Yes | Product verdict checks use `role: product`, `status: completed`, and no `lens` field (`spec:858-869`, `1015`, `2347`, `2427`). |
| SPEC-3 §11 anchor types comply with Template 12 | Template 12 (`templates/12-spec-author.md:146-153`) | Yes | §11 states and uses only approved anchor types (`spec:2266-2277`, `2400-2413`). |
| SPEC-4 author-family bypass fixture remains wired | P3 (`framework.md:125-128`) | Yes | `lifecycle-claim-author-family-bypass.md` remains enumerated and mapped to a regression test (`spec:1017`, `1836-1838`, `2365`, `2379`). |

## 5. Backward compatibility

No schema-level breaking change found. The spec keeps the six prior `manifest_version` entries valid, appends `"1.4.1"` only, and makes `lifecycle_mode` optional (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1095-1159`, `1458-1468`, `1512-1521`). This aligns with release discipline requiring enum widening for a bundle-version bump (`frameworks/llm-dev-v1/framework.md:823-835`).

## 6. Consistency check

SPEC-8 is closed, but SPEC-6 has a current-text consistency defect. The verifier pseudocode says the `{peer, peer, alignment}` shape emits `duplicate-role`, while the fixture table, §6 integration test, and Phase D attack surface all say the same missing-adversarial shape emits `missing-role` (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:813-816`, `1018`, `1278-1280`, `1420-1429`). Because the user specifically required the A-r6 fixtures to remain aligned to §4.9 pseudocode, this is a blocker.

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|
| §4.9 diagnostic contract for duplicate-vs-missing roles conflicts with §4.10 and §6 test expectations for the same `{peer, peer, alignment}` input. | No overriding authority cited. | Template 12 implementability/test-surface requirements (`templates/12-spec-author.md:42-48`, `131-153`). | blocking |

## 8. Issues found

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| A-1 | SPEC-6 regression fixture is not aligned to §4.9 pseudocode. §4.9 assigns `{peer, peer, alignment}` to `duplicate-role`, while §4.10, §6, and the Phase D attack surface expect that same missing-adversarial shape to fail with `missing-role`. A Phase C author cannot implement both contracts. | Template 12 requires the technical design and tests to be implementable/verifiable without guessing (`templates/12-spec-author.md:42-48`) and requires enum/test surfaces to resolve to implementation anchors (`templates/12-spec-author.md:131-153`). P3/P4 define the three engineering roles being enforced (`framework.md:125-137`, `framework.md:255-258`). | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:813-816`, `1018`, `1278-1280`, `1420-1429` | direct-run | Normalize the diagnostic contract. Recommended: §4.9 should say any role-set missing `peer`, `alignment`, or `adversarial` emits `missing-role`; `duplicate-role` is reserved for extra duplicate role entries when all required roles are already present, matching the §6 fifth negative self-test. |

### Should-fix

None.

### Minor

None.

## 9. Verdict

Needs Fixes

## 10. Notes

- SPEC-8 closure verified first and not carried as a blocker.
- No Product-lens review was added because this deliverable is framework-only and not user-facing.
- Evidence is direct-run line-number inspection with `nl`, `rg`, and current on-disk spec text only; prior B.1/B.3 artifacts were not used as load-bearing inputs.
