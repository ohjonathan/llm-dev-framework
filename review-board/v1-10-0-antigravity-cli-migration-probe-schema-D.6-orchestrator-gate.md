---
id: v1-10-0-antigravity-cli-migration-probe-schema-D.6-orchestrator-gate
deliverable_id: v1-10-0-antigravity-cli-migration-probe-schema
phase: D.6
role: final-approval
author_family: claude
status: completed
certification_statement: provider_limited_fallback_complete
strict_p3_certified: false
captured_at: 2026-05-24T15:32:53Z
defers_to_maintainer:
  - D.2-codex-peer-dispatch
  - D.2-codex-alignment-dispatch
  - D.2-codex-adversarial-dispatch
  - D.3-canonical-consolidation
  - D.5-gemini-verifier-dispatch
  - F1-F2-runner-output-hash-backfill-against-broken-AGY-states
---

# D.6 Final-Approval Gate — v1.10.0 AGY CLI Migration Probe-Schema (Slice 1)

## Certification statement

**`provider_limited_fallback_complete`** for Slice 1 of
v1-10-0-antigravity-cli-migration.

The implementation session is a single Claude session; the strict-P3
review path (three non-author-family CLIs producing verdict-shaped
evidence in the current session) is not achievable. Per the source
handoff §5, the slice routes to provider-limited fallback honestly:
D.6 + Phase E are mandatory and present; D.2 / D.3 / D.5 ship as
honest stubs labeled `provider_limited_fallback: true`.

Strict-P3 is **NOT** certified for Slice 1. Closure of the deferred
review chain routes to a maintainer dispatch under a multi-CLI
environment.

## Implementation obligations — verification

The source implementation orchestrator prompt
([`docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-probe-schema-implementation-orchestrator-prompt.md`](../docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-probe-schema-implementation-orchestrator-prompt.md))
lists eight implementation obligations (A through H). All eight are
present in this slice.

| Obligation | Surface | Status |
|------------|---------|--------|
| A. Tokens | [tokens.md](../tokens.md) — `<CLI_AGY?>`, `<CLI_AGY_DISABLE?>`, `<CLI_AGY_TIMEOUT?>` added (Category 4 + orchestrator-only list) | complete |
| B. Probe behavior | [scripts/cli-probe.sh](../scripts/cli-probe.sh) — AGY row added; health-detail block emits `binary presence`, `--print`, `--print-timeout`, `auth state`, `timeout-shaped stdout`, Google-family resolution chain, kill-switch reading | complete |
| C. Manifest schema | [manifest/deliverable-manifest.schema.yaml](../manifest/deliverable-manifest.schema.yaml) — `manifest_version` enum widened to `"1.10.0"`; `cli_capability_matrix.<family>.execution_clis` map added with credential_provenance; `propertyNames: { not: { const: "agy" } }` rejects `cli_capability_matrix.agy` | complete |
| D. Version-signature fixtures (F9) | [examples/v1_10_0-agy-cli-migration-fixtures/F9-r27-version-signature.yaml](../examples/v1_10_0-agy-cli-migration-fixtures/F9-r27-version-signature.yaml) — three R-27 lookup variants | complete |
| E. Credential provenance (F16) | [examples/v1_10_0-agy-cli-migration-fixtures/F16-agy-credential-provenance.yaml](../examples/v1_10_0-agy-cli-migration-fixtures/F16-agy-credential-provenance.yaml) — positive + negative + forbidden-fields cases | complete |
| F. Template 02 | [templates/02-phase-dispatch-handoff.md](../templates/02-phase-dispatch-handoff.md) — Gemini-via-AGY substrate exception inserted alongside GPT-via-Codex; `<CLI_AGY_DISABLE?>` + `<CLI_AGY_TIMEOUT?>` added to `optional_tokens` | complete |
| G. Required fixtures | [examples/v1_10_0-agy-cli-migration-fixtures/](../examples/v1_10_0-agy-cli-migration-fixtures/) — F1, F2, F7, F8a, F9, F13, F14, F16 authored; every fixture carries the 5 provenance fields | complete |
| H. `verify-all.sh` AGY fixture-provenance loop | [scripts/verify-all.sh](../scripts/verify-all.sh) — new loop after v1.9.6 self-receipting fixtures; structural scope (frontmatter only) for the secret-leak guard so documented negative cases don't trip; skip-safe when directory empty; Slice 2 + Slice 4 add payloads without editing loop ownership | complete |

## Hard-invariant attestation

| Invariant | Verification |
|-----------|--------------|
| No `family: agy` | `RG-v1.10.0-probe-4-no-family-agy` passes (0 hits across `manifest/` + `examples/`) |
| No `cli_capability_matrix.agy` as review family | schema `propertyNames` constraint + F8a fixture |
| Gemini CLI not removed | `RG-v1.10.0-probe-5-no-gemini-removal` passes (probe still calls `probe_family gemini`) |
| Gemini-default dispatch preserved | `RG-v1.10.0-probe-3-no-default-flip` — slice does not modify `scripts/dispatch-family-review.sh` or `scripts/verify-family-dispatch.sh` |
| AGY + Gemini CLI ≠ separate Google providers | F7 (`provider-cardinality`) + Template 02 substrate exception comment |
| Kill switch documented | F14 (`agy-kill-switch`) + probe Google-family resolution block |
| Schema is backwards compatible | `bash scripts/verify-schema.sh` exits 0; spot-checks against `manifest/v1.9.6-*`, `manifest/v1.9.5-*`, `manifest/issue-5-*` validate cleanly. The pre-existing `manifest/v1.8-provider-limited-fallback.yaml` schema error (`gate_prerequisites` length) was confirmed against `main @ 525d7fb` to predate this slice's changes. |

## Forbidden-path attestation

`G-scope-1` (manifest gate prerequisite) verifies that no edits land
in any of:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `docs/runtime-overlay-architecture.md`
- `docs/v1.10.0-antigravity-cli-migration-proposal.md`
- `framework.md`

This protects Slice 2 (dispatch / verifier substrate), Slice 3
(runtime overlay), and the proposal-body wayfinding rule. The DC-18
framework-doctrine follow-up remains a separate workstream.

## Issue #42 boundary

Slice 1 does NOT absorb the generic Issue #42 receipt-chain
hardening. Issue #42 enters this migration later through Slice 2
F12 (AGY wrapper-captured stdout coverage). The AGY fixture-
provenance loop in `scripts/verify-all.sh` is Slice 1's narrow
contribution and is scoped to the AGY fixtures directory only.

## DC-19 boundary

DC-19 (raw-vs-normalized stdout canonical-path rule) belongs to
Slice 2. Slice 1's fixture-provenance + credential-provenance
structures are designed to support Slice 2's DC-19 work but do not
settle the canonical-path rule themselves.

## Deferred dispatch (maintainer-owned)

| Item | Owner | Closure command (when multi-CLI environment available) |
|------|-------|--------------------------------------------------------|
| D.2 codex peer | maintainer | `bash scripts/dispatch-family-review.sh --deliverable v1-10-0-antigravity-cli-migration-probe-schema --phase D.2 --role peer --family codex` |
| D.2 codex alignment | maintainer | `... --role alignment --family codex` |
| D.2 codex adversarial | maintainer | `... --role adversarial --family codex` |
| D.3 canonical consolidation | maintainer | `... --phase D.3 --role meta-consolidator --family codex` |
| D.5 gemini verifier | maintainer | `... --phase D.5 --role verifier --family gemini` |
| F1 / F2 runner-output hashes against deliberately-broken AGY states | maintainer (Slice 4 readiness scope) | Direct AGY probe captures — separate from this slice's structural fixtures |

## Maintainer release actions

Per the source handoff §8, all release actions are maintainer-
deferred unless explicitly authorized. This slice ends with changes
staged in the working tree of `codex/v1-10-0-agy-probe-schema`:

| Action | Status |
|--------|--------|
| git commit | deferred — maintainer |
| git tag | deferred — maintainer |
| git push | deferred — maintainer |
| GitHub PR / merge | deferred — maintainer |
| GitHub release | deferred — maintainer |
| Issue closure | deferred — maintainer |

Restamping commits in this workstream are mechanical-only per
`framework.md:1117-1120`: only ROADMAP status/SHA lines and proposal
metadata `TBD` fields may change; verifier, schema, template, token,
script, fixture, and runtime payload changes are forbidden in
restamps.

## Final status string

```
v1-10-0-antigravity-cli-migration-probe-schema: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```
