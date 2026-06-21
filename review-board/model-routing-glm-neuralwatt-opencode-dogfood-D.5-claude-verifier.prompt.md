Verify and consolidate the S4 GLM + Neuralwatt + OpenCode advisory dogfood review.

Read:

- `review-board/model-routing-glm-neuralwatt-opencode-dogfood-review-brief.md`
- `review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml`
- `review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-claude-peer.md`
- `review-board/model-routing-glm-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md`

Confirm whether the implementation enforces GLM lineage, slash-laundering
rejection, Neuralwatt metadata, OpenCode tooling boundaries, redaction, failure
classes, live-probe skip behavior, and recommendation-only governance with
`strict_p3_certified: false`.

Hard execution limit for this seat: do not use shell commands, validation
commands, fixtures, or probes. Use only static inspection of the review brief,
dispatch intent, and committed D.2 artifacts. If a source file is not available
inside that packet, record residual risk instead of claiming you verified the
source directly.

Keep the artifact concise. Do not include a validation-rerun section. Do not
write the plain body strings `direct-run` or `orchestrator-preflight`; if you
need to name those labels, put them inside inline code spans. Prefer the phrase
"no higher-cap evidence is claimed."

Your entire final response must be the complete verifier artifact. If you write
the artifact file directly, it must satisfy the same shape. The artifact must
begin with this YAML frontmatter:

```yaml
---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-glm-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# S4 GLM Neuralwatt OpenCode Dogfood D.5 Claude Verifier`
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
