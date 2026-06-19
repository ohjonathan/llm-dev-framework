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
  - https://docs.z.ai/devpack/tool/others
  - https://docs.z.ai/devpack/tool/claude
  - https://docs.z.ai/devpack/tool/opencode
  - https://opencode.ai/docs/cli/
  - https://opencode.ai/docs/providers/
  - https://github.com/Factory-AI/factory/issues/787
  - https://docs.z.ai/guides/overview/pricing
  - https://github.com/simonw/llm/issues/1347
  - https://www.reddit.com/r/ZaiGLM/comments/1u6a7r6/glm_52_on_zai_is_getting_hammered_right_now/
---

# GLM 5.2 Native Model Option Proposal

## 1. Purpose

Evaluate adding Z.ai's GLM 5.2 as a first-class model option for the
framework's dispatch workflow.

The proposal is to introduce **GLM as a review/model family** and **Z.ai as the
provider-equivalence class**, while using a supported coding-tool substrate for
transport. The preferred v1 transport is Claude Code pointed at Z.ai's
Anthropic-compatible GLM endpoint, but the dispatch family remains `glm`; it
must not be recorded as Claude, Anthropic, OpenAI, GPT, or an OpenAI-compatible
shim. It should also not introduce `family: zai`; Z.ai is the vendor and
provider class, while GLM is the family that dispatches and reviewers select.

This is a proposal only. No dispatcher, verifier, schema, template, token, or
provider-equivalence behavior is changed by this document.

## 2. Recommendation

Adopt GLM 5.2 behind an explicit, non-default dispatch selection:

- `family: glm`
- `expected_provider: glm`
- `execution_provider: glm`
- `expected_cli: claude`
- `execution_cli: claude`
- `dispatch_method: external-cli`
- `glm_transport: claude-code-zai`
- `zai_protocol: anthropic`
- `zai_base_url: https://api.z.ai/api/anthropic`
- `zai_model: glm-5.2[1m]` for Claude Code's 1M-context mapping, with
  `glm-5.2` as the underlying GLM model family target
- `expected_model: auto` unless a live probe proves Claude Code accepts a
  literal GLM model id reliably through `--model`
- provider-equivalence class: `zai`

The recommended implementation path is a **supported-tool external-CLI
substrate**: invoke the real Claude Code binary, but only for `family: glm`
dispatches run it with inline-scoped Z.ai environment variables:

```text
ANTHROPIC_BASE_URL=https://api.z.ai/api/anthropic
ANTHROPIC_AUTH_TOKEN=<ZAI_API_KEY value>
CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000
ANTHROPIC_DEFAULT_OPUS_MODEL=glm-5.2[1m]
ANTHROPIC_DEFAULT_SONNET_MODEL=glm-5.2[1m]
ANTHROPIC_DEFAULT_HAIKU_MODEL=glm-5.2[1m]
```

These variables must be passed to the child process invocation only. They must
not be exported globally, written to user shell profiles, or allowed to affect
ordinary `family: claude` dispatches.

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
family work from the AGY CLI substrate.

GLM should follow that discipline. In v1, the lowest-friction transport is not
raw HTTP; it is Claude Code as a supported GLM Coding Plan tool. The new
exception should therefore be shaped like:

```text
family: glm, execution_provider: glm, execution_cli: claude,
glm_transport: claude-code-zai
```

This keeps the mature `external-cli` receipt path, real executable realpath
checks, provider-probe hash, raw stdout/stderr capture, and verdict-shape
pipeline. It also avoids treating Z.ai's OpenAI-compatible or
Anthropic-compatible protocols as OpenAI or Anthropic provider evidence.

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

Z.ai's Coding Plan tool integration docs distinguish two supported tool
protocol endpoints:

```text
OpenAI Chat Completions: https://api.z.ai/api/coding/paas/v4
Anthropic Messages:     https://api.z.ai/api/anthropic
```

Z.ai's Claude Code guide configures Claude Code with
`ANTHROPIC_BASE_URL=https://api.z.ai/api/anthropic` and
`ANTHROPIC_AUTH_TOKEN=<key>`, and says the interface may still display Claude
models while the actual models used are GLM models. That is useful for
operators but dangerous for this framework if recorded as Claude evidence.

Z.ai also documents OpenAI-compatible SDK usage. That compatibility remains
useful for future follow-up work and for direct probes, but the first
framework-supported path should use a supported coding tool so Coding Plan
usage and headless CLI dispatch stay aligned.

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
2. **Do not relabel GLM as Claude.** Claude Code is only the execution
   substrate. Review artifacts must say `family: glm` and provider class `zai`.
3. **Preserve strict-P3 accounting.** GLM should count as provider class `zai`,
   distinct from OpenAI, Google, and Anthropic.
4. **Use supported-tool transport first.** The Coding Plan is documented around
   supported tools. Raw HTTP should be a later or fallback design, not the
   lowest-friction default.
5. **Fail closed on model identity.** The first version should configure only
   GLM 5.2, preferably `glm-5.2[1m]` in Claude Code's documented mapping. Other
   GLM/Z.ai model ids can be proposed later.
6. **Never persist secrets.** Receipts may record redacted child-process
   environment names and non-secret endpoint/model values, but not API keys,
   bearer tokens, or hidden reasoning.
7. **Make transport provenance reviewable.** Receipts must bind the executable,
   inline-scoped Z.ai endpoint/model configuration, prompt hash, raw transcript
   hash, and artifact hash.
8. **Ship deliberately.** GLM should start as explicit opt-in dispatch, not as a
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
    expected_cli: claude
    expected_model: auto
    dispatch_method: external-cli
    glm_transport: claude-code-zai
    zai_protocol: anthropic
    zai_base_url: https://api.z.ai/api/anthropic
    zai_model: glm-5.2[1m]
    expected_artifact: review-board/<DELIVERABLE_ID>-D.2-glm-adversarial.md
```

The intent must not use:

```yaml
family: zai
```

`expected_cli: claude` is the real binary substrate. The wrapper must record
`execution_provider: glm` and a GLM-specific transport marker such as
`glm_transport: claude-code-zai` so the result cannot be mistaken for Anthropic
provider evidence.

`expected_model: auto` is recommended for v1 because the Claude Code integration
documents GLM model mapping through environment configuration, including the
`glm-5.2[1m]` suffix. The framework should not assume that passing
`--model glm-5.2[1m]` is stable until a live CLI probe proves it. Model identity
must instead be captured through explicit inline environment configuration and
result fields:

```yaml
zai_model_configured: glm-5.2[1m]
claude_code_auto_compact_window: 1000000
```

If implementation probes show that Claude Code reliably accepts a literal GLM
model via `--model`, a later revision may narrow `expected_model` to that
literal. Until then, do not add a broad P14 exception for arbitrary GLM model
ids. The only allowed model mapping for v1 should be the reviewed
`glm-5.2[1m]` Claude Code configuration, with `glm-5.2` understood as the
underlying GLM 5.2 family target.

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
    execution_cli: claude
    glm_transport: claude-code-zai
    zai_protocol: anthropic
    zai_base_url: https://api.z.ai/api/anthropic
    zai_model_configured: glm-5.2[1m]
    claude_code_auto_compact_window: 1000000
    resolved_executable: /path/to/claude
    resolved_executable_realpath: /path/to/claude-or-version-manager-target
    dispatch_method: external-cli
    model_id: auto
    resolved_model: glm-5.2[1m]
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
    command_env_redacted:
      ANTHROPIC_BASE_URL: https://api.z.ai/api/anthropic
      ANTHROPIC_AUTH_TOKEN: <redacted>
      CLAUDE_CODE_AUTO_COMPACT_WINDOW: "1000000"
      ANTHROPIC_DEFAULT_OPUS_MODEL: glm-5.2[1m]
      ANTHROPIC_DEFAULT_SONNET_MODEL: glm-5.2[1m]
      ANTHROPIC_DEFAULT_HAIKU_MODEL: glm-5.2[1m]
    command_argv_redacted:
      - claude
      - --permission-mode
      - bypassPermissions
      - --add-dir
      - <repo-root>
      - -p
      - <prompt-body-redacted>
```

`results:` is the existing dispatch-result top-level key. GLM rows add
transport-specific fields to the base result row; they do not introduce a new
parallel `dispatch_results:` document shape. When `artifact_root` is not the
legacy `review-board`, prompt/raw paths must be under the active artifact root.

The result intentionally does not claim provider response ids, raw Z.ai response
body hashes, or token usage. Claude Code does not expose those raw Z.ai API
objects through its headless CLI contract. The v1 evidence anchor is therefore
CLI-based: real executable identity, version probe, wrapper-owned inline
environment, prompt hash, raw transcript hash, stderr hash, verdict-shaped
artifact hash, and provider-equivalence accounting. A later raw-API adapter may
add provider response body hashing if the board wants API-level evidence.

### 6.4 Claude Code GLM Verifier Branch

GLM should stay on `dispatch_method: external-cli`. The verifier branch should
mirror the existing `gpt via codex` and `gemini via agy` substrate exceptions:

```text
family: glm, execution_provider: glm, execution_cli: claude,
expected_cli: claude, glm_transport: claude-code-zai
```

The verifier should accept a `claude` realpath stem for this exact tuple only.
It must not accept arbitrary `family: glm` receipts through other local
executables, and it must not count the `claude` binary as Anthropic provider
cardinality when the GLM transport marker is present.

Checks that still apply:

- intent/result dispatch id match
- `family: glm`
- `expected_provider: glm`
- `execution_provider: glm`
- `expected_cli: claude`
- `execution_cli: claude`
- `dispatch_method: external-cli`
- `glm_transport: claude-code-zai`
- `zai_protocol: anthropic`
- `zai_base_url: https://api.z.ai/api/anthropic`
- `zai_model_configured` is the reviewed GLM 5.2 mapping
- prompt and artifact hashes
- raw stdout and stderr hashes
- provider probe hash over the actual Claude Code binary version output
- no evidence-cap violations
- verdict artifact shape
- `family: zai` rejection

GLM-specific checks:

- `command_env_redacted.ANTHROPIC_BASE_URL` is exactly
  `https://api.z.ai/api/anthropic`
- `command_env_redacted.ANTHROPIC_AUTH_TOKEN` is exactly `<redacted>`
- no result, raw capture, stderr tail, prompt copy, or artifact contains
  `ZAI_API_KEY` or an unredacted bearer token
- `ANTHROPIC_BASE_URL` pointing at Z.ai is refused for ordinary
  `family: claude` dispatches unless an explicit non-evidence diagnostic mode is
  added; global env bleed must not silently redirect Claude-family evidence
- `resolved_model` may be `glm-5.2[1m]`, `glm-5.2`, or
  `cli-default-unknown` only in a non-strict bootstrap phase; strict-P3 use
  requires a reviewed model mapping field and local receipts proving the
  effective model behavior
- provider cardinality uses `glm -> zai`, not `claude -> anthropic`

### 6.5 Failed GLM Rows

Failed GLM attempts should be visible without pretending to be completed review
evidence. When Claude Code exits non-zero, emits a known auth/endpoint/rate
limit/timeout shape, or produces non-verdict stdout, append a failed result row
with:

```yaml
status: failed
dispatch_method: external-cli
family: glm
execution_provider: glm
execution_cli: claude
glm_transport: claude-code-zai
zai_failure_class: auth | endpoint | rate-limit | server | timeout | invalid-response | cli-shape
command_env_redacted:
  ANTHROPIC_BASE_URL: https://api.z.ai/api/anthropic
  ANTHROPIC_AUTH_TOKEN: <redacted>
```

`--allow-pending` may report the failed row as diagnostic evidence while still
allowing unfinished boards to proceed only when the intent remains pending or a
superseding dispatch is declared. `--require-complete` must reject failed
non-advisory GLM rows, just as it rejects failed CLI dispatch rows today. Any
failure excerpts recorded from stdout or stderr must obey the same redaction and
containment rules as successful rows.

## 7. Claude Code Invocation Contract

The wrapper-owned invocation should use the same headless Claude Code path that
already works for `family: claude`, with the GLM/Z.ai environment scoped to one
child process:

```bash
env \
  ANTHROPIC_BASE_URL=https://api.z.ai/api/anthropic \
  ANTHROPIC_AUTH_TOKEN="$ZAI_API_KEY" \
  CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000 \
  ANTHROPIC_DEFAULT_OPUS_MODEL='glm-5.2[1m]' \
  ANTHROPIC_DEFAULT_SONNET_MODEL='glm-5.2[1m]' \
  ANTHROPIC_DEFAULT_HAIKU_MODEL='glm-5.2[1m]' \
  claude --permission-mode bypassPermissions --add-dir <repo-root> \
    -p <prompt-body>
```

The wrapper may still invoke `"$resolved_realpath"` rather than the literal
`claude` command after normal binary resolution. The receipt should redact
`ANTHROPIC_AUTH_TOKEN` and should not include `ZAI_API_KEY`.

### 7.1 Environment Scope

The implementation must avoid global configuration writes. It must not edit:

- `~/.claude/settings.json`
- shell profile files
- repo-local `.env` files
- tool helper generated config

The only allowed credential source is `ZAI_API_KEY` from the wrapper's
environment, transformed into `ANTHROPIC_AUTH_TOKEN` for the child process and
redacted everywhere else.

### 7.2 Model Identity

Claude Code's Z.ai docs use `glm-5.2[1m]` to enable 1M context. The Chat
Completions API model enum lists `glm-5.2`, while the bracketed suffix is
documented in the Claude Code tool-mapping path. Therefore:

- v1 should configure `glm-5.2[1m]` only for Claude Code transport
- v1 should record `zai_model_configured: glm-5.2[1m]`
- v1 should treat `glm-5.2` as the underlying model-family target
- literal `--model glm-5.2[1m]` should be introduced only after a local live
  probe confirms Claude Code accepts it in headless mode
- strict-P3-critical use should wait until local receipts show stable model
  reporting under this transport

### 7.3 Redaction

Redaction must happen before writing result rows, stderr excerpts, raw metadata,
or diagnostic comments. The forbidden strings include:

- `ZAI_API_KEY`
- the actual API key value
- `ANTHROPIC_AUTH_TOKEN` with an unredacted value
- `Authorization: Bearer <actual token>`

Claude Code may hide raw provider response details, so v1 cannot guarantee
hidden-reasoning field redaction from a raw Z.ai JSON response. The practical
guard is to capture only Claude Code's final stdout artifact and to run the
existing verdict-shape checks over that output. If Claude Code emits visible
reasoning text into the artifact, the artifact should fail review quality or
shape checks and the transport should be re-scoped.

## 8. Reasoning Effort Policy

The raw Z.ai Chat Completion API exposes `reasoning_effort`, but the preferred
v1 transport is Claude Code. Z.ai's Claude Code documentation maps Claude Code
effort selections onto GLM 5.2 effective effort:

- `low`, `medium`, and `high` map to GLM `high`
- `xhigh`, `max`, and `ultracode` map to GLM `max`

For v1, the framework should not invent a direct API field on top of Claude
Code. Instead, it should support a small dispatch option that maps to Claude
Code's supported effort mechanism if that mechanism is available in headless
mode:

```yaml
glm_reasoning_effort_requested: high | max
glm_reasoning_effort_effective: high | max
```

If headless Claude Code does not expose effort selection cleanly, omit the
field from v1 implementation and record the omission as a transport limitation.
Do not claim API-level reasoning effort control when the dispatch path is
tool-mediated.

## 9. Implementation Scope

### 9.1 Provider and Schema Layer

Files likely to change:

- `scripts/_lib/provider_equivalence.py`
- `manifest/deliverable-manifest.schema.yaml`
- `framework.md`
- `README.md`

Proposed behavior:

- Add `glm -> zai` provider equivalence.
- Reject `family: zai` in dispatch-family contexts.
- Document that Z.ai provider cardinality is reached only through `family: glm`,
  even when the execution CLI is Claude Code.
- Add narrow schema/prose allowance for `family: glm` with
  `expected_cli: claude`, `dispatch_method: external-cli`, and
  `glm_transport: claude-code-zai`.
- Keep schema changes narrowly scoped. `dispatch_method` is currently enforced
  primarily by script and Template 02 contract rather than by a schema enum, so
  the implementation should not pretend schema validation alone gates the new
  transport tuple.

### 9.2 Dispatch Wrapper

Files likely to change:

- `scripts/dispatch-family-review.sh`

Proposed behavior:

- Accept `--family glm`.
- Derive `expected_cli: claude` only when the intent declares
  `glm_transport: claude-code-zai`.
- Require `ZAI_API_KEY`.
- Invoke the real Claude Code binary through the existing headless `claude -p`
  path.
- Pass Z.ai variables through inline child-process environment only.
- Redact `ANTHROPIC_AUTH_TOKEN` and `ZAI_API_KEY` in command provenance,
  stderr excerpts, and result rows.
- Write Claude Code stdout to the normal raw stdout capture.
- Enforce verdict-shape parity with the CLI path: final stdout content must
  satisfy the existing F35 verdict artifact contract before the result can be
  marked completed.
- Classify likely failure modes from exit code and stderr/stdout diagnostics:
  auth, endpoint, rate-limit, server, timeout, invalid-response, or cli-shape.
- Fail without writing secrets when `ZAI_API_KEY` is absent.
- Refuse ordinary `family: claude` dispatch when ambient `ANTHROPIC_BASE_URL`
  points at `api.z.ai`, unless a future explicitly non-evidence mode permits
  it. This closes the global-env footgun.

### 9.3 Verifier

Files likely to change:

- `scripts/verify-family-dispatch.sh`

Proposed behavior:

- Reject `family: zai` in intent and result receipts.
- Enforce `expected_provider: glm`, `expected_cli: claude`, and
  `dispatch_method: external-cli`.
- Accept the `claude` executable realpath stem for GLM only when the intent and
  result both declare `glm_transport: claude-code-zai`.
- Verify `provider_probe_hash`, `prompt_sha256`, raw stdout/stderr hashes, and
  `artifact_sha256` are present and well-formed.
- Verify `command_env_redacted.ANTHROPIC_BASE_URL` is exactly
  `https://api.z.ai/api/anthropic`.
- Verify `command_env_redacted.ANTHROPIC_AUTH_TOKEN` is exactly `<redacted>`.
- Verify model mapping fields are limited to reviewed GLM 5.2 values.
- Verify `command_argv_redacted` and `command_env_redacted` contain no API key,
  bearer token, or `ZAI_API_KEY`.
- Preserve the P14 literal-model rule. Do not add a literal GLM model exception
  unless the implementation proves a stable Claude Code `--model` path.

### 9.4 Template and Token Layer

Files likely to change:

- `templates/02-phase-dispatch-handoff.md`
- `tokens.md`

Proposed behavior:

- Add `glm` to family examples.
- Add the `glm via claude` substrate tuple to execution examples.
- Add `<CLI_GLM?>` or equivalent operator-side token documentation.
- Include a GLM intent/result example.
- Warn operators that GLM is suited for long-context work but should be used
  deliberately because reasoning-heavy runs can be quota-, latency-, and
  timeout-sensitive.

The token should remain orchestrator/operator guidance unless a later design
creates template-owned Z.ai invocation slots.

### 9.5 Fixtures and Verification

Files likely to change:

- `examples/glm-claude-code-zai-fixture.py`
- `scripts/verify-all.sh`

Fixture matrix:

| ID | Case | Expected behavior |
|---|---|---|
| G1 | GLM mocked Claude happy path | Fake `claude` binary receives inline Z.ai env, emits verdict-shaped stdout, wrapper writes artifact, verifier passes. |
| G2 | Missing `ZAI_API_KEY` | Wrapper fails before invocation and writes no secret-bearing receipt. |
| G3 | Global Claude env footgun | Ordinary `family: claude` dispatch with ambient `ANTHROPIC_BASE_URL=https://api.z.ai/api/anthropic` is refused or explicitly non-evidence. |
| G4 | Family laundering | `family: claude` result claiming Z.ai/GLM model evidence fails provider accounting. |
| G5 | GLM via wrong binary | `family: glm` with realpath stem other than accepted Claude Code path fails. |
| G6 | Missing transport marker | `family: glm`, `execution_cli: claude` without `glm_transport: claude-code-zai` fails. |
| G7 | Forged Anthropic cardinality | GLM via Claude Code counts as provider class `zai`, not `anthropic`. |
| G8 | `family: zai` | Verifier rejects intent, result, and capability-matrix family keys. |
| G9 | Model mapping allowlist | Only reviewed GLM 5.2 mapping values pass; arbitrary GLM/Z.ai model ids fail closed. |
| G10 | Verdict shape | Empty, prompt-echo, tool-narration-only, or non-verdict stdout fails. |
| G11 | Secret redaction | No result, raw capture, stderr tail, or artifact contains `ZAI_API_KEY`, `ANTHROPIC_AUTH_TOKEN=<actual>`, or bearer token. |
| G12 | Failure classification | Auth, endpoint, rate-limit, timeout, server, invalid-response, and cli-shape failures produce failed rows. |
| G13 | Provider probe | `provider_probe_hash` is present and derived from the actual Claude Code version probe. |
| G14 | Non-default artifact root | Prompt, raw output, stderr, and artifact paths resolve under the active `artifact_root`, not hardcoded `review-board/`. |
| G15 | OpenCode exploratory fixture | Optional fixture proves whether `opencode run` keeps verdict prompt output clean enough for a future distinct-binary substrate. |

Required checks for implementation PR:

- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-tokens.sh`
- `bash examples/verify-handoff-base-fixture.sh`
- `python3 -m py_compile examples/glm-claude-code-zai-fixture.py`
- `python3 examples/glm-claude-code-zai-fixture.py`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-all.sh`

Optional live probe:

- Skip unless `ZAI_API_KEY` is present.
- Use a tiny prompt.
- Do not record hidden reasoning content.
- Redact all authorization.
- Run only through inline-scoped Claude Code environment, not global
  `~/.claude/settings.json` changes.
- Treat live probe failure as an operator/environment signal, not a unit-test
  failure, unless explicitly run in a release qualification environment.

## 10. Rollout Plan

### Phase 0: Review Board Approval

The review board should approve or request changes on:

- family/provider split (`glm` -> `zai`)
- supported-tool `external-cli` transport through Claude Code
- the narrow `glm via claude` substrate exception
- inline-scoped Z.ai environment and global-env footgun guard
- model mapping policy for `glm-5.2[1m]`
- reasoning-effort policy under Claude Code mediation
- secret redaction policy

### Phase 1: Add Contract and Fixture

Implement provider/schema/dispatch/verifier/template/token changes and the
mocked Claude Code/Z.ai fixture. GLM remains explicit opt-in only.

### Phase 2: Dogfood on Non-Critical Reviews

Run GLM on one or more non-strict-P3-critical review tasks. Collect:

- completion status
- latency
- any available usage or quota signal
- timeout/rate-limit behavior
- artifact shape quality
- verifier friction
- receipt readability

### Phase 3: Controlled Strict-P3 Use

Permit GLM in strict-P3 candidate benches only after the repo has enough local
receipts to show that the Claude Code/Z.ai path is reliable and the verifier
catches all known provenance failures.

Starter threshold for the first implementation: at least three non-critical
completed GLM receipts, zero verifier redaction failures, one recorded
rate-limit/timeout or explicit no-failure observation, and one successful
`verify-family-dispatch --require-complete` run over a GLM Claude Code/Z.ai
receipt before GLM is eligible for strict-P3-critical paths.

### Phase 4: Revisit Defaults

Only after Phase 3 should the review board consider whether GLM belongs in any
default family schedule. The default answer should remain "no" until evidence
changes.

## 11. Risks

### 11.1 Global Claude Environment Bleed

The largest operational footgun is setting `ANTHROPIC_BASE_URL` globally. That
would silently redirect ordinary Claude-family dispatches to Z.ai while the
framework might still record Claude/Anthropic evidence. The wrapper should
inline-scope GLM env and reject Z.ai Anthropic endpoint env during ordinary
Claude-family evidence dispatch.

### 11.2 Model Identity Ambiguity

Claude Code may display Claude names while Z.ai uses GLM models behind the
server mapping. The result must record the configured GLM mapping and avoid
strict-P3-critical use until local receipts establish stable effective-model
behavior.

### 11.3 Cost and Quota Burn

GLM 5.2's 1M context is useful but can make token spend invisible until late in
a run. Tool-mediated dispatch may not expose the same token usage fields as raw
API calls. GLM should remain opt-in until operators understand local cost and
quota behavior.

### 11.4 Latency and Timeout Sensitivity

Launch/community reports mention timeouts and slow responses. The wrapper
should classify timeout/network failures clearly and avoid treating a partial
or malformed response as a completed review artifact.

### 11.5 Hidden Reasoning Leakage

Raw Z.ai responses may expose reasoning fields in streaming or message
structures, but Claude Code does not expose raw provider JSON through the
proposed path. The framework should capture only final stdout artifacts and
reject or re-scope the transport if visible reasoning text is emitted into
review artifacts.

### 11.6 Strict-P3 Cardinality Drift

If implementers write `family: zai`, the framework could confuse vendor and
family accounting. The verifier should reject this explicitly rather than
normalizing it silently.

### 11.7 Tool Transport Precedent

Adding `glm via claude` creates another family/substrate exception. The
implementation should keep it as narrow as the `gpt via codex` and
`gemini via agy` precedents and require fixtures before any future
tool-mediated provider path is accepted.

### 11.8 OpenCode And Droid Uncertainty

OpenCode may be a cleaner distinct-binary option, but its verdict-shaped stdout
contract must be proven before it can replace Claude Code. Factory Droid should
not be primary until a fresh probe shows headless BYOK custom model selection
works reliably.

## 12. Non-Goals

- Do not make GLM a default review family.
- Do not add `family: zai`.
- Do not count Z.ai as OpenAI because the API is OpenAI-compatible.
- Do not count Z.ai as Anthropic because the Claude Code transport uses an
  Anthropic-compatible endpoint.
- Do not support arbitrary GLM/Z.ai model ids in the first implementation.
- Do not edit `~/.claude/settings.json` or rely on global Claude Code config.
- Do not add a new dependency on the OpenAI SDK or Z.ai SDK in the first
  Claude Code transport implementation.
- Do not persist hidden reasoning content.
- Do not change existing Codex/GPT/Gemini/Claude dispatch behavior.

## 13. Review Questions

1. Should GLM 5.2 ship as `family: glm` with provider equivalence `zai`?
2. Should v1 use Claude Code as the supported-tool transport instead of raw
   HTTP?
3. Is `glm_transport: claude-code-zai` the right marker for the narrow
   `family: glm` through `execution_cli: claude` exception?
4. Should v1 configure `glm-5.2[1m]` through inline Claude Code environment, or
   require a live probe before choosing between `glm-5.2` and `glm-5.2[1m]`?
5. Should ordinary `family: claude` dispatch fail closed when ambient
   `ANTHROPIC_BASE_URL` points at Z.ai?
6. Should reasoning effort be supported in v1 only if Claude Code exposes a
   stable headless control?
7. Is OpenCode worth validating as the follow-up distinct-binary substrate?
8. Is a mocked Claude Code/Z.ai fixture sufficient for merge, with live probe
   optional, or should release qualification require a live `ZAI_API_KEY` probe?
9. What minimum local receipt evidence is required before GLM can be used in
   strict-P3-critical paths?

## 14. Proposed Review Board Verdict Criteria

Approve this proposal if the board agrees that:

- GLM has enough distinct provider/model identity to be added as its own family.
- The Claude Code/Z.ai supported-tool transport is explicit, narrow, and
  auditable enough for a first implementation.
- The proposed verifier changes are sufficient to prevent family/provider
  accounting drift.
- Secret redaction and global-env bleed prevention are mandatory implementation
  gates.
- GLM remains opt-in until local receipts prove operational reliability.

Request changes if the board wants:

- a different provider-equivalence model,
- a different transport, such as OpenCode or raw HTTP,
- a different reasoning-effort policy,
- live-probe evidence before implementation approval,
- or a broader tool-substrate abstraction before GLM-specific work begins.

Reject if the board believes:

- Claude Code mediated Z.ai transport would undermine existing dispatch
  evidence,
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
- Z.ai Tool Integration docs: document supported-tool scope and both Coding Plan
  protocol endpoints.
- Z.ai Claude Code docs: document the Anthropic-compatible endpoint, token env,
  server-side GLM model mapping, `glm-5.2[1m]`, and effort mapping.
- OpenCode docs: document `opencode run`, output format controls, and Z.AI
  provider setup; this supports a possible follow-up substrate.
- Factory issue #787: records headless `droid exec --model` BYOK custom-model
  friction, so Droid should not be the primary route without a fresh probe.
- Z.ai pricing docs: list GLM-5.2 input/output token pricing.
- GitHub issue #1347 in `simonw/llm`: anecdotal endpoint typo/friction signal.
- Reddit `r/ZaiGLM` GLM 5.2 timeout thread: anecdotal load/quota/latency signal.
