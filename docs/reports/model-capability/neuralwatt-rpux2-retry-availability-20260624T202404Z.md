# Model Capability Assessment neuralwatt-rpux2-retry-availability-20260624T202404Z

- Generated: 2026-06-24T20:31:07Z
- Harness: `rpux-2-v1`
- Mode: `live`
- Catalog fingerprint: `sha256:e6430fec7c13e176abc2ef56488f7e8e2fa710de3db5ddf2f9149e2dd918ab36`

Capability results are advisory route recommendations, not lifecycle evidence.

## Top Recommendations
### Orchestrator
- No usable recommendation.
### Reviewer
- No usable recommendation.
### Advisor
- `neuralwatt/qwen3.5-397b-fast`: 77 (usable), family `qwen`, cap `advisory`
### Builder
- No usable recommendation.
### Architect
- No usable recommendation.

## Availability
- `neuralwatt/glm-5-fast`: probe-failed (api-catalog-miss, live-probe:not-found-404)
- `neuralwatt/glm-5.1-fast`: probe-failed (api-catalog-miss, live-probe:timeout)
- `neuralwatt/qwen3.5-397b-fast`: available (none)

## Probe Results
- advisor / `neuralwatt/glm-5-fast`: 20 (avoid), failure=not-found-404, elapsed=1732ms
- advisor / `neuralwatt/glm-5.1-fast`: 5 (avoid), failure=timeout, elapsed=360029ms
- advisor / `neuralwatt/qwen3.5-397b-fast`: 76 (usable), failure=none, elapsed=6247ms
- advisor / `neuralwatt/qwen3.5-397b-fast`: 77 (usable), failure=none, elapsed=53646ms

## Safety Notes
- Raw stdout/stderr is stored under the operator-local raw run directory.
- This report is redacted and contains no raw Neuralwatt secrets.
- Scores do not promote trust tier, family cardinality, or strict-P3 eligibility.
