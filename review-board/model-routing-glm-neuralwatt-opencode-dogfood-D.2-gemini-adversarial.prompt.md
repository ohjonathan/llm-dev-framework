Perform adversarial static review of the S4 GLM + Neuralwatt + OpenCode dogfood route.

Read:

- `review-board/model-routing-glm-neuralwatt-opencode-dogfood-review-brief.md`
- `review-board/model-routing-glm-neuralwatt-opencode-dogfood-dispatch-intent.yaml`

Hard execution limit for this seat: do not activate Ontos, do not run
`verify-all.sh`, do not run shell commands, do not list directories, do not
announce a multi-step plan, and do not write files. Use the review brief and
this prompt as the static review packet. If you cannot inspect a file within
this packet, state the residual risk instead of starting tool-driven
exploration.

Your entire final response must be the complete review artifact. Start with
the YAML frontmatter below as the first byte of the response. Do not include a
preface, summary, file link, code fence, or any text after the artifact.

The artifact must begin exactly with:

```yaml
---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-glm-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# S4 GLM Neuralwatt OpenCode Dogfood D.2 Gemini Adversarial`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- `## Findings`
- `## Attack Notes`
- `## Residual Risks`

Keep the artifact under 180 lines. If you approve with caveats, use `Approve`
as the bare verdict and put warnings in Findings or Residual Risks.

Attack forged `family: opencode`, `family: neuralwatt`, or
`expected_provider: neuralwatt` claims; non-GLM model leakage; slash laundering
and inverse slash laundering in `opencode_model_ref`; Neuralwatt env metadata
gaps; provider-prefix mismatch; serving-provider cardinality inflation;
trust-tier inflation; raw endpoint/secret/config leaks; invalid OpenCode
failure states; live-probe skip/failure behavior; and any strict-P3/cardinality
promotion.

Remember: print the complete artifact to stdout. Do not narrate actions and do
not write the artifact file yourself; the dispatch wrapper captures stdout.
