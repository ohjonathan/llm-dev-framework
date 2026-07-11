---
id: log_20260709_merge-pull-request-195-from-ohjonathan-codex-v2-0
type: log
status: active
event_type: retire-legacy-gemini-cli-workflow
source: cli
branch: main
created: 2026-07-09
---

# Retire Legacy Gemini CLI Workflow

## Goal

Remove legacy Gemini CLI from active Gemini-family workflow paths. Gemini CLI
is retired, so it must not be used as a direct dispatch override or as the AGY
fallback route.

## Key Decisions

- Gemini-family dispatch now uses `expected_cli: agy`; `expected_cli: gemini`
  and `--expected-cli gemini` are refused before provider invocation.
- `execution_cli_fallback.allowed=true` is rejected at intent preflight rather
  than authorizing AGY to Gemini fallback.
- `LLM_DEV_AGY_DISABLE` is now a retired kill switch that halts
  `expected-cli-unavailable`.
- `scripts/cli-probe.sh` and `scripts/llm-dev doctor --intent` treat retired
  Gemini CLI paths as failures, not non-failing advisories.
- Historical fallback docs/fixtures remain identifiable as historical context;
  active README, token, template, quickref, and AGY dispatch guidance now point
  operators to AGY-only dispatch or provider/tool-limited halt.

## Alternatives Considered

- Preserve legacy Gemini CLI for entitled hosts: rejected because Gemini CLI is
  retired and should not remain in the fallback path.
- Leave fallback receipt verification untouched while retiring live dispatch:
  chosen for this patch so old committed receipts remain readable while live
  wrapper/probe/doctor paths can no longer route through Gemini CLI.

## Impacts

- New Gemini-family work must repair AGY or stop as provider/tool-limited.
- Existing tooling no longer reports legacy Gemini CLI as a valid worker CLI.
- Current workflow documentation no longer instructs operators to use
  `gemini -p`, `execution_cli_fallback`, `--expected-cli gemini`, or
  `LLM_DEV_AGY_DISABLE` as fallback/rollback controls.

## Testing

- `bash -n scripts/dispatch-family-review.sh scripts/cli-probe.sh scripts/llm-dev`
- `shellcheck -S warning -f gcc scripts/dispatch-family-review.sh scripts/cli-probe.sh scripts/llm-dev`
- `python3 -m py_compile examples/post-cutoff-legacy-gemini-warning-fixture.py examples/v1_10_0-agy-substrate-fixture.py`
- `python3 examples/post-cutoff-legacy-gemini-warning-fixture.py`
- `python3 examples/v1_10_0-agy-substrate-fixture.py`
- `git diff --check`

## Review Dispatch Attempt

- Created provider-limited D.2 review packet:
  `review-board/legacy-gemini-cli-retirement-review-brief.md`,
  `review-board/legacy-gemini-cli-retirement-D.2-dispatch-intent.yaml`, and
  `review-board/legacy-gemini-cli-retirement-qwen-advisory-D.2-dispatch-intent.yaml`.
- Gemini review leg was not dispatched through legacy CLI because AGY auth is
  unhealthy and legacy Gemini CLI fallback is retired.
- Claude peer dispatch wrote a failed receipt:
  `review-board/legacy-gemini-cli-retirement-D.2-dispatch-result.yaml`;
  raw output was `Not logged in - Please run /login`.
- GLM alignment dispatch wrote a failed receipt in the same result file; OpenCode
  failed before provider execution while opening its local log under
  `/Users/jonathanoh/.local/share/opencode/log/opencode.log`.
- Qwen advisory dispatch wrote a failed advisory receipt:
  `review-board/legacy-gemini-cli-retirement-qwen-advisory-D.2-dispatch-result.yaml`;
  it hit the same local OpenCode startup failure. The advisory verifier accepts
  the failed advisory receipt as non-certifying.
- `verify-family-dispatch --allow-pending` fails the main board because
  non-advisory Claude and GLM receipts are failed, and passes the Qwen advisory
  sidecar as advisory-only.

## Review Dispatch Retry

- User re-authenticated Claude and AGY locally and requested a retry.
- Added a Gemini/AGY adversarial dispatch row and prompt:
  `review-board/legacy-gemini-cli-retirement-D.2-gemini-adversarial.md`.
- Redispatched Claude as round 2 inside the sandbox; it still returned
  `Not logged in - Please run /login`, and the round-2 failed receipt
  superseded the round-1 failed receipt.
- Direct `agy auth status` inside the sandbox still failed before auth
  observation because AGY could not write logs/crash output under
  `~/.gemini/antigravity-cli` and could not bind a local listener.
- Requested unsandboxed AGY/Gemini dispatch approval; the approval guard denied
  it because it would transmit review prompt/workspace-derived content to an
  external provider.
- Requested unsandboxed Claude dispatch approval; the approval guard denied it
  for the same external-provider data-transfer reason.
- No legacy Gemini CLI fallback was attempted.
