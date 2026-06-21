Verify and consolidate the S4a Neuralwatt + OpenCode advisory dogfood review.

Read:

- `review-board/model-routing-neuralwatt-opencode-dogfood-review-brief.md`
- `review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-intent.yaml`
- `review-board/model-routing-neuralwatt-opencode-dogfood-D.2-claude-peer.md`
- `review-board/model-routing-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md`

Confirm whether the implementation enforces Qwen lineage, Neuralwatt metadata,
OpenCode tooling boundaries, redaction, failure classes, live-probe skip behavior,
and recommendation-only governance with `strict_p3_certified: false`.

Your entire final response must be the complete verifier artifact. If you write
the artifact file directly, it must satisfy the same shape. The artifact must
begin with this YAML frontmatter:

```yaml
---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# S4a Neuralwatt OpenCode Dogfood D.5 Claude Verifier`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- consolidation/verification sections after the bare verdict

Do not put labels, punctuation, or explanation on the verdict word line. For
example, use:

```markdown
## Verdict

Approve

Recommendation-only evidence...
```

not `Approve as recommendation-only evidence`.
