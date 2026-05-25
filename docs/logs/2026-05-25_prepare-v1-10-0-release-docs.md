---
id: log_20260525_prepare-v1-10-0-release-docs
type: log
status: active
event_type: release
source: claude
branch: codex/v1-10-0-release-docs-and-publish
created: 2026-05-25
---

# prepare-v1-10-0-release-docs

## Summary

Authored the client-facing v1.10.0 release docs and merged them as
the immediate predecessor of the `v1.10.0` tag commit. Phases 0–4 of
the [v1.10.0 release publication handoff](../handoffs/2026-05-25-v1-10-0-release-publication-docs-prompt.md).

## Changes Made

- Branched `codex/v1-10-0-release-docs-and-publish` from
  `origin/main` at `e834a056`.
- Rewrote `README.md` (663 → 463 lines) as an adopter landing page
  with the prompt's required shape (Quick Start / What You Get /
  Daily Workflow / v1.10.0 / Upgrade Notes / Safety / Docs Map /
  Requirements / Versioning / License). Bumped the header banner
  from `v1.9.5` to `v1.10.0`. Collapsed the v1.7-v1.9 status-note
  walls; preserved the v1.2 manual onboarding flow as an appendix.
  Kept the install / `update --to latest` instructions accurate to
  actual script behavior (verified against
  `scripts/install-adopter.sh:144-189` and `scripts/llm-dev:202-215`).
- Created `docs/adopter-v1-10-0-upgrade-guide.md` (243 lines)
  covering: who needs the guide, what changes, the no-rewrite path
  for existing `intent.expected_cli: gemini` adopters, AGY opt-in
  steps, the `execution_cli_fallback` policy block, rollback knobs
  (`--expected-cli gemini`, `LLM_DEV_AGY_DISABLE=1`, intent revert,
  pin to earlier tag), validation commands, and known limitations
  (strict-P3 not certified for the framework slice; F-AUTH deferred
  until AGY 1.1.x ships a real `auth` subcommand).
- Updated `CHANGELOG.md` v1.10.0 entry header to read "released
  2026-05-25; Slice 5 closes the workstream" and prepended an
  "Adopter impact" summary block.
- Updated `ROADMAP.md` v1.10.0 closing-slice entry with a
  "Workstream closure (2026-05-25)" block and an
  "Out-of-scope for v1.10.0 publication" block recording PR #40/R-27
  as retargeted post-v1.10.0 and non-blocking.
- Committed (`0352147`), pushed
  `codex/v1-10-0-release-docs-and-publish`, opened
  [PR #50](https://github.com/ohjonathan/llm-dev-framework/pull/50)
  against `main`, and squash-merged after explicit authorization.
- Merge SHA on `main`: `f0a725a552d50d36ab5e50c84d0bfeccf35628d0`.

## Testing

- `bash scripts/verify-frontmatter.sh` — OK.
- `bash scripts/verify-schema.sh` — OK (2 manifests).
- `bash scripts/verify-version-bump.sh` — OK (`1.10.0` in enum).
- `bash scripts/verify-all.sh` — PASSED end-to-end.
- `git diff --check` — clean.
- README banner scan: `rg -n '^# LLM Development Framework .*v1\.9\.5' README.md`
  exit 1 (no old banner remains).
- Forbidden-language scan
  (`silently switches|ordinary --family gemini dispatch now prefers AGY|family: agy|cli_capability_matrix.agy`)
  on README + upgrade guide returns only intentional negative
  invariant prose ("There is no `family: agy`…").
- Full invariant scan across the bundle confirms no active
  `family: agy` or `cli_capability_matrix.agy` declarations exist;
  matches are schema rejection definitions, fixture documentation,
  or review-board negative-invariant attestations.

## Goal

Stand up an adopter-readable v1.10.0 docs surface (README rewrite +
upgrade guide + CHANGELOG/ROADMAP closure markers) before the tag is
cut, per the release publication handoff's two-gate model.

## Key Decisions

- **README rewrite, not patch.** The existing README was 663 lines of
  stacked v1.7-v1.9 status-note blockquotes. The handoff explicitly
  requires a structural rewrite into an adopter landing page; a patch
  would have left the readability problem in place.
- **Kept legacy manual onboarding as an appendix.** The v1.2 manual
  flow (`day-one.sh`, `tokens.local.md`, scope-lock starter blocks) is
  still supported and used by some adopters; demoted it to an appendix
  rather than removing it.
- **Verified installer tag-pinning behavior before describing it.**
  README claims about `update --to latest` resolving to the latest
  semver tag were cross-checked against `scripts/llm-dev:202-215` and
  `scripts/install-adopter.sh:160-189` before being preserved.
- **Squash merge** for PR #50 to keep `main` history clean for a
  docs-only change. The Slice 5 implementation PRs (#48, #49) used
  merge commits because they carried multi-commit lifecycle work;
  PR #50 is a single docs commit so squash is appropriate.
- **Did not delete the source branch** per the handoff's "Do not
  delete the branch unless the maintainer requests it" instruction.
- **PR #40/R-27 retargeting recorded in ROADMAP rather than
  resolved.** The maintainer's 2026-05-25 comment on PR #40 is the
  authoritative retarget decision; ROADMAP cites that decision and
  notes the pre-resume checklist (rebase against main, scrub v1.9.7
  language, rerun R-27 validation).

## Alternatives Considered

- **Patch the existing README in place.** Rejected: the handoff's
  required-shape sections cannot honestly co-exist with the current
  stacked-blockquote opening.
- **Inline the upgrade guide into the README.** Rejected: the
  upgrade guide is procedural (intent edits, fallback policy YAML,
  rollback knobs) and would balloon the README past 800 lines.
- **Author one combined session log.** The handoff explicitly
  prescribes two separate Ontos logs (`prepare-v1-10-0-release-docs`
  + `publish-v1-10-0`) so the docs-prep work archives independently
  from the publication-mechanics work.
- **Mark CHANGELOG release date in a separate commit after merge.**
  Rejected: the prompt requires marking it on the release-docs PR so
  the tagged commit already carries the "released 2026-05-25"
  language.

## Impacts

- `main` now includes the v1.10.0 adopter docs surface at
  `f0a725a`. This is the commit that gets tagged `v1.10.0`.
- Adopters reading README cold get a working landing page instead of
  an internal release-archaeology wall.
- `docs/adopter-v1-10-0-upgrade-guide.md` is now linkable from the
  GitHub Release notes.
- CHANGELOG v1.10.0 entry now shows "released 2026-05-25" at the top.
- ROADMAP records that PR #40/R-27 is **not** a v1.10.0 publication
  blocker, with the pre-resume checklist.

## Related

- Successor log: [`2026-05-25_publish-v1-10-0`](2026-05-25_publish-v1-10-0.md).
- Handoff: [`docs/handoffs/2026-05-25-v1-10-0-release-publication-docs-prompt.md`](../handoffs/2026-05-25-v1-10-0-release-publication-docs-prompt.md).
- Predecessor merge: PR #49 at `e834a05` (Slice 5 ROADMAP restamp).
