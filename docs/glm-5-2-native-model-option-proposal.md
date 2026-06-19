---
id: glm-5-2-native-model-option-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-v1
status: proposed
date: 2026-06-18
target_release: TBD
depends_on:
  - v1.10.0-antigravity-cli-migration-proposal
  - v1.10.0-antigravity-cli-migration-architecture
  - v1.10.0-agy-google-dispatch-spec
  - v1.9.2-model-family-restrictions-spec
  - runtime-overlay-architecture
canonical_sources:
  - framework.md
  - README.md
  - tokens.md
  - templates/02-phase-dispatch-handoff.md
  - manifest/deliverable-manifest.schema.yaml
  - scripts/_lib/provider_equivalence.py
  - scripts/dispatch-family-review.sh
  - scripts/verify-family-dispatch.sh
  - scripts/verify-all.sh
external_references:
  - https://docs.z.ai/guides/llm/glm-5.2
  - https://docs.z.ai/api-reference/llm/chat-completion
  - https://docs.z.ai/guides/develop/http/introduction
  - https://docs.z.ai/guides/develop/openai/python
  - https://docs.z.ai/guides/overview/pricing
  - https://github.com/simonw/llm/issues/1347
  - https://www.reddit.com/r/ZaiGLM/comments/1u6a7r6/glm_52_on_zai_is_getting_hammered_right_now/
---

# GLM 5.2 Native Model Option Proposal

## 1. Purpose

Evaluate adding Z.ai's `glm-5.2` as a first-class model option for the
framework's dispatch workflow.

The proposal is to introduce **GLM as a review/model family** and **Z.ai as the
provider-equivalence class**, with an explicit API-backed dispatch route. The
integration should not pretend that GLM is Claude, Gemini, Codex, GPT, or an
OpenAI shim. It should also not introduce `family: zai`; Z.ai is the vendor and
provider class, while GLM is the family that dispatches and reviewers select.

This is a proposal only. No dispatcher, verifier, schema, template, token, or
provider-equivalence behavior is changed by this document.

## 2. Recommendation

Adopt GLM 5.2 behind an explicit, non-default dispatch selection:

- `family: glm`
- `expected_provider: glm`
- `execution_provider: glm`
- `expected_cli: zai-api`
- `execution_cli: zai-api`
- `dispatch_method: external-api`
- `expected_model: glm-5.2`
- provider-equivalence class: `zai`

The recommended implementation path is a wrapper-owned HTTP integration using
Z.ai Chat Completions. `zai-api` should be treated as the framework's named
external API substrate, not as a local executable discovered on `PATH`.

GLM should be available for deliberate long-context implementation and review
tasks. It should not become a default review family until this repo has local
receipts showing acceptable reliability, cost, latency, and verifier behavior.

## 3. Current Framework State

The current framework has mature machinery for external CLI dispatch:

- `dispatch-family-review.sh` resolves a family to a CLI substrate, invokes it,
  captures prompt/raw/artifact hashes, and writes dispatch receipts.
- `verify-family-dispatch.sh` checks that intent and result receipts preserve
  model family, provider family, executable provenance, artifact hashes, and
  strict-P3 cardinality.
- `provider_equivalence.py` maps families to provider classes such as OpenAI,
  Google, and Anthropic.
- `templates/02-phase-dispatch-handoff.md` is the canonical operator contract
  for dispatch intent and result fields.

The framework already has precedent for a family/substrate mismatch: `gpt`
dispatch can run through the Codex CLI while still counting as an OpenAI-backed
GPT-family review. The Antigravity migration similarly distinguishes Google
family work from the AGY CLI substrate. GLM should follow that discipline, but
with one important difference: the clean Z.ai integration is HTTP API transport,
not a local CLI.

## 4. External Signal

Z.ai's GLM 5.2 documentation positions `glm-5.2` as a flagship text model for
long-horizon engineering workflows, with 1M context and 128K maximum output.
The overview explicitly emphasizes project-scale engineering context,
long-running refactoring, and production-standard adherence as intended use
cases.

The Chat Completion API reference lists `glm-5.2` as the default text model
option and documents `thinking`, `thinking.clear_thinking`, and
`reasoning_effort`. `thinking.type` accepts `enabled` or `disabled`; the default
is enabled. `thinking.clear_thinking` defaults to true. `reasoning_effort` is
documented as GLM-5.2-only, with options including `max`, `xhigh`, `high`,
`medium`, `low`, `minimal`, and `none`; the docs also say `low` and `medium`
map to `high`, `xhigh` maps to `max`, and `minimal`/`none` skip thinking.

Z.ai documents the general HTTP base URL as:

```text
https://api.z.ai/api/paas/v4/
```

For GLM Coding Plan usage, Z.ai documents a dedicated coding endpoint:

```text
https://api.z.ai/api/coding/paas/v4
```

Z.ai also documents OpenAI-compatible SDK usage: callers can use the OpenAI
Python SDK by changing the API key and base URL. That compatibility is useful
for operators, but the framework should still record this as Z.ai/GLM
provenance rather than OpenAI provenance.

Pricing currently lists GLM-5.2 at `$1.40` input and `$4.40` output per 1M
tokens, with cached input listed at `$0.26` per 1M and cached storage marked as
limited-time free.

Community evidence is anecdotal but relevant for safeguards. A public GitHub
issue shows a Coding Plan endpoint typo producing a confusing 404-shaped
failure through an OpenAI-compatible tool. A Reddit thread reports timeouts,
slowdowns, and fast token drain under GLM 5.2 launch/load conditions. These
should guide operational guardrails, not model-quality conclusions.

## 5. Design Principles

1. **Do not collapse family and provider.** GLM is the family. Z.ai is the
   provider-equivalence class. `family: zai` should be invalid.
2. **Do not fake a CLI.** The integration should add an honest `external-api`
   dispatch method instead of disguising HTTP as an external CLI.
3. **Preserve strict-P3 accounting.** GLM should count as provider class `zai`,
   distinct from OpenAI, Google, and Anthropic.
4. **Fail closed on model identity.** The first version should support only
   `glm-5.2`. Other GLM/Z.ai model ids can be proposed later.
5. **Never persist secrets or hidden reasoning.** Receipts may record redacted
   headers and boolean reasoning-content presence, but not API keys or
   `reasoning_content`.
6. **Make endpoint provenance reviewable.** Receipts must bind the endpoint,
   request hash, response metadata, and artifact hash.
7. **Ship deliberately.** GLM should start as explicit opt-in dispatch, not as a
   default review-family choice.

## 6. Proposed Contract

### 6.1 Provider Equivalence

Add one provider-equivalence mapping:

```python
"glm": "zai"
```

This means:

- `same_provider("glm", "glm")` is true.
- `same_provider("glm", "codex")`, `same_provider("glm", "gpt")`,
  `same_provider("glm", "gemini")`, and `same_provider("glm", "claude")` are
  false.
- GLM can contribute independent provider cardinality only as `zai`.

The framework should reject `family: zai` wherever dispatch intents, results,
or capability matrices use family keys.

### 6.2 Dispatch Intent

The intent shape should be explicit:

```yaml
dispatches:
  - dispatch_id: <DELIVERABLE_ID>-D.2-glm-adversarial
    phase: D.2
    role: adversarial
    family: glm
    expected_provider: glm
    expected_cli: zai-api
    expected_model: glm-5.2
    dispatch_method: external-api
    reasoning_effort: high
    expected_artifact: review-board/<DELIVERABLE_ID>-D.2-glm-adversarial.md
```

The intent must not use:

```yaml
family: zai
```

`expected_cli: zai-api` is a named API substrate, not a binary expected on
`PATH`.

`expected_model: glm-5.2` is a deliberate narrow exception to the existing P14
"cross-provider literal model pin" rule. The exception should apply only when
all of these are true:

- `family: glm`
- `expected_cli: zai-api`
- `dispatch_method: external-api`
- `expected_model: glm-5.2`

Every other cross-provider literal model pin remains invalid. This keeps the
API integration fail-closed around the one reviewed model id without reopening
the broader model-selection loophole that P14 closed.

The exception must be added at every current P14 enforcement surface:

- `dispatch-family-review.sh` literal `--model` guard
- `verify-family-dispatch.sh` expected-model verifier
- `verify-family-dispatch.sh` mixed literal-model bundle gate
- `verify-family-dispatch.sh` `model_pin_provider` helper or any successor
  model-pin provider-class helper
- `check-handoff.sh` Template 02 handoff validation
- `templates/02-phase-dispatch-handoff.md` operator guidance
- `framework.md` P14 prose

The exception should not apply to `family: zai`, any non-GLM family, any
non-`external-api` dispatch method, or any GLM model id other than `glm-5.2`.
`external-api` has no local CLI default to delegate model choice to, so the
literal model id is a fail-closed transport requirement rather than an
operator-selected competitor-family model choice.

### 6.3 Dispatch Result

Completed GLM receipts should preserve the same identity split:

```yaml
results:
  - dispatch_id: <DELIVERABLE_ID>-D.2-glm-adversarial
    status: completed
    family: glm
    role: adversarial
    expected_provider: glm
    actual_executed_family: glm
    execution_provider: glm
    provider_equivalence_class: zai
    execution_cli: zai-api
    api_substrate: zai-api
    resolved_executable: zai-api
    resolved_executable_realpath: zai-api
    dispatch_method: external-api
    model_id: glm-5.2
    resolved_model: glm-5.2
    provider_probe_hash: sha256:<hex>
    prompt_path: review-board/.prompts/<capture>.md
    prompt_sha256: sha256:<hex>
    raw_output_path: review-board/.raw/<capture>.raw.txt
    raw_output_hash: sha256:<hex>
    stderr_path: review-board/.raw/<capture>.stderr.txt
    stderr_hash: sha256:<hex>
    exit_code: 0
    evidence_cap: direct-run
    evidence_labels_used: []
    evidence_cap_violations: 0
    artifact_path: review-board/<DELIVERABLE_ID>-D.2-glm-adversarial.md
    artifact_sha256: sha256:<hex>
    api_endpoint: https://api.z.ai/api/paas/v4/chat/completions
    request_sha256: sha256:<hex>
    headers_redacted:
      Authorization: Bearer <redacted>
      Content-Type: application/json
    thinking:
      type: enabled
      clear_thinking: true
    reasoning_effort: high
    command_argv_redacted:
      - POST
      - https://api.z.ai/api/paas/v4/chat/completions
      - Authorization
      - Bearer <redacted>
      - Content-Type
      - application/json
      - model
      - glm-5.2
      - thinking.type
      - enabled
      - thinking.clear_thinking
      - "true"
      - reasoning_effort
      - high
      - messages
      - <prompt-body-redacted>
    api_response_metadata_path: review-board/.raw/<capture>.response-meta.json
```

`results:` is the existing dispatch-result top-level key. GLM rows add
API-specific fields to the base result row; they do not introduce a new
parallel `dispatch_results:` document shape. When `artifact_root` is not the
legacy `review-board`, prompt/raw/sidecar paths must be under the active
artifact root, e.g. `<artifact_root>/.raw/<capture>.response-meta.json`.

`api_substrate: zai-api` is the canonical API-transport identity. The
`resolved_executable` sentinel fields are compatibility fields for the existing
result-row vocabulary and may be accepted only after the verifier has already
confirmed `dispatch_method: external-api`, `family: glm`, and
`api_substrate: zai-api`. The ordinary CLI branch must never accept `zai-api` as
a real executable or realpath.

The response metadata sidecar should contain enough information to verify the
API call without storing hidden model reasoning:

```yaml
endpoint: https://api.z.ai/api/paas/v4/chat/completions
request_sha256: sha256:<hex>
api_response_body_sha256: sha256:<hex>
provider_response_id: <string or null>
status: 200
model: glm-5.2
finish_reason: stop
usage:
  prompt_tokens: <number>
  completion_tokens: <number>
  total_tokens: <number>
reasoning_content_present: true
```

The sidecar must not contain:

- `Authorization` with an unredacted value
- `ZAI_API_KEY`
- hidden reasoning fields such as `reasoning_content`
- full prompt bodies beyond existing raw prompt capture policy

### 6.4 External-API Verifier Branch

`dispatch_method: external-api` should be a separate verifier branch, not a
subtype of the existing CLI path. The branch still verifies family, provider,
model, prompt hash, artifact hash, status, and evidence-cap fields, but it
replaces local executable provenance with API provenance.

CLI-only checks replaced for GLM:

| Existing CLI check | GLM external-api replacement |
|---|---|
| `command -v <expected_cli>` | Require literal `api_substrate: zai-api` and `execution_cli: zai-api`. |
| realpath exists and basename allowlist | After confirming the external-api branch, require `resolved_executable: zai-api` and `resolved_executable_realpath: zai-api`; no host filesystem check. |
| CLI `--version` signature | Record `provider_probe_hash` over API substrate metadata: substrate name, normalized approved base URL, final endpoint, and model id. Per-dispatch effort remains a structured receipt field, not part of the substrate fingerprint. |
| argv proves CLI invocation | `command_argv_redacted` proves method, endpoint, redacted auth, model, thinking, reasoning effort, and redacted prompt body. |

Checks that still apply:

- intent/result dispatch id match
- `family: glm`
- `expected_provider: glm`
- `execution_provider: glm`
- `api_substrate: zai-api`
- `expected_cli: zai-api`
- `execution_cli: zai-api`
- `expected_model: glm-5.2`
- `model_id: glm-5.2`
- `resolved_model: glm-5.2`
- prompt and artifact hashes
- no evidence-cap violations
- verdict artifact shape
- `family: zai` rejection

API-only checks:

- endpoint is the general endpoint or Coding Plan endpoint, with localhost only
  in fixture/test mode
- `request_sha256` is present and matches the response metadata sidecar
- `headers_redacted.Authorization` is exactly `Bearer <redacted>`
- no persisted field contains `ZAI_API_KEY` or an unredacted bearer token
- response metadata sidecar is under the active artifact root's `.raw/`
  directory, normally `review-board/.raw/`
- sidecar endpoint and request hash match the result row
- sidecar includes `api_response_body_sha256` when response bytes exist and
  matches the result row if the result row stores the same hash
- sidecar records provider response id when returned by the API
- sidecar is built from an allowlist of metadata keys and does not persist
  hidden reasoning fields, even if the vendor renames them
- response-side `model`, when present, is `glm-5.2`
- model-pin provider accounting uses the same provider-equivalence class as
  strict-P3 cardinality (`glm -> zai`) or explicitly bypasses the CLI model-pin
  helper for the exact external-api tuple

### 6.5 Failed External-API Rows

Failed GLM API attempts should be visible without pretending to be completed
review evidence. When the wrapper reaches the provider and receives an HTTP,
timeout, network, or parse failure, it should append a failed result row with:

```yaml
status: failed
dispatch_method: external-api
family: glm
execution_provider: glm
execution_cli: zai-api
model_id: glm-5.2
api_endpoint: <endpoint>
request_sha256: sha256:<hex if request was built>
api_failure_class: auth | endpoint | rate-limit | server | timeout-or-network | invalid-response
http_status: <integer or null>
headers_redacted:
  Authorization: Bearer <redacted>
```

`--allow-pending` may report the failed row as diagnostic evidence while still
allowing unfinished boards to proceed only when the intent remains pending or a
superseding dispatch is declared. `--require-complete` must reject failed
non-advisory GLM rows, just as it rejects failed CLI dispatch rows today. A
response metadata sidecar is optional for transport failures that never produce
a response body; when present, it must obey the same redaction and containment
rules as successful sidecars.

### 6.6 Endpoint Allowlist

Endpoint validation should parse the URL, not string-match suffixes. Production
URLs are allowed only when all of these are true:

- scheme is exactly `https`
- no username or password/userinfo is present
- host is exactly `api.z.ai` after IDNA/ASCII normalization and lowercasing
- no trailing-dot host variant is accepted
- port is absent or `443`
- query and fragment are absent
- normalized base path is exactly `/api/paas/v4` or `/api/coding/paas/v4`

The wrapper should strip a single trailing slash from the base URL before
appending `/chat/completions`, then record the normalized final endpoint in the
receipt. Localhost or loopback URLs are allowed only in fixture/test mode and
must never be accepted in production dispatch.

## 7. API Request Shape

The wrapper-owned request should be minimal and auditable:

```json
{
  "model": "glm-5.2",
  "messages": [
    {
      "role": "user",
      "content": "<dispatch prompt>"
    }
  ],
  "thinking": {
    "type": "enabled",
    "clear_thinking": true
  },
  "reasoning_effort": "high",
  "stream": false
}
```

Recommended defaults:

- `LLM_DEV_ZAI_BASE_URL=https://api.z.ai/api/paas/v4`
- endpoint path: `/chat/completions`
- `ZAI_API_KEY` read from environment only
- `reasoning_effort=high`; Z.ai documents provider default `max`, but the
  framework v1 default should be `high` as an explicit cost/latency guard unless
  the review board chooses provider-default parity
- `stream=false` for v1 receipt stability
- timeout configurable through `LLM_DEV_ZAI_TIMEOUT_SECONDS`, defaulting to a
  conservative long-running value

The wrapper should permit the Coding Plan endpoint only through explicit base
URL configuration:

```text
LLM_DEV_ZAI_BASE_URL=https://api.z.ai/api/coding/paas/v4
```

The wrapper should reject unknown production hosts. Test fixtures may use
localhost only under a `--test-mode` or equivalent fixture-only flag.

### 7.1 Request Hash Canonicalization

`request_sha256` should be computed over a canonical UTF-8 JSON request body,
not over shell argv, headers, or response bytes:

- JSON object keys sorted recursively
- arrays preserve their original order
- all strings normalized to Unicode NFC before serialization
- compact separators `,` and `:`
- ASCII escaping disabled; encode the final JSON as UTF-8
- no trailing newline
- no floating-point values are expected in the request; if a future field would
  require floats, define a decimal-string representation before adding it
- prompt content included as sent to the API
- authorization header excluded from the hash
- endpoint excluded from the hash and verified separately through
  `api_endpoint`

This makes request-body provenance reproducible without putting secrets into
the hash input. A future implementation may add a second endpoint-bound hash,
but v1 should keep one request-body hash plus explicit endpoint equality in the
result and sidecar.

`provider_probe_hash` should use the same canonical JSON rules over:

```json
{
  "substrate": "zai-api",
  "base_url": "<normalized base URL>",
  "endpoint": "<final /chat/completions endpoint>",
  "model": "glm-5.2"
}
```

This keeps the probe hash deterministic even though there is no local
`zai-api --version` command.

### 7.2 Response Binding And Redaction

`external-api` provenance is partly wrapper-attested because there is no child
process argv or executable realpath to bind. The implementation should state
that tradeoff directly and add these tamper-evident anchors:

- compute `api_response_body_sha256` over the provider's raw response bytes
  before parsing or redaction; store the hash, not the raw body
- store provider response id when returned by the API
- parse the final artifact only from `choices[0].message.content`
- build response metadata sidecars from an allowlist of keys:
  `endpoint`, `request_sha256`, `api_response_body_sha256`,
  `provider_response_id`, `status`, `model`, `finish_reason`, `usage`, and
  `reasoning_content_present`
- never persist non-allowlisted message fields; this prevents leakage if the
  provider renames hidden reasoning fields
- sanitize stderr tails and error excerpts before writing them to result rows or
  sidecars; redaction must happen at write time, not only during verification

If a provider ever embeds chain-of-thought text directly into
`message.content`, the wrapper cannot reliably separate it from final answer
content. That should be treated as a provider behavior risk and a reason to
disable or re-scope GLM dispatch until the response contract is clarified.

## 8. Reasoning Effort Policy

The review board should make one explicit decision here.

### Option A: narrow framework policy

Accept only:

- `high`
- `max`

This maps cleanly to the intended workflow: `high` for ordinary long-context
review/implementation, `max` for explicitly expensive long-horizon tasks. It
avoids falsely implying that `low` and `medium` are meaningfully distinct when
Z.ai currently documents both as mapped to `high`. It also avoids `minimal` and
`none`, which conflict with the proposal's thinking-enabled design.

### Option B: API-compatible policy

Accept:

- `low`
- `medium`
- `high`
- `max`

This is friendlier to callers who think in cross-provider effort tiers, but
receipts should record both requested and effective effort:

```yaml
reasoning_effort_requested: low
reasoning_effort_effective: high
```

### Recommended decision

Adopt **Option A** for the first implementation. Add Option B only if review
board feedback says cross-provider effort vocabulary matters more than
semantic precision.

## 9. Implementation Scope

### 9.1 Provider and Schema Layer

Files likely to change:

- `scripts/_lib/provider_equivalence.py`
- `manifest/deliverable-manifest.schema.yaml`
- `framework.md`
- `README.md`

Proposed behavior:

- Add `glm -> zai` provider equivalence.
- Accept `dispatch_method: external-api`.
- Reject `family: zai` in dispatch-family contexts.
- Reserve `external-api` for `family: glm` in v1.
- Document that Z.ai provider cardinality is reached only through `family: glm`.
- Keep schema changes narrowly scoped. `dispatch_method` is currently enforced
  primarily by script and Template 02 contract rather than by a schema enum, so
  the implementation should not pretend schema validation alone gates the new
  method.

### 9.2 Dispatch Wrapper

Files likely to change:

- `scripts/dispatch-family-review.sh`

Proposed behavior:

- Accept `--family glm`.
- Require `expected_cli: zai-api` by intent or flag.
- Require `--model glm-5.2`.
- Require `ZAI_API_KEY`.
- Build the Chat Completions request inside the wrapper.
- Redact authorization in command provenance.
- Hash the canonical JSON request body.
- Write only final assistant content to the dispatch raw stdout capture.
- Enforce verdict-shape parity with the CLI path: final assistant content must
  satisfy the existing F35 verdict artifact contract before the result can be
  marked completed.
- Write response metadata sidecar without hidden reasoning content.
- Classify HTTP/API failures:
  - `401` / `403`: authentication or permission
  - `404`: endpoint or model routing
  - `429`: rate limit or quota
  - `5xx`: provider server failure
  - timeout/network exception: timeout or network
- Fail without writing secrets when `ZAI_API_KEY` is absent.

The implementation may use Python stdlib `urllib.request` from the shell
wrapper to avoid adding a new runtime dependency. The OpenAI SDK compatibility
docs are useful confirmation that the API is familiar, but using the SDK would
create dependency/version work this framework does not otherwise need.

### 9.3 Verifier

Files likely to change:

- `scripts/verify-family-dispatch.sh`

Proposed behavior:

- Accept `dispatch_method: external-api`.
- Require `dispatch_method: external-api` for `family: glm`.
- Reject `external-api` for non-GLM families in v1.
- Reject `family: zai` in intent and result receipts.
- Enforce `expected_provider: glm`, `expected_cli: zai-api`, and
  `expected_model: glm-5.2`.
- Verify API endpoint is one of the approved Z.ai endpoints, with localhost
  allowed only in fixture/test mode.
- Verify `request_sha256`, `provider_probe_hash`, `prompt_sha256`, and
  `artifact_sha256` are present and well-formed.
- Verify `headers_redacted.Authorization == "Bearer <redacted>"`.
- Verify `command_argv_redacted` contains no API key, bearer token, or
  `ZAI_API_KEY`.
- Verify response metadata sidecar exists, is under the raw artifact area,
  matches endpoint and request hash, and does not contain `reasoning_content`.
- Verify `thinking.type: enabled` and `thinking.clear_thinking: true`.
- Verify reasoning effort policy according to the review-board decision in
  Section 8.
- Preserve the P14 literal-model rule for every family except the exact GLM
  external-api tuple named in Section 6.2.

### 9.4 Template and Token Layer

Files likely to change:

- `templates/02-phase-dispatch-handoff.md`
- `tokens.md`

Proposed behavior:

- Add `glm` to family examples.
- Add `zai-api` to execution substrate examples.
- Add `external-api` to dispatch method examples.
- Add `<CLI_ZAI_API?>` or equivalent operator-side token documentation.
- Include a GLM intent/result example.
- Warn operators that GLM is suited for long-context work but should be used
  deliberately because reasoning-heavy runs can be quota-, latency-, and
  timeout-sensitive.

The token should remain orchestrator/operator guidance unless a later design
creates template-owned Z.ai invocation slots.

### 9.5 Fixtures and Verification

Files likely to change:

- `examples/glm-external-api-fixture.py`
- `scripts/verify-all.sh`

Fixture matrix:

| ID | Case | Expected behavior |
|---|---|---|
| G1 | GLM mocked happy path | Wrapper writes a verdict-shaped artifact from mocked API JSON; verifier passes. |
| G2 | Missing `ZAI_API_KEY` | Wrapper fails before invocation and writes no secret-bearing receipt. |
| G3 | 401/403 | Receipt or failure classification indicates auth/permission. |
| G4 | 404 | Classification points to endpoint/model route. |
| G5 | 429 | Classification points to quota/rate limit. |
| G6 | 5xx | Classification points to provider server failure. |
| G7 | Timeout/network | Classification points to timeout/network. |
| G8 | Unknown GLM model | Fails closed before invocation. |
| G9 | Exact GLM P14 exception | `family: glm`, `dispatch_method: external-api`, `expected_model: glm-5.2` passes; arbitrary cross-provider literal pins still fail. |
| G10 | `family: zai` | Verifier rejects intent, result, and capability-matrix family keys. |
| G11 | Non-GLM `external-api` | Verifier rejects. |
| G12 | Disallowed endpoint | Production hosts outside the two approved Z.ai bases fail; localhost passes only in test mode. |
| G13 | Forged API substrate | `execution_cli` or resolved executable other than literal `zai-api` fails. |
| G14 | Request hash mismatch | Result and sidecar request hashes must match the canonical body hash. |
| G15 | Sidecar path escape | Sidecar outside `review-board/.raw/`, symlink escape, or traversal path fails. |
| G16 | Response model mismatch | API metadata reporting a model other than `glm-5.2` fails. |
| G17 | Empty or malformed assistant content | Wrapper does not promote empty/non-verdict output to a completed review artifact. |
| G18 | Secret redaction | No result, raw capture, sidecar, or stderr tail contains `ZAI_API_KEY` or bearer token. |
| G19 | Hidden reasoning redaction | Metadata may record presence, but never stores `reasoning_content`. |
| G20 | Provider cardinality | GLM counts as `zai`, distinct from OpenAI/Google/Anthropic. |
| G21 | Non-default artifact root | Prompt, raw output, stderr, response metadata sidecar, and artifact paths resolve under the active `artifact_root`, not hardcoded `review-board/`. |

Required checks for implementation PR:

- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-tokens.sh`
- `bash examples/verify-handoff-base-fixture.sh`
- `python3 -m py_compile examples/glm-external-api-fixture.py`
- `python3 examples/glm-external-api-fixture.py`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-all.sh`

Optional live probe:

- Skip unless `ZAI_API_KEY` is present.
- Use a tiny prompt.
- Do not record hidden reasoning content.
- Redact all authorization.
- Treat live probe failure as an operator/environment signal, not a unit-test
  failure, unless explicitly run in a release qualification environment.

## 10. Rollout Plan

### Phase 0: Review Board Approval

The review board should approve or request changes on:

- family/provider split (`glm` -> `zai`)
- `external-api` dispatch method
- `zai-api` virtual execution substrate
- model pin to `glm-5.2`
- reasoning-effort policy
- endpoint allowlist
- hidden reasoning redaction policy

### Phase 1: Add Contract and Fixture

Implement provider/schema/dispatch/verifier/template/token changes and the
mocked API fixture. GLM remains explicit opt-in only.

### Phase 2: Dogfood on Non-Critical Reviews

Run GLM on one or more non-strict-P3-critical review tasks. Collect:

- completion status
- latency
- usage tokens
- timeout/rate-limit behavior
- artifact shape quality
- verifier friction
- receipt readability

### Phase 3: Controlled Strict-P3 Use

Permit GLM in strict-P3 candidate benches only after the repo has enough local
receipts to show that the API path is reliable and the verifier catches all
known provenance failures.

Starter threshold for the first implementation: at least three non-critical
completed GLM receipts, zero verifier redaction failures, one recorded
rate-limit/timeout or explicit no-failure observation, and one successful
`verify-family-dispatch --require-complete` run over a GLM external-api receipt
before GLM is eligible for strict-P3-critical paths.

### Phase 4: Revisit Defaults

Only after Phase 3 should the review board consider whether GLM belongs in any
default family schedule. The default answer should remain "no" until evidence
changes.

## 11. Risks

### 11.1 Endpoint Confusion

The general endpoint and Coding Plan endpoint differ. Public issue evidence
shows that a small endpoint typo can surface as confusing provider errors. The
wrapper should validate the base URL before dispatch and write the final
endpoint into receipts.

### 11.2 Cost and Quota Burn

GLM 5.2's 1M context is useful but can make token spend invisible until late in
a run. Reasoning-heavy tasks can also produce large outputs. Receipts should
record usage when returned by the provider, and GLM should remain opt-in until
operators understand local cost behavior.

### 11.3 Latency and Timeout Sensitivity

Launch/community reports mention timeouts and slow responses. The wrapper
should classify timeout/network failures clearly and avoid treating a partial
or malformed response as a completed review artifact.

### 11.4 Hidden Reasoning Leakage

Z.ai responses may expose reasoning fields in streaming or message structures.
The framework should not persist hidden reasoning content. It should write only
the final assistant content as the review artifact and may record
`reasoning_content_present: true` in metadata for auditability.

### 11.5 Strict-P3 Cardinality Drift

If implementers write `family: zai`, the framework could confuse vendor and
family accounting. The verifier should reject this explicitly rather than
normalizing it silently.

### 11.6 API Transport Precedent

Adding `external-api` creates a broader pattern future providers may want to
use. The initial implementation should reserve the method for GLM only, so the
review board can evaluate a single narrow exception before generalizing it.

## 12. Non-Goals

- Do not make GLM a default review family.
- Do not add `family: zai`.
- Do not count Z.ai as OpenAI because the API is OpenAI-compatible.
- Do not support arbitrary GLM/Z.ai model ids in the first implementation.
- Do not add a new dependency on the OpenAI SDK or Z.ai SDK unless review board
  feedback prefers that over stdlib HTTP.
- Do not persist hidden reasoning content.
- Do not change existing Codex/GPT/Gemini/Claude dispatch behavior.

## 13. Review Questions

1. Should GLM 5.2 ship as `family: glm` with provider equivalence `zai`?
2. Should `dispatch_method: external-api` be introduced now, scoped only to GLM?
3. Is `zai-api` the right virtual execution substrate name?
4. Should the first implementation support only `glm-5.2`?
5. Should reasoning effort be narrowed to `high|max`, or should the framework
   accept `low|medium|high|max` and record effective normalization?
6. Should the Coding Plan endpoint be allowed through `LLM_DEV_ZAI_BASE_URL`,
   or should it require a separate explicit flag?
7. Should GLM receipts include usage/token accounting as a required field when
   returned by the API?
8. Is a mocked fixture sufficient for merge, with live probe optional, or
   should release qualification require a live `ZAI_API_KEY` probe?
9. What minimum local receipt evidence is required before GLM can be used in
   strict-P3-critical paths?

## 14. Proposed Review Board Verdict Criteria

Approve this proposal if the board agrees that:

- GLM has enough distinct provider/model identity to be added as its own family.
- The API transport is explicit and auditable.
- The proposed verifier changes are sufficient to prevent family/provider
  accounting drift.
- Secret and hidden-reasoning redaction are mandatory implementation gates.
- GLM remains opt-in until local receipts prove operational reliability.

Request changes if the board wants:

- a different provider-equivalence model,
- a no-API-transport policy for v1,
- a different reasoning-effort policy,
- live-probe evidence before implementation approval,
- or a broader external API abstraction before GLM-specific work begins.

Reject if the board believes:

- OpenAI-compatible API transport would undermine existing dispatch evidence,
- GLM should not count as a distinct provider class,
- or Z.ai operational risk is too high for any framework-supported dispatch
  path at this time.

## 15. Source Notes

- Z.ai GLM 5.2 overview: documents the long-context/coding positioning, 1M
  context, and 128K maximum output.
- Z.ai Chat Completion API: documents `glm-5.2`, `thinking`,
  `thinking.clear_thinking`, and `reasoning_effort`.
- Z.ai HTTP docs: document the general endpoint and Coding Plan endpoint.
- Z.ai OpenAI SDK docs: confirm OpenAI-compatible usage with Z.ai API key and
  base URL.
- Z.ai pricing docs: list GLM-5.2 input/output token pricing.
- GitHub issue #1347 in `simonw/llm`: anecdotal endpoint typo/friction signal.
- Reddit `r/ZaiGLM` GLM 5.2 timeout thread: anecdotal load/quota/latency signal.
