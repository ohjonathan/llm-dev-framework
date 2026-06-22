---
id: log_20260621_emit-s6a-route-attestation-evidence-from-wrapper
type: log
status: active
event_type: fix-s6a-opencode-stderr-redaction
source: cli
branch: codex/model-routing-strict-p3-attestation
created: 2026-06-21
---

# Fix S6a OpenCode stderr redaction

## Summary

Fixed the PR #101 live GLM/Neuralwatt/OpenCode blocker where raw
OpenCode stderr could contain high-entropy provider/tool tokens and
fail route-redaction verification after S6a sidecar validation.

## Changes Made

- Added a shared route stream sanitizer that redacts known secret
  shapes and high-entropy tokens, then self-checks with the existing
  secret scanner before persisted use.
- Updated `dispatch-family-review.sh` so OpenCode route results and
  appended receipts bind `stderr_path`/hash to sanitized stderr
  artifacts and remove the raw child stderr file before persistence.
- Sanitized persisted OpenCode `fallback_attempts[].stderr_tail_200`
  while preserving provider status markers.
- Added OpenCode wrapper fixture coverage for successful verdict output
  with secret-like stderr and S6a wrapper append-receipt coverage for
  sanitized stderr paths.
- Clarified schema/template/spec wording that route-aware wrappers may
  persist sanitized stderr evidence instead of raw secret-like stderr.

## Testing

- `python3 -m py_compile scripts/_lib/route_redaction.py examples/model-routing-opencode-fixture.py examples/model-routing-strict-p3-attestation-fixture.py examples/model-routing-neuralwatt-opencode-live-probe.py`
- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh scripts/verify-lifecycle.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-strict-p3-attestation-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py` (skipped: missing `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY`)
- `bash scripts/verify-all.sh`
