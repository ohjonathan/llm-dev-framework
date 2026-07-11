---
id: log_20260706_new-env-test-capability-matrix
type: log
status: active
event_type: exploration
source: codex
branch: main
created: 2026-07-06
---

# new-env-test-capability-matrix

## Objective

Validate the llm-dev-framework in a newly provisioned local environment with
Codex, AGY, Claude Code, OpenCode, and Gemini CLI available; then run a bounded
role-capability performance matrix across the framework's built-in roles and
representative model families.

## Findings

- Ontos activation succeeded with `usable_with_warnings`; direct reads were used
  for task-critical context.
- CLI availability was confirmed for Codex 0.142.5, AGY 1.0.16, Claude Code
  2.1.201, OpenCode 1.17.9, Gemini CLI 0.44.0, Python 3.14.6, and
  check-jsonschema 0.37.1.
- `scripts/llm-dev doctor` correctly refused to run in the framework checkout
  because this repository is not an adopter checkout with `.llm-dev/config.yaml`.
- Initial `bash scripts/verify-all.sh` failed only at
  `model-routing-neuralwatt-opencode-live-probe.py`, classified as a local
  OpenCode CLI/data-dir fault.
- Focused live reruns with a fresh `XDG_DATA_HOME` passed the GLM S6a-attested
  leg and the Qwen advisory leg.
- Full conformance rerun with fresh `XDG_DATA_HOME` passed:
  `/tmp/llm-dev-verify-all-fresh.log` ended with `verify-all: PASSED`.
- Capability assessment reports were written under
  `/tmp/llm-dev-capability-new-env/report/`.
- The bounded live matrix covered GLM, Qwen, Kimi, Claude, GPT/Codex, and
  Gemini/AGY across orchestrator, reviewer, advisor, builder, and architect.

## Conclusions

- The framework itself is healthy in this environment when OpenCode is started
  from a fresh data directory.
- The stale/default OpenCode data directory can produce local live-probe failure;
  using a fresh `XDG_DATA_HOME` is the immediate workaround.
- Gemini/AGY was strongest overall in the primary-family baselines; GPT/Codex
  was strongest for orchestrator but timed out on architect; Claude was strong
  except for orchestrator, which classified as `cli-error`.
- Among OpenCode/Neuralwatt families, Qwen was the most balanced in the
  repo-local rerun; GLM was strong for orchestrator/reviewer/builder/architect
  but advisor timed out in the targeted retry; Kimi was good for advisor and
  architect but builder was unstable across runs.

## Key Decisions

- Ran `verify-all.sh` once normally to capture the real failure, then reran with
  fresh `XDG_DATA_HOME` rather than modifying framework code.
- Used representative Neuralwatt/OpenCode routes rather than every served model:
  `glm-5.2-fast`, `qwen3.6-35b-fast`, and `kimi-k2.6-fast`, with a targeted
  `glm-5.2` reviewer/advisor retry.
- Stored capability raw transcripts in ignored `.llm-dev/capability-runs/` or
  `/tmp`, and stored redacted reports in `/tmp` to avoid adding commit-facing
  report artifacts during the environment test.

## Alternatives Considered

- Running every OpenCode catalog model for every role was avoided to keep live
  API spend and elapsed time bounded.
- Treating the first OpenCode live-probe failure as framework failure was
  rejected after the fresh-data-dir focused probe passed.
- Using only the first `/tmp` capability matrix was rejected for OpenCode
  conclusions because some low cells showed sandbox permission noise; a
  repo-local raw rerun was used for Qwen/Kimi, plus a GLM targeted retry.

## Impacts

- Operators can use this environment for framework development and adopter
  smoke tests.
- For repeatable live OpenCode tests, prefer fresh `XDG_DATA_HOME` and keep raw
  capability workspaces under ignored local paths.
- The current reports are advisory only; they do not create lifecycle evidence,
  strict-P3 receipts, or route trust promotions.

## Next Steps

- Optionally rerun a larger all-model OpenCode capability matrix if spend/time
  is acceptable.
- Investigate the default OpenCode data-dir state that caused the initial
  `local-cli-error`.
- Consider a targeted retry for GPT/Codex architect and Claude orchestrator if
  those roles are important for routing.

## Testing

- `ontos activate`
- `bash scripts/verify-all.sh` (initial run failed only
  `model-routing-neuralwatt-opencode-live-probe.py`)
- `XDG_DATA_HOME=$(mktemp -d) python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
- `XDG_DATA_HOME=$(mktemp -d) bash scripts/verify-all.sh`
- `scripts/llm-dev capability assess --mode live --include-primary ...`
- `scripts/llm-dev capability assess --mode live ...` for repo-local
  OpenCode rerun
- `scripts/llm-dev capability assess --mode live --models neuralwatt/glm-5.2
  --roles reviewer,advisor ...`
