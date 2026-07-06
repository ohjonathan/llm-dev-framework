---
id: log_20260705_eh-14-adversarial-slot-asymmetry-spec-freeze
type: log
status: active
event_type: release
source: codex
branch: v2/eh14-spec
created: 2026-07-05
---

# EH-14 adversarial slot asymmetry spec freeze

## Summary

Authored and froze the EH-14 adversarial slot asymmetry spec for the future
implementation slice. The work stayed docs-only: the spec defines the frozen
Template 05 prompt contract, while the later implementation slice remains
responsible for template, renderer, verifier, and fixture changes.

## Changes Made

- Created `docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md` with
  `id: eh14-spec`, `deliverable_id: eh14-spec`, `status: active`, and declared
  document-id dependencies only.
- Updated the EH-14 tracker row to `authored - PR #176 - freezes at merge`.
- Specified the operational/substantive preflight boundary: operational facts
  are logistics for review, substantive facts are outcome or correctness claims,
  `"the suite passed"` is substantive, outcome-bearing names are withheld, and
  ambiguous facts default to substantive.
- Specified the future Template 05 structure: an operational-preflight slot plus
  `{diff}` and `{spec}` review inputs, with no substantive-facts slot; Templates
  03 and 04 keep their substantive-facts access.
- Froze the adversarial stance and generic hunt-list: falsify rather than
  confirm, with emphasis on empty/null/falsy collections in fail-closed guards,
  vacuous negative controls, boundary inputs, and ordering/normalization.
- Required reproduction support per adversarial finding and kept Template 06 as
  the existing noise filter, without adding a new evidence path or changing
  `strict_p3_core`.
- Resolved EH-14's roster recursion: runtime configuration may prefer codex
  adversarial only when non-author constraints permit; the EH-14 spec review
  does not dogfood the new Template 05; the later implementation board does, with
  claude adversarial because codex authored EH-14.
- Incorporated review feedback by correcting Section 11 anchor types to Template
  12's closed set, hardening neutral provenance/fallback wording, and removing
  dangling `tokens` and `framework` frontmatter dependencies.

## Key Decisions

- The phrase `"the suite passed"` is always substantive preflight and must not be
  rendered into Template 05.
- Provider-limited fallback metadata may be operational only when it is neutral
  provenance about review mode, evidence limitation, and user authorization; any
  outcome-bearing narrative is withheld from Template 05.
- Docs-only or static findings can satisfy repro-required when backed by a
  deterministic grep, parser, or short script over cited lines.
- Static inspection was not promoted into blocker evidence; existing Template 05
  evidence labels and Template 06 consolidation rules remain authoritative.

## Alternatives Considered

- Adding a second EH-14 consolidation filter was rejected because Template 06
  already defines the preservation/downgrade rules.
- Treating static-inspection findings as blocker evidence was rejected because it
  would change evidence semantics outside the docs-only scope.
- Keeping outcome-bearing artifact names in operational preflight was rejected
  because names such as `verify-all-passed.log` leak substantive status.

## Impacts

- Future EH-14 implementation work has a frozen, encodable spec for the
  adversarial prompt asymmetry.
- The Phase A spec does not alter templates, renderers, verifiers, fixtures,
  schemas, receipts, evidence labels, or `strict_p3_core`.
- PR #176 is the merge vehicle for the spec freeze.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- targeted Section 11 anchor-type check
- targeted `depends_on` resolution check
- `XDG_DATA_HOME="$(mktemp -d)" bash scripts/verify-all.sh`
