---
id: log_20260708_issue-191-attested-route-deliverable-id-redaction
type: log
status: active
event_type: fix
source: cli
branch: codex/issue-191-deliverable-id-redaction
created: 2026-07-08
---

# issue-191-attested-route-deliverable-id-redaction-lifecycle

## Summary

Ran the issue #191 lifecycle through D.5 and implemented manifest-bound deliverable-id redaction allowances for attested-route evidence. The fix lets the active manifest's exact long identifier pass high-entropy scanning while preserving detection for unknown identifiers, adjacent secrets, secret-shaped fields, URLs, transcripts, stderr, and committed sidecars.

## Goal

Address GitHub issue #191 with the full llm-dev-framework lifecycle through D.5, including specification, review/consolidation, implementation, post-code review, D.4 disposition, and D.5 verification artifacts.

## Root Cause

The attested-route redaction scanner treated long deliverable identifiers such as `company-os-phase4-s1-gate-clock-integrity` as high-entropy secret candidates. Those identifiers are valid lifecycle evidence keys when they match the active manifest identity, but the previous scanner had no manifest-aware exact-token allowance.

## Fix Applied

Added a narrow `allowed_high_entropy_tokens` path through `scripts/_lib/route_redaction.py`, `scripts/dispatch-family-review.sh`, `scripts/verify-lifecycle.sh`, and `scripts/verify-family-dispatch.sh`. The allowance is derived from the active readable manifest and applies only at exact candidate-token comparison time. It does not suppress arbitrary slugs, does not add global record-field exemptions for `id` or `deliverable_id`, and does not skip the existing secret-shape scanners.

After PR #194 GLM feedback, the helper was centralized as `allowed_high_entropy_tokens_from_manifest` and the producer-side OpenCode promotion gate was patched so real dispatch artifacts no longer fail before verifier replay. The helper also requires a schema-shaped deliverable slug with a component separator, keeping opaque long manifest ids out of the high-entropy allowance.

Added executable regression coverage in `examples/model-routing-redaction-fixture.py` and a strict-P3 issue fixture under `examples/lifecycle-receipt-fixtures/` that verifies a long deliverable id across attested route artifacts, prompts, raw logs, stderr sidecars, dispatch results, and lifecycle receipts.

## Key Decisions

- Keep the allowance manifest-bound and exact-token only.
- Fail closed when `verify-family-dispatch.sh` is run without a readable manifest.
- Preserve real-secret detection for adjacent secret values and unknown high-entropy identifiers.
- Keep producer-side OpenCode promotion and verifier-side replay aligned on the same manifest-derived identity allowance.
- Record Claude Sonnet and Gemini D.5 verifier seats as tool gaps because their CLIs did not produce usable verifier verdicts in this environment.

## Alternatives Considered

- Raising the global entropy threshold was rejected because it would weaken unrelated secret detection.
- Suppressing all hyphenated lifecycle-looking slugs was rejected because it would allow unknown opaque identifiers to bypass scanning.
- Adding `id` or `deliverable_id` to global field suppression was rejected because it would blind structured record scans.

## Testing

- `python3 -m py_compile scripts/_lib/route_redaction.py`
- `bash -n scripts/verify-lifecycle.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/dispatch-family-review.sh`
- `python3 examples/model-routing-redaction-fixture.py`
- `scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-intent.yaml --result examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-result.yaml --manifest examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml --adopter-root /Users/jonathanoh/Developer/workspaces/llm-dev-framework`
- GLM-style producer repro: without manifest allowance returned `True`; with `allowed_high_entropy_tokens_from_manifest({'id':'company-os-phase4-s1-gate-clock-integrity'})` returned `False`.
- `bash scripts/verify-all.sh` was exercised and failed only on the pre-existing live-provider probe path `model-routing-neuralwatt-opencode-live-probe.py`.

## Impacts

Attested-route lifecycle receipts can now include the active deliverable identifier without false-positive redaction failure. The scanner remains conservative for every other high-entropy token and continues to catch real secrets in record fields, artifact text, transcripts, stderr, and sidecars.
