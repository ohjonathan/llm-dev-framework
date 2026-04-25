---
id: framework-integrity-remediation-B.1-r7-codex-alignment
deliverable_id: framework-integrity-remediation
phase: B.1
round: r7
role: alignment
family: codex
evidence_labels_used: [direct-run]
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
status: completed
---

# Alignment Review — framework-integrity-remediation / B.1 / codex

## 1. Architecture compliance

Needs Fixes. The main lifecycle-backing architecture is aligned with the kickoff requirement to reject hollow framework-lifecycle claims: the spec creates `scripts/verify-lifecycle-claim.sh`, enumerates ten fixtures, wires fixture regression into `verify-all.sh`, and preserves the patch boundary (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:85`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:745`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:982`, `docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:25`).

Blocking deviation: §4.9 explicitly disables author-family exclusion for Product verdicts and says the Product family may be the author family (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:901`). That conflicts with P3's author-family exclusion for review boards and with the Product extension, which only permits Product overlap with one of the non-author engineering reviewer families (`frameworks/llm-dev-v1/framework.md:127`, `frameworks/llm-dev-v1/framework.md:167`, `frameworks/llm-dev-v1/templates/19-review-board-product.md:18`, `frameworks/llm-dev-v1/playbook.md:536`).

## 2. Diagram-architecture cross-reference

SPEC-7 closure verified. The current §10.1 diagram includes the three previously prose-only Phase C modified files as internal diagram components: `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml` (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1845`). The alignment list repeats all three with prose references and explains their sub-cluster placement (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1902`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1931`). The data-flow and external/internal prose also accounts for the three surfaces and keeps the internal-box count at thirteen (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1940`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1966`). This satisfies Template 12's diagram/prose gate (`frameworks/llm-dev-v1/templates/12-spec-author.md:64`).

SPEC-5 closure verified. Template 19 remains shown as a read-only external dependency in the architecture diagram (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1866`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1881`), and the prose still enumerates three external dependencies including Template 19 (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1917`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1966`).

## 3. Roadmap alignment

Mostly aligned with the Phase 0 plan. The spec stays within the kickoff's framework-only scope and the scope proposal's patch-class boundary (`docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:18`, `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:22`). It maps the build plan §6 clusters to the eight doctrine/template targets plus the Cluster D verifier surface (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md:97`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1678`). The Product-author-family exception is not roadmap-authorized; it weakens P3 rather than merely implementing the build plan.

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|
| SPEC-7: §10.1 diagram and alignment list include `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml`. | Template 12 diagram gate: `templates/12-spec-author.md:64`; spec focus | Yes | Diagram: `spec-v1.0.md:1845`; list: `spec-v1.0.md:1902`; prose: `spec-v1.0.md:1940`; direct-run `rg` confirmed all three hits. |
| SPEC-6: Phase B backing check parses `role:` and requires peer/alignment/adversarial from distinct non-author families. | P3/P4: `framework.md:127`, `framework.md:255` | Yes | Pseudocode: `spec-v1.0.md:785`; fixture semantics: `spec-v1.0.md:962`; tests: `spec-v1.0.md:1222`; state machine: `spec-v1.0.md:2045`. |
| SPEC-6: adversarial verdict provider must differ from author provider for FL backing. | P3 adversarial-family invariant: `framework.md:178` | Yes | Pseudocode: `spec-v1.0.md:801`; fixture: `spec-v1.0.md:963`; test: `spec-v1.0.md:1226`; state machine: `spec-v1.0.md:2058`. |
| SPEC-5: Template 19 is a visually distinct read-only external dependency and prose count matches. | Template 12 external dependency gate: `templates/12-spec-author.md:68`; Template 19 shape: `templates/19-review-board-product.md:18` | Yes | Diagram/prose: `spec-v1.0.md:1866`, `spec-v1.0.md:1917`, `spec-v1.0.md:1966`. |
| P3 author-family exclusion applies to review boards, including user-facing Product extension. | `framework.md:127`; `framework.md:167`; `templates/19-review-board-product.md:18`; `playbook.md:552` | No | Spec disables author-family exclusion for Product verdicts and allows author-family Product review: `spec-v1.0.md:901`. |
| P14 model-selection/orchestrator-family rule not widened. | `framework.md:400`; `templates/02-phase-dispatch-handoff.md:267` | Yes | Spec adds only `MODE_LABEL` to Template 02 and explicitly preserves the external dispatch contract: `spec-v1.0.md:415`, `spec-v1.0.md:444`. |
| Amendment boundary: patch class only, no schema rework beyond `manifest_version` enum append + optional `lifecycle_mode`. | Scope proposal: `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:24`, `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:113`; build plan release guard: `build-plan.md:167` | Yes | Spec scope and schema sections: `spec-v1.0.md:123`, `spec-v1.0.md:1029`; compatibility: `spec-v1.0.md:1382`. |
| Build plan §6 cluster boundaries and kickoff mechanical-verifier requirement. | Kickoff: `kickoff.md:25`; build plan: `build-plan.md:97` | Yes | Spec cluster mapping and allowlists: `spec-v1.0.md:62`, `spec-v1.0.md:1678`, `spec-v1.0.md:1701`. |
| Template 12 §11 surface enumeration uses only approved anchor types. | `templates/12-spec-author.md:131` | Yes | §11 table spans `spec-v1.0.md:2131`; direct-run parser found 114 rows and zero disallowed anchor types. |
| v1.4.1 release-line stamp and backwards compatibility for v1.0.0-v1.4.0 manifests. | Release discipline: `framework.md:823`; scope open question: `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:138` | Yes | Target and compatibility: `spec-v1.0.md:9`, `spec-v1.0.md:1107`, `spec-v1.0.md:1382`, `spec-v1.0.md:1436`. |

## 5. Backward compatibility

Schema compatibility is aligned. The spec limits schema edits to appending `"1.4.1"` to `manifest_version` and adding optional top-level `lifecycle_mode`, with the `required:` list unchanged (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1029`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1091`). It also explicitly guarantees v1.0.0-v1.4.0 manifests continue to validate (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1436`). This matches framework release discipline requiring enum widening for a release bump (`frameworks/llm-dev-v1/framework.md:823`).

The Product-author-family verifier exception is a compatibility-risk in the other direction: it would bless future user-facing lifecycle claims that P3 would reject.

## 6. Consistency check

A-r4/A-r5/A-r6 closures did not regress on the named surfaces I re-tested: SPEC-1 release/enum handling remains present, SPEC-3 §11 anchor types are Template-12-compliant, SPEC-5 Template 19 remains in the diagram/prose, SPEC-6 role/provider checks are present, and SPEC-7 is closed in the current diagram and alignment list.

The new blocker is a Product-lens/P3 consistency defect: the spec correctly quotes Template 19's "same as one of the three engineering families" permission in one place (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:293`), but later expands that permission to allow the Product family to be the author family (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:901`). The governing docs do not authorize that expansion.

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|
| §4.9 turns off P3 author-family exclusion for Product verdicts and allows Product family to equal `author_family`. | No | P3 excludes author family from reviewing its artifact and Template 19 only permits Product overlap with one of the three engineering reviewer families (`framework.md:127`, `framework.md:167`, `templates/19-review-board-product.md:18`). | blocking |

## 8. Issues found

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| A-1 | The verifier contract allows an author-family Product verdict to back a user-facing `framework lifecycle` claim. This collapses Product review independence: Product may overlap a non-author engineering reviewer family, but the author family is still excluded from reviewing its own artifact. | `framework.md:127` (author family excluded), `framework.md:167` (Product may be same as one of the three engineering families), `templates/19-review-board-product.md:18` (same Template 19 permission), `playbook.md:536` (one author plus three non-author families; Product may overlap engineering). | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:901` | direct-run static inspection of current spec and governing docs | Remove the sentence allowing Product family to be the author family. In §4.9/§4.6/§10.2/§11, make `validate-FL-product` parse Product verdict `family:` and reject `family == author_family`; provider-distinctness can remain off for Product. Add a regression fixture or self-test for author-family Product verdict rejection. |

### Should-fix

None.

### Minor

None.

## 9. Verdict

Needs Fixes

## 10. Notes

Review was direct-run: I regenerated the Ontos map, read the required framework/template/plan/spec files, used `nl -ba`, `rg`, `git diff --numstat efc4f12`, `git ls-files`, and a small parser over §11 anchor types. I did not edit the spec or consolidate verdicts. Product-lens review was not performed because this deliverable is framework-only and not user-facing.
