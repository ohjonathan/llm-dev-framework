# Consolidator Prompt - Model Routing And Tooling Abstraction Proposal

You are the Claude meta-consolidator for
`model-routing-and-tooling-abstraction`, phase `B.3`.

Inputs to consolidate:

- `review-board/model-routing-and-tooling-abstraction-B.1-claude-peer.md`
- `review-board/model-routing-and-tooling-abstraction-B.1-claude-alignment.md`
- `review-board/model-routing-and-tooling-abstraction-B.1-gemini-adversarial.md`

Proposal under review:

```text
docs/model-routing-and-tooling-abstraction-proposal.md
```

Consolidation rules:

- Do not claim strict-P3 certification. This is a proposal-only board.
- Preserve supported blockers and should-fix findings, including statically
  provable design-internal trust/cardinality blockers.
- Downgrade findings that require execution, provider probes, or live endpoint
  behavior when the source evidence is static-inspection only.
- Treat PR #75 as superseded research, not as the active proposal.
- Emit one canonical review verdict for the proposal.

Output exactly to:

```text
review-board/model-routing-and-tooling-abstraction-B.3-verdict.md
```

Use this shape:

```markdown
---
id: model-routing-and-tooling-abstraction-B.3-verdict
deliverable_id: model-routing-and-tooling-abstraction
phase: B.3
role: meta-consolidator
family: claude
evidence_labels_used: []
status: completed
strict_p3_certified: false
---

# Review Verdict - model-routing-and-tooling-abstraction / B.3 / claude

## 1. Inputs reviewed

## 2. Consolidated findings

### Blocking
| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|

### Should-fix
| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|

### Minor
| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|

## 3. Decision summary

## Verdict
Approve

Explain the verdict here. The first non-blank line under `## Verdict` must be
exactly one of `Approve`, `Request changes`, `Reject`, or `Concur`.

## 5. Notes
```
