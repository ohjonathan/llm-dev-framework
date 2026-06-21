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
  - https://github.com/ohjonathan/llm-dev-framework/pull/80#issuecomment-4754818289
  - https://opencode.ai/docs/providers/
  - https://opencode.ai/docs/models/
  - https://opencode.ai/docs/config/
  - https://github.com/musistudio/claude-code-router
  - https://docs.z.ai/guides/llm/glm-5.2
  - https://docs.z.ai/devpack/tool/claude
  - https://portal.neuralwatt.com/docs/integrations/opencode
  - https://portal.neuralwatt.com/docs/api/overview
  - https://portal.neuralwatt.com/models
  - https://portal.neuralwatt.com/models/glm-5.2
  - https://portal.neuralwatt.com/privacy
---

# Model Routing And Tooling Abstraction Proposal

## 1. Purpose

Propose a north-star routing model for adding new model families and tooling
substrates without confusing model lineage, serving-provider provenance, and
receipt-producing execution tools.

The motivating example is GLM. PR #75 correctly identified that GLM should not
be laundered as Claude, Gemini, Codex, GPT, OpenAI, or Anthropic evidence. Its
later review discussion also showed that a single path such as `family: glm`,
Z.ai serving, and Claude Code execution is too narrow: GLM can be served by
Z.ai, Neuralwatt, self-hosted vLLM/SGLang, an OpenAI-compatible gateway, or a
future compliant inference host.

This proposal supersedes PR #75. PR #75 remains useful prior research, but the
framework should design the general abstraction before dogfooding GLM.

This document remains the north-star proposal. Implementation slices may update
the dispatcher, verifier, schema, templates, and fixtures only under the rollout
constraints below; strict-P3 cardinality still remains family-derived.

## 2. Recommendation

Separate three identity fields from one evidence-eligibility gate:

| Field | Meaning | Strict-P3 role | Examples |
| --- | --- | --- | --- |
| `family` | What intelligence/model lineage answered. | Sole lineage/diversity axis. | `claude`, `gemini`, `gpt`, `glm` |
| `serving_provider` | Whose infrastructure and data boundary handled the request. | Compliance metadata only; never cardinality. | `anthropic`, `google`, `openai`, `zai`, `neuralwatt`, `selfhosted` |
| `execution_cli` | Which local tool produced the receipt. | Executable provenance; never cardinality by itself. | `claude`, `codex`, `gemini`, `agy`, `opencode`, `claude-code-router` |
| `evidence_trust_tier` | Whether the tuple is eligible to count as strict-P3 evidence. | Eligibility gate layered after lineage. | `first-party-native`, `attested-third-party`, `self-asserted-router`, `legacy-unattested` |

The model family answers "what intelligence?" The serving provider answers
"whose data/compliance boundary?" The execution CLI answers "what tool
produced the receipt?" The trust tier answers "can this receipt count, or is
it advisory/dogfood evidence only?"

Strict-P3 diversity must remain lineage-derived. A route adds strict-P3
diversity only if it adds a provider-equivalence class derived from `family`
and the receipt is in a strict-P3-eligible `evidence_trust_tier`. Multiple
hosts serving one model lineage create multiple data boundaries, but still only
one lineage slot.

Provider equivalence is verifier-computed, not author-submitted. If a future
receipt carries a display copy of the computed class, the verifier must
recompute it from `family`, reject any mismatch, and never use the stored copy
for cardinality.

Evidence trust tier must follow the same discipline. If a future receipt stores
`evidence_trust_tier`, the verifier must derive or clamp the effective tier
from mechanically available evidence such as `execution_cli`, executable
provenance, `serving_provider`, endpoint-origin evidence, wire protocol, and
the named substrate exception policy. A stored tier is advisory display data; it
must never promote a self-asserted or unverified route into strict-P3 evidence.

For first-party families, the default remains first-party serving through the
family-native or already-approved substrate:

```yaml
family: claude
serving_provider: anthropic
execution_cli: claude
evidence_trust_tier: first-party-native
```

For multi-provider open-weight or API-compatible families, receipts should be
able to express the richer non-cardinality data boundary:

```yaml
family: glm
serving_provider: neuralwatt
execution_cli: opencode
evidence_trust_tier: self-asserted-router
model_id: glm-5.2
wire_protocol: openai-compatible
```

`wire_protocol` is metadata, not an identity or provenance axis. It may help
operators and fixtures reason about OpenAI-compatible or Anthropic-compatible
configuration, but it must not drive strict-P3 cardinality.

Model restrictions remain keyed by `family` or provider-stem lineage, never by
`serving_provider`, `execution_cli`, or `wire_protocol`. A policy key such as
`neuralwatt` cannot restrict `family: glm` unless it is also an actual
family/stem lineage key.

OpenCode is the first OpenAI-compatible CLI substrate implemented under this
proposal. S3 kept it narrow: OpenCode is tooling only, represented as
`family: glm` plus `execution_cli: opencode` in advisory route mode, never as
`family: opencode` and never as strict-P3 evidence. S4a extends the same named
advisory predicate to a Neuralwatt-served Qwen route:
`family: qwen`, `serving_provider: neuralwatt`, and
`execution_cli: opencode`. Neuralwatt remains serving-provider metadata, not
model lineage. Claude Code Router remains a lower-trust S5 exploration path
for using Claude Code as tooling rather than treating Claude Code as only a
Claude-model vehicle.

First-run setup should eventually expose this split directly to adopters. That
work is broader than a v1.x connector slice: it should be treated as v2.0 route
planning scope because it affects role capability matching, model selection,
connector fallback, and operator failure policy. The setup flow should ask which
model lineages the repo wants to enable, then which execution CLIs/connectors
may serve each lineage, then how model versions are resolved. This keeps
"Claude Code as a connector", "AGY as the Gemini-family execution CLI", "Codex
as the GPT/Codex execution surface", and "OpenCode as an OpenAI-compatible
substrate" from collapsing back into one overloaded provider field.

## 3. Why The Current Shape Is Not Enough

The current framework derives provider equivalence from family:

```python
codex -> openai
gpt -> openai
claude -> anthropic
gemini -> google
unknown stems -> themselves
```

That must remain the strict-P3 diversity axis. It prevents same-lineage or
same-vendor variants from double-counting as independent review evidence. In
today's approved substrate exceptions, the execution CLI may differ from the
family, but the lineage class is still family-derived:

- GPT-via-Codex records GPT-family work through Codex tooling while collapsing
  with Codex into the OpenAI equivalence class.
- Gemini-via-AGY records Gemini-family work through AGY tooling while counting
  as the Google/Gemini lineage slot.

GLM breaks a different assumption: the same `family: glm` might be served by
different data boundaries:

- Z.ai through Claude Code's Anthropic-compatible integration.
- Z.ai through OpenCode's Z.AI Coding Plan or OpenAI-compatible setup.
- Neuralwatt through an OpenAI-compatible API.
- Self-hosted open weights through a local OpenAI-compatible server.
- A compliant inference host that self-serves GLM open weights.

All of these may produce GLM-family work. They should collapse to one
lineage/diversity slot, while preserving distinct serving-provider metadata
for data security, retention, region, compliance, redaction, and operator risk
review. The framework therefore needs a vocabulary that separates lineage from
the serving/data boundary and from the receipt-producing tool.

## 4. Field Contracts

### 4.1 `family`

`family` is the model lineage or intelligence class used for review diversity
and model-family restrictions. It must not be a vendor gateway or execution
tool name.

Examples:

- `glm` is valid as a family.
- `zai`, `neuralwatt`, `opencode`, and `claude-code-router` are not families.

For GLM, strict-P3 cardinality should derive from the GLM lineage. The future
implementation should not map `glm -> zai`; GLM served by Z.ai, Neuralwatt,
self-hosting, or another host must remain one GLM lineage slot. If the
framework keeps a single `glm` family string and unknown stems already
self-class, no explicit `PROVIDER_EQUIVALENCE` entry is needed. Add an entry
only if future GLM labels need collapse, and collapse them to the GLM lineage
class, never to `zai` or another serving provider.

### 4.2 `serving_provider`

`serving_provider` is the entity or deployment boundary that receives prompts
and returns model outputs. It is the primary field for data-security,
jurisdiction, retention, audit, and compliance discussion.

`serving_provider` is not the existing `execution_provider` field. Current
dispatch-result rows use `execution_provider` as wrapper-produced dispatch
provenance that must equal `intent.expected_provider`; workers may not
self-report it in verdict frontmatter. A future migration may rename or
deprecate that legacy field, but this proposal treats `serving_provider` as a
new additive compliance/data-boundary field that must not overwrite,
reinterpret, or be inferred from `execution_provider`.

Examples:

- `anthropic` for Claude served by Anthropic.
- `zai` for GLM served by Z.ai.
- `neuralwatt` for GLM served by Neuralwatt.
- `selfhosted` for an operator-controlled local or cloud deployment.

`serving_provider` must not become a strict-P3 cardinality axis. Three serving
providers hosting GLM create three compliance boundaries but one GLM lineage
slot. The field should be used for eligibility, redaction, live-probe policy,
and operator risk review.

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
CLI to a family, serving provider, and trust tier before counting review
evidence.

Any future allowlist widening must cite a named substrate-exception schema and
a fixture matrix, matching the discipline used by GPT-via-Codex and
Gemini-via-AGY. A bare executable allowlist edit is not sufficient.
Advisory, non-cardinality substrate allowlist widening may use the available
provider-limited board strength when the author family makes true strict-P3
impossible, but it must declare `strict_p3_certified: false` and
`merge_authority: recommendation_only`.

### 4.4 `evidence_trust_tier`

`evidence_trust_tier` is a closed eligibility gate. It does not add diversity;
it decides whether an otherwise distinct lineage receipt may count for
strict-P3.

The effective tier is verifier-derived, not author-trusted. The verifier should
compute the highest supported tier from the route evidence and clamp or reject
any stored value that overstates that evidence. In particular, executable
realpath/version evidence proves which tool ran; endpoint-origin, protocol, and
provider configuration evidence determine whether that tool used a native
provider-owned route or a foreign/router-compatible route.

Initial vocabulary for review:

| Tier | Meaning | Strict-P3 eligibility |
| --- | --- | --- |
| `first-party-native` | Approved first-party or named substrate path with executable provenance and a native/provider-owned route for that family/tooling contract. | Eligible. |
| `attested-third-party` | Third-party serving with independent non-endpoint attestation accepted by the review board. | Eligible only after a named attestation mechanism exists. |
| `self-asserted-router` | Generic router or arbitrary base URL whose endpoint self-asserts model/provider identity. | Not eligible; advisory/dogfood only. |
| `legacy-unattested` | Historical or weaker receipts without the new fields or trust proof. | Not eligible through this field; preserve existing legacy gates only. |

No `attested-third-party` mechanism exists today. Until one is designed and
reviewed, OpenCode and Claude Code Router routes to arbitrary providers should
default to `self-asserted-router`.

Executable provenance wins when the CLI and serving route disagree. A
first-party CLI pointed at a foreign or provider-compatible endpoint is not
`first-party-native`, even if the serving provider owns the model weights. For
example, GLM served by Z.ai through Claude Code's Anthropic-compatible endpoint
should start as:

```yaml
family: glm
serving_provider: zai
execution_cli: claude
wire_protocol: anthropic-compatible
evidence_trust_tier: self-asserted-router
```

That route may become eligible only through a future independent attestation
mechanism and named substrate fixture matrix.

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
- The execution CLI has a documented and verified provider configuration path.

Fail closed for strict-P3: if a dispatch cannot identify family, serving
provider, execution CLI, and evidence trust tier, it should not be eligible for
strict-P3 evidence. It may still produce advisory, exploratory, or dogfood
evidence if receipts are honest about the trust tier.

### 5.1 V2.0 Route Planner And First-Run UX

The full installer or first-run setup surface should be deferred to v2.0. It
should collect an adopter-owned route profile before the first deliverable is
scaffolded, but only after the framework has a route planner that can account
for role capability needs. The profile is distinct from a deliverable manifest:
it records local operator policy and connector availability, while manifests
continue to describe deliverable-specific phase assignments and evidence
requirements.

The setup flow should ask in this order:

1. Which model families/lineages should this repo enable for authoring and
   review, such as Claude, Gemini, GPT/Codex, GLM, or future families?
2. For each enabled family, which execution CLIs/connectors are allowed, such
   as `claude`, `agy`, `codex`, `gemini`, `opencode`, or
   `claude-code-router`, and what is their preferred order?
3. For each connector route, what serving provider and wire protocol are
   expected, and is the route first-party native, advisory/router-mediated, or
   future attested third-party?
4. For each family or route, should model selection use the current P14
   `auto` rule, or should a human/operator-owned profile pin a model id?
5. On failure, should the wrapper halt and ask, try the next approved connector,
   try a same-family fallback model, or require an explicit one-off override?

`auto` remains the default and strictest path: dispatch intents use
`expected_model: auto`; the wrapper delegates to the target CLI or route
resolver; receipts record `resolved_model`, `model_selection_rule`, and the
rule version. A pinned model policy may be supported only as adopter/operator
configuration, not as an AI-authored cross-family handoff shortcut. The verifier
must preserve P14 by distinguishing `operator-route-profile` model pins from
orchestrator-authored literal model pins and by rejecting any profile mutation
that would let the active orchestrator silently downgrade another provider.

The profile should be stored outside historical receipts, likely as a future
`.llm-dev/routes.yaml` or a schema-versioned extension to `.llm-dev/config.yaml`.
Until that schema exists, the current flat `.llm-dev/config.yaml` should remain
bootstrap-only. Installer prompting must also preserve deterministic,
non-interactive installs: CI, fixture, and one-prompt install paths should be
able to choose defaults or pass an explicit profile file without a TTY prompt.

Route profiles are configuration and operator UX, not strict-P3 evidence. They
may select which connector is attempted, but receipts still have to prove the
actual `family`, `serving_provider`, `execution_cli`, model id, redaction
metadata, and effective trust tier. Secrets should remain in provider CLIs,
environment managers, or secret stores; framework-managed route profiles may
reference secret names but must not store raw secret values.

This belongs beside the FSM work, but not inside the A/B/C/D/E lifecycle phase
FSM itself. Treat it as a v2.0 adopter setup and route-resolution FSM that
precedes Phase 0 and feeds dispatch: `unconfigured -> probed -> selected ->
dispatched -> failed -> operator-decision -> redispatched`. Lifecycle phases
should consume the selected route evidence, not own the installer questions.

## 6. OpenCode As First OpenAI-Compatible CLI

OpenCode is implemented in S3 as the first OpenAI-compatible CLI substrate.
The implementation is intentionally direct-to-dispatch-intent rather than
route-profile driven: an intent must declare `family: glm`,
`expected_cli: opencode`, `advisory_only: true`, `advisory_mode: route`,
`serving_provider`, `wire_protocol: openai-compatible`,
`evidence_trust_tier: self-asserted-router`, logical `expected_model`, an
`opencode_model_ref` such as `zai/glm-5.2`, and redacted endpoint metadata.
Route-profile consumption stays deferred to the v2.0 route planner.

S4a keeps the same trust boundary and adds a Neuralwatt dogfood route for Qwen.
The accepted tuple is deliberately concrete rather than generic:

```yaml
family: qwen
expected_provider: qwen
expected_cli: opencode
expected_model: Qwen/Qwen3-Coder-480B-A35B-Instruct
advisory_only: true
advisory_mode: route
serving_provider: neuralwatt
wire_protocol: openai-compatible
evidence_trust_tier: self-asserted-router
opencode_provider_id: neuralwatt
opencode_model_ref: neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct
opencode_base_url_env: NEURALWATT_BASE_URL
opencode_api_key_env: NEURALWATT_API_KEY
endpoint_origin_label: neuralwatt
```

Operators may choose a different Neuralwatt Qwen model id through operator
configuration, but receipts must still use the concrete Qwen lineage and
redacted Neuralwatt env/config metadata. `family: neuralwatt` and
`family: opencode` remain invalid.

OpenCode was chosen first because its documentation supports custom
OpenAI-compatible providers through `@ai-sdk/openai-compatible`,
`options.baseURL`, env-referenced provider credentials, and per-project
configuration.

The S3 implementation proves:

- Headless invocation can accept a review prompt and produce a clean
  verdict-shaped artifact.
- Per-dispatch or repo-local configuration can isolate provider/base URL/model
  without mutating global user config.
- Secrets are redacted from receipts, raw captures, config snapshots, and
  stderr tails.
- The result can bind `family`, `serving_provider`, `execution_cli`,
  `evidence_trust_tier`, model id, prompt hash, raw output hash, stderr hash,
  and artifact hash.
- Provider cardinality does not derive from `opencode` or
  `serving_provider`; it remains family-derived.
- Neuralwatt/OpenCode dogfood does not make broad OpenAI-compatible routes
  strict-P3 eligible; strict promotion remains S6.

OpenCode must not become a family. It is a receipt-producing execution CLI.
Until independent attestation exists, arbitrary OpenAI-compatible OpenCode
routes remain `self-asserted-router` and therefore not strict-P3 eligible.

## 7. Claude Code Router Exploration

Claude Code Router should be explored, but router-mediated evidence must
default to lower trust.

The default representation for review should be:

```yaml
execution_cli: claude-code-router
evidence_trust_tier: self-asserted-router
```

If a future probe shows the framework actually invokes `claude` while the
router redirects traffic underneath it, the proposal should treat that as a
separate router-mediated Claude substrate, still lower trust by default:

```yaml
execution_cli: claude
router_substrate: claude-code-router
evidence_trust_tier: self-asserted-router
```

The important invariant is that router-mediated Claude Code must not inherit
Anthropic/Claude trust or strict-P3 eligibility merely because the UI or local
tooling is Claude Code. It may become strict-P3 eligible only through a future
independent attestation design and a named substrate fixture matrix.

## 8. Proposed Receipt Shape

The proposal recommends this north-star result shape for new multi-provider
families:

```yaml
results:
  - dispatch_id: <DELIVERABLE_ID>-D.2-glm-adversarial
    status: completed
    family: glm
    serving_provider: neuralwatt
    execution_cli: opencode
    evidence_trust_tier: self-asserted-router
    model_id: glm-5.2
    wire_protocol: openai-compatible
    resolved_executable_realpath: /path/to/opencode
    provider_probe_hash: sha256:<hex>
    prompt_sha256: sha256:<hex>
    raw_output_hash: sha256:<hex>
    stderr_hash: sha256:<hex>
    artifact_sha256: sha256:<hex>
    endpoint_origin_redacted: true
    endpoint_origin_hash: sha256:<hex>
    command_env_redacted:
      OPENAI_API_KEY: <redacted>
      OPENAI_BASE_URL: <redacted>
```

The exact field names are proposal-level. The important semantics are fixed:
provider-equivalence class is derived from `family`, while `serving_provider`
is compliance metadata and `evidence_trust_tier` gates eligibility. Stored
cardinality and trust-tier fields are optional display data, not trusted
inputs. Verifier logic must recompute provider-equivalence from `family`, derive
or clamp the effective trust tier from route evidence, reject mismatches or
overstatements, and never trust stored values for strict-P3 cardinality or
eligibility.

## 9. Redaction And Endpoint Metadata

S2 defines a verifier-enforced redaction contract before accepting
OpenAI-compatible or router-mediated receipts. The contract is based on
detectable patterns and positive redaction markers, not unverifiable references
to "actual" secret values.

Secret-bearing env/config snapshots must be parsed structures when available
and may use only explicit positive markers for secret values:

- `<redacted>`
- `<redacted:env>`
- `<redacted:secret>`
- `<secret-redacted>`

Empty strings, `null`, `***`, `hidden`, omitted fields, and similar placeholders
are not proof of safe redaction when a secret-bearing key is present. Verifiers
reject known secret env names, obvious future secret suffixes such as
`_API_KEY`, `_AUTH_TOKEN`, `_ACCESS_TOKEN`, `_SECRET`, and `_BEARER_TOKEN`,
bearer headers, common token prefixes, JWT-shaped values, conservative
high-entropy strings, and URLs containing credentials or secret query
parameters.

S2 result/receipt metadata is additive and non-cardinality:

```yaml
command_env_redacted:
  OPENAI_API_KEY: <redacted:env>
provider_config_redacted:
  headers:
    Authorization: <secret-redacted>
endpoint_origin_redacted: true
endpoint_origin_hash: sha256:<hex>
endpoint_origin_label: neuralwatt
```

Endpoint origins are redacted by default for non-first-party, router-compatible,
or self-hosted routes because base URLs can reveal internal hostnames, tenants,
deployment regions, credentials, or query tokens. Audit remains possible through
`serving_provider`, a coarse `endpoint_origin_label`, and
`endpoint_origin_hash`, which binds the original origin without disclosing it.
Operators may intentionally disclose a public non-secret endpoint origin only
with `endpoint_origin_public: true`, `endpoint_origin_public_url`, a hash, and a
coarse label; verifiers reject userinfo, query strings, fragments, private or
internal hosts, tenant-like labels, and secret-bearing URLs.

## 10. Backward Compatibility

Existing receipts must not be restamped or silently upgraded. Historical
receipts that lack `serving_provider` or `evidence_trust_tier` should remain
valid only through their existing gates. If a new display layer needs a value,
it should treat those fields as `legacy-unattested`, not as newly proven
first-party serving.

Future receipts may populate first-party defaults when the wrapper itself
knows the native path:

- `family: claude` with native Claude CLI may record `serving_provider:
  anthropic` and `evidence_trust_tier: first-party-native`.
- `family: gemini` with approved Gemini/AGY paths may record
  `serving_provider: google` and `evidence_trust_tier: first-party-native`.
- `family: codex` and `family: gpt` through approved OpenAI paths may record
  `serving_provider: openai` and `evidence_trust_tier: first-party-native`.

New multi-provider families or alternate-provider routes should require
explicit `serving_provider` and `evidence_trust_tier` once implemented. This
proposal should not break historical receipts or require old review-board
artifacts to be migrated.

## 11. Live Probe Requirement

Every new serving-provider/tooling profile should require a live provider probe
before it can move beyond advisory/dogfood use. Live probes alone are not
enough to promote a generic router to strict-P3 eligibility because the same
endpoint can self-assert model and provider identity.

Minimum live probe goals:

- Confirm the execution CLI can run in the intended headless mode.
- Confirm the configured provider/base URL/model are actually used.
- Confirm stdout can produce a verdict-shaped artifact without prompt echo or
  tool narration.
- Confirm secrets do not appear in result rows, raw captures, stderr excerpts,
  prompt copies, artifacts, or config snapshots.
- Confirm endpoint metadata is redacted or hashed according to policy.
- Confirm failure modes are classified for auth, endpoint, rate limit, timeout,
  server error, and invalid response when feasible.

Serving-provider compliance claims belong in operator review and live-probe
evidence, not in the `serving_provider` field definition. For example,
Neuralwatt or any other third-party host must be reviewed for prompt/completion
data path and retention behavior before operators treat that token as anything
more than compliance metadata; that review does not by itself promote the route
above `self-asserted-router`.

Strict-P3 promotion requires more than a live probe for arbitrary routers. It
also requires a review-board-approved trust-tier policy, named substrate
exception, fixture matrix, and independent attestation mechanism when the route
is not first-party native.

The proposal PR itself remains fixture-free and live-probe-free. These
requirements apply to future implementation PRs.

## 12. Rollout Shape

Recommended follow-up slices after proposal approval:

1. **Contract and gate slice:** add proposal-approved support for
   `serving_provider` and `evidence_trust_tier` together, preserving current
   first-party behavior and treating historical receipts as non-upgraded.
2. **Redaction slice:** add verifier-enforced denylist and endpoint-origin
   redaction fixtures before accepting new secret-bearing provider config.
3. **OpenCode advisory substrate slice:** implemented in S3 as a direct
   dispatch-intent route using OpenCode, isolated inline config, mocked
   OpenAI-compatible provider fixtures, redaction checks, and closed failure
   classification, defaulting to `self-asserted-router`.
4. **Neuralwatt + OpenCode dogfood slice:** implemented in S4a as direct
   advisory routing for `family: qwen`, `serving_provider: neuralwatt`,
   `expected_cli: opencode`, Neuralwatt env/config redaction, mocked fixture
   coverage, and a skipped-unless-configured live probe. The route remains
   `self-asserted-router` and recommendation-only.
5. **GLM dogfood slice:** still S4; add GLM through one reviewed serving
   provider as advisory/dogfood evidence first, likely Z.ai or Neuralwatt
   depending on data path and live probe results.
6. **Claude Code Router exploration:** still S5; probe whether router-mediated
   Claude Code can satisfy executable provenance and verdict-shape requirements,
   remaining lower-trust by default.
7. **Strict-P3 promotion slice:** still S6; only after a real strict-P3 review board,
   independent attestation design, and named substrate fixture matrix should
   any non-first-party router path become strict-P3 eligible.

Do not add the route profile as an S2.5 runtime slice in v1.x. Route profiles,
first-run setup questions, role capability matching, and connector/model
fallback policy should be gathered into a larger v2.0 planning track.

Any implementation touching `provider_equivalence.py`,
`verify-family-dispatch.sh` executable allowlists, or strict-P3 provider
cardinality must go through a strict-P3-capable board. This proposal board is
advisory by construction.
Advisory, non-cardinality substrate allowlist widening may use the available
provider-limited board strength when the author family makes true strict-P3
impossible, but it must declare `strict_p3_certified: false` and
`merge_authority: recommendation_only`.

The advisory board's remaining implementation obligations are tracked in
`docs/trackers/model-routing-and-tooling-abstraction.md`; implementation slices
should treat the applicable rows there as acceptance criteria rather than as
optional notes.

## 13. Non-Goals

- Do not implement runtime support in this proposal PR.
- Do not move strict-P3 cardinality to `serving_provider`.
- Do not make OpenCode, Claude Code Router, Neuralwatt, or Z.ai model families.
- Do not make GLM a default review family.
- Do not declare Neuralwatt compliant without direct data-path and attestation
  verification.
- Do not require historical receipts to be migrated in the proposal PR.
- Do not add arbitrary OpenAI-compatible routing without live probes,
  redaction fixtures, and lower-trust receipt labeling.
- Do not make `wire_protocol` or any transport metadata a provenance axis.
- Do not let first-run model pins bypass P14; operator-owned route profiles must
  be distinguished from AI-authored cross-family literal pins in the v2.0 route
  planner.
- Do not store raw API keys, bearer tokens, or secret-bearing endpoint URLs in
  framework-managed route profiles.

## 14. Review Questions

1. Is the `family`/`serving_provider`/`execution_cli` split clear now that
   strict-P3 cardinality remains family-derived?
2. Is `evidence_trust_tier` the right name and shape for strict-P3 eligibility?
3. Should the first trust-tier vocabulary be
   `first-party-native`, `attested-third-party`, `self-asserted-router`, and
   `legacy-unattested`?
4. Which v1 serving providers should be supported beyond first-party providers?
5. What minimal compliance/security fields belong in receipts versus docs?
6. What independent attestation would be sufficient to promote a
   third-party/router route beyond `self-asserted-router`?
7. Is OpenCode the right first OpenAI-compatible CLI substrate if it starts as
   advisory/dogfood only?
8. Should Claude Code Router be represented as `execution_cli:
   claude-code-router`, `execution_cli: claude` plus `router_substrate`, or a
   separate experimental bridge?
9. How should model restrictions apply when `family` and `serving_provider`
   are independent but cardinality remains family-derived? Answer for S1:
   restrictions stay keyed by `family` / provider-stem lineage; serving-
   provider keys fail as unknown policy keys.
10. Should the first-run route profile live in `.llm-dev/routes.yaml`, a
    schema-versioned extension to `.llm-dev/config.yaml`, or both?
11. Which failure policies should be supported first: halt-and-ask,
    next-connector, same-family fallback model, or explicit one-off override?

## 15. Proposed Review Board Verdict Criteria

Approve this proposal if the board agrees that:

- Family/lineage remains the sole strict-P3 diversity axis.
- `serving_provider` is necessary as a non-cardinality data/compliance field.
- `evidence_trust_tier` is the right gate for strict-P3 eligibility.
- OpenCode is the right first OpenAI-compatible CLI to evaluate, starting as
  lower-trust advisory/dogfood evidence.
- Claude Code Router belongs in exploratory lower-trust scope until probed and
  independently attested.
- Historical receipts must not be silently upgraded.
- Redaction and endpoint-origin policy are mandatory before implementation.
- First-run route-profile UX is necessary before adding broad connector choices
  that would otherwise be hidden in manifests or hand-authored dispatch intents.

Request changes if the board wants:

- different field names,
- a different first OpenAI-compatible CLI,
- a stricter or simpler trust-tier model,
- live probe evidence before approving the architecture,
- a narrower GLM-only proposal instead of the general abstraction,
- or more detail on independent attestation before any implementation slice.

Reject if the board believes:

- generic OpenAI-compatible or router-mediated routing is too broad even for
  advisory/dogfood evidence,
- `serving_provider` would weaken current strict-P3 provenance guarantees even
  as a non-cardinality field,
- or the proposal should return to the PR #75 GLM-specific shape.

## 16. Source Notes

- PR #75 and its follow-up comments provide the GLM/Z.ai/Neuralwatt motivation
  and the reason this proposal supersedes the narrower GLM-only path.
- The PR #80 review comment identified the cardinality/category-error risk and
  motivated the `evidence_trust_tier` revision.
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
