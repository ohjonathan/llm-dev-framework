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
evidence trust.

## Decision

Added a proposal and pending review-board package for the Model Routing And
Tooling Abstraction proposal.

The proposal frames:

- `family` as the model lineage/intelligence.
- `serving_provider` as the non-cardinality data/compliance boundary.
- `execution_cli` as the local receipt-producing tool.
- `evidence_trust_tier` as the strict-P3 eligibility gate.

It treats OpenCode as the first planned OpenAI-compatible CLI substrate and
keeps Claude Code Router in exploratory scope until provenance and verdict
shape are proven.

Follow-up PR feedback identified a category error in the first version: it left
strict-P3 provider cardinality open to `serving_provider`. The proposal was
updated to make family/lineage-derived provider equivalence a fixed invariant,
demote wire protocol to metadata, and default generic routers to lower-trust
advisory/dogfood evidence.

## Key Decisions

- Keep this PR proposal-only with no runtime, schema, dispatcher, verifier, or
  template implementation changes.
- Use PR #75 as superseded prior research rather than carrying the GLM-specific
  implementation path forward.
- Keep strict-P3 cardinality derived from `family`, not `serving_provider`.
- Require future live provider probes before advisory/dogfood use, while
  requiring independent attestation before generic routers can become
  strict-P3 eligible.
- Preserve backward compatibility without silently upgrading historical
  receipts into first-party serving evidence.
- Leave v1 serving provider set, compliance fields, and attestation mechanisms
  as explicit review-board questions.

## Rationale

The existing framework derives strict-P3 provider equivalence from family. That
must remain the diversity axis. The missing capability is not provider
cardinality by host; it is non-cardinality metadata for GLM served by Z.ai,
Neuralwatt, self-hosting, or another OpenAI-compatible provider through
different execution tools, plus an eligibility gate that keeps lower-trust
routers out of strict-P3 until independently attested.

## Alternatives Considered

- Continue PR #75: too narrow, because it overfits GLM to Z.ai plus Claude
  Code and does not solve Neuralwatt/self-host/OpenCode routing.
- Add only OpenCode support: useful but premature without deciding how
  serving-provider provenance and evidence trust are represented.
- Add only GLM support: likely to recreate the same abstraction pressure on the
  next open-weight or gateway-served model.

## Consequences

- PR #75 should be closed as superseded after the new proposal PR is opened and
  linked.
- Review-board prompts now ask Claude and Gemini to pressure-test layer
  boundaries, OpenCode, Claude Code Router, family-derived cardinality,
  evidence trust tiers, backward compatibility, redaction, and live probe
  limits.
- Future implementation work can proceed in slices after proposal approval:
  contract and trust gate, redaction, OpenCode advisory substrate, GLM dogfood,
  Claude Code Router exploration, and strict-P3 promotion only after
  independent attestation.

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
