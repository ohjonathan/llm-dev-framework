Perform adversarial static review of the S5 Claude Code Router exploration.

Read:

- `review-board/model-routing-claude-code-router-exploration-review-brief.md`
- `review-board/model-routing-claude-code-router-exploration-dispatch-intent.yaml`
- `scripts/_lib/route_trust.py`
- `scripts/verify-family-dispatch.sh`
- `examples/model-routing-claude-code-router-fixture.py`
- `docs/model-routing-and-tooling-abstraction-proposal.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`

Attack forged `family: claude-code-router`, `expected_provider: claude`, or
`expected_provider: claude-code-router` claims; non-GLM model leakage through
top-level model fields, `model_candidate_list`, or `provider_config_redacted`;
Anthropic-compatible endpoint masquerading; `serving_provider` drift away from
Z.ai; `router_substrate` omission; trust-tier inflation; endpoint/config leaks;
and any strict-P3/cardinality promotion.

Your entire final response must be the complete review artifact. Start with
the YAML frontmatter below as the first byte of the response. Do not include a
preface, summary, file link, code fence, or any text after the artifact.

The artifact must begin exactly with:

```yaml
---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-claude-code-router-exploration
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# S5 Claude Code Router Exploration D.2 Gemini Adversarial`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- `## Findings`
- `## Attack Notes`
- `## Residual Risks`

Keep the artifact under 180 lines. If you approve with caveats, use `Approve`
as the bare verdict and put warnings in Findings or Residual Risks.

Remember: print the complete artifact to stdout. Do not narrate actions and do
not write the artifact file yourself; the dispatch wrapper captures stdout.
