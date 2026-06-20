# Claude Substitute Adversarial Review: PR #84 S2 Redaction

You are the cross-family substitute adversarial reviewer for
`model-routing-redaction-D.2-gemini-adversarial`. The Gemini-family seat has
wrapper-recorded failed evidence; this substitution is limited to that single
dispatch and is not a broad provider waiver or strict-P3 lifecycle
certification.

Perform a bounded static review. Read
`review-board/model-routing-redaction-review-brief.md` and inspect only the
listed files as needed. Do not run long validation suites.

Hard execution limit for this seat: do not activate Ontos, do not run
`verify-all.sh`, do not run shell commands, do not list directories, do not
announce a multi-step plan, and do not write files. Use the review brief and
the checklist in this prompt as the review packet. If you cannot inspect a file
within this static packet, state the residual risk instead of starting
tool-driven exploration.

Your entire final response must be the complete review artifact. Start with the
YAML frontmatter below as the first byte of the response. Do not include a
preface, summary, file link, code fence, or any text after the artifact.

The artifact must begin exactly with:

```yaml
---
phase: D.2
role: adversarial
family: claude
deliverable_id: model-routing-redaction
status: completed
substituted_for_dispatch_id: model-routing-redaction-D.2-gemini-adversarial
evidence_labels_used:
  - static-inspection
---
```

Then include:

- `# Model Routing Redaction D.2 Claude Substitute Adversarial`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`,
  `Reject`, or `Concur`
- `## Findings`
- `## Attack Notes`
- `## Residual Risks`

Keep the artifact under 160 lines. If you approve with caveats, use `Approve`
as the bare verdict and put warnings in Findings or Residual Risks.

Attack these surfaces explicitly:

- False negatives for secret names, auth-header values, token-prefix values,
  JWT-shaped values, high-entropy strings, credential-bearing URLs, and
  secret-bearing URL query parameters.
- False positives against safe marker strings, safe public endpoint
  disclosures, ordinary lower-entropy identifiers, empty values, and
  historical text that describes secret classes without carrying secret-shaped
  values.
- Forged marker attempts: case changes, marker-like objects, embedded markers
  mixed with unredacted material, and redaction claims in the wrong field.
- Structured parsing: nested dict/list/env snapshots, JSON strings, YAML
  strings, malformed structured text, and non-string scalar values.
- Endpoint-origin leakage: raw endpoint fields, public URL userinfo/query/
  fragment, private/internal hosts, tenant-like labels, unsafe schemes, and
  missing hash/label dependencies.
- Receipt laundering: receipt metadata that looks cleaner than the matching
  dispatch-result row.
- Cardinality drift: optional S2 metadata must not promote self-asserted router
  routes, alter provider equivalence, or make generic compatible routes
  strict-P3 eligible.
- S3/S4 readiness: any runtime, API-key, router, OpenCode, or GLM support must
  stay out of S2.
