---
id: gemini-cli-consumer-cutoff-impact-response-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-v1
status: proposed
date: 2026-06-19
depends_on:
  - v1.10.0-antigravity-cli-migration-proposal
  - v1.10.0-antigravity-cli-migration-architecture
  - v1.10.0-agy-google-dispatch-spec
  - v1.10.0-agy-fallback-contract-spec
  - adopter-v1-10-0-upgrade-guide
canonical_sources:
  - README.md
  - CHANGELOG.md
  - ROADMAP.md
  - tokens.md
  - docs/adopter-v1-10-0-upgrade-guide.md
  - docs/specs/v1.10.0-agy-fallback-contract-spec.md
  - docs/specs/v1.10.0-agy-google-dispatch-spec.md
  - scripts/cli-probe.sh
  - scripts/dispatch-family-review.sh
external_references:
  - https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/
---

# Gemini CLI Consumer Cutoff Impact Response Proposal

## 1. Purpose

Update the framework's adopter guidance and host diagnostics after Google's
Gemini CLI to Antigravity CLI transition announcement reached its consumer
cutoff date.

The framework already has the important runtime architecture: v1.10.0 added AGY
(`agy`) as the guarded execution CLI substrate for Gemini-family dispatch while
preserving `family: gemini` and the single Google provider-equivalence slot.
The remaining problem is that some adopter-facing prose still reads as if
Gemini CLI is a generally safe legacy path for all users. As of June 18, 2026,
that is no longer true for consumer/free Gemini CLI access.

This proposal recommends a docs-and-diagnostics impact response. It does not
remove Gemini CLI, rename the Gemini family, or silently alter existing dispatch
behavior.

## 2. External Signal

Google published "An important update: Transitioning Gemini CLI to Antigravity
CLI" on May 19, 2026. The post says Antigravity CLI is available, Google is
unifying Gemini CLI effort into Antigravity CLI, and Antigravity CLI keeps key
Gemini CLI workflow concepts such as Agent Skills, Hooks, Subagents, and
Extensions as Antigravity plugins.

The same post gives the date that matters for adopters: on June 18, 2026,
Gemini CLI and Gemini Code Assist IDE extensions stop serving requests for
Google AI Pro, Google AI Ultra, and free individual users. Enterprise and
Standard Gemini Code Assist customers, Gemini Code Assist for GitHub through
Google Cloud, and paid Gemini / Gemini Enterprise Agent Platform API-key paths
remain supported.

Date context for this proposal: the announcement's operational boundary is
June 18, 2026. Local session logs and UTC review captures can straddle June
18/19, so downstream specs should key behavior to the announced cutoff date,
not to the author's local clock.

## 3. Current Framework State

The framework already contains the core Antigravity migration architecture:

- `tokens.md` defines `<CLI_AGY?>`, `<CLI_AGY_DISABLE?>`, and
  `<CLI_AGY_TIMEOUT?>`.
- `scripts/cli-probe.sh` probes both AGY and Gemini CLI and describes the
  Google-family resolution chain.
- `scripts/dispatch-family-review.sh` supports `family: gemini` with
  `execution_cli: agy`, plus the Slice 5 AGY to Gemini fallback contract.
- `scripts/verify-family-dispatch.sh` accepts only the narrow Gemini-via-AGY
  substrate exception and rejects `family: agy`.
- `docs/specs/v1.10.0-agy-fallback-contract-spec.md` records the exact
  `execution_cli_fallback` policy and result fields.
- Runtime overlays can generate an AGY package, but AGY plugin activity remains
  non-evidence.

Local probe on the maintainer host at proposal time reported healthy `agy
1.0.9` and installed `gemini 0.44.0`. The repo's mechanics are broadly ready
for AGY; the remaining impact is adopter guidance, diagnostics, and
release-policy clarity.

## 4. Problem Statement

The current docs preserve important compatibility language, but the wording can
now mislead consumer/free users:

- `docs/adopter-v1-10-0-upgrade-guide.md` says existing Gemini CLI users have
  "no immediate intent rewrite required" and "You can stop here."
- `README.md` says existing intent files do not need to change to keep working.
- `README.md` describes AGY as optional when a deliverable opts into
  `intent.expected_cli: agy`.
- The fallback contract says Gemini CLI remains the legacy fallback, without
  always distinguishing enterprise/paid Gemini CLI access from consumer/free
  Gemini CLI access after June 18, 2026.

These statements are still schema-compatible and historically true for v1.10.0,
but they are no longer good operational advice for users whose Gemini CLI access
was served through the consumer/free channels Google retired.

## 5. Decision Proposal

Adopt this guidance:

1. AGY is the recommended Google-family execution path for all new adopter work.
2. Consumer/free Google-family dispatch should be treated as AGY-required after
   June 18, 2026.
3. Gemini CLI remains supported only as a legacy, compatibility, enterprise, or
   paid/API-key path.
4. Existing intent compatibility remains unchanged: the wrapper should not
   silently promote legacy Gemini-direct intents to AGY.
5. The AGY to Gemini fallback contract remains valid, but docs should say that
   fallback is only operationally useful when the host's Gemini CLI credentials
   are still entitled to serve requests.

The proposal separates runtime behavior from operator guidance. Compatibility
remains stable; advice becomes current.

## 6. Proposed Scope

### 6.1 Documentation updates

Update:

- `README.md`: distinguish schema compatibility from consumer/free operational
  viability; describe AGY as operationally required for consumer/free
  Google-family dispatch after June 18, 2026 and optional only for
  enterprise/paid Gemini CLI users who intentionally stay on legacy Gemini.
- `docs/adopter-v1-10-0-upgrade-guide.md`: keep the compatibility guarantee,
  qualify "You can stop here," add an "After June 18, 2026" section, and mark
  `--expected-cli gemini`, `LLM_DEV_AGY_DISABLE=1`, and
  `execution_cli_fallback.allowed_clis: [gemini]` as enterprise/paid legacy
  controls rather than general rollback recommendations.
- `docs/specs/v1.10.0-agy-fallback-contract-spec.md`: clarify that Gemini
  fallback records honest provenance but cannot make a non-serving consumer
  Gemini CLI useful after the cutoff.
- `tokens.md`: qualify `<CLI_GEMINI?>` as legacy/enterprise/paid after the
  cutoff and `<CLI_AGY?>` as the recommended Google-family path for new work.
- `templates/02-phase-dispatch-handoff.md`: add the dated operational note near
  the Gemini-via-AGY and fallback sections.
- `docs/specs/reviewer-failure-modes-quickref.md`: add a quick reference note
  for `legacy-gemini-without-override` and consumer cutoff confusion.

Do not edit frozen historical handoff prompts only to rewrite old dated
guidance; preserve them as historical records unless a separate docs-truth spec
authorizes it.

### 6.2 Diagnostics updates

Add a non-failing diagnostic to `scripts/cli-probe.sh`:

- When the effective probe date is on or after 2026-06-18, AGY is missing or
  unhealthy, and Gemini CLI is present, emit a warning that Gemini CLI may
  require enterprise/paid entitlement and that consumer/free users should
  install or repair AGY.
- When a post-cutoff dispatch or doctor context can statically observe a
  declared legacy Gemini path, such as `expected_cli: gemini`,
  `LLM_DEV_AGY_DISABLE=1`, or
  `execution_cli_fallback.allowed_clis: [gemini]`, emit the same warning even
  if AGY is healthy. This avoids suppressing the warning in the common failure
  mode where AGY transiently fails and fallback reaches a non-serving consumer
  Gemini CLI.
- Do not fail the probe solely because of the date. Enterprise/paid Gemini CLI
  remains valid.
- Do not require a live Gemini request during probe.
- Make the effective date testable without changing the system clock, for
  example with an orchestrator-only test override such as `LLM_DEV_PROBE_DATE`.

Optionally thread that warning through `scripts/llm-dev doctor` if the wrapper
does not already surface the full `cli-probe.sh` output.

### 6.3 Release notes

Add a small patch-line release note, likely v1.12.x or the next active patch
line, with this message:

- Google consumer/free Gemini CLI serving ended on June 18, 2026.
- The framework already supports AGY for Gemini-family dispatch.
- New consumer/free Google-family work should use `expected_cli: agy`.
- Gemini CLI fallback remains only for hosts with valid enterprise/paid/API-key
  access.

## 7. Non-Goals

- No Gemini CLI removal.
- No `family: agy`.
- No strict-P3 provider-cardinality change.
- No automatic rewrite of existing dispatch intents.
- No silent runtime promotion from `expected_cli: gemini` or missing
  `expected_cli` to AGY.
- No API-backed Google dispatch substrate.
- No live auth/account probing that stores account identifiers, emails, tokens,
  refresh tokens, or other secrets.

## 8. Compatibility and Risk

Existing committed manifests, dispatch intents, dispatch results, lifecycle
receipts, and fixtures should continue to validate. The only proposed code
change is an advisory probe warning.

The highest-risk current behavior is operator prose that suggests Gemini CLI is
still an equally useful general fallback. The fix is to distinguish
compatibility from operational viability.

The highest risk of overcorrection is globally failing Gemini CLI paths, which
would break enterprise/paid users and contradict Google's stated continued
support. The response must be a warning and guidance update, not a removal.

## 9. Acceptance Criteria

- README and adopter upgrade guide distinguish schema compatibility from
  consumer/free operational viability after June 18, 2026.
- AGY is described as the normal Google-family path for new consumer/free work.
- Gemini CLI is described as legacy/enterprise/paid rather than removed.
- `LLM_DEV_AGY_DISABLE=1` and `--expected-cli gemini` are documented as
  legacy/enterprise/paid rollback controls.
- Diagnostics warn, but do not fail, when a post-cutoff host has Gemini CLI but
  lacks healthy AGY, or when a post-cutoff intent declares Gemini-direct or
  Gemini-fallback execution.
- The probe warning can be tested deterministically without changing the system
  clock.
- The warning stores no secrets and performs no live billable request.
- Edited docs continue to state that AGY and Gemini CLI count as one
  `google`/`gemini` provider slot.
- `bash scripts/verify-frontmatter.sh` passes.
- `bash scripts/verify-schema.sh` passes.
- A targeted review board has reviewed this proposal before implementation.

## 10. Review Questions

1. Is docs-and-diagnostics enough, or should the wrapper itself refuse new
   consumer/free Gemini-direct dispatches after the cutoff?
2. Should the proposed `cli-probe.sh` warning be date-gated permanently, or
   should it be tied to a configurable environment variable for testability?
3. Are there adopter personas for whom "consumer/free AGY-required" is too
   strong because their Gemini CLI remains valid outside enterprise?
4. Should this ship as a v1.12.x patch, or be folded into the next planned
   release line?
5. Does any proposed wording accidentally imply that AGY and Gemini CLI count as
   separate strict-P3 provider slots?

## 11. Review Status

Claude reviewed this proposal through `dispatch-family-review.sh` and returned
Approve in
`review-board/gemini-cli-consumer-cutoff-impact-response-proposal-claude-review-r3.md`.
This is the primary model-attested approval: the dispatch selected Claude
`opus`, completed without a 429 classification, and wrote the worker artifact
recorded in the dispatch result.

Gemini-family review through AGY returned a corroborating Approve in
`review-board/gemini-cli-consumer-cutoff-impact-response-proposal-gemini-agy-review-r2.md`.
The first AGY attempt failed the F35 stdout-shape gate, then the tighter r2
redispatch completed and verifies cleanly with the dispatch result. The result
also records a stderr throttle warning and `cli-default-unknown` model identity,
so this leg is useful Google-family corroboration rather than a stronger
attestation than the Claude gate.

Claude review finding PR-T-4 asked for the nonexistent Claude r2 reference to
be corrected. This committed proposal resolves that by referencing the
materialized Claude r3 artifact; the captured review artifacts remain unchanged
as provenance.
