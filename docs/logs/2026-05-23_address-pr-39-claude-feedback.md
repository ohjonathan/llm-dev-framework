---
id: log_20260523_address-pr-39-claude-feedback
type: log
status: active
event_type: fix
source: cli
branch: codex/agy-cli-migration-proposal
created: 2026-05-23
concepts:
  - antigravity-cli
  - gemini-cli
  - pr-39-review
  - dispatch
  - strict-p3
---

# address-pr-39-claude-feedback

## Summary

Revised the v1.10.0 Antigravity CLI migration proposal in response to Claude's
three-lens PR #39 review.

## Root Cause

The first proposal correctly framed `agy` as a Google-family CLI substrate, but
it under-specified the hard parts:

- AGY 1.0.1 `--print` can exit 0 on timeout while writing timeout text to
  stdout, so `--print` alone is not strict-P3-grade.
- The current verifier rejects `execution_cli: agy` at both the intent/result
  equality check and executable realpath allowlist.
- The proposal did not name the carried-forward G-scope-1 invariant retirement
  needed to edit `verify-family-dispatch.sh`.

## Fix Applied

- Added `target_release: v1.10.0` and the PR URL to frontmatter.
- Made the AGY migration explicitly staged: add guarded AGY support first,
  default to AGY only after fixtures pass, and keep Gemini CLI as legacy
  fallback.
- Replaced the literal `provider: google` receipt framing with the current
  schema shape: `execution_provider: gemini`, `execution_cli: agy`, and
  provider-equivalence class `google`.
- Added the `gpt` via `codex` precedent as the model for `gemini` via `agy`.
- Added required wrapper guards for AGY stdout/stderr error text, timeout
  detection, `--sandbox --print`, `--dangerously-skip-permissions` refusal,
  model-restriction preservation, and F35/F36 output-shape parity.
- Added verifier/schema/template requirements for `expected_cli: agy`,
  Template 02, ALLOW_RE relaxation via a narrow substrate exception, and
  `family: agy` rejection.
- Added fixtures for timeout exit-0, health fallback, kill switch,
  no-double-count, model restrictions, and legacy Gemini fixture preservation.

## Testing

- Ran `git diff --check -- docs/v1.10.0-antigravity-cli-migration-proposal.md`.
- Ran `ontos map --verbose` filtered for the new proposal/log and confirmed no
  invalid-frontmatter or broken-dependency warning for the edited proposal.
  Existing enum warnings in unrelated docs remain.
