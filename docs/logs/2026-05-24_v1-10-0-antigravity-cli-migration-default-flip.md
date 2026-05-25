---
id: log_20260524_v1-10-0-antigravity-cli-migration-default-flip
type: log
status: active
event_type: chore
source: codex
branch: codex/v1-10-0-agy-default-flip
created: 2026-05-24
---

# v1-10-0-antigravity-cli-migration-default-flip

## Summary

Slice 4 of `v1-10-0-antigravity-cli-migration` — the final slice — flips
the Google-family default execution CLI from Gemini CLI to AGY
(Antigravity) for healthy hosts. The flip is guarded by a live AGY
verdict-shape probe that gated the implementation; Gemini CLI remains
the **legacy fallback** (not removed); the kill switch
(`LLM_DEV_AGY_DISABLE=1`) continues to force Gemini CLI even when AGY is
healthy. Provider/family cardinality is unchanged — AGY + Gemini CLI
continue to count as one google/gemini provider slot. Ships under
provider-limited fallback (single Claude session has only two distinct
non-author review families locally). Strict-P3 is NOT certified; D.2 /
D.3 / D.5 ship as honest blocked stubs; D.6 + retro + this log complete.
Maintainer release actions deferred.

## Goal

Implement Slice 4 end-to-end per
[docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-default-flip-orchestrator-prompt.md](../handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-default-flip-orchestrator-prompt.md):
flip the default while preserving every hard invariant (no `family: agy`,
no `cli_capability_matrix.agy`, no Gemini CLI removal, no silent
intent/result mismatch, runtime overlay / plugin install / skill
activation / hook output remain non-evidence). Run a live verdict-shape
probe against local `agy 1.0.2` as the gating evidence; block the flip
if it fails.

## Key Decisions

- **Guarded flip with a live verdict-shape gating probe.** The user
  authorized "perform the flip, unless the live verdict-shape probe or
  model/credential restriction preflight fails." The probe succeeded
  (exit 0, ~6 s, stdout sha256 `ff0008dc…`), so the flip proceeds.
- **Auto-resolution inside the wrapper.** When `--family gemini` is
  invoked WITHOUT `--expected-cli` AND the kill switch is off AND
  `--test-mode` is off AND `--cli-binary` is unset AND AGY is healthy
  at probe time, the wrapper promotes the substrate selection to AGY.
  The existing intent cross-check still enforces intent/result honesty.
- **Test-mode bypass for the auto-resolution block.** The
  gemini-wrapper-maintenance and f36-wrapper-integration fixtures
  exercise `--family gemini` through explicit `--cli-binary <stub>` +
  `--test-mode`. Auto-resolution MUST NOT second-guess that explicit
  selection — the bypass keeps the fixtures green without weakening
  production behavior.
- **Preserve Slice 1 F14 provenance verbatim** at the top level of
  the fixture (the `verify-all.sh` AGY fixture-provenance loop is
  forbidden to edit and scans top-level fields by exact name). Slice 4
  evidence rides in a nested `slice_4_post_flip_capture:` block.
- **No net-new AGY tokens.** Slice 1's `<CLI_AGY?>`,
  `<CLI_AGY_DISABLE?>`, `<CLI_AGY_TIMEOUT?>` already cover the
  post-flip surface; only descriptions change in `tokens.md`.
- **Provider-limited fallback path.** Strict-P3 not achievable
  in-session; D.6 + Phase E + retro present; D.2 / D.3 / D.5 ship as
  honest blocked stubs; maintainer release actions deferred.

## Alternatives Considered

- **Block the flip instead of proceeding.** Would have applied if the
  live verdict-shape probe had failed OR if Finding F-AUTH had been a
  hard blocker. Rejected because the verdict-shape probe succeeded
  (authoritative liveness signal) and F-AUTH is a Slice-2-inherited
  structural limitation with `credential_class: unknown` as an honest
  schema-spec-sanctioned fallback.
- **Read the intent file inside the wrapper to derive `expected_cli`.**
  Considered as an alternative to AGY-health-based auto-resolution.
  Rejected because the wrapper auto-resolution is simpler and the
  existing intent cross-check enforces honesty in the same downstream
  path. Stale intents fail honestly.
- **Centralize health predicates into `scripts/_lib/agy_health.sh`.**
  Considered. Deferred — not in Slice 4 scope; recorded in retro §5
  for maintainer follow-up.

## Changes Made

### Code surfaces

- [`scripts/cli-probe.sh`](../../scripts/cli-probe.sh) — header
  comment + AGY substrate row note + `agy_health_detail` Google-family
  resolution UNSET-branch wording all updated to the post-flip reading
  ("AGY is preferred for Google-family dispatch when healthy; Gemini
  CLI is the legacy fallback (v1.10.0 Slice 4 default flip)").
- [`scripts/dispatch-family-review.sh`](../../scripts/dispatch-family-review.sh)
  — new Slice 4 auto-resolution block inserted after the `--expected-cli`
  validation. Gated on `family == gemini && expected_cli_override == ""
  && LLM_DEV_AGY_DISABLE unset && test_mode != 1 && cli_binary_override == ""`.

### Docs + tokens

- [`templates/02-phase-dispatch-handoff.md`](../../templates/02-phase-dispatch-handoff.md)
  — new "Gemini-via-AGY default flip (Slice 4 of v1.10.0)" subsection.
- [`tokens.md`](../../tokens.md) — narrow wording updates for
  `<CLI_GEMINI?>` and `<CLI_AGY?>`; NO net-new AGY tokens.

### Fixtures + captures

- [`examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml`](../../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml)
  — Slice 1 provenance preserved verbatim at top level;
  `slice_4_post_flip_capture:` block appended.
- [`examples/v1_10_0-agy-cli-migration-fixtures/captures/F14-post-flip-kill-switch.txt`](../../examples/v1_10_0-agy-cli-migration-fixtures/captures/F14-post-flip-kill-switch.txt)
  — live capture; sha256 `346efb486b5e01f47093b86ae94ba5ef728556f5355d2f93ebb491a1c293090e`.

### Lifecycle artifacts

- [`manifest/v1-10-0-antigravity-cli-migration-default-flip.yaml`](../../manifest/v1-10-0-antigravity-cli-migration-default-flip.yaml)
- [`docs/trackers/v1-10-0-antigravity-cli-migration-default-flip.md`](../trackers/v1-10-0-antigravity-cli-migration-default-flip.md)
- [`review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`](../../review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md)
- [`review-board/v1-10-0-antigravity-cli-migration-default-flip-D.2-codex-peer.md`](../../review-board/v1-10-0-antigravity-cli-migration-default-flip-D.2-codex-peer.md)
- [`review-board/v1-10-0-antigravity-cli-migration-default-flip-D.2-codex-alignment.md`](../../review-board/v1-10-0-antigravity-cli-migration-default-flip-D.2-codex-alignment.md)
- [`review-board/v1-10-0-antigravity-cli-migration-default-flip-D.2-codex-adversarial.md`](../../review-board/v1-10-0-antigravity-cli-migration-default-flip-D.2-codex-adversarial.md)
- [`review-board/v1-10-0-antigravity-cli-migration-default-flip-D.3-verdict.md`](../../review-board/v1-10-0-antigravity-cli-migration-default-flip-D.3-verdict.md)
- [`review-board/v1-10-0-antigravity-cli-migration-default-flip-D.5-gemini-verifier.md`](../../review-board/v1-10-0-antigravity-cli-migration-default-flip-D.5-gemini-verifier.md)
- [`review-board/v1-10-0-antigravity-cli-migration-default-flip-D.6-orchestrator-gate.md`](../../review-board/v1-10-0-antigravity-cli-migration-default-flip-D.6-orchestrator-gate.md)
- [`docs/retros/v1-10-0-antigravity-cli-migration-default-flip-retro.md`](../retros/v1-10-0-antigravity-cli-migration-default-flip-retro.md)
- this Phase E log

### Release docs

- [`ROADMAP.md`](../../ROADMAP.md) — Slice 4 row added (merge SHA `TBD`).
- [`CHANGELOG.md`](../../CHANGELOG.md) — `## v1.10.0 — Antigravity CLI
  Migration (Slice 4 — default flip)` entry prepended.
- [`README.md`](../../README.md) — Status note added documenting the
  four-slice arc + default flip + kill switch + legacy-fallback contract.

### Forbidden surfaces — empty diff (G-scope-4)

Verified `git diff --name-only main...HEAD` returns no output for any of:
`manifest/deliverable-manifest.schema.yaml`,
`manifest/example-manifest.yaml`,
`manifest/example-user-facing-manifest.yaml`,
`scripts/verify-family-dispatch.sh`,
`scripts/generate-overlays.sh`,
`scripts/llm-dev`,
`docs/runtime-overlay-architecture.md`,
`scripts/verify-all.sh`,
`framework.md`,
`docs/v1.10.0-antigravity-cli-migration-proposal.md`.

## Impacts

### Behavior changes

- Ordinary `--family gemini` dispatch (no `--expected-cli`) now
  auto-promotes to AGY when AGY is healthy and the kill switch is off.
- `LLM_DEV_AGY_DISABLE=1` continues to force Gemini CLI; combined with
  explicit `--expected-cli agy` it halts `expected-cli-unavailable`
  (unchanged).
- Explicit `--expected-cli agy` continues to halt
  `expected-cli-unavailable` when AGY is broken (unchanged).
- Stale `expected_cli: gemini` intents against healthy-AGY hosts now
  fail the intent cross-check honestly post-flip (operator must update
  the intent OR pass `--expected-cli gemini`).
- Test-mode dispatches (`--test-mode` + `--cli-binary <stub>`) bypass
  auto-resolution and continue to honor the explicit family-native
  selection.

### Non-changes

- Provider/family cardinality unchanged; AGY + Gemini CLI = one
  google/gemini provider slot.
- No `family: agy`. No `cli_capability_matrix.agy`.
- Gemini CLI not removed.
- Lifecycle receipt schema unchanged.
- Strict-P3 lifecycle verification behavior unchanged.
- Runtime overlay evidence boundary preserved (Slice 3).
- `scripts/verify-family-dispatch.sh` unchanged.

## Testing

All commands run from the worktree at `codex/v1-10-0-agy-default-flip`.

| Command | Result |
|---------|--------|
| `bash -n scripts/cli-probe.sh && bash -n scripts/dispatch-family-review.sh` | OK |
| `bash scripts/cli-probe.sh` (kill switch unset) | Renders post-flip Google-family resolution wording verbatim; `agy_status=ok gemini_status=ok` |
| `LLM_DEV_AGY_DISABLE=1 bash scripts/cli-probe.sh` | Reads "kill switch SET … forced to Gemini CLI"; captured under `examples/v1_10_0-agy-cli-migration-fixtures/captures/F14-post-flip-kill-switch.txt` (sha256 `346efb48…`) |
| `bash scripts/verify-frontmatter.sh` | OK (frontmatter ⇔ body for all templates) |
| `bash scripts/verify-schema.sh` | OK (2 manifests validated) |
| `bash scripts/verify-family-dispatch.sh --allow-pending` | OK (multiple dispatch bundles verified) |
| `python3 examples/v1_10_0-agy-substrate-fixture.py` | PASS — 9 substrate behaviors verified |
| `python3 examples/runtime-overlay-fixture.py` | OK |
| `python3 examples/gemini-wrapper-maintenance-fixture.py` | PASS (after auto-resolution test-mode bypass) |
| `python3 examples/f36-wrapper-integration-fixture.py` | PASS — all 4 cases (after auto-resolution test-mode bypass) |
| `bash scripts/verify-all.sh` | **PASSED** (full suite green) |
| `check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml manifest/v1-10-0-antigravity-cli-migration-default-flip.yaml` | ok |
| `git diff --check` | clean |
| Forbidden-surface diff vs `main` | empty (G-scope-4 satisfied) |
| Gating live verdict-shape probe (`agy --sandbox --print --print-timeout 60s`) | PASS — verdict-shaped stdout, exit 0, ~6 s, sha256 `ff0008dc86af01726b7c78378e93c1f009b1baefe6adbd2d2d485fad138ed24a` |
| F14 post-flip capture present + provenance recorded | sha256 `346efb486b5e01f47093b86ae94ba5ef728556f5355d2f93ebb491a1c293090e` |

Ontos: `ontos map --sync-agents` succeeded (documents 127, AGENTS.md
synced); 21 errors / 180 warnings are pre-existing diagnostics unrelated
to Slice 4 (matches the session-start activation report of
`usable_with_warnings`). `ontos log --auto` succeeded.

## Status

```
v1-10-0-antigravity-cli-migration-default-flip: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```
