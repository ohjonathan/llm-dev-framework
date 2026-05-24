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

## Slice 2 / Slice 4 additions

Later slices add fixtures under this directory without editing the
loop in `scripts/verify-all.sh`:

- Slice 2 owns F3 (dispatch happy path), F4 (Gemini fallback), F5
  (timeout hard-fail), F6 (permission guard), F8b (verifier gate),
  F10 (rate limit), F11 (model restrictions), F12 (verdict shape),
  F17 (`expected_cli: agy` + unhealthy).
- Slice 3 owns F15 (overlay labeling).
- Slice 4 re-executes F14 against the post-flip default-resolution
  code path and stores the post-flip capture alongside the Slice 1
  capture.

Each new fixture MUST carry the five provenance fields above; the
`scripts/verify-all.sh` loop enforces them regardless of which slice
authored the fixture.
