---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

/goal Objective: execute the V2-I96 goal-card adapter implementation from existing proposal, tracker, and handoff context.
Context: deliverable=v2i96-goalcard; author_family=codex/openai; review=one non-author boundary review.
Read first: docs/v2/goal-mode-integration-proposal.md, docs/v2/trackers/implementation.md, scripts/llm-dev.
Hard boundaries: Goal cards are operator-owned launch aids only. Do not treat goal-mode status as evidence, do not create receipts or lifecycle artifacts from this card, and never claim review certification, D.6 approval, merge readiness, or release authority from it.
Done when: the goal-card command, boundary verifier, docs, examples, and fixture checks are present, or a halt is surfaced.
Halt/surface: Halt if the implementation would touch lifecycle templates, dispatch semantics, worker-session contracts, receipts, strict-P3 predicates, the D.6 gate, merge authority, or release authority.
