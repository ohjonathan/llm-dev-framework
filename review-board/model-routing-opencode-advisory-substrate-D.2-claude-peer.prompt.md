# Claude Peer Review: PR #85 S3 OpenCode Advisory Substrate

You are the non-author peer reviewer for the S3 OpenCode advisory substrate
follow-up. The implementation author/meta-orchestrator family is Codex, so this
Claude seat is non-author and cross-provider.

Perform a bounded static review. Read
`review-board/model-routing-opencode-advisory-substrate-review-brief.md` and
inspect only the listed files if needed. Do not run long validation suites.

Use the filesystem to write a concise final artifact to:
`review-board/model-routing-opencode-advisory-substrate-D.2-claude-peer.md`

The artifact must begin exactly with:

```yaml
---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# Model Routing OpenCode Advisory Substrate D.2 Claude Peer`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- `## Findings`
- `## Residual Risks`

Keep the artifact under 140 lines. If you approve with caveats, use `Approve`
as the bare verdict and put warnings in Findings or Residual Risks.

Challenge these points explicitly:

- OpenCode remains tooling, not a review family or cardinality provider.
- GLM lineage is enforced for all intent/result model surfaces.
- `opencode_model_ref` validation is exact enough to prevent argv/config drift.
- Endpoint hashing cannot leak raw base URLs, userinfo, paths, or query data.
- Redaction no longer broadly suppresses `recovery_caveat` free text.
- Failure class state is closed-enum and state-machine safe.
- Result-only and intent-only OpenCode forgeries fail closed.
- Fixtures cover the review findings without weakening existing S1/S2 gates.
