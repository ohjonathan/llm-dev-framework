# Model Capability Assessment neuralwatt-rpux2-retry-primary-20260624T210451Z

- Generated: 2026-06-24T21:29:45Z
- Harness: `rpux-2-v1`
- Mode: `live`
- Catalog fingerprint: `sha256:e6430fec7c13e176abc2ef56488f7e8e2fa710de3db5ddf2f9149e2dd918ab36`

Capability results are advisory route recommendations, not lifecycle evidence.

## Top Recommendations
### Orchestrator
- `neuralwatt/qwen3.6-35b-fast`: 86 (preferred), family `qwen`, cap `advisory`
### Reviewer
- No usable recommendation.
### Advisor
- `neuralwatt/qwen3.6-35b-fast`: 72 (usable), family `qwen`, cap `advisory`
### Builder
- `neuralwatt/qwen3.6-35b-fast`: 72 (usable), family `qwen`, cap `advisory`
### Architect
- `neuralwatt/qwen3.6-35b-fast`: 5 (avoid), family `qwen`, cap `advisory`

## Primary-Family Comparisons
### Orchestrator
- `gpt-codex`: 90 (preferred), family `gpt`
- `gemini`: 90 (preferred), family `gemini`
- `claude`: 86 (preferred), family `claude`
### Reviewer
- No baseline result.
### Advisor
- `claude`: 77 (usable), family `claude`
- `gpt-codex`: 77 (usable), family `gpt`
- `gemini`: 77 (usable), family `gemini`
### Builder
- `claude`: 81 (preferred), family `claude`
- `gpt-codex`: 39 (avoid), family `gpt`
- `gemini`: 10 (avoid), family `gemini`
### Architect
- `gpt-codex`: 90 (preferred), family `gpt`
- `gemini`: 86 (preferred), family `gemini`
- `claude`: 29 (avoid), family `claude`

## Availability
- `neuralwatt/qwen3.6-35b-fast`: available (none)

## Probe Results
- advisor / `neuralwatt/qwen3.6-35b-fast`: 72 (usable), failure=none, elapsed=5674ms
- orchestrator / `neuralwatt/qwen3.6-35b-fast`: 86 (preferred), failure=none, elapsed=4869ms
- advisor / `neuralwatt/qwen3.6-35b-fast`: 72 (usable), failure=none, elapsed=11165ms
- builder / `neuralwatt/qwen3.6-35b-fast`: 72 (usable), failure=none, elapsed=4750ms
- architect / `neuralwatt/qwen3.6-35b-fast`: 5 (avoid), failure=timeout, elapsed=240038ms
- orchestrator / `claude`: 86 (preferred), failure=none, elapsed=142103ms
- advisor / `claude`: 77 (usable), failure=none, elapsed=197388ms
- builder / `claude`: 81 (preferred), failure=none, elapsed=91525ms
- architect / `claude`: 29 (avoid), failure=auth-401-403, elapsed=226495ms
- orchestrator / `gpt-codex`: 90 (preferred), failure=none, elapsed=112359ms
- advisor / `gpt-codex`: 77 (usable), failure=none, elapsed=45974ms
- builder / `gpt-codex`: 39 (avoid), failure=cli-missing, elapsed=95714ms
- architect / `gpt-codex`: 90 (preferred), failure=none, elapsed=118734ms
- orchestrator / `gemini`: 90 (preferred), failure=none, elapsed=12800ms
- advisor / `gemini`: 77 (usable), failure=none, elapsed=18112ms
- builder / `gemini`: 10 (avoid), failure=rate-limit-429, elapsed=2754ms
- architect / `gemini`: 86 (preferred), failure=none, elapsed=11923ms

## Safety Notes
- Raw stdout/stderr is stored under the operator-local raw run directory.
- This report is redacted and contains no raw Neuralwatt secrets.
- Scores do not promote trust tier, family cardinality, or strict-P3 eligibility.
