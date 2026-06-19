# Targeted Adversarial Substitute Review: Gemini CLI Consumer Cutoff Phase A

Review the current working tree implementation for deliverable
`gemini-cli-consumer-cutoff-impact-response-phase-a`.

This is a narrow cross-family substitute for the blocked Gemini-family
adversarial review
`gemini-cli-consumer-cutoff-impact-response-phase-a-gemini-adversarial-review-r1`.
AGY was attempted first and produced provider-limited artifact-shape/timeout
captures. Gemini CLI direct was then attempted with documented legacy override
provenance and failed with the post-cutoff ineligible-tier authentication error.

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
- docs preserving valid legacy/enterprise/paid/API-key Gemini CLI access;
- the stderr-only advisory warning behavior, so `cli-probe.sh --output <file>`
  does not write transient warnings into generated token stanzas.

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

Write the full verdict-shaped Markdown artifact to:
`review-board/gemini-cli-consumer-cutoff-impact-response-phase-a-claude-substitute-adversarial-review-r1.md`.

The artifact must have YAML frontmatter with `phase`, `role`, `family`,
`deliverable_id`, and `status`, then an H1, then a `## Verdict` section whose
first non-blank line is exactly one of: `Approve`, `Request changes`, `Reject`,
or `Concur`.
