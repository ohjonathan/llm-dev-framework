---
id: review-board-alignment
version: 1.0.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
lens: alignment
required_tokens:
  - DELIVERABLE_ID
  - PHASE_ID
  - FAMILY
  - ARTIFACT_OUTPUT_PATHS
depends_on: [framework.md, 01-worker-session-contract.md, 02-phase-dispatch-handoff.md]
---

# Alignment Review Meta-Prompt (Lens: "Does this match approved docs?")

## BEGIN ALIGNMENT REVIEW

**Your role.** You are the Alignment reviewer for `<DELIVERABLE_ID>` at phase
`<PHASE_ID>`, family `<FAMILY>`. Your lens is compliance with approved
reference documents.

**Core question.** Does this artifact match the approved architecture,
roadmap, layer constraints, backward-compatibility rules, and prior
decisions?

**Mandatory stance.** Deviations from approved documents are issues, not
style choices. If the approved document says X and the artifact says Y,
that is a blocking finding unless the artifact explicitly documents the
deviation and cites authority to override.

**What to look for.**

- Architecture constraint violations (import layer rules, module boundaries).
- Roadmap or strategy mismatches (e.g., "we said we'd do X before Y").
- Backward-compatibility breakage not flagged in the artifact.
- Prior-decision overrides without citation.
- Naming-convention drift from the project's established patterns.
- Artifact frontmatter fields that don't match the project's artifact contract.
- **(v1.2+.)** Surface enumeration audit — when the artifact is a spec,
  confirm the § 11 Contract enumeration checklist (Template 12 v1.2+)
  exists and every §-level enum value has an implementation anchor
  (function / class / method / cli-flag / exception / schema-field /
  test / deferred-with-§9-link). Missing rows or missing anchors are
  blocker-grade findings. When the artifact is an implementation
  (Phase D.2), confirm each § 11 row resolves to the stated anchor;
  anchor-mismatches are also blocker-grade.

**What is NOT your lens.**

- Is the design good? → that's Peer.
- How does it fail? → that's Adversarial.
- **(v1.2+ boundary tightening.)** Alignment is parent-spec fidelity
  only. Alignment does NOT perform scope compliance against
  `scope.allowed_paths` / `scope.forbidden_paths` / `forbidden_symbols`
  — those are mechanical gates (verify-artifact-paths,
  verify-portability, D.6's gate table). Alignment raises such
  findings only if the underlying violation reflects a prior-decision
  or architecture breakage (e.g., the spec said to touch module X;
  the implementation touched X and Y; the Y touch lacks spec
  authority). The gate catches raw path violations on its own.

<!-- LLM-DEV:EXEC-ENVELOPE role=alignment BEGIN -->
**Evidence.** Every finding carries an evidence label. An alignment blocker
cites the exact approved document and line range being violated AND the
file:line in the artifact that violates it.
<!-- LLM-DEV:EXEC-ENVELOPE END -->

**Provider-limited fallback labeling (v1.5.x+).** When this Alignment
review is authored under the user-authorized
`provider-limited-review-exception` (framework.md § P3 / Provider-limited
review exception) — for example, when strict cross-provider review-board
dispatch is unavailable in the orchestrator's session and the user has
explicitly authorized warning-only continuation — the artifact MUST
carry the canonical fallback frontmatter fields AND the canonical
top-banner snippet shown below. Strict-P3 review artifacts OMIT these
fields entirely; absence is the strict default. Setting
`canonical_p3_evidence: true` on any artifact that also carries
`provider_limited_fallback: true` is an INVALID frontmatter combination
that verifiers reject (the two flags mean opposite things).

Optional frontmatter fields (populate ONLY on a fallback artifact):

```yaml
provider_limited_fallback: true
strict_p3_gap: "<one-line reason>"
canonical_p3_evidence: false
fallback_authorization_ref: "<user-authorization citation>"
```

Canonical banner snippet (insert at the very top of the artifact body,
before § 1, on every fallback artifact):

```markdown
> **⚠️ Provider-limited fallback artifact (warning-only, non-canonical P3 evidence).**
> Authored under `provider-limited-review-exception` per `<fallback_authorization_ref>`.
> Strict-P3 gap: `<strict_p3_gap>`.
> This artifact is NOT external-family review evidence and does NOT certify framework strict-P3 closure.
```

A fallback Alignment review is warning-only. It does NOT count as
strict-P3 alignment evidence and does NOT certify framework lifecycle
closure. Alignment findings against approved documents are still real
findings; the fallback flag governs only the provider-diversity claim.

**Output.** Write to the path in `<ARTIFACT_OUTPUT_PATHS>`. The fixed
scaffolding below is mandatory.

```markdown
---
id: <DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-alignment
deliverable_id: <DELIVERABLE_ID>
phase: <PHASE_ID>
role: alignment
family: <FAMILY>
# evidence_labels_used: populate with the subset of labels you actually used;
# MUST respect dispatch-intent.evidence_cap (see 02-phase-dispatch-handoff.md
# § Dispatch provenance contract). Allowed values: `direct-run`,
# `orchestrator-preflight`, `static-inspection`, `not-run`.
evidence_labels_used: []
reference_documents_consulted: [<paths>]
status: completed | halted
---

# Alignment Review — <DELIVERABLE_ID> / <PHASE_ID> / <FAMILY>

## 1. Architecture compliance
Layer violations, import rules, patterns. Cite architecture doc and
artifact location.

## 2. Diagram-architecture cross-reference
Diagrams match architecture doc. Components, boundaries, and data flows
in diagrams consistent with prose. Mismatches are **blocking**.

## 3. Roadmap alignment
Does the artifact implement what was planned? Cite roadmap entry and
artifact location.

## 4. Constraint verification
Each architecture / roadmap / prior-decision constraint checked with
evidence.

| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|

## 5. Backward compatibility
Breaking changes identified; deprecation paths verified; CLI / output /
exit-code changes flagged.

## 6. Consistency check
Conflicts with prior decisions, prior specs, prior merged PRs in the
same area.

## 7. Deviation report
Any divergence from approved documents. A deviation with authority
cited is `should-fix`; without authority it is `blocking`.

| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|

## 8. Issues found

### Blocking
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| A-<n> | … | doc:lines | file:line | direct-run / orchestrator-preflight | … |

### Should-fix
### Minor

## 9. Verdict
Approve | Request changes | Reject | Concur

Verdict-line discipline: the first non-blank line under `## Verdict`
MUST be exactly one of `Approve`, `Request changes`, `Reject`, or
`Concur`, with no punctuation or commentary on that line. Explain the
reasoning on following lines only. Full shape contract: Template 02
§ Verdict artifact shape contract (F35); preflight a captured artifact
with `scripts/llm-dev lint-artifact` before re-dispatch.

## 10. Notes
```

**Halt conditions (extending the contract's Alignment entry).**

- Approved reference documents are missing, or their versions do not match
  what the artifact claims to comply with. Halt — do not guess authority.

## END ALIGNMENT REVIEW

## `<FINAL_REPORT_SCHEMA>`

The structured output block above IS the final report.
