---
id: log_20260618_update-glm-proposal-claude-code-substrate
type: log
status: active
event_type: decision
source: codex
branch: codex/glm-5-2-proposal-review
created: 2026-06-18
---

# Update GLM proposal Claude Code substrate

## Context

PR #75 originally proposed GLM 5.2 as a first-class `glm` family backed by
Z.ai through a raw HTTP/external API dispatch path. Follow-up review discussion
identified a lower-friction supported-tool route: run the real Claude Code CLI
with Z.ai's Anthropic-compatible endpoint while still recording the dispatch as
`family: glm` and provider-equivalence class `zai`.

## Goal

Update the proposal and review-board prompts so the LLM review board evaluates
the Claude Code/Z.ai substrate design rather than the earlier raw HTTP API
transport.

## Decision

Reframed the proposal around:

- `family: glm`
- provider-equivalence class `zai`
- `expected_cli: claude`
- `execution_cli: claude`
- `dispatch_method: external-cli`
- `glm_transport: claude-code-zai`
- inline-scoped `ANTHROPIC_BASE_URL=https://api.z.ai/api/anthropic`
- inline-scoped `ANTHROPIC_AUTH_TOKEN` derived from `ZAI_API_KEY`
- reviewed model mapping `glm-5.2[1m]`

The proposal now treats Claude Code as an execution substrate only. It preserves
the requirement that GLM must not be counted as Claude/Anthropic evidence and
that `family: zai` remains invalid.

## Key Decisions

- Keep GLM on the existing binary-anchored `external-cli` verifier path for v1.
- Require a narrow `glm via claude` exception with an explicit
  `glm_transport: claude-code-zai` marker.
- Avoid global Claude Code configuration writes and require child-process-only
  Z.ai environment variables.
- Use `expected_model: auto` unless a live probe proves a literal GLM model id
  is stable through Claude Code headless mode.
- Treat raw HTTP/provider response hashing as a possible later adapter, not the
  proposal's primary implementation route.

## Rationale

Claude Code is a documented Z.ai Coding Plan integration and fits the
framework's existing external CLI receipt machinery better than a new raw API
dispatch method. The design keeps real executable provenance, prompt/raw/stderr
hashes, artifact hashing, and verdict-shape checks while preventing provider
cardinality laundering by recording GLM as `glm -> zai`.

## Alternatives Considered

- Raw HTTP/external API dispatch: more direct API evidence, but it introduces a
  new dispatch method and self-attested transport branch.
- A custom `zai` shim CLI: stronger name separation, but it may bypass Z.ai's
  documented Coding Plan tool path and adds repo-owned transport code.
- OpenCode/Droid/Crush as substrates: plausible follow-ups, but their headless
  verdict-output and BYOK behavior need separate local probes.

## Consequences

- Future implementation work should focus on provider equivalence, dispatch,
  verifier, template, token, and fixture changes for the narrow Claude Code/Z.ai
  tuple.
- Review-board prompts now ask reviewers to stress Claude Code environment
  bleed, model identity ambiguity, `family: glm` versus provider class `zai`,
  and the risk of over-broad substrate exceptions.
- GLM remains opt-in and should not be used for strict-P3-critical evidence
  until local receipts establish reliability and redaction behavior.

## Impacts

- No runtime framework behavior changed in this proposal-only PR.
- Proposal scope moved away from `external-api` and `zai-api` fields.
- Review intent remains non-strict-P3 proposal review evidence with Claude and
  Gemini seats pending.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending --intent review-board/glm-5-2-native-model-option-dispatch-intent.yaml --result review-board/glm-5-2-native-model-option-dispatch-result.yaml`
- `bash scripts/verify-all.sh`
