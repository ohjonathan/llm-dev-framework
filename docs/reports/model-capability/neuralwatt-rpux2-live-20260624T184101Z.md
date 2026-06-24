# Model Capability Assessment neuralwatt-rpux2-live-20260624T184101Z

- Generated: 2026-06-24T20:04:53Z
- Harness: `rpux-2-v1`
- Mode: `live`
- Catalog fingerprint: `sha256:ea2bf88846148406ad02611b7f07449eef524ce168d5fc775c6cce9b688ebbe3`

Capability results are advisory route recommendations, not lifecycle evidence.

## Top Recommendations
### Orchestrator
- `neuralwatt/moonshotai/Kimi-K2.7-Code`: 90 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 90 (preferred), family `qwen`, cap `advisory`
- `neuralwatt/kimi-k2.5-fast`: 85 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/kimi-k2.6-fast`: 81 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), family `kimi`, cap `advisory`
### Reviewer
- `neuralwatt/moonshotai/Kimi-K2.6`: 90 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/glm-5.2`: 86 (preferred), family `glm`, cap `advisory`
- `neuralwatt/kimi-k2.5-fast`: 86 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/qwen3.6-35b-fast`: 86 (preferred), family `qwen`, cap `advisory`
- `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), family `kimi`, cap `advisory`
### Advisor
- `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 86 (preferred), family `qwen`, cap `advisory`
- `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/moonshotai/Kimi-K2.6`: 81 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/glm-5.2`: 77 (usable), family `glm`, cap `advisory`
- `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 76 (usable), family `qwen`, cap `advisory`
### Builder
- `neuralwatt/moonshotai/Kimi-K2.6`: 90 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 86 (preferred), family `qwen`, cap `advisory`
- `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 86 (preferred), family `qwen`, cap `advisory`
- `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/kimi-k2.5-fast`: 77 (usable), family `kimi`, cap `advisory`
### Architect
- `neuralwatt/kimi-k2.6-fast`: 90 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/moonshotai/Kimi-K2.6`: 90 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/moonshotai/Kimi-K2.7-Code`: 90 (preferred), family `kimi`, cap `advisory`
- `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 90 (preferred), family `qwen`, cap `advisory`
- `neuralwatt/zai-org/GLM-5.1-FP8`: 90 (preferred), family `glm`, cap `advisory`

## Primary-Family Comparisons
### Orchestrator
- `gpt-codex`: 90 (preferred), family `gpt`
- `gemini`: 81 (preferred), family `gemini`
- `claude`: 5 (avoid), family `claude`
### Reviewer
- `gpt-codex`: 90 (preferred), family `gpt`
- `claude`: 86 (preferred), family `claude`
- `gemini`: 68 (usable), family `gemini`
### Advisor
- `claude`: 77 (usable), family `claude`
- `gpt-codex`: 39 (avoid), family `gpt`
- `gemini`: 10 (avoid), family `gemini`
### Builder
- `gemini`: 100 (preferred), family `gemini`
- `claude`: 81 (preferred), family `claude`
- `gpt-codex`: 39 (avoid), family `gpt`
### Architect
- `gpt-codex`: 90 (preferred), family `gpt`
- `gemini`: 86 (preferred), family `gemini`
- `claude`: 29 (avoid), family `claude`

## Availability
- `neuralwatt/glm-5-fast`: probe-failed (api-catalog-miss, live-probe:not-found-404)
- `neuralwatt/glm-5.1-fast`: probe-failed (api-catalog-miss, live-probe:timeout)
- `neuralwatt/glm-5.2`: available (none)
- `neuralwatt/kimi-k2.5-fast`: opencode-only (api-catalog-miss)
- `neuralwatt/kimi-k2.6-fast`: available (none)
- `neuralwatt/moonshotai/Kimi-K2.5`: catalog-warning (catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss)
- `neuralwatt/moonshotai/Kimi-K2.6`: catalog-warning (catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss)
- `neuralwatt/moonshotai/Kimi-K2.7-Code`: catalog-warning (catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss)
- `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: catalog-warning (catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss)
- `neuralwatt/Qwen/Qwen3.6-35B-A3B`: catalog-warning (catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss)
- `neuralwatt/qwen3.5-397b-fast`: probe-failed (live-probe:cli-missing)
- `neuralwatt/qwen3.6-35b-fast`: available (none)
- `neuralwatt/zai-org/GLM-5.1-FP8`: catalog-warning (catalog-warning:opencode-ref-object-id-mismatch, api-catalog-miss)

## Probe Results
- advisor / `neuralwatt/glm-5-fast`: 20 (avoid), failure=not-found-404, elapsed=1668ms
- advisor / `neuralwatt/glm-5.1-fast`: 5 (avoid), failure=timeout, elapsed=180031ms
- advisor / `neuralwatt/glm-5.2`: 68 (usable), failure=none, elapsed=89060ms
- orchestrator / `neuralwatt/glm-5.2`: 5 (avoid), failure=timeout, elapsed=180021ms
- reviewer / `neuralwatt/glm-5.2`: 86 (preferred), failure=none, elapsed=163325ms
- advisor / `neuralwatt/glm-5.2`: 77 (usable), failure=none, elapsed=74630ms
- builder / `neuralwatt/glm-5.2`: 5 (avoid), failure=timeout, elapsed=180028ms
- architect / `neuralwatt/glm-5.2`: 5 (avoid), failure=timeout, elapsed=180030ms
- advisor / `neuralwatt/kimi-k2.5-fast`: 72 (usable), failure=none, elapsed=4889ms
- orchestrator / `neuralwatt/kimi-k2.5-fast`: 85 (preferred), failure=none, elapsed=6265ms
- reviewer / `neuralwatt/kimi-k2.5-fast`: 86 (preferred), failure=none, elapsed=12101ms
- advisor / `neuralwatt/kimi-k2.5-fast`: 68 (usable), failure=none, elapsed=5083ms
- builder / `neuralwatt/kimi-k2.5-fast`: 77 (usable), failure=none, elapsed=51673ms
- architect / `neuralwatt/kimi-k2.5-fast`: 39 (avoid), failure=cli-missing, elapsed=53772ms
- advisor / `neuralwatt/kimi-k2.6-fast`: 68 (usable), failure=none, elapsed=5036ms
- orchestrator / `neuralwatt/kimi-k2.6-fast`: 81 (preferred), failure=none, elapsed=11289ms
- reviewer / `neuralwatt/kimi-k2.6-fast`: 39 (avoid), failure=cli-missing, elapsed=42709ms
- advisor / `neuralwatt/kimi-k2.6-fast`: 72 (usable), failure=none, elapsed=12772ms
- builder / `neuralwatt/kimi-k2.6-fast`: 76 (usable), failure=none, elapsed=5776ms
- architect / `neuralwatt/kimi-k2.6-fast`: 90 (preferred), failure=none, elapsed=44753ms
- advisor / `neuralwatt/moonshotai/Kimi-K2.5`: 76 (usable), failure=none, elapsed=16853ms
- orchestrator / `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), failure=none, elapsed=38660ms
- reviewer / `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), failure=none, elapsed=50247ms
- advisor / `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), failure=none, elapsed=21309ms
- builder / `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), failure=none, elapsed=41710ms
- architect / `neuralwatt/moonshotai/Kimi-K2.5`: 81 (preferred), failure=none, elapsed=11472ms
- advisor / `neuralwatt/moonshotai/Kimi-K2.6`: 81 (preferred), failure=none, elapsed=27650ms
- orchestrator / `neuralwatt/moonshotai/Kimi-K2.6`: 81 (preferred), failure=none, elapsed=13818ms
- reviewer / `neuralwatt/moonshotai/Kimi-K2.6`: 90 (preferred), failure=none, elapsed=43197ms
- advisor / `neuralwatt/moonshotai/Kimi-K2.6`: 81 (preferred), failure=none, elapsed=46035ms
- builder / `neuralwatt/moonshotai/Kimi-K2.6`: 90 (preferred), failure=none, elapsed=61758ms
- architect / `neuralwatt/moonshotai/Kimi-K2.6`: 90 (preferred), failure=none, elapsed=72279ms
- advisor / `neuralwatt/moonshotai/Kimi-K2.7-Code`: 72 (usable), failure=none, elapsed=6975ms
- orchestrator / `neuralwatt/moonshotai/Kimi-K2.7-Code`: 90 (preferred), failure=none, elapsed=96654ms
- reviewer / `neuralwatt/moonshotai/Kimi-K2.7-Code`: 77 (usable), failure=none, elapsed=59119ms
- advisor / `neuralwatt/moonshotai/Kimi-K2.7-Code`: 72 (usable), failure=none, elapsed=4785ms
- builder / `neuralwatt/moonshotai/Kimi-K2.7-Code`: 73 (usable), failure=none, elapsed=26108ms
- architect / `neuralwatt/moonshotai/Kimi-K2.7-Code`: 90 (preferred), failure=none, elapsed=65398ms
- advisor / `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 73 (usable), failure=none, elapsed=20994ms
- orchestrator / `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 81 (preferred), failure=none, elapsed=20145ms
- reviewer / `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 81 (preferred), failure=none, elapsed=14764ms
- advisor / `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 76 (usable), failure=none, elapsed=7213ms
- builder / `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 86 (preferred), failure=none, elapsed=61626ms
- architect / `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`: 90 (preferred), failure=none, elapsed=39402ms
- advisor / `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 73 (usable), failure=none, elapsed=12715ms
- orchestrator / `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 90 (preferred), failure=none, elapsed=61236ms
- reviewer / `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 76 (usable), failure=none, elapsed=8267ms
- advisor / `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 86 (preferred), failure=none, elapsed=38697ms
- builder / `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 86 (preferred), failure=none, elapsed=96544ms
- architect / `neuralwatt/Qwen/Qwen3.6-35B-A3B`: 86 (preferred), failure=none, elapsed=117574ms
- advisor / `neuralwatt/qwen3.5-397b-fast`: 39 (avoid), failure=cli-missing, elapsed=58589ms
- advisor / `neuralwatt/qwen3.6-35b-fast`: 63 (avoid), failure=none, elapsed=7655ms
- orchestrator / `neuralwatt/qwen3.6-35b-fast`: 81 (preferred), failure=none, elapsed=12909ms
- reviewer / `neuralwatt/qwen3.6-35b-fast`: 86 (preferred), failure=none, elapsed=11187ms
- advisor / `neuralwatt/qwen3.6-35b-fast`: 72 (usable), failure=none, elapsed=5061ms
- builder / `neuralwatt/qwen3.6-35b-fast`: 72 (usable), failure=none, elapsed=7197ms
- architect / `neuralwatt/qwen3.6-35b-fast`: 86 (preferred), failure=none, elapsed=59048ms
- advisor / `neuralwatt/zai-org/GLM-5.1-FP8`: 77 (usable), failure=none, elapsed=146079ms
- orchestrator / `neuralwatt/zai-org/GLM-5.1-FP8`: 5 (avoid), failure=timeout, elapsed=180033ms
- reviewer / `neuralwatt/zai-org/GLM-5.1-FP8`: 81 (preferred), failure=none, elapsed=73229ms
- advisor / `neuralwatt/zai-org/GLM-5.1-FP8`: 5 (avoid), failure=timeout, elapsed=180038ms
- builder / `neuralwatt/zai-org/GLM-5.1-FP8`: 5 (avoid), failure=timeout, elapsed=180035ms
- architect / `neuralwatt/zai-org/GLM-5.1-FP8`: 90 (preferred), failure=none, elapsed=158257ms
- orchestrator / `claude`: 5 (avoid), failure=timeout, elapsed=180030ms
- reviewer / `claude`: 86 (preferred), failure=none, elapsed=48901ms
- advisor / `claude`: 77 (usable), failure=none, elapsed=103988ms
- builder / `claude`: 81 (preferred), failure=none, elapsed=93364ms
- architect / `claude`: 29 (avoid), failure=not-found-404, elapsed=148412ms
- orchestrator / `gpt-codex`: 90 (preferred), failure=none, elapsed=116112ms
- reviewer / `gpt-codex`: 90 (preferred), failure=none, elapsed=78875ms
- advisor / `gpt-codex`: 39 (avoid), failure=cli-missing, elapsed=99838ms
- builder / `gpt-codex`: 39 (avoid), failure=cli-missing, elapsed=119838ms
- architect / `gpt-codex`: 90 (preferred), failure=none, elapsed=137807ms
- orchestrator / `gemini`: 81 (preferred), failure=none, elapsed=26927ms
- reviewer / `gemini`: 68 (usable), failure=none, elapsed=11382ms
- advisor / `gemini`: 10 (avoid), failure=rate-limit-429, elapsed=2772ms
- builder / `gemini`: 100 (preferred), failure=none, elapsed=113678ms
- architect / `gemini`: 86 (preferred), failure=none, elapsed=11524ms

## Safety Notes
- Raw stdout/stderr is stored under the operator-local raw run directory.
- This report is redacted and contains no raw Neuralwatt secrets.
- Scores do not promote trust tier, family cardinality, or strict-P3 eligibility.
