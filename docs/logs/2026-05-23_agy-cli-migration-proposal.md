---
id: log_20260523_agy-cli-migration-proposal
type: log
status: active
event_type: decision
source: cli
branch: main
created: 2026-05-23
concepts:
  - antigravity-cli
  - gemini-cli
  - dispatch
  - strict-p3
  - runtime-overlays
---

# agy-cli-migration-proposal

## Goal

Check whether the framework already had a proposal for migrating from Gemini
CLI to Antigravity CLI (`agy`), then draft one if absent.

## Key Decisions

- No tracked AGY/Antigravity migration proposal existed.
- Added `docs/v1.10.0-antigravity-cli-migration-proposal.md` as a proposed
  framework-scope document.
- Framed AGY as Google's preferred execution CLI substrate for Gemini-family
  work, not as a distinct strict-P3 review family.
- Preserved Gemini CLI as a legacy fallback path until fixtures and direct-run
  dispatch evidence justify defaulting to AGY.

## Alternatives Considered

- Direct string replacement from `gemini` to `agy`: rejected because it risks
  breaking provider/family receipt semantics and strict-P3 cardinality.
- New `agy` family: rejected because AGY is a product/CLI substrate, while the
  review family remains Gemini/Google.
- Deferring with no proposal: rejected because Google now publicly encourages
  Gemini CLI users to migrate to Antigravity CLI and the local workspace has
  `agy` installed.

## Impacts

- New proposal is indexed by Ontos and appears in the context map as
  `v1.10.0-antigravity-cli-migration-proposal`.
- No runtime code, token, dispatcher, verifier, or overlay behavior changed.
- Future implementation scope is now explicit: probe/token layer, dispatch
  wrapper, verifier semantics, runtime overlays, and fixtures.

## Testing

- Ran `ontos activate` and read the context map before work.
- Verified current docs had Gemini CLI machinery but no AGY proposal.
- Checked external Google announcements and migration docs.
- Probed local CLIs: `agy` version `1.0.1`; `gemini` version `0.42.0`.
- Ran `ontos map --sync-agents`; it indexed 76 documents. The command still
  exits nonzero because of pre-existing enum and dependency warnings.
- Ran `ontos map --verbose` and confirmed the new proposal has no invalid
  frontmatter or broken dependency warning; it only has the normal no-incoming
  dependency warning for a new proposal root.
