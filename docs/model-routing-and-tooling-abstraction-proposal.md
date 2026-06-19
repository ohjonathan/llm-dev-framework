---
id: model-routing-and-tooling-abstraction-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-v1
status: proposed
date: 2026-06-19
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
  - templates/02-phase-dispatch-handoff.md
  - manifest/deliverable-manifest.schema.yaml
  - scripts/_lib/provider_equivalence.py
  - scripts/dispatch-family-review.sh
  - scripts/verify-family-dispatch.sh
  - review-board/model-routing-and-tooling-abstraction-dispatch-intent.yaml
external_references:
  - https://github.com/ohjonathan/llm-dev-framework/pull/75
  - https://github.com/ohjonathan/llm-dev-framework/pull/75#issuecomment-4754570683
  - https://opencode.ai/docs/providers/
  - https://opencode.ai/docs/models/
  - https://opencode.ai/docs/config/
  - https://github.com/musistudio/claude-code-router
  - https://docs.z.ai/guides/llm/glm-5.2
  - https://docs.z.ai/devpack/tool/claude
  - https://portal.neuralwatt.com/models/glm-5.2
  - https://portal.neuralwatt.com/privacy
---

# Model Routing And Tooling Abstraction Proposal

## 1. Purpose

Propose a north-star routing model for adding new model families and tooling
substrates without confusing model identity, serving-provider provenance, and
receipt-producing execution tools.

The motivating example is GLM. PR #75 correctly identified that GLM should not
be laundered as Claude, Gemini, Codex, GPT, OpenAI, or Anthropic evidence. Its
later review discussion also showed that the first proposal collapsed too much
into one path: `family: glm`, Z.ai as the provider class, and Claude Code as
the execution substrate. That shape works for Z.ai's Claude Code integration,
but it cannot represent GLM served by Neuralwatt, self-hosted vLLM/SGLang, an
OpenAI-compatible gateway, or a future compliant inference host.

This proposal supersedes PR #75. PR #75 remains useful prior research, but the
framework should now design the general abstraction first and use GLM only as
the first likely dogfood case.

This is a proposal-only document. It does not change dispatcher, verifier,
schema, template, token, or provider-equivalence behavior.

## 2. Recommendation

Split routing and receipt identity into four explicit layers:

| Layer | Meaning | Examples |
| --- | --- | --- |
| `family` | What intelligence/model lineage answered. | `claude`, `gemini`, `gpt`, `glm` |
| `serving_provider` | Whose infrastructure and data boundary handled the request. | `anthropic`, `google`, `openai`, `zai`, `neuralwatt`, `selfhosted` |
| `execution_cli` | Which local tool produced the receipt. | `claude`, `codex`, `gemini`, `agy`, `opencode`, `claude-code-router` |
| `transport_profile` | Which protocol/config shape connected tool to provider. | `first-party-native`, `anthropic-compatible`, `openai-compatible`, `local-openai-compatible` |

The model family answers "what intelligence?" The serving provider answers
"whose data/compliance boundary?" The execution CLI answers "what tool
produced the receipt?"

For first-party families, the default remains first-party serving through the
family-native or already-approved substrate:

```yaml
family: claude
serving_provider: anthropic
execution_cli: claude
transport_profile: first-party-native
```

For multi-provider open-weight or API-compatible families, receipts should be
able to express a richer tuple:

```yaml
family: glm
serving_provider: neuralwatt
provider_equivalence_class: neuralwatt
execution_cli: opencode
transport_profile: openai-compatible
model_id: glm-5.2
```

OpenCode should be the first planned OpenAI-compatible CLI substrate. Claude
Code Router should be explored as a separate tool-substrate path that uses
Claude Code as tooling rather than treating Claude Code as only a Claude-model
vehicle.

## 3. Why The Current Shape Is Not Enough

The current framework generally derives provider cardinality from family:

```python
codex -> openai
gpt -> openai
claude -> anthropic
gemini -> google
```

That is correct for the current first-party model set and for existing
substrate exceptions like GPT-via-Codex and Gemini-via-AGY. In those cases, the
execution CLI may differ from the family, but the provider boundary is still
stable enough to derive from family.

GLM breaks that assumption. The same `family: glm` might be served by:

- Z.ai through Claude Code's Anthropic-compatible integration.
- Z.ai through OpenCode's Z.AI Coding Plan or OpenAI-compatible setup.
- Neuralwatt through an OpenAI-compatible API.
- Self-hosted open weights through a local OpenAI-compatible server.
- A compliant inference host that self-serves GLM open weights.

All of these may produce GLM-family work. They should not necessarily count as
the same provider class for strict-P3 cardinality, compliance, data residency,
or redaction review. The framework therefore needs a vocabulary that separates
model lineage from the serving/data boundary and from the receipt-producing
tool.

## 4. Layer Contracts

### 4.1 `family`

`family` is the model lineage or intelligence class used for review diversity
and model-family restrictions. It must not be a vendor gateway or execution
tool name.

Examples:

- `glm` is valid as a family.
- `zai`, `neuralwatt`, `opencode`, and `claude-code-router` are not families.

### 4.2 `serving_provider`

`serving_provider` is the entity or deployment boundary that receives prompts
and returns model outputs. It is the primary field for data-security,
jurisdiction, retention, audit, and provider-cardinality discussion.

Examples:

- `anthropic` for Claude served by Anthropic.
- `zai` for GLM served by Z.ai.
- `neuralwatt` for GLM served by Neuralwatt, if direct verification confirms
  prompt/completion data does not route to Z.ai.
- `selfhosted` for an operator-controlled local or cloud deployment.

The review board should decide whether strict-P3 provider cardinality should
move fully from static `family -> provider` mapping to receipt tuple mapping.
This proposal treats that as the central open design question, not an
implementation decision to hide in a dispatcher patch.

### 4.3 `execution_cli`

`execution_cli` is the local executable or wrapper that the framework invokes
and from which receipts collect executable realpath, version probe, stdout,
stderr, prompt hash, and artifact hash.

Examples:

- `claude`
- `codex`
- `gemini`
- `agy`
- `opencode`
- `claude-code-router`

Execution CLI is not provider evidence by itself. `opencode` can drive OpenAI,
Z.ai, Neuralwatt, local OpenAI-compatible servers, or other providers.
`claude-code-router` can preserve Claude Code as a tool surface while routing
requests to non-Anthropic providers. Receipts must therefore bind the execution
CLI to a serving provider and transport profile before counting review
evidence.

### 4.4 `transport_profile`

`transport_profile` describes the protocol/config shape that connects the
execution CLI to the serving provider.

Initial vocabulary for review:

- `first-party-native`: family-native provider and tool path.
- `anthropic-compatible`: Anthropic Messages-style endpoint used for a
  non-Anthropic provider.
- `openai-compatible`: OpenAI Chat Completions-compatible API.
- `local-openai-compatible`: local or self-hosted OpenAI-compatible endpoint.

The profile should remain coarse. It should not encode secrets, exact command
argv, or every provider-specific knob. Those belong in redacted result fields
and live probe receipts.

## 5. Decision Framework For Routing

First-party serving should be the default when it exists and satisfies the
task's security, reliability, and cost needs. A non-first-party serving
provider should be allowed only when the intent names the reason.

Candidate reasons:

- The requested family is open-weight or not available from a first-party
  provider under the needed workflow.
- Data residency, retention, or compliance constraints make the first-party
  provider unsuitable.
- The alternate provider offers a materially better context, latency, quota, or
  cost profile for the task.
- The operator is using self-hosted infrastructure for control or compliance.
- The execution CLI has a documented and verified transport profile for that
  provider.

The proposal recommends a fail-closed posture: if a dispatch cannot identify
family, serving provider, execution CLI, and transport profile, it should not
be eligible for strict-P3 evidence.

## 6. OpenCode As First OpenAI-Compatible CLI

OpenCode is the preferred first OpenAI-compatible CLI substrate to evaluate
because its documentation explicitly supports custom OpenAI-compatible
providers through `@ai-sdk/openai-compatible`, `options.baseURL`, provider
credentials, and per-project `opencode.json` configuration.

The first implementation proposal after this architecture should prove:

- Headless invocation can accept a review prompt and produce a clean
  verdict-shaped artifact.
- Per-dispatch or repo-local configuration can isolate provider/base URL/model
  without mutating global user config.
- Secrets are redacted from receipts, raw captures, config snapshots, and
  stderr tails.
- The result can bind `family`, `serving_provider`, `execution_cli`,
  `transport_profile`, model id, prompt hash, raw output hash, stderr hash, and
  artifact hash.
- Provider cardinality does not derive from `opencode`; it derives from the
  serving-provider decision the review board approves.

OpenCode should not become a family. It is a receipt-producing execution CLI.

## 7. Claude Code Router Exploration

Claude Code Router should be explored, but not promoted to first-class
strict-P3 support until a separate probe proves its receipt behavior.

It may be one of:

- `execution_cli: claude-code-router`, if the framework invokes the router
  binary directly.
- `execution_cli: claude` plus a router transport/profile marker, if the
  router only wraps or redirects Claude Code invocations.
- An experimental substrate excluded from strict-P3 evidence until the review
  board chooses a stable representation.

The open question is whether Claude Code Router should be treated as a true
execution CLI, a transport profile layered under Claude Code, or a diagnostic
bridge. The answer matters because executable provenance and provider
cardinality must not silently inherit Anthropic/Claude semantics when the
actual serving provider is different.

## 8. Proposed Receipt Shape

The proposal recommends this north-star result shape for new multi-provider
families:

```yaml
results:
  - dispatch_id: <DELIVERABLE_ID>-D.2-glm-adversarial
    status: completed
    family: glm
    serving_provider: neuralwatt
    provider_equivalence_class: neuralwatt
    execution_cli: opencode
    transport_profile: openai-compatible
    model_id: glm-5.2
    resolved_executable_realpath: /path/to/opencode
    provider_probe_hash: sha256:<hex>
    prompt_sha256: sha256:<hex>
    raw_output_hash: sha256:<hex>
    stderr_hash: sha256:<hex>
    artifact_sha256: sha256:<hex>
    endpoint_origin: https://api.neuralwatt.com/v1
    endpoint_origin_redacted: false
    command_env_redacted:
      OPENAI_API_KEY: <redacted>
      OPENAI_BASE_URL: https://api.neuralwatt.com/v1
```

The exact field names are intentionally proposal-level. The review board should
decide whether `provider_equivalence_class` should become a direct copy of
`serving_provider`, a normalized vendor class, or a separate cardinality field.

## 9. Backward Compatibility

Existing first-party families should keep working through inference until a
future migration changes receipts:

- `family: claude` infers `serving_provider: anthropic`.
- `family: gemini` infers `serving_provider: google`.
- `family: codex` and `family: gpt` infer `serving_provider: openai`.
- `execution_cli: agy` remains a Google/Gemini substrate, not a family.

New multi-provider families or alternate-provider routes should require
explicit `serving_provider` and `transport_profile` once implemented. The
proposal should not break historical receipts or require old review-board
artifacts to be restamped.

## 10. Live Probe Requirement

Every new serving-provider/tooling profile should require a live provider probe
before strict-P3 eligibility.

Minimum live probe goals:

- Confirm the execution CLI can run in the intended headless mode.
- Confirm the configured provider/base URL/model are actually used.
- Confirm stdout can produce a verdict-shaped artifact without prompt echo or
  tool narration.
- Confirm secrets do not appear in result rows, raw captures, stderr excerpts,
  prompt copies, or artifacts.
- Confirm failure modes are classified for auth, endpoint, rate limit, timeout,
  server error, and invalid response when feasible.

The proposal PR itself remains fixture-free and live-probe-free. The live probe
requirement applies to future implementation PRs.

## 11. Rollout Shape

Recommended follow-up slices after proposal approval:

1. **Contract slice:** add schema/prose support for `serving_provider` and
   `transport_profile`, preserving current first-party inference.
2. **OpenCode substrate slice:** add OpenCode capability probing and a mocked
   OpenAI-compatible provider fixture.
3. **GLM dogfood slice:** add GLM through one reviewed serving provider, likely
   Z.ai or Neuralwatt depending on review-board outcome and live probe results.
4. **Claude Code Router exploration:** probe whether router-mediated Claude
   Code can satisfy executable provenance and verdict-shape requirements.
5. **Cardinality hardening:** decide whether strict-P3 provider diversity is
   counted by family-derived provider, explicit serving provider, or a
   version-gated hybrid.

## 12. Non-Goals

- Do not implement runtime support in this proposal PR.
- Do not close the provider-cardinality design question without review-board
  approval.
- Do not make OpenCode, Claude Code Router, Neuralwatt, or Z.ai model families.
- Do not make GLM a default review family.
- Do not declare Neuralwatt compliant without direct data-path and attestation
  verification.
- Do not require historical receipts to be migrated in the proposal PR.
- Do not add arbitrary OpenAI-compatible routing without live probes and
  redaction fixtures.

## 13. Review Questions

1. Are `family`, `serving_provider`, `execution_cli`, and
   `transport_profile` the right layer names and boundaries?
2. Should strict-P3 provider cardinality move from static `family -> provider`
   to receipt tuple fields?
3. Which v1 serving providers should be supported beyond first-party providers?
4. What minimal compliance/security fields belong in receipts versus docs?
5. Should Claude Code Router be a first-class execution CLI, a transport
   profile under `claude`, or an experimental substrate?
6. What live probe evidence is sufficient before a new provider/tool tuple is
   eligible for strict-P3?
7. Is OpenCode the right first OpenAI-compatible CLI substrate?
8. How should model restrictions apply when `family` and `serving_provider`
   are independent?
9. What backward-compatibility cutoff should introduce explicit
   `serving_provider` requirements?

## 14. Proposed Review Board Verdict Criteria

Approve this proposal if the board agrees that:

- The three-layer identity split is necessary before implementing GLM broadly.
- OpenCode is the right first OpenAI-compatible CLI to evaluate.
- Claude Code Router belongs in exploratory scope but not strict-P3 support
  until probed.
- Backward-compatible inference for existing first-party receipts is acceptable.
- Provider cardinality and compliance details are explicitly deferred to
  review-board decisions rather than hidden implementation choices.

Request changes if the board wants:

- different layer names,
- a different first OpenAI-compatible CLI,
- a firmer provider-cardinality decision in the proposal,
- live probe evidence before approving the architecture,
- or a narrower GLM-only proposal instead of the general abstraction.

Reject if the board believes:

- provider cardinality must remain strictly family-derived,
- OpenAI-compatible routing is too broad for this framework,
- or the abstraction would weaken current strict-P3 provenance guarantees.

## 15. Source Notes

- PR #75 and its follow-up comments provide the GLM/Z.ai/Neuralwatt motivation
  and the reason this proposal supersedes the narrower GLM-only path.
- OpenCode docs state that it supports custom OpenAI-compatible providers,
  provider configuration, model selection, and per-project config.
- Claude Code Router documents model routing, multi-provider support,
  request/response transformation, and dynamic model switching inside Claude
  Code.
- Z.ai docs establish GLM 5.2 as a long-context coding model and document the
  Claude Code integration that motivated PR #75.
- Neuralwatt public pages motivate the serving-provider/data-boundary question
  for GLM, while leaving data-path and compliance-attestation verification as
  required follow-up work.
