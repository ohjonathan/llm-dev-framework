---
id: gemini-cli-consumer-cutoff-impact-response-implementation-orchestrator-prompt
type: reference
status: draft
date: 2026-06-19
target_release: v1.12.1
parent_deliverable_id: gemini-cli-consumer-cutoff-impact-response-proposal
depends_on:
  - gemini-cli-consumer-cutoff-impact-response-proposal
  - v1.10.0-antigravity-cli-migration-proposal
  - v1.10.0-agy-google-dispatch-spec
  - v1.10.0-agy-fallback-contract-spec
  - adopter-v1-10-0-upgrade-guide
---

# Gemini CLI Consumer Cutoff Impact Response Implementation Orchestrator Prompt

Use this prompt to implement the accepted proposal in
`docs/gemini-cli-consumer-cutoff-impact-response-proposal.md`. This is a
docs-and-diagnostics slice. It must make the June 18, 2026 Google consumer/free
Gemini CLI cutoff visible to adopters without removing Gemini CLI, adding
`family: agy`, changing strict-P3 provider cardinality, silently promoting
legacy Gemini intents to AGY, or performing live auth/account probing.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Start from `main` after PR #76 has merged.
3. Create branch `codex/gemini-cli-cutoff-phase-a`.
4. Inspect local dirt and stage only files belonging to this slice.
5. Read the accepted proposal and the latest PR #76 review comment before
   editing. Treat the proposal as the source of truth and the PR comment as
   implementation guidance.

## Load First

- `docs/gemini-cli-consumer-cutoff-impact-response-proposal.md`
- `docs/logs/2026-06-18_gemini-cli-consumer-cutoff-impact-response-proposa.md`
- `README.md`
- `docs/adopter-v1-10-0-upgrade-guide.md`
- `docs/specs/v1.10.0-agy-fallback-contract-spec.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `tokens.md`
- `templates/02-phase-dispatch-handoff.md`
- `docs/specs/reviewer-failure-modes-quickref.md`
- `scripts/cli-probe.sh`
- `scripts/llm-dev`
- `scripts/verify-all.sh`
- `examples/v1_10_0-agy-cli-migration-fixtures/`
- representative dispatch-intent YAML under `review-board/` and `examples/`
  that contains `dispatches[*].expected_cli` and
  `execution_cli_fallback.allowed_clis`

Read-only provenance:

- `review-board/gemini-cli-consumer-cutoff-impact-response-proposal-claude-review-r3.md`
- `review-board/gemini-cli-consumer-cutoff-impact-response-proposal-gemini-agy-review-r2.md`
- `review-board/gemini-cli-consumer-cutoff-impact-response-proposal-dispatch-result.yaml`

Do not edit the review-board captures or review artifacts from PR #76 just to
fix citation nits. They are provenance.

## Scope

Allowed paths:

- `README.md`
- `CHANGELOG.md`
- `docs/adopter-v1-10-0-upgrade-guide.md`
- `docs/specs/v1.10.0-agy-fallback-contract-spec.md`
- `docs/specs/reviewer-failure-modes-quickref.md`
- `tokens.md`
- `templates/02-phase-dispatch-handoff.md`
- `scripts/cli-probe.sh`
- `scripts/llm-dev`
- `examples/v1_10_0-agy-cli-migration-fixtures/`
- `scripts/verify-all.sh`
- optional focused helper/fixture files under `examples/` if needed
- Ontos log under `docs/logs/`

Forbidden paths:

- `scripts/dispatch-family-review.sh`, unless a verifier failure proves it is
  strictly necessary for warning surfacing.
- `scripts/verify-family-dispatch.sh`
- `manifest/deliverable-manifest.schema.yaml`
- historical handoff prompts and frozen historical logs, except for a new
  session log.
- review-board raw captures and final review artifacts from the proposal.
- runtime overlay generated outputs.

## Deliverable Id

deliverable id: `gemini-cli-consumer-cutoff-impact-response-phase-a`

Use this exact token for any new fixture metadata, review-board dispatches,
session log title, and final status language.

## User Goal

The user wants the accepted proposal built end to end. Success means adopter
docs no longer imply that Gemini CLI is a general consumer/free fallback after
June 18, 2026, and framework diagnostics warn operators when a post-cutoff host
or manifest is likely to route Google-family work through legacy Gemini CLI.

The slice must preserve compatibility. A host with valid enterprise, paid, or
API-key Gemini CLI access must still be allowed. Warnings must be advisory and
non-failing.

## Implementation Plan

### 1. Documentation updates

Update the public guidance named by the proposal:

- `README.md`: distinguish schema compatibility from consumer/free operational
  viability. Say AGY is the normal Google-family execution path for new
  consumer/free work after June 18, 2026. Say Gemini CLI remains valid for
  legacy, enterprise, paid, and API-key contexts.
- `docs/adopter-v1-10-0-upgrade-guide.md`: keep the compatibility guarantee,
  but qualify "no immediate intent rewrite required" and "You can stop here."
  Add a dated "After June 18, 2026" note. Reframe `--expected-cli gemini`,
  `LLM_DEV_AGY_DISABLE=1`, and
  `execution_cli_fallback.allowed_clis: [gemini]` as legacy/enterprise/paid
  rollback controls, not general consumer/free advice.
- `docs/specs/v1.10.0-agy-fallback-contract-spec.md`: state that Gemini
  fallback records honest provenance but cannot make non-serving consumer/free
  Gemini CLI credentials useful after the cutoff.
- `tokens.md`: qualify `<CLI_GEMINI?>` as legacy/enterprise/paid after the
  cutoff and `<CLI_AGY?>` as the recommended Google-family path for new
  consumer/free work.
- `templates/02-phase-dispatch-handoff.md`: add the dated operational note near
  Gemini-via-AGY and fallback sections. Keep `family: gemini` and
  `execution_cli: agy` semantics intact.
- `docs/specs/reviewer-failure-modes-quickref.md`: update
  `legacy-gemini-without-override` or add a nearby note for consumer cutoff
  confusion.
- `CHANGELOG.md`: add a small next-patch note. The current changelog uses dated
  release headers rather than an `Unreleased` bucket, so use `v1.12.1` unless
  the repo has moved to a newer active patch line.

Do not rewrite old historical handoff prompts solely because their advice is
dated. If a live/public doc quotes old wording, update that live doc only.

### 2. `cli-probe.sh` non-failing warnings

Add a non-failing post-cutoff diagnostic. The warning must be visible in probe
output and should also be easy for tests to assert.

Date behavior:

- Cutoff date is inclusive: `2026-06-18`.
- Default effective date is `date -u +%Y-%m-%d`.
- Add `LLM_DEV_PROBE_DATE` as an orchestrator/test override.
- `LLM_DEV_PROBE_DATE` must be strict `YYYY-MM-DD`.
- Invalid override values should fail with exit 64 and a clear message before
  emitting a misleading warning.
- No behavior should depend on local timezone.

Host-state warning:

- If effective date is on or after `2026-06-18`, Gemini CLI is present, and AGY
  is missing or unhealthy, emit an advisory warning:
  consumer/free Gemini CLI serving ended on June 18, 2026; Gemini CLI may
  require enterprise/paid/API-key entitlement; install/repair AGY for
  consumer/free Google-family work.
- Do not fail solely because this warning fires.
- Do not perform a live Gemini request.
- Do not inspect, print, or store account identifiers, emails, tokens, refresh
  tokens, or any secret-bearing credential material.

Intent/static warning:

- If effective date is on or after `2026-06-18`, warn when a dispatch-intent or
  doctor context statically declares a legacy Gemini path, even when AGY is
  healthy.
- Statically observable triggers include:
  - any mapping with `expected_cli: gemini`;
  - `execution_cli_fallback.allowed_clis` containing `gemini`;
  - `LLM_DEV_AGY_DISABLE` set in the environment.
- Important input-shape distinction: `expected_cli` and
  `execution_cli_fallback.allowed_clis` live in dispatch-intent YAML, not in the
  deliverable manifest. The deliverable manifest only advertises capabilities
  such as `execution_cli_fallback_supported: true` and
  `cli_capability_matrix`.
- Prefer adding `--intent FILE` to `scripts/cli-probe.sh` for dispatch-intent
  scans. Keep existing `--manifest FILE` behavior for R-27/version-signature
  manifest checks. Do not make `--manifest` silently pretend to validate
  intent-only fields.
- Use structured YAML parsing for `--intent` scans. Do not use ad hoc greps.
- Walk nested mappings/lists defensively so current dispatch-intent and
  dispatch-result-like fixture shapes are handled.
- Live warning inputs are forward-looking dispatch intents. Dispatch-result
  files are historical receipts; they may be used only as structural parser
  fixtures, not as live warning sources.
- If intent YAML cannot be parsed, fail with exit 64 and a clear
  `intent-load-failed` or equivalent input-error message rather than silently
  ignoring the warning check.
- Manifest-level warnings are optional and must be tied only to manifest-level
  facts. Do not treat `execution_cli_fallback_supported: true` alone as a
  legacy-Gemini risk; it is just a capability declaration.

Warning copy should be short, stable, and fixture-friendly. Prefer one stable
token such as `post-cutoff-legacy-gemini-warning` in the line.

### 3. `scripts/llm-dev doctor` surfacing

`scripts/llm-dev doctor --manifest <path>` already accepts a deliverable
manifest. Add an explicit dispatch-intent input, preferably
`scripts/llm-dev doctor --intent <path>`, and make the same warning visible
through doctor when that intent declares post-cutoff legacy Gemini execution or
when `LLM_DEV_AGY_DISABLE` is set.

Acceptable implementations:

- Call `scripts/cli-probe.sh --intent <path>` in a scoped way and surface only
  the warning lines, preserving doctor readability; or
- factor a small shared helper if that is cleaner and does not create a large
  abstraction.

Doctor must not fail solely because of the cutoff warning. It may still fail for
pre-existing doctor failures.

### 4. Fixtures and tests

Add focused fixtures for the warning behavior. At minimum cover:

- pre-cutoff date: no warning for the same state;
- post-cutoff with Gemini present and AGY missing/unhealthy: warning, exit code
  unchanged except for pre-existing missing-family semantics;
- post-cutoff dispatch intent with `expected_cli: gemini`: warning even when
  AGY is healthy;
- post-cutoff dispatch intent with
  `execution_cli_fallback.allowed_clis: [gemini]`: warning;
- clean deliverable manifest with only `execution_cli_fallback_supported: true`:
  no legacy-Gemini warning from that field alone;
- post-cutoff `LLM_DEV_AGY_DISABLE=1`: warning;
- invalid `LLM_DEV_PROBE_DATE`: exit 64 with clear error;
- invalid `--intent` YAML: exit 64 with clear error;
- no warning that implies `family: agy`.

Prefer a small Python or shell fixture under `examples/` that stubs PATH with
fake `agy` and `gemini` binaries. Wire it into `scripts/verify-all.sh` so the
behavior stays covered.

Keep fixture output deterministic. Do not rely on real local Gemini or AGY
credentials.

### 5. Release and bookkeeping

- Update `CHANGELOG.md` with a concise docs/diagnostics note.
- Add an Ontos session log at the end with Goal, Key Decisions, Alternatives
  Considered, Impacts, and Testing.
- Run `ontos map --sync-agents` after adding docs/logs.

## Acceptance Criteria

- README and adopter guide distinguish compatibility from consumer/free
  operational viability after June 18, 2026.
- AGY is documented as the normal Google-family path for new consumer/free
  work.
- Gemini CLI is documented as legacy/enterprise/paid/API-key rather than
  removed.
- `LLM_DEV_AGY_DISABLE=1`, `--expected-cli gemini`, and Gemini fallback policy
  are documented as legacy/enterprise/paid rollback controls.
- `cli-probe.sh` emits a non-failing post-cutoff warning when the host has
  Gemini CLI but lacks healthy AGY.
- `cli-probe.sh --intent` or `doctor --intent` emits a non-failing post-cutoff
  warning when a dispatch intent declares Gemini-direct or Gemini-fallback
  execution.
- `cli-probe.sh --manifest` continues to serve manifest/R-27 checks and does
  not silently scan for intent-only fields that deliverable manifests do not
  own.
- `LLM_DEV_PROBE_DATE` makes warning tests deterministic and uses strict,
  timezone-neutral parsing.
- No warning performs live auth/account probing or stores secret material.
- Edited docs still state that AGY and Gemini CLI count as one
  `google`/`gemini` provider slot.
- No implementation path introduces `family: agy`.
- Existing AGY fixture and dispatch verification semantics still pass.

## Review Plan

This is a Phase A implementation slice. After implementation and local
validation, run a targeted advisory review board unless the user explicitly
asks to skip it. This targeted review is recommendation-only and is not a
strict-P3 lifecycle attestation; host-max family count is expected to be two
non-author families for this slice.

Minimum targeted review:

- Claude family, lens `alignment` or Template 04 equivalent.
- Gemini family, lens `adversarial` or Template 05 equivalent.

Gemini execution caveat: the proposal review for this same deliverable hit an
AGY F35 stdout-shape failure on the first attempt, and the successful AGY r2
still carried a 429/throttle caveat. For verdict-shaped implementation review,
either budget for an AGY retry or intentionally use Gemini-direct with
`--expected-cli gemini` plus a non-empty
`legacy_execution_cli_override_reason`, recording the reason honestly. Do not
hide AGY F35/429 caveats.

Review prompts should ask reviewers to verify:

- warnings are advisory, not behavior changes;
- no `family: agy`;
- no live auth/account probing;
- post-cutoff date and `LLM_DEV_PROBE_DATE` semantics are deterministic;
- dispatch-intent scanning uses structured parsing and catches
  `expected_cli: gemini` plus Gemini fallback policy;
- deliverable manifest scanning does not falsely claim to check intent-only
  fields;
- docs avoid implying enterprise/paid Gemini CLI is removed.

If review-board dispatch is unavailable because of provider limits, record an
honest blocker or provider-limited fallback note. Do not fabricate review
evidence.

## Validation Commands

Run these before final response:

```bash
bash scripts/cli-probe.sh
LLM_DEV_PROBE_DATE=2026-06-17 bash scripts/cli-probe.sh --intent <clean-dispatch-intent-fixture>
LLM_DEV_PROBE_DATE=2026-06-18 bash scripts/cli-probe.sh --intent <legacy-gemini-dispatch-intent-fixture>
LLM_DEV_PROBE_DATE=2026-06-18 bash scripts/llm-dev doctor --intent <legacy-gemini-dispatch-intent-fixture>
bash scripts/verify-frontmatter.sh
bash scripts/verify-schema.sh
bash scripts/verify-shellcheck.sh
bash scripts/verify-all.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "gemini-cli-consumer-cutoff-impact-response-phase-a" --auto
```

If the final implementation uses a dedicated fixture command instead of the two
inline `cli-probe.sh --intent` commands above, run that fixture directly and
through `verify-all.sh`.

## Stop Conditions

Stop only if one of these occurs:

- The warning cannot be implemented without changing dispatch selection,
  fallback authorization, or strict-P3 provider cardinality.
- The implementation would require `family: agy`.
- The implementation would require a live Gemini or AGY auth/account request.
- The repo's manifest shapes are too ambiguous to parse safely without a schema
  change. In that case, document the ambiguity and propose the narrow schema
  addition separately.
- Validation exposes an existing unrelated failure that blocks proving this
  slice; record the failure exactly and do not paper over it.

CLI unavailability is not a stop condition by itself. Use stubs/fixtures for
diagnostic tests and record live CLI limitations honestly.

## Commit / PR / Merge Policy

Unless the user explicitly authorizes publishing:

| Action | May perform in session? | Owner |
| --- | --- | --- |
| git commit | No, unless explicitly authorized | Maintainer-deferred |
| git tag | No | Maintainer-deferred |
| git push | No | Maintainer-deferred |
| GitHub PR / merge | No | Maintainer-deferred |
| GitHub release | No | Maintainer-deferred |

If the user authorizes a PR, open it as a draft first. The PR body must include
what changed, why it changed, user/developer impact, and validation commands.

## Final Response Status Language

If implementation and validation pass:

`gemini-cli-consumer-cutoff-impact-response-phase-a: implementation complete; advisory diagnostics added; strict-P3 cardinality unchanged; maintainer release actions deferred`

If implementation is blocked:

`gemini-cli-consumer-cutoff-impact-response-phase-a: blocked — <specific blocker>; no dispatch behavior changed`
