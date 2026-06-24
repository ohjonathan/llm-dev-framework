---
id: log_20260624_rpux-2-model-capability-harness
type: log
status: complete
event_type: feature
source: codex
branch: codex/rpux-2-model-capability-harness
created: 2026-06-24
---

# rpux-2-model-capability-harness

## Summary

Implemented the RPUX-2 advisory model capability harness for Neuralwatt/OpenCode
route candidates and primary-family comparison baselines. The harness inventories
catalogs by route tuple, can run role-shaped probes in explicit live mode, writes
operator-local raw transcripts, and emits redacted operator-reviewed summaries
plus a non-applied route recommendation snippet.

## Implementation

- Added `scripts/model-capability-assess.py` with inventory, fixture, and live
  modes; role probes for orchestrator, reviewer, advisor, builder, and
  architect; scoring bands; failure classification; token/cost capture when
  available; catalog fingerprinting; and strict trust-wall assertions.
- Added `scripts/llm-dev capability assess` as the adopter-facing wrapper.
- Added `examples/model-capability-assess-fixture.py` and registered it in
  `scripts/verify-all.sh`.
- Added `.llm-dev/capability-runs/` to `.gitignore` so raw transcripts remain
  operator-local.
- Updated README, provenance, and v2 trackers to describe the advisory-only
  harness and the remaining durable-cache/resolver follow-up.
- Addressed PR review feedback: route recommendation snippets now emit separate
  role/family entries so a `qwen` route is never listed under `family: glm`;
- Addressed Claude review feedback: live OpenCode probes now inject
  `OPENCODE_CONFIG_CONTENT`, adopter wrappers pass both repo and framework
  roots, availability probes and primary baselines are excluded from route
  recommendations, tracked reports omit model-output previews, AGY/Codex primary
  probes match repo conventions, and fixture coverage exercises these paths.
- Addressed Claude re-review feedback: prompt echoes no longer cap substantive
  JSON answers, answer parsing chooses the most complete JSON object, AGY
  failure classification avoids substantive-stdout false positives, empty
  primary-family Markdown sections are suppressed, and malformed
  `--api-catalog-json` inputs fail with clean operator diagnostics.

## Key Decisions

- Default mode is `inventory` to avoid accidental paid live probes.
- Live probes are opt-in with `--mode live`; primary-family baselines are opt-in
  with `--include-primary`.
- Capability scores remain recommendations only. They are not written to
  receipts, do not create a trust-tier field, and cannot promote strict-P3
  eligibility.
- Full OpenCode-routable Neuralwatt coverage is represented as availability
  rows; stale or failed refs are classified once before role probes are skipped.
- Advisory route snippets retain the route-profile shape but group
  recommendations by role and family to preserve the framework family axis.

## Alternatives Considered

- Auto-applying `.llm-dev/routes.yaml` recommendations was rejected; the harness
  writes a snippet for operator review only.
- Writing a durable capability cache was deferred to the route-resolver/state
  slices so this implementation does not create a second evidence ledger.

## Impacts

- Operators can now compare Neuralwatt/OpenCode `glm`, `qwen`, and `kimi` routes
  against role rubrics and optional Claude/GPT/Gemini baselines.
- Raw transcripts stay local under `.llm-dev/capability-runs/`; redacted reports
  under `docs/reports/model-capability/` are an operator-reviewed commit surface
  when the default report root is used.
- GLM-5.2 remains the only named Neuralwatt strict-P3-attestable route through
  the existing `neuralwatt-opencode-glm-5-2-v1` profile; other Neuralwatt
  routes remain advisory unless a future profile is reviewed.

## Testing

- `python3 examples/model-capability-assess-fixture.py`
- `python3 -m py_compile scripts/model-capability-assess.py examples/model-capability-assess-fixture.py`
- `bash -n scripts/llm-dev && bash -n scripts/verify-all.sh`
- `scripts/llm-dev capability assess --mode fixture --run-id wrapper-fixture --raw-root /tmp/llm-dev-capability-wrapper/raw --report-root /tmp/llm-dev-capability-wrapper/report --include-primary`
- `bash scripts/verify-capability.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-strict-p3-attestation-fixture.py`
- `scripts/model-capability-assess.py --mode inventory --run-id inventory-smoke --raw-root /tmp/llm-dev-capability-inventory/raw --report-root /tmp/llm-dev-capability-inventory/report`
- Re-review closeout also reran focused fixture/py_compile checks, wrapper
  fixture smoke, inventory smoke, `bash scripts/verify-capability.sh`,
  `python3 examples/model-routing-opencode-fixture.py`,
  `python3 examples/model-routing-strict-p3-attestation-fixture.py`, and
  `git diff --check`.

## Documentation

- Updated `README.md`, `PROVENANCE.md`, `docs/v2/trackers/route-planner.md`,
  and `docs/v2/trackers/implementation.md`.
