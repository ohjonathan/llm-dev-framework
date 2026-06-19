# Alignment Review Prompt — GLM 5.2 Native Model Option Proposal

You are the Claude alignment reviewer for `glm-5-2-native-model-option`, phase
`B.1`. Your lens is compliance with approved framework precedents and existing
contracts.

Proposal under review:

```text
docs/glm-5-2-native-model-option-proposal.md
```

Reference documents and surfaces:

- `docs/v1.10.0-antigravity-cli-migration-proposal.md`
- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/specs/v1.9.2-model-family-restrictions-spec.md`
- `docs/runtime-overlay-architecture.md`
- `framework.md`
- `README.md`
- `tokens.md`
- `templates/02-phase-dispatch-handoff.md`
- `manifest/deliverable-manifest.schema.yaml`
- `scripts/_lib/provider_equivalence.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`

Alignment questions:

- Does `family: glm` with provider equivalence `zai` fit existing
  provider-family doctrine?
- Does `family: glm` through `execution_cli: claude` and
  `glm_transport: claude-code-zai` follow the AGY/GPT substrate precedent
  without creating a fake provider family?
- Is keeping GLM on `dispatch_method: external-cli` consistent with current
  dispatch/result verification architecture?
- Does the model restriction proposal preserve v1.9.2 fail-closed semantics?
- Does the proposal avoid unsupported edits to defaults, strict-P3 claims, or
  existing provider behavior?
- Are all deviations from prior docs explicit and authorized as proposal
  choices?

Output exactly to:

```text
review-board/glm-5-2-native-model-option-B.1-claude-alignment.md
```

Use this shape:

```markdown
---
id: glm-5-2-native-model-option-B.1-claude-alignment
deliverable_id: glm-5-2-native-model-option
phase: B.1
role: alignment
family: claude
evidence_labels_used: []
reference_documents_consulted: []
status: completed
---

# Alignment Review — glm-5-2-native-model-option / B.1 / claude

## 1. Architecture compliance

## 2. Diagram-architecture cross-reference

## 3. Roadmap alignment

## 4. Constraint verification
| Constraint | Source (doc:lines) | Verified? | Evidence |
|------------|--------------------|-----------|----------|

## 5. Backward compatibility

## 6. Consistency check

## 7. Deviation report
| Divergence | Authority cited? | Authority source | Severity |
|------------|------------------|------------------|----------|

## 8. Issues found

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

Explain the verdict here. The first non-blank line under `## Verdict` must
be exactly one of `Approve`, `Request changes`, `Reject`, or `Concur`.

## 10. Notes
```

If you request changes, replace the verdict token with `Request changes` and
make findings specific enough for the proposal author to patch.
