---
id: v2-artifact-library-proposal
type: spec
status: proposed
slice: V2-I95
depends_on:
  - v2-master-proposal
  - v2-implementation-tracker
---

# V2 Artifact Library Proposal

## 1. Purpose

V2 should add an **Artifact Library**: a versioned collection of thin,
reusable artifact shapes for repetitive model-authored outputs. These shapes
are **artifact accelerators**. They save model attention, reduce handoff drift,
and make maintainer-facing artifacts more consistent without adding new
lifecycle doctrine.

This proposal registers `V2-I95` as an independent V2 adapter/user-surface
slice. It is not part of the strict-P3 certification core.

## 2. Definition

An **artifact accelerator** is a versioned, non-gating template that turns
already-known context into a repeatable artifact shape.

An accelerator MAY:

- organize, summarize, and adapt existing evidence;
- link to canonical lifecycle artifacts, tests, issues, commits, and review
  outputs;
- standardize maintainer-facing prose for common workflow surfaces.

An accelerator MUST NOT:

- create evidence;
- certify review;
- change verdict semantics;
- add lifecycle phases or gates;
- authorize release actions;
- claim strict-P3 evidence, strict-P3 certification, or merge readiness.

The boundary is load-bearing: accelerators sit around the framework, not inside
its certification predicate.

## 3. First Tranche: GitHub Boundary Six

The first implementation tranche should ship six accelerators that sit at the
GitHub boundary:

| Accelerator | Purpose |
| --- | --- |
| PR description | Convert lifecycle context into a clear pull-request body. |
| PR review comment | Standardize GitHub review feedback with finding, evidence, reproduction, and suggested action. |
| Review response matrix | Track each reviewer finding through decision, fix, evidence, and residual risk. |
| Issue intake | Convert a GitHub issue or user request into framework-ready scope context. |
| Issue closeout comment | Summarize what landed, validation, caveats, and deferred release actions. |
| Changelog entry | Produce a consistent changelog block from approved scope and validation evidence. |

This tranche intentionally does not include release notes, adopter upgrade
notes, CI investigation reports, reproduction reports, evidence packs,
maintainer handoffs, decision records, risk registers, or test plans. Those
remain good follow-up candidates after the first library shape is proven.

## 4. Implementation Slice

`V2-I95` should be implemented as a proposal-to-library slice with these
outputs:

- `docs/v2/artifact-library.md` - the implemented library index, usage rules,
  and tranche inventory.
- `templates/artifacts/` - the accelerator template home.
- Six initial accelerator templates under `templates/artifacts/`.
- A minimal metadata contract for every accelerator:

```yaml
id: <stable-token>
version: <semver>
category: <github-adapter | docs-adapter | evidence-adapter | maintainer-handoff>
lifecycle_effect: none
required_inputs: []
may_reference: []
must_not_claim: []
```

`lifecycle_effect: none` is mandatory. An accelerator with any other lifecycle
effect is not an accelerator and must be proposed as lifecycle doctrine through
the existing template process.

## 5. Non-Goals

`V2-I95` does not:

- modify templates `00` through `24`;
- change Template 02 dispatch semantics;
- change verdict-shape validation;
- change strict-P3 evidence, receipt, or D.6 gate semantics;
- add `.github` repository templates in the proposal-only PR;
- create the first six accelerator files in the proposal-only PR.

The future implementation may choose to add `.github/PULL_REQUEST_TEMPLATE.md`
or `.github/ISSUE_TEMPLATE/` adapters, but only as thin pointers or wrappers
around the Artifact Library. The canonical accelerator definitions should live
in the framework library, not only in GitHub-specific configuration.

## 6. Acceptance Criteria For The Implementation Slice

`V2-I95` is complete when:

- the library index exists and names the boundary above;
- the six GitHub-boundary accelerators exist under `templates/artifacts/`;
- every accelerator declares the metadata contract, including
  `lifecycle_effect: none`;
- no accelerator claims evidence creation, review certification, strict-P3
  evidence, strict-P3 certification, merge authority, or release authority;
- documentation explains that accelerators adapt existing lifecycle evidence
  but do not replace lifecycle artifacts;
- validation confirms the initial tranche exists and the lifecycle-effect
  boundary is mechanically or reviewably enforced.

## 7. Research Grounding

This proposal follows four existing patterns without importing their mechanics
as framework doctrine:

- GitHub PR templates make repeated pull-request bodies a first-class
  repository workflow surface.
- GitHub issue forms show that structured issue intake can be useful when it
  stays close to the user's workflow.
- Diataxis is useful as a classification lens: accelerators should be shaped by
  the user's immediate task, not by a desire to make every artifact doctrinal.
- Architecture Decision Records show the value of short, durable, lightweight
  records for decisions that should outlive a chat transcript.

The Artifact Library borrows the repeatability and task-fit of those patterns
while preserving the V2 invariant: certification still comes from lifecycle
evidence and verifiers, not from adapter prose.
