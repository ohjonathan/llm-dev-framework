---
id: framework-integrity-remediation-B.1-r6-codex-alignment
deliverable_id: framework-integrity-remediation
phase: B.1
round: r6
role: alignment
family: codex
evidence_labels_used: [direct-run]
reference_documents_consulted:
  - frameworks/llm-dev-v1/templates/04-review-board-alignment.md
  - frameworks/llm-dev-v1/framework.md
  - frameworks/llm-dev-v1/playbook.md
  - docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
  - docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
  - frameworks/llm-dev-v1/templates/12-spec-author.md
  - frameworks/llm-dev-v1/templates/19-review-board-product.md
status: completed
---

# Alignment Review — framework-integrity-remediation / B.1 r6 / codex

## 1. Architecture compliance

Approved. The current spec under review is the on-disk artifact at 2,836
lines and matches the stated round-6 diff posture (`+1451 / -270` versus
`efc4f12` by `git diff --numstat`); I did not normalize it back to the
original commit.

The spec stays inside the approved patch-class framework-amendment boundary:
it adds P18, canonical mode labels, eight doctrine/template edits, one
verifier, ten fixtures, `verify-all.sh` fixture wiring, and only two additive
schema edits (`manifest_version` enum append + optional `lifecycle_mode`)
without changing roles, the phase state machine, or existing verifier
signatures (`framework-integrity-remediation-spec-v1.0.md:27-45`,
`:62-106`, `:123-128`). That aligns with the kickoff goal to add mechanical
lifecycle-backing rejection (`docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:25-37`),
the scope proposal's patch-class posture (`docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:22-31`),
and the build plan's cluster boundaries (`framework-integrity-remediation-build-plan.md:97-148`).

## 2. Diagram-architecture cross-reference

SPEC-5 closure verified. Template 19 is now visible inside the architecture
diagram's double-colon external-dependency region, and the verifier's
read-only frontmatter-validation flow to Template 19 is shown
(`framework-integrity-remediation-spec-v1.0.md:1794-1865`). The prose
alignment list names Template 19 as the third external consumed reference and
states that it is read-only and not edited (`:1868-1896`). The data-flow prose
states that `verify-lifecycle-claim.sh` reads Template 19's documented
frontmatter shape when validating Product verdicts (`:1898-1909`). The
external-component count is now three and includes Template 19
(`:1911-1918`).

This matches Template 19's governing shape: Product applies only to
`user_facing: true` Phase B.1 / B.2 / D.2 boards and may overlap an
engineering family in a separate session (`templates/19-review-board-product.md:18-23`);
its output frontmatter uses `role: product`, `family`, `evidence_labels_used`,
and `status`, with no `lens` field (`templates/19-review-board-product.md:118-130`).

## 3. Roadmap alignment

Aligned. The spec implements the kickoff's narrow framework-remediation goal
without bundling product recovery (`docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md:18-23`,
`:68-89`). It maps directly to the scope proposal's four admitted clusters:
canonical lifecycle labels, closure discipline, incident-input durability, and
mechanical lifecycle-backing enforcement
(`docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:32-112`).

The spec also matches build plan §6: the eight named doctrine/template targets
are enumerated as Phase C MAY-edit files (`framework-integrity-remediation-spec-v1.0.md:1678-1700`);
Cluster D is limited to `scripts/verify-lifecycle-claim.sh`, `verify-all.sh`,
ten lifecycle fixtures, the D.6 helper fixture, and the additive manifest
edits (`:1701-1740`). That corresponds to build plan Cluster 1, 2, and 3
target surfaces (`framework-integrity-remediation-build-plan.md:97-148`).

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|
| SPEC-5: Template 19 appears as a read-only external dependency; verifier read/validation flow shown; external count updated | Template 19 user-facing/product contract: `templates/19-review-board-product.md:18-23`, `:118-130`; alignment diagram requirement via Template 04: `templates/04-review-board-alignment.md:93-95` | Yes | Diagram shows read-only validation and Template 19 in external block: `spec:1847-1865`; alignment list: `spec:1883-1896`; data-flow: `spec:1902-1907`; count: `spec:1911-1918`. |
| SPEC-6: Phase B backing check parses `role:` and requires peer/alignment/adversarial from distinct non-author families | P3/P4 require three distinct non-author family verdicts and Peer/Alignment/Adversarial roles: `framework.md:125-138`, `:255-264`; playbook strict board composition: `playbook.md:536-558` | Yes | P18 proposed rule: `spec:250-267`; retro schema/prose: `spec:467-481`, `:518-544`; verifier pseudocode: `spec:785-800`, `:916-926`; state machine: `spec:1982-1992`. |
| SPEC-6: adversarial verdict provider differs from author provider | P3 adversarial-family invariant: `framework.md:178-184` | Yes | P18 proposed rule: `spec:253-264`; verifier pseudocode: `spec:801-815`, `:927-932`; state machine: `spec:1995-2006`. |
| SPEC-6 regression coverage includes missing-role and same-provider-adversarial bypasses | Build plan requires structural invalidity failures, not mere presence checks: `framework-integrity-remediation-build-plan.md:141-148` | Yes | Ten-fixture table includes `lifecycle-claim-missing-role.md` and `lifecycle-claim-same-provider-adversarial.md`: `spec:934-963`; test strategy includes both fixtures and negative self-tests: `spec:1218-1231`, `:1281-1300`; adversarial attacks #7/#8 exercise the same bypasses: `spec:1357-1378`. |
| P5 evidence-weighted consensus remains intact | `framework.md:268-279` | Yes | Spec adds mechanical checks and reviewer attack obligations without weakening evidence/blocker preservation; high-risk Phase D attack posture is explicit: `spec:51-56`, `:1447-1455`. |
| P14 model-selection / orchestrator-family rule not disturbed | `framework.md:400-447`; playbook external-family dispatch rules: `playbook.md:618-658`, `:749-764` | Yes | Spec does not add cross-provider model pins or dispatch-model selection; touched surfaces are doctrine/templates/verifier/schema only: `spec:1678-1740`, exclusion list `spec:1742-1788`. |
| Amendment remains patch-shaped and framework-only | Scope proposal: `docs/proposals/2026-04-24_framework-integrity-remediation-scope.md:22-31`, `:113-144`; build plan release guard: `framework-integrity-remediation-build-plan.md:167-172` | Yes | Spec patch boundary, release line, and out-of-scope list are consistent: `spec:27-45`, `:108-128`, `:1107-1126`, `:1659-1788`. |
| §11 contract enumeration covers surfaces with Template-12-compliant anchors | Template 04 requires §11 enumeration for specs: `templates/04-review-board-alignment.md:41-48`; Template 12 allowed anchors: `templates/12-spec-author.md:131-153` | Yes | §11 table covers enum/test/schema/verifier surfaces: `spec:2068-2197`; direct extraction of the last column found only `cli-flag`, `deferred`, `function`, `schema-field`, and `test` after excluding header rows; §11 summary confirms Template 12 compliance: `spec:2198-2211`. |
| v1.4.1 release-line stamp follows release discipline | `framework.md:823-841`; build plan §9: `framework-integrity-remediation-build-plan.md:167-172` | Yes | Spec appends `"1.4.1"` and keeps pre-merge release SHA mechanics separate: `spec:39-44`, `:1029-1059`, `:1107-1126`. |

## 5. Backward compatibility

Backward compatibility is preserved. The schema work is explicitly additive:
`"1.4.1"` is appended to the existing `manifest_version` enum and the six
prior entries remain unchanged (`framework-integrity-remediation-spec-v1.0.md:1039-1048`);
`lifecycle_mode` is optional, not added to `required`, and cross-field checks
live in the verifier rather than schema invariants (`:1061-1103`). The
migration and compatibility sections state that v1.0.0 through v1.4.0
manifests continue to validate (`:1384-1390`, `:1436-1441`). That satisfies
framework release discipline's requirement that a new bundle version be present
in the manifest enum (`framework.md:823-841`) while avoiding a schema break.

## 6. Consistency check

No conflicts found with the current framework/playbook doctrine. P3/P4
engineering board requirements, P5 evidence handling, P14 model-selection
exclusion, and the proposed P18 lifecycle-backing layer are internally
consistent in the spec. Product-lens handling remains structural only for
user-facing lifecycle backing and does not add a Product review to this
framework-only B.1 review.

The A-r6 changes also preserve earlier closure boundaries: Template 19 is not
edited (`framework-integrity-remediation-spec-v1.0.md:1782-1788`), the generic
`verify-all.sh` checks array is not extended with a no-arg verifier
invocation (`:982-999`, `:1777-1781`), and the manifest schema work remains
the two additive edits (`:1029-1103`).

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|
| None found. | n/a | n/a | n/a |

## 8. Issues found

### Blocking

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| None | No alignment blockers found. | n/a | n/a | direct-run | n/a |

### Should-fix

None.

### Minor

None.

## 9. Verdict

Approve.

SPEC-5 closure verified. SPEC-6 closure verified.

## 10. Notes

Direct-run checks used for this review included Ontos activation, line-numbered
reads of the required documents, `rg`/`awk` checks over the spec, `wc -l` on
the artifact, and `git diff --numstat efc4f12 --` for the committed-snapshot
comparison. `ontos map` regenerated `Ontos_Context_Map.md` but exited nonzero
because existing repository documents carry invalid metadata statuses/types;
`python3 -m ontos map` is unavailable in this environment. I treated the
generated map and required documents as load-bearing context and did not write
any file except this verdict artifact.
