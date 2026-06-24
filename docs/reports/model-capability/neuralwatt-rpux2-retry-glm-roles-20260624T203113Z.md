# Model Capability Assessment neuralwatt-rpux2-retry-glm-roles-20260624T203113Z

- Generated: 2026-06-24T21:02:14Z
- Harness: `rpux-2-v1`
- Mode: `live`
- Catalog fingerprint: `sha256:ebb9095f84ab0aa12b9caaec3cdfb3ddac52e9afe3921eddde32b187c5cc4461`

Capability results are advisory route recommendations, not lifecycle evidence.

## Top Recommendations
### Orchestrator
- `neuralwatt/glm-5.2`: 90 (preferred), family `glm`, cap `advisory`
- `neuralwatt/zai-org/GLM-5.1-FP8`: 81 (preferred), family `glm`, cap `advisory`
### Reviewer
- No usable recommendation.
### Advisor
- `neuralwatt/glm-5.2`: 90 (preferred), family `glm`, cap `advisory`
- `neuralwatt/zai-org/GLM-5.1-FP8`: 5 (avoid), family `glm`, cap `advisory`
### Builder
- `neuralwatt/glm-5.2`: 39 (avoid), family `glm`, cap `advisory`
- `neuralwatt/zai-org/GLM-5.1-FP8`: 39 (avoid), family `glm`, cap `advisory`
### Architect
- `neuralwatt/zai-org/GLM-5.1-FP8`: 90 (preferred), family `glm`, cap `advisory`
- `neuralwatt/glm-5.2`: 5 (avoid), family `glm`, cap `advisory`

## Availability
- `neuralwatt/glm-5.2`: available (none)
- `neuralwatt/zai-org/GLM-5.1-FP8`: catalog-warning (catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss)

## Probe Results
- advisor / `neuralwatt/glm-5.2`: 81 (preferred), failure=none, elapsed=156472ms
- orchestrator / `neuralwatt/glm-5.2`: 90 (preferred), failure=none, elapsed=116918ms
- builder / `neuralwatt/glm-5.2`: 39 (avoid), failure=cli-missing, elapsed=125019ms
- architect / `neuralwatt/glm-5.2`: 5 (avoid), failure=timeout, elapsed=360043ms
- advisor / `neuralwatt/glm-5.2`: 90 (preferred), failure=none, elapsed=101386ms
- advisor / `neuralwatt/zai-org/GLM-5.1-FP8`: 90 (preferred), failure=none, elapsed=303704ms
- orchestrator / `neuralwatt/zai-org/GLM-5.1-FP8`: 81 (preferred), failure=none, elapsed=13775ms
- builder / `neuralwatt/zai-org/GLM-5.1-FP8`: 39 (avoid), failure=cli-missing, elapsed=47111ms
- architect / `neuralwatt/zai-org/GLM-5.1-FP8`: 90 (preferred), failure=none, elapsed=275266ms
- advisor / `neuralwatt/zai-org/GLM-5.1-FP8`: 5 (avoid), failure=timeout, elapsed=360033ms

## Safety Notes
- Raw stdout/stderr is stored under the operator-local raw run directory.
- This report is redacted and contains no raw Neuralwatt secrets.
- Scores do not promote trust tier, family cardinality, or strict-P3 eligibility.
