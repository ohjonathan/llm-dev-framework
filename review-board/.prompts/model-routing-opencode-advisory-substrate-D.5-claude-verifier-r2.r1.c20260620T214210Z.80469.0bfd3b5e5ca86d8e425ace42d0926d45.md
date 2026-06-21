# Claude Verifier R2: PR #85 S3 OpenCode Advisory Substrate

You are the non-author verifier/consolidator for the committed S3 OpenCode
advisory substrate follow-up. The implementation author/meta-orchestrator
family is Codex, so this Claude verifier is non-author.

This is a corrective R2 pass after commit `4a695be` so the review evidence
checks the committed diff, not an uncommitted worktree. Read
`review-board/model-routing-opencode-advisory-substrate-review-brief.md`, the
D.2 artifacts, and the first D.5 artifact if helpful.

Perform bounded static verification. You may run small targeted checks, but do
not run long validation suites.

Use the filesystem to write a concise final artifact to:
`review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r2.md`

The artifact must begin exactly with:

```yaml
---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# Model Routing OpenCode Advisory Substrate D.5 Claude Verifier R2`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- `## Corrections`
- `## Verification Notes`
- `## Residual Risks`

Keep the artifact under 140 lines.

Verify these exact points:

- `scripts/_lib/route_redaction.py` does **not** suppress high-entropy scanning
  for `recovery_caveat`; only generated capture/supersession ID fields are in
  `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS`.
- Wrapper `recovery_caveat` text uses the stable `<expected-artifact>`
  placeholder rather than absolute paths or generated scratch IDs.
- OpenCode provider tokens are now lowercase metadata tokens in result
  verification.
- Failed OpenCode advisory rows now require exact `artifact_sha256:
  sha256:missing`.
- The final code still enforces GLM lineage, exact `provider/model`
  `opencode_model_ref`, endpoint hashing without raw URL leakage, closed failure
  classes, and OpenCode-as-tooling boundaries.
