# Claude Adversarial Review: PR #80 S1 Contract Gates

You are the adversarial cross-provider reviewer for the S1 model-routing
contract-gate implementation. The implementation author/meta-orchestrator family
is Codex, so this Claude seat is non-author and cross-provider.

Perform a bounded static review. Read
`review-board/model-routing-contract-gates-review-brief.md` and inspect only the
listed files if needed. Do not run long validation suites.

Use the filesystem to write a concise final artifact to:
`review-board/model-routing-contract-gates-D.2-claude-adversarial.md`

The artifact must begin exactly with:

```yaml
---
phase: D.2
role: adversarial
family: claude
deliverable_id: model-routing-contract-gates
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# Model Routing Contract Gates D.2 Claude Adversarial`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- `## Findings`
- `## Residual Risks`

Keep the artifact under 120 lines. If you approve with caveats, use `Approve`
as the bare verdict and put warnings in Findings or Residual Risks.

Attack these failure modes explicitly:

- A forged `evidence_trust_tier: first-party-native` on router, third-party, or
  mismatched-wire evidence.
- `serving_provider`, `execution_cli`, or `wire_protocol` accidentally counting
  as provider diversity or model-restriction keying.
- Missing new fields being silently upgraded, downgraded, or restamped.
- `attested-third-party`, `self-asserted-router`, or `legacy-unattested`
  satisfying strict-P3.
- GLM aliases splitting cardinality or mapping GLM to `zai`.
- Accidental OpenCode, GLM runtime, router runtime, endpoint config, API key, or
  new provider support outside S1.
