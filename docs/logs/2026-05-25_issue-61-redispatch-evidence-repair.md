---
id: log_20260525_issue-61-redispatch-evidence-repair
type: log
status: active
event_type: fix
source: codex
branch: main
created: 2026-05-25
---

# issue-61-redispatch-evidence-repair

## Summary

Implemented Issue #61 redispatch evidence repair across the dispatch
wrapper, family/lifecycle verifiers, adopter repair CLI, fixtures, and
operator docs.

## Root Cause

Pre-fix redispatches reused bare `dispatch_id` for prompt/raw capture
paths. A later execution could overwrite bytes referenced by an older
receipt, and lifecycle verification had no explicit supersession model
to retain older receipts while excluding them from strict-P3 selection.

## Fix Applied

The wrapper now generates a per-execution `capture_id`, writes
prompt/stdout/stderr evidence to capture-specific paths, stores stderr
hashes, preserves same-`dispatch_id` result history, and marks older
captures/receipts superseded when later rounds append receipts. Verifiers
match by explicit `capture_id`/`dispatch_id` before legacy fallback,
validate stderr hashes, reject active duplicate result rows, reject
missing/self/cyclic capture supersession, and reject missing/self/cyclic/
cross-tuple receipt supersession. Added `scripts/llm-dev
repair-redispatch` for pre-fix shared-path histories, with required
issue reference and repair metadata, optional freezing of new capture
bytes, receipt-inventory locking, and no fabrication of old overwritten
evidence.

## Testing

- `python3 examples/redispatch-evidence-repair-fixture.py`
- `python3 examples/v1_10_0-agy-substrate-fixture.py`
- `bash scripts/verify-shellcheck.sh`
- `bash scripts/verify-schema.sh`
- `git diff --check`
- `bash scripts/verify-all.sh`
- `ontos activate`
