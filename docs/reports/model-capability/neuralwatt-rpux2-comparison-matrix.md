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

## Latency Summary

- Latency uses successful full role probes from the live run and targeted retries; availability-only catalog probes are excluded.
- `Successful role probes` can exceed `Roles covered` when a role succeeded more than once across retries.
- Unresolved failures/gaps distinguish attempted full role probes that never succeeded from roles that were not covered by a full probe.

| Model | Group | Successful role probes | Roles covered | Median latency | Fastest successful | Slowest successful | Unresolved failures / gaps |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8 | Neuralwatt / qwen | 5 | 5/5 | 20.1s | advisor 7.2s | builder 61.6s | none |
| neuralwatt/Qwen/Qwen3.6-35B-A3B | Neuralwatt / qwen | 5 | 5/5 | 61.2s | reviewer 8.3s | architect 117.6s | none |
| neuralwatt/glm-5.2 | Neuralwatt / glm | 4 | 3/5 | 109.2s | advisor 74.6s | reviewer 163.3s | architect:timeout, builder:cli-missing |
| neuralwatt/kimi-k2.5-fast | Neuralwatt / kimi | 5 | 4/5 | 8.5s | advisor 5.1s | builder 51.7s | architect:cli-missing |
| neuralwatt/kimi-k2.6-fast | Neuralwatt / kimi | 6 | 5/5 | 12.9s | builder 5.8s | architect 44.8s | none |
| neuralwatt/moonshotai/Kimi-K2.5 | Neuralwatt / kimi | 5 | 5/5 | 38.7s | architect 11.5s | reviewer 50.2s | none |
| neuralwatt/moonshotai/Kimi-K2.6 | Neuralwatt / kimi | 5 | 5/5 | 46.0s | orchestrator 13.8s | architect 72.3s | none |
| neuralwatt/moonshotai/Kimi-K2.7-Code | Neuralwatt / kimi | 5 | 5/5 | 59.1s | advisor 4.8s | orchestrator 96.7s | none |
| neuralwatt/qwen3.5-397b-fast | Neuralwatt / qwen | 1 | 1/5 | 53.6s | advisor 53.6s | advisor 53.6s | 4 roles unprobed |
| neuralwatt/qwen3.6-35b-fast | Neuralwatt / qwen | 8 | 5/5 | 9.2s | builder 4.8s | architect 59.0s | none |
| neuralwatt/zai-org/GLM-5.1-FP8 | Neuralwatt / glm | 4 | 3/5 | 115.7s | orchestrator 13.8s | architect 275.3s | advisor:timeout, builder:cli-missing |
| claude | Primary baseline / claude | 6 | 4/5 | 98.7s | reviewer 48.9s | advisor 197.4s | architect:auth-401-403 |
| gpt-codex | Primary baseline / gpt | 6 | 4/5 | 114.2s | advisor 46.0s | architect 137.8s | builder:cli-missing |
| gemini | Primary baseline / gemini | 7 | 5/5 | 12.8s | reviewer 11.4s | builder 113.7s | none |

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
