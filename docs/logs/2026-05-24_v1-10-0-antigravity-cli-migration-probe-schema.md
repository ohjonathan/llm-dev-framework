---
id: log_20260524_v1-10-0-antigravity-cli-migration-probe-schema
type: log
status: complete
event_type: chore
source: codex
branch: codex/v1-10-0-agy-probe-schema
created: 2026-05-24
concepts:
  - antigravity-cli
  - probe-schema
  - slice-1
  - provider-limited-fallback
  - cli-capability-matrix
  - credential-provenance
  - kill-switch
---

# Phase E log — v1.10.0 AGY CLI Migration Probe-Schema (Slice 1)

## Summary

Implemented Slice 1 of `v1-10-0-antigravity-cli-migration`. Slice 1
is the probe / token / manifest-schema / Template 02 / fixture-
provenance foundation that makes Antigravity (AGY) a visible, opt-in
execution-CLI substrate for Gemini-family work — without changing
any default. Ordinary Gemini-family dispatch remains Gemini-default
through Slice 3; the AGY default flip lands in Slice 4 only, behind
F1–F17 + direct-probe readiness.

## Goal

Land the eight implementation obligations from the source
implementation orchestrator prompt
([`docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-probe-schema-implementation-orchestrator-prompt.md`](../handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-probe-schema-implementation-orchestrator-prompt.md))
plus the slice's lifecycle artifacts (manifest, tracker, D.2 / D.3
/ D.5 honest provider-limited stubs, D.6 orchestrator gate, retro,
this Phase E log) on the branch `codex/v1-10-0-agy-probe-schema`,
cut from `main @ 525d7fb`.

## Changes Made

| Surface | Change |
|---------|--------|
| Manifest schema | Backwards-compatible additive: `manifest_version` enum widened to include `"1.10.0"`; `cli_capability_matrix` gains `expected_version_regex` + `execution_clis` + `propertyNames` rejection of `agy`. |
| Example manifests | Both example manifests carry `cli_capability_matrix.gemini.execution_clis.{gemini, agy}` with `credential_provenance.credential_class: consumer`, `secrets_stored: false`. No `cli_capability_matrix.agy` key. |
| Tokens | `<CLI_AGY?>`, `<CLI_AGY_DISABLE?>`, `<CLI_AGY_TIMEOUT?>` added to Category 4 and the orchestrator-only token list. |
| Probe | `scripts/cli-probe.sh` reports AGY substrate + health-detail block + Google-family resolution chain + kill-switch reading. Live host had AGY 1.0.2 + Gemini 0.43.0 both healthy. |
| Template 02 | Gemini-via-AGY substrate exception added alongside GPT-via-Codex. Intent / result examples preserve the canonical AGY frontmatter; `CLI_AGY_DISABLE` + `CLI_AGY_TIMEOUT` added to `optional_tokens`. |
| Fixtures | 8 Slice-1 fixtures under `examples/v1_10_0-agy-cli-migration-fixtures/` (F1, F2, F7, F8a, F9, F13, F14, F16), each with 5 provenance fields. |
| verify-all.sh | New AGY fixture-provenance loop (Slice 1 owner; Slice 2 + 4 extend). |
| Lifecycle artifacts | Manifest, tracker, 6 review-board artifacts (3 D.2 stubs + D.3 verdict stub + D.5 verifier stub + D.6 orchestrator gate), retro, this Phase E log. |
| Forbidden surfaces | Untouched: `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/generate-overlays.sh`, `scripts/llm-dev`, `docs/runtime-overlay-architecture.md`, `docs/v1.10.0-antigravity-cli-migration-proposal.md`, `framework.md`. |

## Key Decisions

- **Schema additivity via two new optional properties.**
  `cli_capability_matrix.<family>` gains `expected_version_regex`
  (family-level) and `execution_clis` (per execution-CLI map with
  credential_provenance). Both are optional; pre-v1.10.0 manifests
  validate unchanged. `additionalProperties: false` at the family-
  property level required adding both explicitly — silently
  relaxing additionalProperties was rejected as it would weaken
  schema enforcement on every other family field.
- **`cli_capability_matrix.agy` rejection via `propertyNames`.**
  Used `propertyNames: { not: { const: "agy" } }` (draft-07
  compatible). `check-jsonschema` honored it on the first attempt
  — no fallback to a grep-based guard inside
  `scripts/verify-schema.sh` was needed.
- **Probe row + AGY health detail block, not a separate stanza.**
  AGY ships as a row inside the existing Category 4 table (matches
  the `gpt` precedent of a special-cased family row) plus a
  dedicated `### AGY health detail` block immediately after the
  stanza.
- **Single fixtures directory + shared provenance loop.** All AGY
  fixtures live under `examples/v1_10_0-agy-cli-migration-fixtures/`.
  The `scripts/verify-all.sh` AGY loop iterates that directory only,
  not legacy v1.9.5 / v1.9.6 fixture trees. Slice 2 + Slice 4 drop
  in payloads without re-defining the loop. F13
  (`legacy-fixture-policy`) records this coexistence rule.
- **Forbidden-fields guard scoped to YAML frontmatter only.** Initial
  draft scanned the entire fixture file and tripped on F16's
  documented negative cases (`account_id=`, `refresh_token=`,
  `user@example.com`) inside fenced code blocks. Scoping the
  forbidden-fields + email-leak guard to YAML frontmatter resolved
  this without weakening the protection: real data lives in
  frontmatter; documentation of negative cases lives in body
  markdown.
- **Honest provider-limited fallback for D.2 / D.3 / D.5.** Single
  Claude session cannot dispatch three non-author-family CLIs. D.2
  codex peer / alignment / adversarial + D.3 canonical verdict + D.5
  gemini verifier ship as frontmatter-correct stubs labeled
  `status: blocked` and `provider_limited_fallback: true`. Closure
  routes to a maintainer dispatch. D.6 orchestrator gate emits
  `provider_limited_fallback_complete`.

## Alternatives Considered

- **Add a brand-new top-level `agy` block instead of a per-family
  execution_clis map.** Rejected: would create a parallel surface
  that future verifier code has to special-case, and would imply
  `family: agy` semantics that the spec explicitly forbids.
- **Use a regex `propertyNames` pattern with negative lookahead
  (`^(?!agy$).+$`).** Rejected: not all JSON Schema validators
  support negative lookahead reliably. `not: { const: "agy" }` is
  cleaner and worked under `check-jsonschema` on the first attempt.
- **Bump `manifest_version` of every pre-v1.10.0 manifest to
  `"1.10.0"` to opt them into the new schema branch.** Rejected:
  needlessly invasive and would lose the v1.X.X traceability
  history. The schema is genuinely backwards-compatible.
- **Skip the AGY row in the probe family table and use only a
  dedicated AGY health detail block.** Rejected: operators reading
  the table would not see AGY at all without scrolling past the
  table — the row + detail combination matches the `gpt` precedent
  and is more discoverable.
- **Require strict-P3 dispatch from this session.** Rejected per
  the source handoff §5: strict-P3 is unavailable in a single
  Claude session. Provider-limited fallback is the explicitly
  sanctioned path.

## Testing

- `bash scripts/check-meta-orchestrator-handoff.sh
  docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-probe-schema-implementation-orchestrator-prompt.md`
  — **PASS** (9/9 fields detected, exit 0).
- `bash scripts/verify-schema.sh` — **PASS** (2 manifests
  validated; exit 0). Both example manifests validate against the
  v1.10.0-enriched schema. Spot-check confirms
  `manifest/v1-10-0-antigravity-cli-migration-probe-schema.yaml`
  also validates.
- `bash scripts/verify-frontmatter.sh` — **PASS** (frontmatter ⇔
  body for all templates; exit 0) after declaring `CLI_AGY_DISABLE`
  + `CLI_AGY_TIMEOUT` in Template 02's `optional_tokens`.
- `bash scripts/verify-all.sh` — **PASS** (full conformance suite;
  exit 0). AGY fixture-provenance loop reports `PASS` for all 8
  Slice-1 fixtures with the message `(all 5 provenance fields
  present; no forbidden secrets in frontmatter)`.
- `git diff --check` — **PASS** (no whitespace errors; exit 0).
- `ontos map --sync-agents` — **PASS** (Context map regenerated:
  108 documents; AGENTS.md synced). 21 errors / 137 warnings are
  pre-existing diagnostics from unrelated docs (invalid_enum on
  status fields, missing references) — they predate Slice 1 and
  are NOT introduced by this slice.
- `ontos log --event-type chore --source codex --title
  v1-10-0-antigravity-cli-migration-probe-schema --auto` —
  **PASS** (session log created at this file path; original rich
  content re-written over the auto-generated stub after the call).
- `bash scripts/cli-probe.sh` — live capture (AGY 1.0.2 healthy,
  Gemini 0.43.0 healthy on the implementation host); SHA-256
  `c7297241badf83c984efaaaffb2af07791d84a5cbbb8211775c777eaab89cd63`
  in
  [`examples/v1_10_0-agy-cli-migration-fixtures/captures/cli-probe-current.txt`](../../examples/v1_10_0-agy-cli-migration-fixtures/captures/cli-probe-current.txt).

Pre-existing failures NOT introduced by this slice:

- `manifest/v1.8-provider-limited-fallback.yaml::$.gate_prerequisites
  is too short` — confirmed against `main @ 525d7fb` via
  `git stash push` of the schema change + re-validate. Predates
  Slice 1.
