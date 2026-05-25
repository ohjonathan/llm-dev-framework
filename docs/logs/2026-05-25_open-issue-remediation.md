---
id: log_20260525_open-issue-remediation
type: log
status: active
event_type: fix
source: cli
branch: codex/open-issue-remediation
created: 2026-05-25
---

# Open issue remediation

## Summary

Implemented the open-issue remediation wave for v1.10.1: strict-P3
zero-attempt fallback hard-fail, AGY stdin prompt delivery, Gemini-direct
legacy override gating, round-2 prompt artifact-path preflight, R-27
CLI version-signature enforcement, operational `scripts/llm-dev` reporting
commands, live-doc stale phrase checks, and Ontos hard-error cleanup.

## Goal

Close the current safety, AGY correctness, adopter-operations, reporting,
and documentation-health gaps while preserving the existing verification
surface and retargeting PR #40 behavior to v1.10.1-compatible code.

## Root Cause

The framework had several accepted transitional paths that were too loose:
provider-limited fallback could be claimed without a legitimate dispatch
attempt, AGY prompt delivery still exposed prompt text through argv, new
Gemini-family intents could silently continue to target legacy Gemini direct,
round-2 redispatch prompts could carry stale artifact references, and older
Ontos frontmatter still depended on paths from a historical repository layout.

## Fix Applied

Key decisions:

- Treat zero-attempt fallback rows as hard failures with
  `zero-attempt-provider-limited-fallback` and recovery class
  `orchestrator-self-grant`.
- Route AGY prompt text through stdin, record `stdin_path` and
  `stdin_sha256`, and keep argv redacted and prompt-free.
- Require `manifest_version: "1.10.1"` Gemini-direct work to carry a
  non-empty `legacy_execution_cli_override_reason`.
- Port PR #40's R-27 version-signature guard onto current v1.10.1 code
  without merging the stale/conflicting PR branch wholesale.
- Add non-destructive adopter operations for wrapper drift, artifact
  rebinding, post-merge reconciliation, review-chain reporting, and live-doc
  stale phrase scanning.
- Move nonexistent historical source references out of Ontos `depends_on`
  and keep only resolvable current repository dependencies there.

Alternatives considered:

- Keeping the historical v1.9.5/v1.9.6 all-fallback pass fixtures green was
  rejected because issue #52 explicitly requires zero-attempt fallback to
  fail in the next patch.
- Merging PR #40 directly was rejected because its branch is conflicting and
  predates the current v1.10.0 AGY migration surface.
- Creating placeholder Ontos documents for missing historical inputs was
  rejected in favor of preserving them as non-activation `inputs`.

Impacts:

- Some previously accepted provider-limited fallback closures now fail until
  they include an actual external-cli, external-api, or AGY attempt.
- Generated Gemini-family intents default to AGY-aware conventions; legacy
  Gemini direct remains available only with an explicit override reason.
- Ontos activation has no hard errors; remaining warnings are pre-existing
  enum/incoming-dependency hygiene warnings.

## Testing

- `bash scripts/verify-all.sh`
- `git diff --check`
- `ontos activate`
- `ontos doctor`
- `bash scripts/llm-dev verify-live-docs`
- `bash scripts/verify-shellcheck.sh`
- `python3 examples/v1_10_0-agy-substrate-fixture.py`
- `python3 examples/r27-version-signature-fixture.py`
- `python3 examples/v1_7_1-gemini-workspace-fixture.py`
- `bash scripts/llm-dev review-chain report examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml`
- `bash scripts/llm-dev post-merge --pr 40 --branch codex/r27-provider-auth-version-signature`
