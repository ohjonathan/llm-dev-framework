---
id: log_20260621_address-pr-95-re-review-feedback
type: log
status: active
event_type: fix
source: codex
branch: codex/neuralwatt-opencode-dogfood
created: 2026-06-21
---

# Address PR 95 re-review feedback

## Summary

Addressed PR #95 re-review feedback on the Neuralwatt/OpenCode Qwen
advisory route. Closed the inverse slash-laundering gap, tightened
model-id redaction suppression for mixed-case glued secrets, and added
verifier checks for nested OpenCode provider config env bindings.

## Root Cause

The Qwen lineage helper checked only the terminal slash segment while
OpenCode dispatch/config used the entire model reference remainder after
the provider prefix. That let refs such as `neuralwatt/glm-4.6/qwen3`
pass as Qwen while carrying a foreign-family segment. The redaction
suppression also evaluated lowered model-id parts, leaving a narrow
mixed-case entropy band. Finally, provider config metadata verified
provider/model but not the nested `baseURL_env` and `apiKey_env` fields.

## Fix Applied

Updated dispatcher and verifier Qwen lineage checks to require every
slash segment in the post-provider model string to be Qwen lineage.
Added verifier checks that `provider_config_redacted.options.baseURL_env`
and `.apiKey_env` match the route env binding. Refined the model-id
redaction suppression to preserve legitimate Qwen ids while rejecting
high-entropy unknown residue in model-id shaped fields.

## Testing

- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh scripts/cli-probe.sh`
- `python3 -m py_compile scripts/_lib/route_redaction.py examples/model-routing-opencode-fixture.py examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-neuralwatt-opencode-live-probe.py` (skipped: missing `NEURALWATT_BASE_URL`, `NEURALWATT_API_KEY`)
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `git diff --check`
- `bash scripts/verify-all.sh`
