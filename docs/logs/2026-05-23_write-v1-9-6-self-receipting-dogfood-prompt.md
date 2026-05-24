---
id: log_20260523_write-v1-9-6-self-receipting-dogfood-prompt
type: log
status: active
event_type: chore
source: codex
branch: main
created: 2026-05-23
---

# write-v1-9-6-self-receipting-dogfood-prompt

## Summary

Wrote the v1.9.6 implementation orchestrator prompt for the next
narrow slice after the v1.9.5 release: self-receipting dogfood
re-adjudication. The prompt starts from the v1.9.5 retro's ranked
recommendations and focuses on the cross-family D.5 rerun candidate
`ra-v195-claude-self-d5-verifier`, the provider-vs-family equality
decision, and the orchestrator-artifact frontmatter clarification.

## Changes Made

- Added
  `docs/handoffs/2026-05-23-v1-9-6-self-receipting-dogfood-orchestrator-prompt.md`.
- Included the Template 24 nine-field implementation-orchestrator
  handoff checklist.
- Verified the current v1.9.5 release exists before drafting the
  prompt.
- Regenerated Ontos context with `ontos map --sync-agents`; pre-existing
  unrelated Ontos diagnostics remain.

## Testing

- `bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-9-6-self-receipting-dogfood-orchestrator-prompt.md`
  -> OK, 9/9 fields detected.
- Trailing-whitespace scan on the new handoff prompt -> no trailing
  whitespace.
- `gh release view v1.9.5 --json tagName,url,publishedAt,name,isDraft,isPrerelease,targetCommitish`
  -> release exists, published 2026-05-23, not draft, not prerelease.
- `ontos map --sync-agents` -> context map generated, AGENTS synced;
  existing validation errors/warnings remain unrelated.

## Goal

Prepare an executable v1.9.6 handoff prompt that keeps the next slice
focused on closing the v1.9.5 dogfood re-adjudication caveat without
absorbing the whole deferred backlog.

## Key Decisions

- Make the primary objective a non-Claude rerun of the v1.9.5 D.5
  verifier, preferably Gemini and conditionally GPT-via-Codex.
- Include the provider-equality vs family-equality rule as the only
  closely related code-sized decision.
- Include the spec frontmatter clarification as the only doc-sized
  companion fix.
- Explicitly defer the `--allow-warn` fixture, template codification,
  and #26/#27 unless Phase A proves scope expansion is tiny and honest.

## Alternatives Considered

- Bundling all v1.9.6 deferred items into one prompt; rejected to avoid
  a backlog-dump slice.
- Writing a direct implementation plan instead of a lifecycle
  orchestrator prompt; rejected because the project pattern expects a
  full Phase 0 through E handoff for release slices.
- Forcing `re_adjudication_queue[]` usage; rejected because the schema
  requires a real blocked-family/provider reference, so the prompt makes
  that a Phase A question.

## Impacts

- The next implementation session has a bounded, mechanically linted
  prompt for v1.9.6.
- v1.9.5 remains released and untouched; any rerun evidence is
  post-release evidence.
- Strict-P3 claims remain guarded; the prompt separates "v1.9.5 dogfood
  caveat closed" from "v1.9.6 strict-P3 certified."
