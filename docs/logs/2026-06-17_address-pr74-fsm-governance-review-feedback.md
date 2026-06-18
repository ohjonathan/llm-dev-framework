---
id: log_20260617_address-pr74-fsm-governance-review-feedback
type: log
status: active
event_type: decision
source: codex
branch: codex/policy-sovereign-fsm-proposal
created: 2026-06-17
concepts:
  - fsm
  - policy-sovereignty
  - pr-review-feedback
---

# address-pr74-fsm-governance-review-feedback

## Context
PR #74 received top-level review feedback on the
`policy-sovereign-fsm-governance-proposal`. The comment accepted the core
design and identified hardening gaps around override spoofing, verifier-script
classification, dependency-file protection, playbook doctrine boundaries,
static replay fixtures, policy ownership, and Stage 1 advisory report output.

## Decision
Folded the actionable feedback into
`docs/proposals/policy-sovereign-fsm-governance-proposal.md`.

The proposal now:

- requires authenticated maintainer proof for `human_override` blocks, with
  signed commits as the minimum local mechanism;
- classifies changes to verifier scripts, verifier registration, exit-code
  semantics, and verification workflows as T4;
- classifies dependency and execution-environment configuration changes as T3;
- treats behavioral or logical `playbook.md` changes as T3 minimum, with T0
  available only for authenticated mechanical typo/formatting downgrades;
- specifies static YAML replay cases that run as fast local tests;
- records `llm-dev-framework` as the canonical host for policy files and
  workflow definitions, with `fsm` reading caller-supplied policy data;
- specifies `.llm-dev/fsm/advisory.md` as the Stage 1 advisory report path;
- extends the future `verify-fsm-run.sh` candidate to check override
  authentication and advisory report shape.

## Rationale
The feedback closes real downgrade and spoofing risks. Raw YAML authority is
forgeable, verifier edits can weaken every lower tier, and dependency files
control the execution environment. These surfaces deserve explicit minimum
tier rules before the proposal is reviewed as an implementation direction.

## Consequences
The PR remains documentation-only, but the proposal now carries stronger
initial policy floors and clearer Stage 1 implementation constraints.

Verification to run after this log:

- `ontos map`
- `git diff --check`
- staged diff checks before commit
