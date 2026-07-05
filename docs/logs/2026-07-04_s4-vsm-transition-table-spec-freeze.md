---
id: log_20260704_s4-vsm-transition-table-spec-freeze
type: log
status: active
event_type: release
source: codex
branch: codex/v2-wave4-s4-vsm-spec
created: 2026-07-04
---

# S4 VSM transition table spec freeze

## Summary

Archived the S4 Wave-4 VSM transition-table spec session before merge of PR
#166. The PR authors the Template-12 Phase-A docs-only spec for
`v2-wave4-s4-vsm-transition-table-spec`, including the formal ten-state
state/event table, guard predicates, re-entrance rules, halt vocabulary, and
mapping notes required before the Q6 ownership ruling and later V2-LCP work.

## Changes Made

- Goal: freeze the S4 VSM transition-table spec as the maintainer-approved
  input to the Q6 ownership ruling.
- Key decisions:
  - The VSM vocabulary is limited to `created`, `ready`, `running`,
    `waiting_on_gate`, `waiting_on_dispatch`, `retry_scheduled`, `paused`,
    `completed`, `failed`, and `cancelled`.
  - Strict-P3 remains a gate condition expressed through `waiting_on_gate` and
    G6; it is never a lifecycle phase.
  - The lifecycle VSM does not absorb the RP-3 resolver or dispatch-attempt
    machine.
  - Run-scoped terminal events require no still-open attempts, preserving S1's
    `recoverable-open` and `terminal-unrecoverable` classifications.
  - `run_completed` requires prior D.6/G6 closure with `strict_p3_core`,
    `coverage_complete`, no withheld D.6 status, and no open attempts.
- Alternatives considered:
  - Folding dispatch attempts into the lifecycle table was rejected under the
    three-separate-mechanisms rule.
  - Treating strict-P3 as a phase was rejected; it remains a gate predicate.
  - Letting run-scoped cancel close over an open attempt was rejected because it
    contradicts S1 recovery classification.
- Impacts:
  - PR #166 updates the S4 register row and adds the S4 spec.
  - Freeze occurs at merge of PR #166; downstream Wave-4/LCP work consumes the
    merged spec and maintainer Q6 ruling.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `python3 scripts/verify-authoring-constraints.py ac-impl-detail --path docs/v2/specs/v2-wave4-vsm-transition-table-spec.md`
- Manual matrix sanity check: 10 VSM state rows x 16 C1 event columns, with no
  blank cells.
