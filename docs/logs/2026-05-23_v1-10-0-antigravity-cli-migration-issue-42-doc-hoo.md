---
id: log_20260523_v1-10-0-antigravity-cli-migration-issue-42-doc-hoo
type: log
status: active
event_type: chore
source: codex
branch: codex/v1-10-0-agy-implementation-plan
created: 2026-05-23
---

# v1-10-0-antigravity-cli-migration-issue-42-doc-hook

## Summary

Added a narrow Issue #42 hook to the v1.10.0 AGY migration planning docs. The
update ties AGY readiness to the Gemini CLI stdout-shape/strict-P3 receipt
failure class without absorbing the generic receipt-chain hardening work into
this migration.

## Goal

Make the AGY migration explicitly answer the Gemini CLI brittleness reported in
GitHub issue #42 while keeping path rebinding, prompt path preflight, verifier
command drift, and grouped diagnostics scoped to follow-up framework hardening.

## Key Decisions

- AGY verdict-required review dispatches use wrapper-captured `--print` stdout
  as the canonical artifact source.
- Empty stdout plus worker-written artifact remains rejected for AGY in
  v1.10.0; the migration does not create a generic post-hoc rebind path.
- F12 now carries the Issue #42 Gemini stdout-shape regression as an AGY
  strict-P3 receipt fixture expectation.

## Changes Made

- Updated the AGY Google dispatch spec with Issue #42 regression scope,
  wrapper-captured stdout expectations, and F12 acceptance language.
- Updated the default-flip readiness spec to block the flip until AGY proves
  stable verdict-shaped review output under the strict-P3 receipt path.

## Alternatives Considered

- Folding all of issue #42 into this PR was rejected because path rebinding,
  round-path preflight, verifier-command drift, and grouped `review_pending`
  diagnostics are provider-agnostic framework hardening, not AGY migration.

## Impacts

Implementation slices now have a concrete regression hook proving AGY resolves
the Gemini-specific stdout/receipt pain point before any default flip.

## Testing

- `bash scripts/verify-frontmatter.sh` passed.
- `bash scripts/verify-all.sh` passed.
- `git diff --check` passed.
