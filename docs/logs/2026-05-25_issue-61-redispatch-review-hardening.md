---
id: log_20260525_issue-61-redispatch-review-hardening
type: log
status: active
event_type: fix
source: codex
branch: codex/issue-61-redispatch-evidence-repair
created: 2026-05-25
---

# issue-61-redispatch-review-hardening

## Summary

Addressed post-PR review feedback on Issue #61 redispatch evidence repair.
The follow-up closes the two peer blockers and hardens the adversarial
capture-supersession and repair-tool audit surfaces.

## Root Cause

The first #61 implementation protected accidental redispatch overwrites,
but review identified new operator-driven gaps: capture-level
supersession in dispatch-result files lacked receipt-level integrity
checks, `repair-redispatch` could skip unreadable declared stderr, and
repair writes updated the receipt inventory before the corresponding
dispatch result.

## Fix Applied

`verify-family-dispatch.sh` now validates capture supersession targets,
back-links, required supersession fields, and cycles. `scripts/llm-dev
repair-redispatch` now requires `--issue-ref`, requires a substantive
reason, uses the receipt-inventory lock, refuses superseded-only result
matches, hard-fails unreadable declared stderr, writes dispatch results
before receipt inventory, and records repair audit metadata on receipts
and frozen result rows. The lifecycle receipt schema now requires
`stderr_sha256` when `stderr_path` is present and accepts repair audit
fields. Docs were updated to clarify capture-id versus run-id
supersession.

## Key Decisions

- Keep capture supersession in dispatch-result files keyed by
  `capture_id`; keep receipt supersession keyed by `run_id`.
- Treat repair metadata as additive audit evidence instead of a schema
  version bump.
- Refuse irrecoverable or ambiguous repairs rather than inventing hashes
  or choosing superseded result rows.

## Alternatives Considered

- Reusing receipt supersession logic directly for dispatch results was
  rejected because result rows supersede by capture identity, not receipt
  run identity.
- Allowing missing stderr to remain a warning was rejected because a
  declared stderr path is evidence and must be hash-verifiable.

## Impacts

Pre-fix/shared-path adopters must pass `--issue-ref` and a meaningful
reason when using `repair-redispatch`. Malformed capture supersession
claims now fail family-dispatch verification instead of hiding rows.

## Testing

- `python3 examples/redispatch-evidence-repair-fixture.py`
- `python3 examples/v1_10_0-agy-substrate-fixture.py`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/verify-schema.sh`
- `scripts/llm-dev verify-live-docs`
- `git diff --check`
- `bash scripts/verify-all.sh`
- `ontos activate`
