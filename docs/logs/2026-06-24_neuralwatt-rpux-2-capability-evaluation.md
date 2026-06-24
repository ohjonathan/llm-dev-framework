---
id: log_20260624_neuralwatt-rpux-2-capability-evaluation
type: log
status: active
event_type: exploration
source: codex
branch: main
created: 2026-06-24
---

# Neuralwatt RPUX-2 capability evaluation

## Objective

Execute the original Neuralwatt/OpenCode model capability evaluation using the
merged RPUX-2 harness from PR #113. Preserve the route-planner trust wall:
capability scores remain advisory only, raw transcripts stay operator-local,
and no route recommendation is auto-applied.

## Findings

- Inventory run: `neuralwatt-rpux2-inventory-20260624T184041Z`.
  - Found 13 OpenCode-routable Neuralwatt refs across GLM, Kimi, and Qwen.
  - Inventory report and route-snippet skeleton were written under
    `docs/reports/model-capability/` and `.llm-dev/capability-runs/`.
- Live run: `neuralwatt-rpux2-live-20260624T184101Z`.
  - Wrote redacted JSON/Markdown reports and an operator-review-only route
    recommendation snippet.
  - Ten Neuralwatt refs received full role probes; `glm-5-fast`,
    `glm-5.1-fast`, and `qwen3.5-397b-fast` remained availability-only or
    failed availability.
  - Strongest Neuralwatt role results:
    - Orchestrator: `neuralwatt/moonshotai/Kimi-K2.7-Code` and
      `neuralwatt/Qwen/Qwen3.6-35B-A3B` scored 90.
    - Reviewer: `neuralwatt/moonshotai/Kimi-K2.6` scored 90.
    - Advisor: `neuralwatt/Qwen/Qwen3.6-35B-A3B` scored 86.
    - Builder: `neuralwatt/moonshotai/Kimi-K2.6` scored 90.
    - Architect: `neuralwatt/kimi-k2.6-fast`,
      `neuralwatt/moonshotai/Kimi-K2.6`,
      `neuralwatt/moonshotai/Kimi-K2.7-Code`,
      `neuralwatt/Qwen/Qwen3.5-397B-A17B-FP8`, and
      `neuralwatt/zai-org/GLM-5.1-FP8` scored 90.
- Primary-family baselines completed with mixed results:
  - GPT/Codex was strongest for orchestrator, reviewer, and architect but had
    `cli-missing` failures for advisor and builder.
  - Gemini/AGY was strongest for builder and usable/preferred in most other
    roles, with an advisor `rate-limit-429`.
  - Claude was preferred for reviewer/builder, usable for advisor, and failed
    orchestrator/architect via timeout/not-found classes.
- The GPT/Codex baseline wrote unintended repo-side files during probing
  (`examples/model-capability-assess-inventory-fixture.py`,
  `llm-dev_framework_boundary_design.json`, and a `verify-all.sh` edit).
  These probe side effects were removed so only intended report artifacts
  remain.
- Follow-up targeted retries were run for failed/inconclusive cells:
  - `neuralwatt-rpux2-retry-availability-20260624T202404Z`
  - `neuralwatt-rpux2-retry-glm-roles-20260624T203113Z`
  - `neuralwatt-rpux2-retry-kimi-fast-20260624T210229Z`
  - `neuralwatt-rpux2-retry-primary-20260624T210451Z`
- Retry results filled several gaps:
  - `neuralwatt/qwen3.5-397b-fast` recovered from availability
    `cli-missing` to advisor usable score 77.
  - `neuralwatt/glm-5.2` recovered orchestrator to preferred score 90 and
    advisor to preferred score 90, but builder still failed `cli-missing` and
    architect still timed out at 360s.
  - `neuralwatt/zai-org/GLM-5.1-FP8` recovered orchestrator to preferred score
    81 and retained architect preferred score 90, but advisor still timed out
    at 360s and builder failed `cli-missing`.
  - `neuralwatt/kimi-k2.6-fast` reviewer recovered to usable score 76.
  - `neuralwatt/kimi-k2.5-fast` reviewer scored usable 72 on retry, while
    architect still failed `cli-missing`.
  - Claude orchestrator recovered to preferred score 86; Claude architect
    still failed, now classified as `auth-401-403` after a long run.
  - GPT/Codex advisor recovered to usable score 77; GPT/Codex builder still
    failed `cli-missing`.
  - Gemini advisor recovered to usable score 77; Gemini builder hit
    `rate-limit-429`.

## Conclusions

- Neuralwatt recommendations are useful as route-planner advice but remain
  non-evidence. They must not alter strict-P3 eligibility, family cardinality,
  receipts, lifecycle inventories, or route-trust behavior.
- Kimi and Qwen candidates dominated the usable/preferred role results. GLM
  had role-specific value (`glm-5.2` for reviewer/advisor and
  `zai-org/GLM-5.1-FP8` for architect) but also repeated timeout/unavailability
  failures.
- After retries, GLM should be treated as role-selective rather than globally
  weak: it produced preferred orchestrator/advisor/architect cells, but the
  slow/failing cells are stable enough to avoid for builder and some advisor or
  architect paths.
- Primary-family baseline gaps were mostly transient except Claude architect,
  GPT/Codex builder, and Gemini builder, which remained failure-classed on the
  targeted retry.
- Catalog warnings are material: many long-form OpenCode refs had
  `opencode-ref-object-id-mismatch` plus `api-catalog-miss`. Operators should
  review route ids, exact model ids, cost, and trust policy before translating
  the snippet into `.llm-dev/routes.yaml`.
- Token-derived cost estimates were unavailable for role probes in the
  redacted summary; catalog pricing was captured where available. Energy
  measurement was unavailable.

## Key Decisions

- Ran the full live matrix without `--models`, using all discovered
  OpenCode-routable Neuralwatt refs.
- Included primary-family baselines with `--include-primary` and
  `--allow-gemini-fallback`.
- Did not apply the generated route snippet.
- Kept raw stdout/stderr under `.llm-dev/capability-runs/` and only exposed
  redacted report paths under `docs/reports/model-capability/`.

## Alternatives Considered

- Restarting with a shorter timeout was rejected because it would change the
  requested full-matrix semantics and lose harness-owned failure classes.
- Keeping GPT/Codex-generated repo edits was rejected; they were probe
  artifacts, not requested framework changes.

## Impacts

- Generated operator-reviewed report surfaces:
  - `docs/reports/model-capability/neuralwatt-rpux2-inventory-20260624T184041Z.json`
  - `docs/reports/model-capability/neuralwatt-rpux2-inventory-20260624T184041Z.md`
  - `docs/reports/model-capability/neuralwatt-rpux2-live-20260624T184101Z.json`
  - `docs/reports/model-capability/neuralwatt-rpux2-live-20260624T184101Z.md`
  - `docs/reports/model-capability/neuralwatt-rpux2-retry-availability-20260624T202404Z.json`
  - `docs/reports/model-capability/neuralwatt-rpux2-retry-glm-roles-20260624T203113Z.json`
  - `docs/reports/model-capability/neuralwatt-rpux2-retry-kimi-fast-20260624T210229Z.json`
  - `docs/reports/model-capability/neuralwatt-rpux2-retry-primary-20260624T210451Z.json`
- Generated operator-local raw run data and route snippets under
  `.llm-dev/capability-runs/`.
- Added this session log.

## Testing

- `python3 examples/model-capability-assess-fixture.py`
- `python3 -m py_compile scripts/model-capability-assess.py examples/model-capability-assess-fixture.py`
- `bash scripts/verify-capability.sh`

## Next Steps

- Operator-review the generated route recommendation snippet before any
  `.llm-dev/routes.yaml` changes.
- Treat stale aliases, catalog mismatches, CLI failure classes, missing
  token/cost data, and absent energy measurement as caveats in any downstream
  route planning.
