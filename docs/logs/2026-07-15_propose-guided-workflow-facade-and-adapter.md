---
id: log_20260715_propose-guided-workflow-facade-and-adapter
type: log
status: active
event_type: chore
source: cli
branch: main
created: '2026-07-15'
depends_on:
  - guided-workflow-facade-and-adapter-proposal
---

# propose-guided-workflow-facade-and-adapter

## Summary

Created a v2 architecture proposal that converts the TRIP-workflow review into
a framework-native guided facade and provider-neutral workflow-adapter design
while preserving the existing lifecycle, evidence, VSM, and authority
boundaries.

## Goal

Produce a decision-ready proposal for improving llm-dev-framework operator
ergonomics without importing TRIP's weaker assurance/release implementation or
creating a second lifecycle authority.

## Changes Made

- Added `docs/v2/guided-workflow-facade-and-adapter-proposal.md`.
- Proposed one generated `llm-dev-flow` Output-B skill presenting
  Plan/Build/Certify as views over the existing phases.
- Defined read-only `status`, `next`, and `resume` behavior for the first
  tranche.
- Proposed a schema-backed adopter profile and digest-bound context capsule.
- Distinguished provider-neutral workflow recipes from S4's canonical VSM
  workflow definition and defined advisory, author-support, and
  canonical-driver modes.
- Specified append-only continuity, provenance, safety, implementation
  tranches, acceptance criteria, validation fixtures, alternatives, risks, and
  sequencing guardrails.

## Key Decisions

- Borrow TRIP's progressive-disclosure facade, not its assurance model.
- Name the portable execution artifact a `workflow recipe`; S4 remains the
  sole lifecycle workflow definition.
- Keep the initial facade Output B with `lifecycle_effect: none`,
  `evidence_effect: none`, and no mutation behavior.
- Prefer one task-level generated skill over three independently authored
  runtime commands or skills.
- Use Plan/Build/Certify rather than Plan/Implement/Release so the facade does
  not imply merge or publication authority.
- Require separate future authorization for every implementation tranche.

## Alternatives Considered

- Importing or copying TRIP was rejected due to unresolved licensing, absent
  upstream CI/tests, portability defects, and prose-only enforcement.
- A second lifecycle/workflow-definition schema was rejected because S4 and
  the Q6 ruling already establish the canonical definition and owner.
- A monolithic `ARCHI.md` was rejected in favor of an Ontos-aware generated
  context capsule.
- Immediate Output-A runner implementation was rejected because only the
  Output-B substrate is currently implemented and the sequencing roadmap does
  not authorize this build.

## Impacts

- The proposal is docs-only and does not modify a tracker, schema, runtime,
  verifier, CLI, lifecycle, receipt, or release path.
- It creates a concrete future path for task-level UX, durable resume behavior,
  structured adopter context, and runtime-neutral recipe adapters.
- The maintainer must still decide whether the facade extends V2-I96 or becomes
  a sibling slice and assign an execution handle when sequencing permits.

## Testing

- `ontos activate` loaded the new document as `spec/proposed` and refreshed the
  context map.
- All seven declared document dependencies resolve to unique IDs under
  `docs/`.
- `git diff --no-index --check /dev/null <proposal>` emitted no whitespace
  errors.
- No trailing whitespace, unresolved substitution token, `TODO`, or `TBD` was
  found in the proposal.
- `ontos doctor --frontmatter` reported no new proposal frontmatter error; its
  repository-wide failure remains the pre-existing malformed review YAML and
  existing enum diagnostics.
- `ontos map --sync-agents` was attempted after the session log but could not
  complete because of the same pre-existing malformed YAML, duplicate ID, and
  enum diagnostics; unrelated files were left untouched.
- No executable implementation was added, so no product test suite was run.
