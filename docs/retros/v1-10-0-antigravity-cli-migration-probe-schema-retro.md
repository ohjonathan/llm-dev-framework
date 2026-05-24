---
id: v1-10-0-antigravity-cli-migration-probe-schema-retro
deliverable_id: v1-10-0-antigravity-cli-migration-probe-schema
type: log
status: complete
date: 2026-05-24
target_release: v1.10.0
---

# v1.10.0 — AGY CLI Migration Probe-Schema (Slice 1) Retro

## 1. Goal

Implement Slice 1 of `v1-10-0-antigravity-cli-migration`: make
Antigravity (AGY) a visible, opt-in execution-CLI substrate for
Gemini-family work without changing any default. Concretely: ship
the probe / token / manifest-schema / Template 02 / fixture-
provenance foundation that later slices (dispatch wrapper, runtime
overlay, default flip) consume.

## 2. Outcome

All eight implementation obligations from the source orchestrator
prompt landed.

- **A. Tokens.** `<CLI_AGY?>`, `<CLI_AGY_DISABLE?>`,
  `<CLI_AGY_TIMEOUT?>` added to `tokens.md` Category 4 and the
  orchestrator-only token list.
- **B. Probe.** `scripts/cli-probe.sh` gained an AGY substrate row,
  an AGY health-detail block (binary presence, `--print`,
  `--print-timeout`, observable auth state, timeout-shaped stdout
  deferral, kill-switch reading), and a Google-family resolution
  chain summary. AGY 1.0.2 was live on the implementation host and
  every health check returned OK against `--help` introspection.
- **C. Schema.** `manifest/deliverable-manifest.schema.yaml` gained
  `manifest_version: "1.10.0"`; per-family `expected_version_regex`;
  `execution_clis` map keyed by execution-CLI name with nested
  `expected_version_regex`, `writes_files_non_interactively`,
  `fallback_models`, `model_restrictions`, and `credential_provenance`
  branches; a `propertyNames` constraint at `cli_capability_matrix`
  level that rejects `agy` as a family key. Both example manifests
  validate.
- **D + E + G. Fixtures.** Eight Slice-1 fixtures authored:
  F1 (cli-probe), F2 (cli-health), F7 (provider-cardinality),
  F8a (agy-family-gate-schema), F9 (r27-version-signature),
  F13 (legacy-fixture-policy), F14 (agy-kill-switch),
  F16 (agy-credential-provenance). Each carries the five required
  provenance fields (fixture_path, runner_output_sha256,
  captured_at, session_id, exact_invocation). F1 references a live
  cli-probe capture under `captures/`; the rest are structural
  fixtures with explicit `runner_output_kind: structural`.
- **F. Template 02.** A new "Gemini-via-AGY substrate exception"
  section sits between the Gemini stdout-only contract and the
  Wrapper rejection diagnostics, mirroring the GPT-via-Codex
  precedent. Intent / result examples preserve `family: gemini`,
  `expected_cli: agy`, `execution_cli: agy`. The substrate-not-family
  comment is present. `<CLI_AGY_DISABLE?>` + `<CLI_AGY_TIMEOUT?>`
  were added to the template's `optional_tokens` so
  `scripts/verify-frontmatter.sh` stays green.
- **H. verify-all.sh AGY loop.** A new fixture-provenance loop sits
  after the v1.9.6 self-receipting fixtures loop. It iterates
  `examples/v1_10_0-agy-cli-migration-fixtures/*.yaml`, asserts the
  five provenance fields are present, and runs a forbidden-fields +
  email-leak guard scoped to YAML frontmatter only. Skip-safe when
  the directory is empty. Slice 2 and Slice 4 add payloads under the
  same directory without editing the loop.

Final status emitted:

```
v1-10-0-antigravity-cli-migration-probe-schema: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```

## 3. What went well

- **Architecture + spec carried the implementation.** PR #41 had
  already settled the contract shape (schema fields, R-27 lookup,
  credential provenance, F1-F17 inventory, Template 02 example).
  Slice 1 was mostly transcription, not design.
- **`additionalProperties: false` discipline held.** Adding two new
  optional properties (`expected_version_regex` + `execution_clis`)
  did not break any existing manifest in tree. Schema validation
  exited 0 on the first attempt.
- **AGY was actually installed.** AGY 1.0.2 + Gemini 0.43.0 on the
  implementation host meant the cli-probe live capture had real
  values for every health check (binary presence, `--print` flag,
  `--print-timeout` flag, observable auth state). F1's
  `runner_output_sha256` is a real hash, not a placeholder.
- **`propertyNames: { not: { const: "agy" } }` worked under
  `check-jsonschema`.** No fallback to a `grep`-based negative-case
  guard in `scripts/verify-schema.sh` was needed.
- **Frontmatter-scoped forbidden-fields check resolved the F16
  documentation paradox.** Initial draft of the AGY loop scanned the
  whole fixture file and trip on F16's documented negative cases
  (the literal strings `account_id=`, `refresh_token=`,
  `user@example.com` inside fenced code blocks). Switching the scope
  to YAML frontmatter only resolved it; the markdown body remains
  free to document forbidden patterns as examples.

## 4. What didn't go as planned

- **Strict-P3 unachievable in a single Claude session.** D.2 codex
  peer / alignment / adversarial and D.5 gemini verifier all ship
  as honest provider-limited stubs. Closure routes to a maintainer
  dispatch under a multi-CLI environment. This was anticipated by
  the source handoff §5 and is explicitly recorded in the D.6
  orchestrator gate.
- **`verify-frontmatter.sh` caught my first Template 02 token
  references.** `<CLI_AGY_DISABLE?>` and `<CLI_AGY_TIMEOUT?>` were
  referenced in the new substrate example but not declared in the
  template's `optional_tokens`. Easy fix; would have been caught
  before commit anyway. Improved my mental model: ANY new
  `<TOKEN?>` reference in a template body MUST land in the template
  frontmatter at the same time.
- **`v1.8-provider-limited-fallback.yaml` carries a pre-existing
  schema error.** During spot-check validation of non-example
  manifests, `manifest/v1.8-provider-limited-fallback.yaml` failed
  with `gate_prerequisites: ... is too short`. Confirmed against
  `main @ 525d7fb` (pre-slice) that the error predates this slice's
  changes. Not Slice 1's bug to fix; recorded in D.6 hard-invariant
  attestation. A separate follow-up could address it (or the
  manifest could be marked as a fixture that intentionally fails
  the `minItems` rule for some other purpose).
- **Ontos workspace mismatch.** `ontos activate` from the
  implementation session targeted `/Users/jonathanoh/Developer/company-os`,
  not this repo. The Phase E Ontos log is written manually into
  this repo's `docs/logs/` using the existing filename convention,
  rather than via `ontos log --auto`. The handoff's expected
  `ontos log` command remains in the validation section for the
  maintainer to run from this repo's root after re-activating
  Ontos.

## 5. What I'd do differently next time

- **Wire `<TOKEN?>` declaration validation earlier.** When the
  implementer first opens a template for edit, the loop
  `optional_tokens` ⊇ `referenced tokens` should be checked
  automatically as part of the edit's own smoke check, not deferred
  to `verify-frontmatter.sh` at the end of the slice.
- **Capture two cli-probe captures, not one.** F1's structural-vs-
  live-capture mixing is awkward: F1 has a live capture for the
  "both healthy" state but structural notes for the other six
  scenarios. A clean future slice would land six separate captures
  (one per scenario) in `captures/` and reference them from F1.
  Slice 4 readiness scope owns this if needed.
- **Surface the pre-existing v1.8 schema error in the parent
  tracker.** The v1.8 manifest error is unrelated to Slice 1 but
  potentially blocks any future slice that runs `check-jsonschema`
  over the manifest tree. Flagging this in
  `docs/trackers/v1-10-0-antigravity-cli-migration.md` would let
  the maintainer decide whether to fix or pin it.

## 6. Deferred items / open follow-ups

| Item | Owner | Slice / Workstream |
|------|-------|---------------------|
| D.2 codex peer / alignment / adversarial dispatch | maintainer | Slice 1 closure |
| D.3 canonical consolidation | maintainer | Slice 1 closure |
| D.5 gemini verifier dispatch | maintainer | Slice 1 closure |
| AGY broken-state live captures (F1 / F2 scenario expansion) | Slice 4 readiness | Slice 4 |
| AGY dispatch happy path + Gemini fallback (F3 / F4) | Slice 2 | Slice 2 |
| AGY timeout-shaped stdout hard-fail (F5) | Slice 2 | Slice 2 |
| AGY permission-guard fixture (F6) | Slice 2 | Slice 2 |
| AGY verifier-family-gate fixture (F8b) | Slice 2 | Slice 2 |
| AGY rate-limit fixture (F10) | Slice 2 | Slice 2 |
| AGY model-restrictions fixture (F11) | Slice 2 | Slice 2 |
| AGY verdict-shape fixture (F12) — Issue #42 entry point | Slice 2 | Slice 2 |
| AGY overlay labeling (F15) | Slice 3 | Slice 3 |
| `expected_cli: agy` + unhealthy halt (F17) | Slice 2 | Slice 2 |
| F14 post-flip kill-switch regression | Slice 4 | Slice 4 |
| DC-18 framework-doctrine codification | separate workstream | tbd |
| DC-19 raw-vs-normalized stdout canonical-path rule | Slice 2 | Slice 2 |
| Pre-existing `manifest/v1.8-provider-limited-fallback.yaml` schema error | maintainer | unrelated to AGY workstream |

## 7. Concrete v1.10.1 / v1.10.0-rc recommendations

None at this slice — Slice 1 is foundational and additive only. The
v1.10.0 release line proceeds to Slice 2 (dispatch / verifier
substrate) next. The Slice 2 handoff at
[`docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-probe-schema-orchestrator-prompt.md`](../handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-probe-schema-orchestrator-prompt.md)
and the forward-meta orchestrator prompt should be consulted before
opening the Slice 2 branch.
