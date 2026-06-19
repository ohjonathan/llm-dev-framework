---
id: log_20260619_propose-model-routing-tooling-abstraction
type: log
status: active
event_type: decision
source: codex
branch: codex/model-routing-tooling-proposal
created: 2026-06-19
---

# Propose model routing tooling abstraction

## Context

PR #75 proposed a narrower GLM 5.2 native model option. Follow-up research and
review discussion showed that GLM can be reached through multiple serving
providers and tooling substrates, so a single `glm -> zai via claude` proposal
would not address the broader routing problem.

## Goal

Create a proposal-only branch and PR that supersedes PR #75 with a north-star
architecture for separating model family, serving provider, execution CLI, and
transport profile.

## Decision

Added a proposal and pending review-board package for the Model Routing And
Tooling Abstraction proposal.

The proposal frames:

- `family` as the model lineage/intelligence.
- `serving_provider` as the data/compliance boundary.
- `execution_cli` as the local receipt-producing tool.
- `transport_profile` as the protocol/config shape.

It treats OpenCode as the first planned OpenAI-compatible CLI substrate and
keeps Claude Code Router in exploratory scope until provenance and verdict
shape are proven.

## Key Decisions

- Keep this PR proposal-only with no runtime, schema, dispatcher, verifier, or
  template implementation changes.
- Use PR #75 as superseded prior research rather than carrying the GLM-specific
  implementation path forward.
- Require future live provider probes before any new provider/tool tuple is
  eligible for strict-P3 evidence.
- Preserve backward compatibility by allowing existing first-party families to
  infer serving provider until a future migration is approved.
- Leave provider-cardinality, v1 serving provider set, and compliance fields as
  explicit review-board questions.

## Rationale

The existing framework derives provider class mostly from family. That remains
adequate for current first-party families and approved substrate exceptions,
but it cannot express GLM served by Z.ai, Neuralwatt, self-hosting, or another
OpenAI-compatible provider through different execution tools. A layered model
keeps intelligence, data boundary, and tool provenance distinct.

## Alternatives Considered

- Continue PR #75: too narrow, because it overfits GLM to Z.ai plus Claude
  Code and does not solve Neuralwatt/self-host/OpenCode routing.
- Add only OpenCode support: useful but premature without deciding how
  provider cardinality and serving-provider provenance are represented.
- Add only GLM support: likely to recreate the same abstraction pressure on the
  next open-weight or gateway-served model.

## Consequences

- PR #75 should be closed as superseded after the new proposal PR is opened and
  linked.
- Review-board prompts now ask Claude and Gemini to pressure-test layer
  boundaries, OpenCode, Claude Code Router, provider cardinality, backward
  compatibility, and live probe requirements.
- Future implementation work can proceed in slices after proposal approval:
  contract, OpenCode substrate, GLM dogfood, Claude Code Router exploration,
  and cardinality hardening.

## Impacts

- No runtime behavior changes.
- No historical receipt migration.
- No provider-equivalence changes in this proposal PR.
- Adds one proposal document, four prompt files, one dispatch intent, and this
  session log.

## Testing

- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending --intent review-board/model-routing-and-tooling-abstraction-dispatch-intent.yaml --result review-board/model-routing-and-tooling-abstraction-dispatch-result.yaml`
- `bash scripts/verify-all.sh`
