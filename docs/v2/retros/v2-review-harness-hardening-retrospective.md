---
id: v2-review-harness-hardening-retrospective
deliverable_id: v2-review-harness-hardening
deliverable_id_note: "synthetic spanning id; cross-slice release-batch retro for EH-14/EH-15-A/EH-15-B and V2-I96"
phase: E
role: retrospective
family: codex
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-07
author_family: codex/openai
depends_on:
  - r3-release-prep-kickoff
  - v2-0-batch-kickoffs
  - v2-implementation-tracker
  - review-harness-hardening-proposal
  - v2-goal-mode-integration-proposal
  - v2-spine-retrospective
---

# Retrospective - v2 Review-Harness Hardening Batch

Phase-E retrospective for the final v2.0.0 release-prep batch. This is a docs/retro record, not
lifecycle evidence, not a strict-P3 board, and not release authority. The batch folded four merged
PRs into v2.0.0 after the durable-state spine: V2-I96 goal cards (#177), EH-15-A regression
coverage (#179), EH-14 adversarial-slot asymmetry (#180), and EH-15-B must-fire corpus plus the C4
fail-closed input-validation hardening (#182).

## Context

The spine retro recorded the C1/C3/C4 durable-state arc. The release-prep batch records the
counter-lesson from the same period: even a unanimous structured board can miss a real falsifier.
The C4 `recovery_states={}` bug was caught by loose falsification review after the 9/9 Board E
approval, and that miss became the reason to harden the review harness itself before cutting the
v2.0.0 tag.

The completion definition is intentionally narrow. v2.0.0 now includes the spine plus the release
batch above. It does not mean EH-15-C is built, Move 6 is complete, V2-I95 is merged, C5 is
approved, or any strict-P3/evidence authority changed.

## What went well

- **Loose falsification fed durable harness memory.** The C4 fail-closed bug turned into EH-14's
  adversarial-slot asymmetry and EH-15's regression loop. The harness now gives the adversarial
  seat a cleaner operational-only preflight, asks it to falsify rather than confirm, and requires
  reproducible code catches to leave a regression trail.

- **V2-I96 found the right boundary after several wrong ones.** The goal-card verifier started as a
  natural-language claim detector and was repeatedly falsified through punctuation, word order,
  frontmatter, wrapping, and path-masking attacks in Codex/ChatGPT review. Claude's initial
  boundary review identified the negation-bypass family and residual punctuation risk. Gemini's
  structural pivot to a byte-fixed `Hard boundaries` disclaimer ended the regex loop: persisted
  goal cards are bounded structurally, while the cards remain non-gating operator aids.

- **EH-15-A made fix-round memory mechanical.** Template 14 now records Regression Coverage, and
  the fix-summary/D.6 path checks that code fixes cite present, runnable, registered fixtures. The
  early spoof findings around substring matching and registered markdown artifacts were useful:
  they forced the gate to distinguish runnable fixtures from prose artifacts rather than treating
  any registered path as enough.

- **EH-15-B threaded under-validation and over-validation.** GLM pressure on the C4
  input-validation hardening pushed beyond the initial `run_id`/`recovery_states` fix into the full
  selected-field and `extra_deltas` typed-input surface. The final shape still avoids the
  over-validation trap: an unknown but string recovery class is a comparison blocker, not a type
  error. That balance matters because fail-closed should reject malformed inputs without turning
  legitimate divergent state into malformed state.

- **The corpus-scope rule became concrete.** EH-15-B made the standing corpus guard-class-scoped:
  relevant boards import must-fire controls for the classes they touch instead of pretending every
  docs-only or adapter-only slice needs the whole corpus. That keeps the discipline load-bearing
  without making every future review drag irrelevant fixtures behind it.

## What hurt

- **The board missed the motivating bug.** The release batch exists because structured review,
  pre-board review, and D.6 status were not enough to catch the C4 empty-map fail-closed bypass.
  The process needed a non-ceremonial falsification backstop and then needed to preserve the catch
  as repeatable machinery.

- **Regex prose policing was the wrong layer for goal cards.** Several rounds tried to tune a
  natural-language verifier into something exact. Each patch closed one phrasing class and exposed
  another, or risked rejecting legitimate launch text. The durable lesson is to hard-gate structure
  and metadata for non-gating adapters, not fuzzy prose.

- **"Exercised by verify-all" was easy to overstate.** EH-15-A's first shapes could confuse "path
  mentioned" with "fixture run" and "registered artifact" with "runnable regression." The verifier
  became stronger only after the spoof cases made those distinctions explicit.

- **Fail-closed validation has two opposite failure modes.** EH-15-B had to avoid both
  under-validation, where malformed caller values leak bare exceptions, and over-validation, where
  valid but bad state raises instead of producing a blocker report. The review took multiple rounds
  because both mistakes look like "stricter validation" at a distance.

- **Release labels were stale after the batch moved.** The release docs still said spine-only after
  the post-spine batch merged. That was an honest sequencing artifact, but it would have become an
  overclaim/underclaim mix at tag time: v2.0.0 included more than the spine, while EH-15-C, Move 6,
  and V2-I95 still remained outside the tag.

## Carry-forward

- **Keep falsification separate from certification.** The loose falsification charter should stay
  cheap, fresh, and non-certifying. EH-14 and EH-15 feed its reproducible catches back into
  structured review without turning loose review into a lifecycle board.

- **Promote only crisp classes to EH-15-C.** EH-15-C remains deferred and should stay selective:
  promote anti-pattern lints only when the class is crisp and low-false-positive. Fuzzy classes
  belong in per-deliverable fixtures or the guard-class corpus, not global lint law.

- **Use structural boundaries for non-gating adapters.** For V2-I96-like surfaces, the hard guard is
  metadata, section structure, and frozen boundary text. A goal card can help a human orchestrator,
  but it cannot create evidence, certify review, approve D.6, merge, release, or alter lifecycle
  authority.

- **Keep Move 6 and V2-I95 honest.** Move 6 remains open. V2-I95 Artifact Library is implemented
  only on `wip/preserve-v2i95-v2i125-move6` and is not merged into v2.0.0. C5 and scheduling
  authority remain deferred.

- **Do not cut the tag in-session.** This retro and the release-doc restamp prepare the maintainer
  to cut `v2.0.0`; they do not cut it, merge it, or publish the GitHub release.
