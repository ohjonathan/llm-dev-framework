---
id: log_20260626_v2-issue-execution-handles
type: log
status: active
event_type: decision
source: cli
branch: codex/v2-issue-execution-handles
created: 2026-06-26
---

# v2 issue execution handles

## Context

Wave 1 showed that agent work is easier to coordinate when implementation
slices and surfaced framework defects have GitHub issue handles (#107, #108,
#109), while the v2 proposal and trackers remain the canonical source for
scope and certification. The user asked to make this a captured v2 framework
practice and open a PR.

## Goal

Codify the v2 practice that docs remain canonical and GitHub issues act as
execution handles for agents.

## Decision

v2 now states an execution-handle rule in the master proposal, records the
rule and known handles in the implementation tracker, and instructs the Wave-1
orchestrator to record an issue/PR handle or an explicit "no issue needed"
note before dispatching Phase-U fixes or Wave-1 slices.

## Rationale

GitHub issues are useful for agent discoverability and progress tracking, but
making them canonical would weaken the existing Ontos/docs/tracker discipline.
The rule preserves the docs as source of truth while giving agents a small
operational packet for each slice, blocker, or framework defect.

## Alternatives Considered

- Make GitHub issues canonical: rejected because issues can drift from
  proposal/tracker invariants and receipt certification.
- Leave the practice implicit in Wave 1: rejected because future orchestrators
  could miss the pattern and fall back to doc-only tracking.
- Add verifier/schema enforcement immediately: deferred until v2 proves the
  workflow in practice.

## Consequences

Future v2 orchestration should create or record a handle for each dispatched
slice/blocker, link that handle back to the canonical tracker/doc row, and
correct issue prose if it conflicts with the docs. Issue closure is treated as
a release/action claim that requires the relevant review, D.6 gate where
applicable, validation evidence, and tracker update.

## Testing / Hygiene

- `git diff --check -- docs/v2/v2-proposal.md docs/v2/trackers/implementation.md docs/v2/orchestrator-prompts/wave-1-build.md`
- `bash scripts/verify-frontmatter.sh docs/v2/v2-proposal.md docs/v2/trackers/implementation.md docs/v2/orchestrator-prompts/wave-1-build.md`
- `bash scripts/verify-portability.sh`

These are lightweight hygiene checks for this docs-only change. They do not
prove the new v2 execution-handle semantics, and no CI checks were configured
for the PR branch at the time of authoring.
