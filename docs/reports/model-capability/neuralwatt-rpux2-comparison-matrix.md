# Model Capability Comparison Matrix

- Generated: 2026-06-24T21:58:37Z
- Source runs: full live matrix plus targeted retries.
- Cell rule: best successful score across these runs; if no successful retry/result exists, the failed score is shown with the failure class.
- Bold scores are `preferred` (>=80); plain scores are `usable` or lower. Scores are advisory route recommendations only, not lifecycle evidence.

## Neuralwatt / OpenCode Routes

| Model | Family | Orchestrator | Reviewer | Advisor | Builder | Architect |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8 | qwen | **81** | **81** | 76 | **86** | **90** |
| neuralwatt/Qwen/Qwen3.6-35B-A3B | qwen | **90** | 76 | **86** | **86** | **86** |
| neuralwatt/glm-5.2 | glm | **90** | **86** | **90** | 39 (cli-missing) | 5 (timeout) |
| neuralwatt/kimi-k2.5-fast | kimi | **85** | **86** | 68 | 77 | 39 (cli-missing) |
| neuralwatt/kimi-k2.6-fast | kimi | **81** | 76 | 72 | 76 | **90** |
| neuralwatt/moonshotai/Kimi-K2.5 | kimi | **81** | **81** | **81** | **81** | **81** |
| neuralwatt/moonshotai/Kimi-K2.6 | kimi | **81** | **90** | **81** | **90** | **90** |
| neuralwatt/moonshotai/Kimi-K2.7-Code | kimi | **90** | 77 | 72 | 73 | **90** |
| neuralwatt/qwen3.5-397b-fast | qwen | — | — | 77 | — | — |
| neuralwatt/qwen3.6-35b-fast | qwen | **86** | **86** | 72 | 72 | **86** |
| neuralwatt/zai-org/GLM-5.1-FP8 | glm | **81** | **81** | 5 (timeout) | 39 (cli-missing) | **90** |


## Primary-Family Baselines

| Model | Family | Orchestrator | Reviewer | Advisor | Builder | Architect |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| claude | claude | **86** | **86** | 77 | **81** | 29 (auth-401-403) |
| gemini | gemini | **90** | 68 | 77 | **100** | **86** |
| gpt-codex | gpt | **90** | **90** | 77 | 39 (cli-missing) | **90** |

## Availability And Persistent Caveats

| Model | Latest availability | Problems |
| --- | --- | --- |
| neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8 | catalog-warning / ok | catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss |
| neuralwatt/Qwen/Qwen3.6-35B-A3B | catalog-warning / ok | catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss |
| neuralwatt/glm-5-fast | probe-failed / failed | api-catalog-miss, live-probe:not-found-404 |
| neuralwatt/glm-5.1-fast | probe-failed / failed | api-catalog-miss, live-probe:timeout |
| neuralwatt/glm-5.2 | available / ok | none |
| neuralwatt/kimi-k2.5-fast | opencode-only / ok | api-catalog-miss |
| neuralwatt/kimi-k2.6-fast | available / ok | none |
| neuralwatt/moonshotai/Kimi-K2.5 | catalog-warning / ok | catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss |
| neuralwatt/moonshotai/Kimi-K2.6 | catalog-warning / ok | catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss |
| neuralwatt/moonshotai/Kimi-K2.7-Code | catalog-warning / ok | catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss |
| neuralwatt/qwen3.5-397b-fast | available / ok | none |
| neuralwatt/qwen3.6-35b-fast | available / ok | none |
| neuralwatt/zai-org/GLM-5.1-FP8 | catalog-warning / ok | catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss |

## Source Reports

- `neuralwatt-rpux2-live-20260624T184101Z`: `docs/reports/model-capability/neuralwatt-rpux2-live-20260624T184101Z.json`
- `neuralwatt-rpux2-retry-availability-20260624T202404Z`: `docs/reports/model-capability/neuralwatt-rpux2-retry-availability-20260624T202404Z.json`
- `neuralwatt-rpux2-retry-glm-roles-20260624T203113Z`: `docs/reports/model-capability/neuralwatt-rpux2-retry-glm-roles-20260624T203113Z.json`
- `neuralwatt-rpux2-retry-kimi-fast-20260624T210229Z`: `docs/reports/model-capability/neuralwatt-rpux2-retry-kimi-fast-20260624T210229Z.json`
- `neuralwatt-rpux2-retry-primary-20260624T210451Z`: `docs/reports/model-capability/neuralwatt-rpux2-retry-primary-20260624T210451Z.json`
