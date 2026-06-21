# Claude Verifier R3: PR #85 Optional Follow-Up

You are the non-author verifier for the PR #85 round-2 optional follow-up. The
implementation author/meta-orchestrator family is Codex, so this Claude verifier
is non-author.

This R3 pass is intentionally narrow. Verify only the changes after the R2 board:

- `scripts/verify-family-dispatch.sh` now rejects non-terminal OpenCode rows
  carrying `opencode_dispatch_failure_class` before the `--allow-pending` early
  return.
- `examples/model-routing-opencode-fixture.py` covers a non-terminal OpenCode
  row with a stray failure class.
- `review-board/model-routing-opencode-advisory-substrate-dispatch-intent.yaml`
  declares `merge_authority: recommendation_only`.
- The proposal/tracker guidance explains that advisory, non-cardinality
  substrate allowlist widening may use available provider-limited board strength
  only when it declares `strict_p3_certified: false` and
  `merge_authority: recommendation_only`.

Perform bounded static verification. You may run small targeted commands if
useful, but do not run long validation suites.

Use the filesystem to write a concise final artifact to:
`review-board/model-routing-opencode-advisory-substrate-D.5-claude-verifier-r3.md`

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

- `# Model Routing OpenCode Advisory Substrate D.5 Claude Verifier R3`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- `## Verification Notes`
- `## Residual Risks`

Keep the artifact under 120 lines. Confirm whether the optional round-2 items
are addressed without changing OpenCode's advisory, non-cardinality posture.
