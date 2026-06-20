# Gemini Adversarial Review: PR #85 S3 OpenCode Advisory Substrate

You are the non-author adversarial reviewer for the S3 OpenCode advisory
substrate follow-up. The implementation author/meta-orchestrator family is
Codex. This Gemini-family seat is expected to run through the AGY execution
substrate and is review evidence, not runtime support.

Perform a bounded static review. Read
`review-board/model-routing-opencode-advisory-substrate-review-brief.md` and
inspect only the listed files as needed.

Hard execution limit for this seat: do not activate Ontos, do not run
`verify-all.sh`, do not run shell commands, do not list directories, do not
announce a multi-step plan, and do not write files. Use the review brief and
the checklist in this prompt as the review packet. If you cannot inspect a file
within this static packet, state the resulting residual risk instead of starting
a tool-driven exploration.

Your entire final response must be the complete review artifact. Start with the
YAML frontmatter below as the first byte of the response. Do not include a
preface, summary, file link, code fence, or any text after the artifact.

The artifact must begin exactly with:

```yaml
---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# Model Routing OpenCode Advisory Substrate D.2 Gemini Adversarial`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`, `Reject`, or `Concur`
- `## Findings`
- `## Attack Notes`
- `## Residual Risks`

Keep the artifact under 160 lines. If you approve with caveats, use `Approve`
as the bare verdict and put warnings in Findings or Residual Risks.

Attack these surfaces explicitly:

- Non-GLM model leakage through `expected_model`, result model fields,
  candidate lists, fallback/provenance fields, and `opencode_model_ref`.
- Malformed `opencode_model_ref` values that could corrupt argv or inline
  config JSON.
- Forged OpenCode routes where only the intent or only the result claims
  `execution_cli: opencode`.
- Trust-tier inflation, missing endpoint audit, or `first-party-native` claims.
- Provider/cardinality drift from `serving_provider` or `opencode_provider_id`.
- Raw API keys, bearer tokens, endpoint URLs, stderr/raw/artifact leaks, and
  high-entropy caveat text.
- Failed/completed result state-machine bugs around failure classes and missing
  artifacts.
- Schema drift that makes `opencode` a top-level capability family.
