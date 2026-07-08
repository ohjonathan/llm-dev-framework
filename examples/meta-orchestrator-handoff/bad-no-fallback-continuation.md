# Example: one-shot implementation-orchestrator handoff prompt (BAD)

This fixture reproduces the **v1.5.0 incident shape** — a Meta Orchestrator-emitted handoff prompt that warns the implementation orchestrator not to fabricate strict-P3 evidence but does NOT specify a continuation path when strict dispatch is unavailable. A Claude Code implementation orchestrator reading this prompt chose the safest interpretation ("stop") instead of producing labeled provider-limited fallback artifacts through D.6 and E.

`scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md` must exit 1 (at minimum the Worktree Isolation section and fields 5, 6, 7, 8, 9, and 10 are missing or vacuous).

This is a NEGATIVE fixture — do not use it as a template for real handoffs. Use `good-full-checklist.md` instead.

---

You are Claude Code acting as the implementation orchestrator.

## Deliverable id

`deliverable_id: example-foo-bar`

## User goal

Ship the foo-bar deliverable.

## Exact artifact list through Phase E

- Phase 0: manifest + tracker.
- Phase A: spec.
- Phase B / D: review-board artifacts.
- Phase E: retro.

## Strict-provider path

Dispatch real workers via the framework wrappers. Status: `strict_p3_review_complete`.

## Honesty rule

Do not fabricate strict-P3 review-board evidence. Do not claim unavailable external model-family reviews. Record provider limitations honestly. If you cannot dispatch the strict-P3 board, write nothing; the maintainer will figure it out.

This is the part of the handoff that, in the v1.5.0 incident, the Meta Orchestrator over-emphasized. Note that nothing in this prompt tells the implementation orchestrator what to DO under provider limits — only what NOT to do. That is the incident shape this fixture exists to catch.
