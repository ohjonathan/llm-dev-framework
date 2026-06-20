# PR #85 S3 OpenCode Advisory Substrate Review Brief

## Scope

Review the S3 OpenCode advisory substrate follow-up on branch
`codex/opencode-advisory-substrate`.

This slice makes OpenCode an `execution_cli` substrate only. It is advisory,
OpenAI-compatible, self-asserted-router evidence, and never a strict-P3 review
family. The route remains keyed by real model family `glm`; `opencode` must not
be added to provider equivalence, strict-P3 cardinality, or family-level CLI
capability branches.

## Files To Inspect

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/_lib/route_redaction.py`
- `examples/model-routing-opencode-fixture.py`
- `manifest/deliverable-manifest.schema.yaml`
- `scripts/verify-all.sh`
- `docs/model-routing-and-tooling-abstraction-proposal.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`
- `docs/logs/2026-06-20_s3-opencode-advisory-substrate.md`

## Implementation Contract

The dispatcher must allow `--family glm` with OpenCode only when the intent
declares `expected_cli: opencode`, `advisory_only: true`, and
`advisory_mode: route`. `--family opencode` must always be rejected.

OpenCode route metadata must include `serving_provider`, `wire_protocol:
openai-compatible`, `evidence_trust_tier: self-asserted-router`, logical GLM
`expected_model`, redacted endpoint audit metadata, and `execution_cli:
opencode`. OpenCode cannot assert `first-party-native` trust.

The route must enforce GLM lineage. `expected_model`, `model_id`,
`resolved_model`, `model_used`, `primary_model_requested`,
`model_candidate_list[]`, and the model segment of `opencode_model_ref` must be
`glm` or `glm-*` when present. `opencode_model_ref` must be exactly
`provider/model`, with the provider matching `opencode_provider_id` and the
model segment matching `^[A-Za-z0-9][A-Za-z0-9._:-]*$`.

The dispatcher-owned OpenCode argv and config metadata must be redacted and
schema-shaped. Base URL hashing must avoid leaking raw endpoint material: hash
only `scheme://hostname[:port]`, record unset as `env:<ENV>:unset`, and record
unparseable values as `env:<ENV>:set-unparseable`.

OpenCode failures are closed-enum only: `missing-auth`, `auth-401-403`,
`not-found-404`, `rate-limit-429`, `server-5xx`, `timeout`, or
`malformed-output`. Malformed or non-verdict stdout fails closed even when the
CLI exits 0. Failed OpenCode rows without a verdict artifact must record
`artifact_sha256: sha256:missing`; completed rows must not carry a failure
class.

Redaction must not broadly suppress free text. `recovery_caveat` is scanned like
ordinary result metadata; wrapper caveats should use stable placeholders instead
of absolute paths or generated high-entropy scratch IDs.

Schema support must reject top-level `cli_capability_matrix.opencode` while
allowing `cli_capability_matrix.glm.execution_clis.opencode`.

## Required Challenges

Reviewers should actively challenge:

- Non-GLM model leakage through intent fields, result fields, fallback fields,
  and `opencode_model_ref`.
- Forged result-only or intent-only OpenCode route tuples.
- Missing or overstated trust metadata, including missing endpoint audit and
  `first-party-native` claims.
- Provider/cardinality drift from `serving_provider`, `opencode_provider_id`,
  or `execution_cli`.
- Raw secret, bearer token, endpoint URL, config, stderr, raw transcript, or
  artifact leakage.
- OpenCode failure rows with missing, invalid, or misplaced failure classes.
- Shell/argv quoting bugs around `opencode_model_ref` and endpoint hashing.
- Schema drift that treats OpenCode as a model family rather than tooling.

## Validation Already Run By Implementation Session

Before board dispatch, the implementation session ran:

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/cli-probe.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`

Reviewers may use static inspection only. Do not treat this list as direct-run
reviewer evidence unless you rerun commands yourself.
