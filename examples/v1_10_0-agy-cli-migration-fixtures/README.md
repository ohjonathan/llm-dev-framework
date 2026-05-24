# v1.10.0 AGY CLI Migration Fixtures

This directory hosts the Antigravity (AGY) CLI migration fixture set for
`v1-10-0-antigravity-cli-migration`. Slice 1 (probe-schema) owns the
provenance contract enforced by `scripts/verify-all.sh`; Slice 2
(dispatch/verifier) and Slice 4 (default flip) drop additional fixture
payloads under this directory without re-defining the loop.

## Fixture provenance contract

Every fixture in this directory MUST include the following five fields
at the top level. `scripts/verify-all.sh` rejects any AGY fixture that
omits one of them.

| Field | Type | Meaning |
|-------|------|---------|
| `fixture_path` | string | Repo-relative path of this fixture file. Allows `scripts/verify-all.sh` to confirm the fixture has not been moved without its provenance being updated. |
| `runner_output_sha256` | string (64-char hex) | SHA-256 of the captured runner output that backs this fixture. For structural fixtures (no live runner output), use `0000000000000000000000000000000000000000000000000000000000000000` AND set `runner_output_kind: structural`. |
| `captured_at` | RFC 3339 UTC timestamp | When the runner output was captured. |
| `session_id` | string | Session identifier of the capture run. Slice 1 uses `slice-1-impl-2026-05-24-2e675ea9`. |
| `exact_invocation` | string | The exact command line that produced the runner output (or `n/a — structural fixture` for structural fixtures). |

## Slice 1 fixture inventory

| Fixture | File | Proves |
|---------|------|--------|
| F1 | `F1-cli-probe.yaml` | Google-family probe covers AGY, Gemini, both, AGY missing with Gemini, and neither. |
| F2 | `F2-cli-health.yaml` | Broken AGY falls back to healthy Gemini; all-broken halts with `no-google-family-cli-available`. |
| F7 | `F7-provider-cardinality.yaml` | AGY + Gemini CLI cannot double-count as two Google-provider families. |
| F8a | `F8a-agy-family-gate-schema.yaml` | Schema accepts `execution_cli: agy` only under `family: gemini`; rejects `cli_capability_matrix.agy` as a new review family. |
| F9 | `F9-r27-version-signature.yaml` | AGY-routed dispatches use AGY regex; Gemini-routed dispatches use Gemini regex; AGY without an AGY branch fails closed with `cli-version-signature-mismatch`. |
| F13 | `F13-legacy-fixture-policy.yaml` | Existing Gemini fixtures stay legacy; AGY fixtures are added alongside without retroactively requiring AGY provenance fields on pre-v1.10.0 fixtures. |
| F14 | `F14-agy-kill-switch.yaml` | `<CLI_AGY_DISABLE?>` (`LLM_DEV_AGY_DISABLE=1`) forces Gemini CLI even when AGY is healthy. Slice 4 re-executes this against the post-flip default-resolution code path. |
| F16 | `F16-agy-credential-provenance.yaml` | Observable credential class records pass; `credential_class: unknown` under active `model_restrictions` fails closed with `credential-class-unobservable-under-restrictions`. |

## Forbidden fields

The following keys MUST NOT appear in any AGY fixture (they would
indicate credential leakage):

- `account_id`
- `email`
- `refresh_token`
- `access_token`
- any field whose name contains `secret` other than the literal
  `secrets_stored: false` provenance declaration.

`scripts/verify-all.sh` enforces this as a forbidden-fields check.

## Captures

Real runner outputs that back specific fixtures live under
`captures/`. SHA-256 hashes in the fixture YAMLs reference those
captures so they can be re-verified deterministically.

## Slice 2 fixture inventory

| Fixture | File | Proves |
|---------|------|--------|
| F3  | `F3-agy-dispatch-happy-path.yaml`     | AGY dispatch records `family: gemini` + `execution_cli: agy` + `gemini_via_agy_substrate: true`; accepted by `is_gemini_via_agy_substrate`. |
| F4  | `F4-gemini-fallback.yaml`             | Ordinary `--family gemini` without `--expected-cli agy` continues to select Gemini CLI even when AGY is healthy. |
| F5  | `F5-agy-timeout-hard-fail.yaml`       | Two timeout-text variants in stdout with exit 0 fail dispatch via the maintained pattern list (both directions). |
| F6  | `F6-agy-permission-guard.yaml`        | Wrapper-owned argv; dangerous / interactive / background flags refused; sandbox/print/timeout injected; AGY-emitted refusal text fails dispatch even at exit 0. |
| F8b | `F8b-agy-family-gate-verifier.yaml`   | Verifier accepts AGY only under `family: gemini` + `execution_cli: agy`; rejects `family: agy` and forged stem/family/provider combinations; provider cardinality unchanged. |
| F10 | `F10-agy-rate-limit.yaml`             | AGY-shaped rate-limit signals on either stream trip the existing M5 classification; vocabulary unchanged across substrates. |
| F11 | `F11-model-restrictions.yaml`         | Concrete permitted models pass; denied models, missing `intent_model_restrictions`, `cli-default-unknown`, and `credential_class: unknown` under active restrictions all fail closed. |
| F12 | `F12-verdict-shape.yaml`              | AGY + Gemini structured verdict-field parity; Issue #42 stdout-shape class via AGY wrapper-captured stdout; outer-fenced normalization (DC-19); empty stdout + worker-written artifact rejected; no raw stdout hash equivalence required. |
| F17 | `F17-expected-cli-unavailable.yaml`   | Intent `expected_cli: agy` + unhealthy AGY (missing binary / broken auth / failed probe / kill switch) halts with `expected-cli-unavailable` instead of silent Gemini fallback. |

## Slice 3 fixture inventory

| Fixture | File | Proves |
|---------|------|--------|
| F15 | `F15-agy-overlay.yaml` | `scripts/generate-overlays.sh --target agy` produces a package whose `plugin.json` lives at the root, metadata stamps `evidence_role: none`, `--target all` includes `agy`, the wrapper delegates correctly, and the `--agy-import-manifest` validator hard-fails (exit 64) before publication on `prompt_sha256` override, path traversal, evidence metadata mutation, and strict-P3 status injection. Safe inventories pass and are recorded as non-evidence provenance. |

## Slice 4 additions

Slice 4 re-executes F14 against the post-flip default-resolution
code path and stores the post-flip capture alongside the Slice 1
capture without editing the loop in `scripts/verify-all.sh`.

Each new fixture MUST carry the five provenance fields above; the
`scripts/verify-all.sh` loop enforces them regardless of which slice
authored the fixture.
