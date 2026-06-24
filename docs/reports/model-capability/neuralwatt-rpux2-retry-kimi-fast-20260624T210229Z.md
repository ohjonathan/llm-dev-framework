# Model Capability Assessment neuralwatt-rpux2-retry-kimi-fast-20260624T210229Z

- Generated: 2026-06-24T21:04:44Z
- Harness: `rpux-2-v1`
- Mode: `live`
- Catalog fingerprint: `sha256:7a1932015a2f54e810dee1450fbbf61700f7ab92fe3452ebdca2fbb2fd0c0905`

Capability results are advisory route recommendations, not lifecycle evidence.

## Top Recommendations
### Orchestrator
- No usable recommendation.
### Reviewer
- `neuralwatt/kimi-k2.6-fast`: 76 (usable), family `kimi`, cap `advisory`
- `neuralwatt/kimi-k2.5-fast`: 72 (usable), family `kimi`, cap `advisory`
### Advisor
- No usable recommendation.
### Builder
- No usable recommendation.
### Architect
- `neuralwatt/kimi-k2.6-fast`: 90 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/kimi-k2.5-fast`: 39 (avoid), family `kimi`, cap `advisory`

## Availability
- `neuralwatt/kimi-k2.5-fast`: opencode-only (api-catalog-miss)
- `neuralwatt/kimi-k2.6-fast`: available (none)

## Probe Results
- advisor / `neuralwatt/kimi-k2.5-fast`: 72 (usable), failure=none, elapsed=6458ms
- reviewer / `neuralwatt/kimi-k2.5-fast`: 72 (usable), failure=none, elapsed=8546ms
- architect / `neuralwatt/kimi-k2.5-fast`: 39 (avoid), failure=cli-missing, elapsed=68054ms
- advisor / `neuralwatt/kimi-k2.6-fast`: 76 (usable), failure=none, elapsed=5779ms
- reviewer / `neuralwatt/kimi-k2.6-fast`: 76 (usable), failure=none, elapsed=12966ms
- architect / `neuralwatt/kimi-k2.6-fast`: 90 (preferred), failure=none, elapsed=31811ms

## Safety Notes
- Raw stdout/stderr is stored under the operator-local raw run directory.
- This report is redacted and contains no raw Neuralwatt secrets.
- Scores do not promote trust tier, family cardinality, or strict-P3 eligibility.
