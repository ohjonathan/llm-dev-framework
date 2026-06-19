# Targeted Adversarial Review: Gemini CLI Consumer Cutoff Phase A

Review the current working tree implementation for deliverable
`gemini-cli-consumer-cutoff-impact-response-phase-a`.

Act adversarially. Try to find ways this docs-and-diagnostics slice could
mislead adopters, silently change dispatch behavior, conflate manifest and
dispatch-intent shapes, or overstate Gemini CLI removal.

Focus on:

- `scripts/cli-probe.sh --intent` structured YAML scanning and error behavior;
- `LLM_DEV_PROBE_DATE` parsing and cutoff inclusivity (`2026-06-18`);
- warning triggers for host state, `LLM_DEV_AGY_DISABLE`, `expected_cli: gemini`, and Gemini fallback policy;
- `scripts/llm-dev doctor --intent` surfacing;
- fixture coverage in `examples/post-cutoff-legacy-gemini-warning-fixture.py`;
- docs and tokens preserving `family: gemini` / `execution_cli: agy` and one google/gemini provider slot;
- docs preserving valid legacy/enterprise/paid/API-key Gemini CLI access.

Do not require runtime refusal of Gemini CLI. The accepted Phase A decision is
advisory diagnostics plus current guidance, not dispatch behavior changes.

Useful validation already run by the orchestrator:

- `bash scripts/cli-probe.sh`
- `LLM_DEV_PROBE_DATE=2026-06-17 bash scripts/cli-probe.sh --intent examples/post-cutoff-legacy-gemini-warning-fixtures/clean-intent.yaml`
- `LLM_DEV_PROBE_DATE=2026-06-18 bash scripts/cli-probe.sh --intent examples/post-cutoff-legacy-gemini-warning-fixtures/legacy-expected-cli-intent.yaml`
- `python3 examples/post-cutoff-legacy-gemini-warning-fixture.py`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/llm-dev verify-live-docs`
- `bash scripts/verify-version-bump.sh --allow-untagged-newest`
- `bash scripts/verify-all.sh`
- `git diff --check`

Do not run shell commands, spawn background tasks, or launch another validation
suite. Perform this review from the prompt context and the repository files
already available to you, then return the artifact directly.

Return a full verdict-shaped Markdown artifact with YAML frontmatter, an H1,
and a `## Verdict` section whose first non-blank line is exactly one of:
`Approve`, `Request changes`, `Reject`, or `Concur`.

Important capture requirement: stream the full artifact body to stdout in this
response. Do not write the artifact only to an external file or workspace note.
The first bytes of stdout must be the YAML frontmatter delimiter `---`, followed
by the complete Markdown review artifact.
