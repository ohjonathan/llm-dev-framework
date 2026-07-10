You are the GLM D.5 verifier for `issue-198-agy-health-classification` through the attested Neuralwatt/OpenCode route.

Output only one verdict-shaped Markdown artifact to stdout. Do not write or edit any file. Do not wrap it in a code fence. Do not add commentary before or after the artifact. Cite short SHAs only. Do not include an `id` frontmatter field. Do not include full SHA-256 values, capture IDs, route-attestation file paths, or long opaque identifiers.
For route-redaction compatibility, avoid long raw identifiers, slash-heavy paths,
URLs, and `key=value` strings in the artifact body. Refer to files by short
basename or prose labels where possible. Keep individual diagnostic tokens under
32 characters; for example, say "dispatch fatal class is listener blocked" rather
than emitting the exact long field/value string.

Artifact path for redispatch preflight only, do not echo this path in the artifact body: `review-board/issue-198-agy-health-classification/D.5-glm-verifier.md`.

Required frontmatter:
---
deliverable_id: issue-198-agy-health-classification
phase: D.5
role: verifier
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.5 GLM Verifier

Verify PR #200 issue #198 through D.5 only. Do not update or approve D.6.

Inputs:
- Canonical verdict: `docs/reviews/issue-198-agy-health-classification-D.3-canonical-verdict.md`
- Fix summary: `docs/reviews/issue-198-agy-health-classification-D.4-fix-summary.md`
- Manifest: `manifests/issue-198-agy-health-classification.yaml`
- Script changes: `scripts/_lib/agy-health.sh`, `scripts/cli-probe.sh`, `scripts/dispatch-family-review.sh`
- Fixture: `examples/v1_10_0-agy-substrate-fixture.py`

Run:
- `git status --short --branch`
- `bash -n scripts/cli-probe.sh scripts/dispatch-family-review.sh scripts/_lib/agy-health.sh`
- `python3 examples/v1_10_0-agy-substrate-fixture.py`
- `bash scripts/verify-schema.sh --manifest manifests/issue-198-agy-health-classification.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-198-agy-health-classification.yaml --base main`
- `bash scripts/verify-falsification-loop.sh --manifest manifests/issue-198-agy-health-classification.yaml --stage post_board`

Verify:
- The helper catches no-auth-subcommand, listener denial, filesystem denial, auth-shaped failure, and flag drift.
- Probe and dispatch share classification behavior.
- AGY dispatch uses wrapper-owned `--log-file` when supported.
- No `gemini -p`, direct Gemini CLI, or `execution_cli_fallback.allowed=true` path remains.
- Advisory falsification remains mandatory before D.6.

Use sections:
## Checks Run
## Blocker Closure
## Regression Risk
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`, `Reject`, or `Concur`.
