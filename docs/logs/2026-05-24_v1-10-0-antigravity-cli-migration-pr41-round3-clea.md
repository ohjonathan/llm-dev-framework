---
id: log_20260524_v1-10-0-antigravity-cli-migration-pr41-round3-clea
type: log
status: active
event_type: chore
source: codex
branch: codex/v1-10-0-agy-implementation-plan
created: 2026-05-24
---

# v1-10-0-antigravity-cli-migration-pr41-round3-cleanup

## Summary

Addressed the useful round-3 PR #41 cleanup findings from the provider-limited
Claude review. The update keeps the PR in planning-doc scope while closing the
architecture/spec drift, anchoring Issue #42, and naming the deferred
receipt-chain hardening boundary.

## Goal

Make the v1.10.0 AGY planning docs merge-ready without broadening the workstream
into framework-doctrine edits or generic Issue #42 hardening.

## Key Decisions

- Added the `intent_model_restrictions` snapshot rule to the architecture so it
  matches the dispatch spec and handoff.
- Scoped Issue #42 to the Gemini CLI stdout-shape regression class that AGY is
  meant to replace, with GitHub issue anchors in the relevant specs and handoff.
- Left generic path rebinding, round-path preflight, verifier-command drift,
  grouped diagnostics, and post-hoc artifact rebinding as deferred framework
  receipt-chain hardening outside v1.10.0.
- Avoided editing `framework.md`; the proposal-edit precedent concern is
  captured as tracker guidance for future implementation slices instead.

## Changes Made

- Updated the architecture release boundary, verifier model, and default-flip
  prerequisites.
- Updated the AGY dispatch spec to anchor Issue #42, require F35/F36
  single-fence normalization instead of making it optional, and preserve a
  normalized stdout path when normalization applies.
- Updated the default-flip readiness spec and dispatch-verifier handoff with
  Issue #42 context.
- Updated the v1.10.0 tracker deferred/excluded section with the receipt-chain
  hardening boundary and a no-further-proposal-body-edits note.

## Alternatives Considered

- Editing `framework.md` to define successor-PR proposal amendment doctrine was
  deferred because it would broaden this planning PR and is not needed to merge
  the AGY program.
- Adding a new implementation slice for generic Issue #42 receipt-chain
  hardening was rejected as out of scope for v1.10.0 AGY migration.

## Impacts

Round-3 should-fix items P3-1, P3-2, and X3-2 are addressed in the PR docs.
The framework-level X3-5 concern remains a follow-up doctrine topic rather than
a PR #41 gate.

## Testing

- All six v1.10.0 AGY handoffs passed `scripts/check-meta-orchestrator-handoff.sh`.
- `bash scripts/verify-frontmatter.sh` passed.
- `bash scripts/verify-all.sh` passed.
- `git diff --check` passed.
- `ontos map --sync-agents` regenerated the map and synced AGENTS.md, exiting
  1 only on pre-existing Ontos diagnostics.
