---
id: log_20260617_expand-fsm-proposal-review-board-context
type: log
status: active
event_type: decision
source: codex
branch: codex/policy-sovereign-fsm-proposal
created: 2026-06-17
concepts:
  - fsm
  - review-board-context
  - policy-sovereignty
---

# expand-fsm-proposal-review-board-context

## Context
Jonathan asked to add enough detail for the proposal to be shared with LLM
review-board members who do not already know `llm-dev-framework` or the
standalone `fsm` seed.

## Decision
Expanded `docs/proposals/policy-sovereign-fsm-governance-proposal.md` with
reviewer-facing context:

- added a Reviewer Orientation section explaining `llm-dev-framework`, the
  full lifecycle, strict-P3, dispatches, receipts, D.5, D.6, Ontos, and the
  current `fsm` seed boundary;
- added concrete T0-T4 scenarios so reviewers can test tier behavior against
  real examples;
- added a Review Board Packet with recommended reading order, approval/change
  criteria, a suggested verdict shape, and out-of-scope items;
- renumbered headings so the document remains navigable after the new
  sections.

## Rationale
The original proposal was accurate for maintainers already familiar with the
framework, but it assumed too much context for external LLM reviewers. The
review board needs a cold-start explanation of why the framework exists, what
strict-P3 protects, what the FSM seed currently does, and what the proposal is
asking reviewers to decide.

## Consequences
The proposal is longer, but it is more self-contained and easier to dispatch to
reviewers who have not read the full historical corpus. No framework behavior
changes.

Verification to run after this log:

- `ontos map`: generated context map with 155 documents and 219 warnings.
- `git diff --check`: clean.
- New log whitespace check: clean.
- Staged diff checks before commit.
