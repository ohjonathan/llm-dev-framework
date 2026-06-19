---
id: log_20260618_gemini-cli-consumer-cutoff-impact-response-phase-a
type: log
status: complete
event_type: chore
source: codex
branch: codex/gemini-cli-cutoff-phase-a
created: 2026-06-18
---

# gemini-cli-consumer-cutoff-impact-response-phase-a

## Summary

Implemented the Phase A docs-and-diagnostics response for Google's June 18,
2026 consumer/free Gemini CLI serving cutoff.

## Goal

Make the cutoff visible to adopters without removing Gemini CLI, introducing
`family: agy`, changing strict-P3 provider cardinality, silently promoting
legacy Gemini intents to AGY, or performing live auth/account probing.

## Key Decisions

- Added advisory-only post-cutoff diagnostics rather than dispatch refusal.
- Added `LLM_DEV_PROBE_DATE` as a strict `YYYY-MM-DD` test override so warning
  behavior is deterministic and UTC-neutral.
- Added `scripts/cli-probe.sh --intent` for structured dispatch-intent YAML
  scans. Kept `--manifest` scoped to manifest/R-27 version-signature checks.
- Warn on statically declared legacy Gemini paths (`expected_cli: gemini`,
  `execution_cli_fallback.allowed_clis: [gemini]`) even when AGY is healthy,
  closing the PR #76 entitlement-blind-spot guidance.
- Keep the intent walk conservative for Phase A: any supplied intent document
  containing static Gemini-direct or Gemini-fallback declarations can warn,
  including advisory or superseded rows. This remains acceptable while the
  signal is advisory-only; a future gating signal should narrow to active
  dispatch rows first.
- Kept the release note pending instead of released so the slice does not widen
  `manifest_version` or touch the deliverable schema.

## Changes Made

- `scripts/cli-probe.sh` emits non-failing
  `post-cutoff-legacy-gemini-warning` lines for post-cutoff host, intent, and
  kill-switch triggers, and exits 64 for invalid probe dates or invalid intent
  YAML.
- `scripts/llm-dev doctor --intent <path>` surfaces the same warning without
  dumping the full probe report and only fails for input errors.
- Added a stubbed fixture suite under
  `examples/post-cutoff-legacy-gemini-warning-fixtures/` plus
  `examples/post-cutoff-legacy-gemini-warning-fixture.py`, wired through
  `scripts/verify-all.sh`.
- Updated README, adopter guide, fallback contract spec, tokens, dispatch
  handoff template, reviewer quickref, and CHANGELOG to distinguish schema
  compatibility from post-cutoff consumer/free operational viability.
- Extended `examples/_fixture_lib.py` with an optional `env` parameter for
  scoped fixture command execution.

## Alternatives Considered

- Hard-failing Gemini-direct or Gemini-fallback dispatch after the cutoff was
  rejected because enterprise, paid, and API-key Gemini CLI access remains
  valid.
- Widening `manifest_version` to `1.12.1` was rejected for this slice because
  the work is docs-and-diagnostics only and the implementation handoff forbids
  schema edits.
- Grep-based intent scanning was rejected; the implementation uses PyYAML and
  recursively walks mappings/lists.

## Impacts

- Consumer/free adopters now see AGY as the normal Google-family path after
  June 18, 2026.
- Existing Gemini CLI paths remain compatible for entitled legacy contexts.
- Diagnostics can be asserted in fixtures without depending on real local
  Gemini or AGY credentials.
- Strict-P3 provider cardinality remains unchanged; AGY and Gemini CLI still
  occupy one google/gemini provider slot.

## Testing

- `bash scripts/cli-probe.sh`
- `LLM_DEV_PROBE_DATE=2026-06-17 bash scripts/cli-probe.sh --intent examples/post-cutoff-legacy-gemini-warning-fixtures/clean-intent.yaml`
- `LLM_DEV_PROBE_DATE=2026-06-18 bash scripts/cli-probe.sh --intent examples/post-cutoff-legacy-gemini-warning-fixtures/legacy-expected-cli-intent.yaml`
- `python3 examples/post-cutoff-legacy-gemini-warning-fixture.py`
- `bash scripts/verify-family-dispatch.sh --intent review-board/gemini-cli-consumer-cutoff-impact-response-phase-a-dispatch-intent.yaml --result review-board/gemini-cli-consumer-cutoff-impact-response-phase-a-dispatch-result.yaml`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/llm-dev verify-live-docs`
- `bash scripts/verify-version-bump.sh --allow-untagged-newest`
- `bash scripts/verify-all.sh`
- `git diff --check`

## Review

Targeted advisory review board:

- This board is an advisory implementation review, not a strict-P3 D.2
  lifecycle board. The review-board intent keeps `phase: D.2` on individual
  rows only as D.2-compatible role labels for traceability. Because
  Gemini-family execution was blocked on this host, both completed review
  artifacts are Claude-family captures.
- `gemini-cli-consumer-cutoff-impact-response-phase-a-claude-alignment-review-r1`
  completed through Claude with verdict `Approve`.
- `gemini-cli-consumer-cutoff-impact-response-phase-a-gemini-adversarial-review-r1`
  was attempted through AGY first. AGY produced provider-limited captures: one
  response wrote the verdict-like artifact outside wrapper-validated stdout,
  and the constrained retry timed out after unrelated validation narration.
- The same Gemini-family dispatch was then attempted through documented
  Gemini-direct legacy override provenance, but the host returned the
  post-cutoff Gemini CLI ineligible-tier authentication error.
- `gemini-cli-consumer-cutoff-impact-response-phase-a-claude-substitute-adversarial-review-r1`
  is the narrow same-role cross-family substitute for that blocked Gemini
  adversarial review. It completed through Claude with verdict `Approve`.
- `scripts/verify-family-dispatch.sh --intent review-board/gemini-cli-consumer-cutoff-impact-response-phase-a-dispatch-intent.yaml --result review-board/gemini-cli-consumer-cutoff-impact-response-phase-a-dispatch-result.yaml`
  passes with the Gemini adversarial row recorded as an advisory failed capture
  superseded by the authorized cross-family substitute.

## Closure

- PR #77 was approved for merge with no blocking follow-up requested.
- Two residual notes were accepted and documented: the review-board rows retain
  `phase: D.2` only as traceability labels under an advisory board
  classification, and the Phase A intent walker may warn on advisory or
  superseded rows because the warning remains advisory-only.
- Final merge path is docs-and-diagnostics only; no commits, tags, schema
  version bumps, provider cardinality changes, or hidden Gemini-to-AGY
  promotion were introduced outside the approved Phase A slice.
