---
id: log_20260618_gemini-cli-consumer-cutoff-impact-response-proposa
type: log
status: active
event_type: decision
source: codex
branch: codex/gemini-cli-cutoff-impact-proposal
created: 2026-06-18
---

# Gemini CLI consumer cutoff impact response proposal

## Summary

Drafted a proposal for the framework response to Google's Gemini CLI consumer
cutoff and routed it through the LLM review board with both Claude and
Gemini-family/AGY reviewers.

## Goal

Assess the impact of Google's May 19, 2026 announcement that Gemini CLI and
Code Assist IDE extensions stop serving free, Google AI Pro, and Google AI
Ultra individual users on June 18, 2026, then propose a conservative response
for `llm-dev-framework`.

## Key Decisions

- Added `docs/gemini-cli-consumer-cutoff-impact-response-proposal.md` as a
  proposed docs-and-diagnostics response rather than a runtime behavior change.
- Recommended treating AGY as the normal Google-family execution path for new
  consumer/free work after June 18, 2026 while preserving Gemini CLI as a
  legacy/enterprise/paid entitlement path.
- Kept AGY inside the existing `family: gemini` / Google provider slot and did
  not introduce `family: agy`, preserving strict-P3 family cardinality.
- Recommended no silent runtime promotion from Gemini CLI to AGY; wrappers and
  docs should make the post-cutoff boundary clear, but dispatch semantics stay
  explicit.
- Proposed non-failing probe diagnostics for stale post-cutoff Gemini-only
  setups, including a deterministic `LLM_DEV_PROBE_DATE` test override.
- Routed the proposal through Claude and Gemini/AGY review-board dispatches;
  both returned `Approve`.

## Changes Made

- Created the proposal document with source context, local repository impact,
  recommended response, implementation slices, acceptance criteria, review
  questions, and review-board outcomes.
- Created review-board dispatch intent, prompts, raw captures, result YAML, and
  final review artifacts for Claude r3 and Gemini/AGY r2.
- Updated the proposal review-board section after both reviewers completed,
  including the AGY r1 stdout-shape failure and successful r2 rerun.

## Alternatives Considered

- Removing Gemini CLI support was rejected because enterprise and paid
  entitlement paths remain valid and the existing v1.10.0 fallback contract
  still needs to represent them honestly.
- Creating `family: agy` was rejected because AGY is an execution CLI substrate,
  not a distinct review family.
- Silently promoting Gemini CLI dispatches to AGY was rejected because it would
  hide execution identity from receipts and review provenance.
- Doing nothing was rejected because existing README and adopter-guide language
  can mislead consumer/free users after the June 18, 2026 cutoff.

## Impacts

- The proposal gives reviewers enough context to decide whether to proceed with
  a follow-up docs-and-diagnostics implementation slice.
- It narrows expected implementation to documentation, fallback-contract
  wording, templates, reviewer quick references, probe warnings, and tests.
- It leaves runtime dispatch compatibility intact for existing enterprise/paid
  Gemini CLI users.

## Testing

- `ontos activate`
- `bash scripts/cli-probe.sh`
- `bash scripts/dispatch-family-review.sh --family claude --lens proposal-reviewer --prompt-file review-board/.prompts/gemini-cli-consumer-cutoff-impact-response-proposal-claude.prompt.md --model auto --dispatch-id gemini-cli-consumer-cutoff-impact-response-proposal-claude-review-r3 --artifact-path review-board/gemini-cli-consumer-cutoff-impact-response-proposal-claude-review-r3.md --intent-file review-board/gemini-cli-consumer-cutoff-impact-response-proposal-dispatch-intent.yaml --result-file review-board/gemini-cli-consumer-cutoff-impact-response-proposal-dispatch-result.yaml`
- `bash scripts/dispatch-family-review.sh --family gemini --expected-cli agy --lens proposal-reviewer --prompt-file review-board/.prompts/gemini-cli-consumer-cutoff-impact-response-proposal-gemini-agy.prompt.md --model auto --dispatch-id gemini-cli-consumer-cutoff-impact-response-proposal-gemini-agy-review-r2 --artifact-path review-board/gemini-cli-consumer-cutoff-impact-response-proposal-gemini-agy-review-r2.md --intent-file review-board/gemini-cli-consumer-cutoff-impact-response-proposal-dispatch-intent.yaml --result-file review-board/gemini-cli-consumer-cutoff-impact-response-proposal-dispatch-result.yaml`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/gemini-cli-consumer-cutoff-impact-response-proposal-dispatch-intent.yaml --result review-board/gemini-cli-consumer-cutoff-impact-response-proposal-dispatch-result.yaml`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-schema.sh`
