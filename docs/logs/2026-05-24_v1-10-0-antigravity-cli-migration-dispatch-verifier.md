---
id: log_20260524_v1-10-0-antigravity-cli-migration-dispatch-verifier
type: log
status: complete
event_type: chore
source: codex
branch: codex/v1-10-0-agy-dispatch-verifier
created: 2026-05-24
concepts:
  - antigravity-cli
  - dispatch-verifier
  - slice-2
  - provider-limited-fallback
  - is-gemini-via-agy-substrate
  - g-scope-1.5
  - dc-19
---

# v1-10-0-antigravity-cli-migration-dispatch-verifier (Slice 2) — Phase E Ontos log

## Summary

Implemented Slice 2 of `v1-10-0-antigravity-cli-migration` end-to-end
on branch `codex/v1-10-0-agy-dispatch-verifier` off `main @ 559b6da`
(PR #43 merge). Wired explicit Antigravity (AGY) execution-CLI
substrate support into [`scripts/dispatch-family-review.sh`](../../scripts/dispatch-family-review.sh)
and the narrow `is_gemini_via_agy_substrate` exception into
[`scripts/verify-family-dispatch.sh`](../../scripts/verify-family-dispatch.sh).
Shipped nine Slice-2 fixtures (F3 / F4 / F5 / F6 / F8b / F10 / F11 /
F12 / F17). Resolved DC-19 (raw-vs-normalized stdout canonical-path
rule). Stated G-scope-1.5 successor invariant. Wrote the full
lifecycle artifact set through Phase E under provider-limited
fallback. Final status:

```
v1-10-0-antigravity-cli-migration-dispatch-verifier: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```

## Changes Made

| Surface | Change |
|---------|--------|
| [`scripts/dispatch-family-review.sh`](../../scripts/dispatch-family-review.sh) | New `--expected-cli` arg; `gemini_via_agy_substrate` flag; `agy_print_timeout` env default (`LLM_DEV_AGY_TIMEOUT`, default `10m`); AGY binary resolution + extended `allow_re` to include `agy` stem + AGY substrate stem guard; `LLM_DEV_AGY_DISABLE` kill switch honoring; `expected-cli-unavailable` halt (missing binary | kill switch); AGY invocation branch inside the gemini case (`agy --sandbox --print --print-timeout <duration>`); AGY-aware failure classifiers (`AGY_TIMEOUT_PATTERN`, `AGY_AUTH_PATTERN`, `is_agy_timeout`, `is_agy_auth_or_sandbox_or_interactive`, `agy_dispatch_fatal_class`) scanning BOTH streams; stdout-emitted 429 elevation for AGY; `resolved_model: cli-default-unknown` for AGY; AGY `command_argv_redacted` shape; post-dispatch `credential_class` probe via `agy auth status`; `intent_model_restrictions` snapshot computed from merged intent policy; `raw_stdout_normalized_path` + `raw_stdout_normalized_sha256` (DC-19); `credential-class-unobservable-under-restrictions` halt; new fields plumbed through to the result Python heredoc and emitted as optional keys (legacy receipt shape preserved). |
| [`scripts/verify-family-dispatch.sh`](../../scripts/verify-family-dispatch.sh) | `ALLOW_RE` widened to include `agy` stem with G-scope-1.5 successor-invariant comment; explicit `family: agy` rejection guard at the top of the per-dispatch loop (handles case/whitespace via `.lower()`); new `is_gemini_via_agy_substrate` predicate added next to `is_gpt_via_codex` (4-axis: intent family/provider/cli + result family/provider/cli + stem + cardinality); combined acceptance now `if not (is_gpt_via_codex or is_gemini_via_agy_substrate)`; AGY active-restriction checks — missing `intent_model_restrictions` snapshot and `credential_class: unknown` both rejected when policy is active. |
| [`templates/02-phase-dispatch-handoff.md`](../../templates/02-phase-dispatch-handoff.md) | New "Gemini-via-AGY dispatch contract (Slice 2 of v1.10.0)" section after the Slice 1 substrate exception, before "Wrapper rejection diagnostics". Documents operator invocation (`--family gemini --expected-cli agy`), wrapper-owned argv contract, AGY result-field table (`raw_stdout_normalized_path`, `credential_class`, `intent_model_restrictions`, `gemini_via_agy_substrate`, `agy_dispatch_fatal_class`), DC-19 canonical-stdout-path rule, and G-scope-1.5 verifier exception note. No new `<TOKEN?>` references (Slice 1 already declared `<CLI_AGY_DISABLE?>`, `<CLI_AGY_TIMEOUT?>`); `verify-frontmatter.sh` clean. |
| [`examples/v1_10_0-agy-cli-migration-fixtures/`](../../examples/v1_10_0-agy-cli-migration-fixtures/) | Nine new structural fixtures: F3 (happy path), F4 (Gemini fallback), F5 (timeout hard-fail), F6 (permission guard), F8b (verifier gate), F10 (rate limit), F11 (model restrictions), F12 (verdict shape + Issue #42 boundary), F17 (expected-cli-unavailable). Each carries the five provenance fields (`fixture_path`, `runner_output_sha256`, `captured_at`, `session_id`, `exact_invocation`) and `runner_output_kind: structural` with the canonical zero hash. README.md updated with Slice 2 inventory table. |
| [`manifest/v1-10-0-antigravity-cli-migration-dispatch-verifier.yaml`](../../manifest/v1-10-0-antigravity-cli-migration-dispatch-verifier.yaml) | New Slice 2 deliverable manifest stamping `manifest_version: "1.10.0"`. Declares scope (allowed_paths matching the handoff §Scope; forbidden_paths covering Slice 1 / Slice 3 / Slice 4 owned surfaces + framework.md + proposal body). 11 cardinality_assertions, 6 regression_guards (RG-v1.10.0-dv-1 through RG-v1.10.0-dv-6), 8 gate_prerequisites including the new G-scope-1.5 + G-scope-2. Validated against the schema via `check-jsonschema`. |
| [`docs/trackers/v1-10-0-antigravity-cli-migration-dispatch-verifier.md`](../trackers/v1-10-0-antigravity-cli-migration-dispatch-verifier.md) | New tracker mirroring Slice 1's seven-column format (phase | owner | status | artifact | evidence | timestamp). Covers phases 0, A, C.1–C.5, D.2 (3 lenses), D.3, D.5, D.6, E. |
| `review-board/v1-10-0-antigravity-cli-migration-dispatch-verifier-*.md` | Six review-board artifacts: three D.2 stubs (codex peer / alignment / adversarial — provider-limited fallback), D.3 verdict stub (blocked pending D.2), D.5 gemini-verifier stub (with optional `--expected-cli agy` dogfood path for the maintainer), D.6 orchestrator gate (certification statement, obligation table A–J, hard-invariant + forbidden-path + DC-19 + G-scope-1.5 attestations, deferred-dispatch table, maintainer release actions deferred, final status string). D.4 fix-summary intentionally skipped because D.3 carries no blockers under provider-limited fallback. |
| [`docs/retros/v1-10-0-antigravity-cli-migration-dispatch-verifier-retro.md`](../retros/v1-10-0-antigravity-cli-migration-dispatch-verifier-retro.md) | Goal, per-obligation outcome (A–J), what-went-well (5), what-didn't-go-as-planned (4), what-I'd-do-differently (3), deferred items table (defers Slice 3 / Slice 4 / DC-18 / live-capture follow-ups), v1.10.1 recommendations (none — Slice 2 is implementation, not recommendation). |
| [`ROADMAP.md`](../../ROADMAP.md) | New "Slice 2 — Dispatch / verifier substrate (in progress)" sub-section under the v1.10.0 entry. Documents scope, DC-19 closure, G-scope-1.5 successor invariant, and hard-invariant preservation. Merge SHA placeholder is `TBD` (will be restamped from `TBD` to the Slice 2 merge SHA in a separate post-merge mechanical-only commit per [`framework.md:1107-1120`](../../framework.md)). |

## Key Decisions

- **Provider-limited fallback (mirrors Slice 1).** Single Claude
  session has only two distinct non-author review families available
  (codex, gemini). AGY counts as gemini substrate; gpt counts as
  codex substrate. Strict-P3 needs three distinct families and is
  structurally not achievable in-session. D.2 / D.3 / D.5 ship as
  honest stubs with `provider_limited_fallback: true`. The D.5
  stub recommends the maintainer dogfood `--expected-cli agy` to
  smoke-test F3 + F11 + F12 in one pass.
- **Operator interface for AGY: opt-in via `--expected-cli agy`.**
  No `--family agy` (preserved hard invariant). Without
  `--expected-cli agy`, `--family gemini` continues to select
  Gemini CLI (Gemini-default preserved; flip is Slice 4).
- **Failure classifiers scan BOTH stdout AND stderr for AGY.**
  AGY 1.0.x can emit timeout / 429 / auth / sandbox / interactive
  shapes on stdout while exiting 0 — the existing M5 / verdict-
  shape gates focused on stderr-only or stdout-only signals would
  miss the AGY-on-stdout shapes. Extended in a family-aware way
  so other CLIs are unaffected.
- **DC-19 implementation: write a separate `*.normalized.txt`
  file when normalization changes content.** Receipt records BOTH
  `raw_stdout_path` AND `raw_stdout_normalized_path` (paired with
  their hashes). The verdict-shape gate's existing read order
  (artifact → raw stdout) is unchanged; the new path is additive
  receipt provenance. Per-spec: "receipts retain both paths when
  normalization occurs."
- **`elif` over nested `if` in the gemini case.** The original
  Slice 2 nesting broke the v1.7.1 Workstream B fixture's regex
  that pins the Gemini `cd "$repo_root"` wrap. Restructured to a
  three-arm `elif` chain — AGY substrate, then concrete `-m`,
  then default — which preserves the v1.7.1 pattern AND keeps the
  AGY path single-branch.
- **Maintainer release actions deferred per handoff §8.** No
  commits, no push, no PR opened in this session. The session ends
  with all Slice 2 work staged in the working tree of
  `codex/v1-10-0-agy-dispatch-verifier`.

## Testing

| Check | Result |
|-------|--------|
| `bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-dispatch-verifier-implementation-orchestrator-prompt.md` | OK (9/9 fields detected) |
| `bash -n scripts/dispatch-family-review.sh` | exit 0 |
| `bash -n scripts/verify-family-dispatch.sh` | exit 0 |
| `bash scripts/verify-family-dispatch.sh --allow-pending` | exit 0 (no regression on pre-Slice-2 dispatches) |
| `bash scripts/verify-schema.sh` | exit 0 (both example manifests validate) |
| `bash scripts/verify-frontmatter.sh` | exit 0 (Template 02 frontmatter ⇔ body) |
| `bash scripts/verify-all.sh` | **PASSED** (all 17 AGY fixtures pass provenance loop; v1.7.1 Workstream B Gemini-workspace fixture re-passes after `elif` restructure) |
| `git diff --check` | clean (no whitespace issues) |
| `check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml manifest/v1-10-0-antigravity-cli-migration-dispatch-verifier.yaml` | ok |
| `ontos map --sync-agents` | exit 0; AGENTS.md synced; map regenerated (117 docs); 8 invalid_enum warnings are pre-existing and unrelated to Slice 2 |

Post-log re-check (after writing this file):

| Check | Result |
|-------|--------|
| `bash scripts/verify-frontmatter.sh` | exit 0 |
| `git diff --check` | clean |
| `bash scripts/verify-all.sh` | PASSED |
