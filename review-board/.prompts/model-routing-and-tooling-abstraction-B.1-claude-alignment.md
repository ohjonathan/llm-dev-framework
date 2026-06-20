# Alignment Review Prompt - Model Routing And Tooling Abstraction Proposal

You are the Claude alignment reviewer for
`model-routing-and-tooling-abstraction`, phase `B.1`. Your lens is compliance
with approved framework precedents and existing contracts.

Proposal under review:

```text
docs/model-routing-and-tooling-abstraction-proposal.md
```

Reference documents and surfaces:

- `framework.md`
- `README.md`
- `templates/02-phase-dispatch-handoff.md`
- `manifest/deliverable-manifest.schema.yaml`
- `scripts/_lib/provider_equivalence.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `docs/v1.10.0-antigravity-cli-migration-proposal.md`
- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/specs/v1.9.2-model-family-restrictions-spec.md`
- `docs/runtime-overlay-architecture.md`

Alignment questions:

- Does the proposal preserve current GPT-via-Codex and Gemini-via-AGY
  substrate precedents?
- Does it avoid treating OpenCode, Claude Code Router, Neuralwatt, or Z.ai as
  model families?
- Does the proposal preserve existing provider-equivalence doctrine by keeping
  strict-P3 cardinality derived from `family`, not `serving_provider`?
- Does it require verifiers to recompute provider-equivalence/cardinality from
  `family` and reject any stored-field mismatch?
- Does `evidence_trust_tier` act as an eligibility gate rather than a diversity
  count?
- Does the backward-compatibility section avoid silently upgrading historical
  receipts into first-party serving evidence?
- Are live provider probes required before advisory/dogfood use, while router
  strict-P3 promotion requires independent attestation?
- Is GLM through Claude Code's Anthropic-compatible endpoint kept out of
  `first-party-native` unless a future attestation mechanism promotes it?
- Does the proposal keep allowlist-widening behind named substrate exceptions
  and fixture matrices?
- Are proposal-only boundaries clear enough that no runtime behavior is implied
  by this PR?

Output exactly to:

```text
review-board/model-routing-and-tooling-abstraction-B.1-claude-alignment.md
```

Use this shape:

```markdown
---
id: model-routing-and-tooling-abstraction-B.1-claude-alignment
deliverable_id: model-routing-and-tooling-abstraction
phase: B.1
role: alignment
family: claude
evidence_labels_used: []
reference_documents_consulted: []
status: completed
---

# Alignment Review - model-routing-and-tooling-abstraction / B.1 / claude

## 1. Architecture compliance

## 2. Precedent compatibility

## 3. Backward compatibility

## 4. Constraint verification
| Constraint | Source | Verified? | Evidence |
|------------|--------|-----------|----------|

## 5. Issues found

### Blocking
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|

### Should-fix
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|

### Minor
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|

## Verdict
Approve

Explain the verdict here. The first non-blank line under `## Verdict` must be
exactly one of `Approve`, `Request changes`, `Reject`, or `Concur`.

## 7. Notes
```

If you request changes, replace the verdict token with `Request changes` and
make findings specific enough for the proposal author to patch.
